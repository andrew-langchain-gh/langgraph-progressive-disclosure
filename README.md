# Progressive disclosure of skills in a LangGraph agent

A skill library grows without bound; a context window does not. **Progressive
disclosure** is the pattern that reconciles them: the agent carries a one-line
description of every skill at all times, and pays for a skill's full
instructions only when it decides that skill applies.

This repo demonstrates the pattern twice over the same skill library — once
built from scratch on `create_agent`, once using the Deep Agents
`SkillsMiddleware` — and prints a console trace so you can watch each level of
disclosure happen.

```bash
cp .env.example .env      # set ANTHROPIC_API_KEY
uv run main.py            # both implementations, same question
```

## The three levels

| Level | What loads | When | Cost here |
| --- | --- | --- | --- |
| 1 — Metadata | `name` + `description` from each SKILL.md frontmatter | Every request, always in the system prompt | 613 characters, all three skills |
| 2 — Instructions | The full SKILL.md body | Only when the agent decides the skill applies | 2,068–2,491 characters per skill |
| 3 — Resources | Files bundled beside the SKILL.md | Only when the loaded instructions link to them | 944–2,068 characters per file |

Three small skills already cost 12,400 characters if you inline them all. The
metadata that lets the model choose between them costs 613. That ratio is the
whole argument, and it gets more lopsided with every skill you add.

## The skill library

Both agents read the same directory. Each skill is a folder whose name matches
the `name` in its frontmatter:

```
skills/
├── csv-cleaning/
│   ├── SKILL.md                          # frontmatter (L1) + body (L2)
│   └── references/common-issues.md       # L3
├── statistical-summary/
│   ├── SKILL.md
│   └── references/choosing-tests.md      # L3
└── report-formatting/
    ├── SKILL.md
    └── assets/report-template.md         # L3
```

```markdown
---
name: csv-cleaning
description: Clean and normalize messy tabular data before analysis — inconsistent
  headers, mixed date formats, duplicate rows, numeric columns stored as text, and
  ambiguous missing-value markers.
---

# CSV Cleaning
...
```

Only `name` and `description` are required. The description is doing the real
work: it is the *only* thing the model sees when deciding whether to spend
context on this skill, so it should say what the skill does **and when to reach
for it**. Level 3 is reachable only because the SKILL.md body links to it —
nothing scans the directory on the model's behalf.

`progressive_disclosure/skills.py` parses this layout and is shared by both
implementations.

## Implementation A — from scratch (`progressive_disclosure/from_scratch.py`)

Plain `create_agent`, no Deep Agents dependency. The mechanism is two pieces:

**A middleware appends the catalog to the system prompt** on every model call.
`wrap_model_call` gives you the outgoing request; `override` returns a modified
copy:

```python
class SkillDiscoveryMiddleware(AgentMiddleware):
    def __init__(self, skills: dict[str, Skill]) -> None:
        super().__init__()
        self.skills = skills
        self.tools = [self._load_skill_tool(), self._read_resource_tool()]

    def wrap_model_call(self, request, handler):
        addendum = SKILLS_INSTRUCTIONS.format(catalog=self.catalog)
        existing = [dict(b) for b in request.system_message.content_blocks]
        return handler(
            request.override(
                system_message=SystemMessage(content=[*existing, {"type": "text", "text": addendum}])
            )
        )
```

The catalog is `- **{name}**: {description}` per skill. Nothing else about the
skill is in the prompt.

**Tools hold the bodies.** `load_skill(skill_name)` returns the SKILL.md body
plus a listing of the files bundled with it; `read_skill_resource(skill_name,
relative_path)` returns one of those files. Both are registered by assigning to
`self.tools` in the middleware — `create_agent` picks up middleware-registered
tools automatically.

Building the catalog in `__init__` is fine for a fixed directory. If skills can
change while the process runs, load them in a `before_agent` hook instead so
each run sees the current library.

## Implementation B — Deep Agents (`progressive_disclosure/with_deepagents.py`)

The same three levels, with the framework owning levels 1 and 2:

```python
create_deep_agent(
    model=model,
    system_prompt=SYSTEM_PROMPT,
    backend=FilesystemBackend(root_dir=PROJECT_ROOT, virtual_mode=True),
    skills=["/skills/"],
)
```

`SkillsMiddleware` scans the paths in `skills=` at startup, parses each
frontmatter, and injects the name, description, and path into the system
prompt. Level 2 and level 3 both arrive through the built-in `read_file` tool —
there is no dedicated skill-loading tool, just the path the middleware
advertised.

Two things to know:

- **Paths in `skills=` are backend-relative and POSIX**, not OS paths. With
  `FilesystemBackend(root_dir=PROJECT_ROOT)`, `"/skills/"` means
  `PROJECT_ROOT/skills`. Skills need a backend that can actually read them; with
  the default `StateBackend` you seed files through `invoke(files={...})`
  instead.
- **Subagents do not inherit skills.** A custom subagent gets its own
  `"skills": [...]` key or it gets none.

### Which to use

Use `create_deep_agent(skills=[...])` unless you need something it does not do.
Reach for the from-scratch version when you want to own the mechanism —
skills that come from a database rather than a filesystem, a loading step that
enforces its own authorization, or gating a tool on whether the relevant skill
was loaded first (add `skills_loaded` to the state schema and have `load_skill`
return a `Command` that appends to it).

Note that `SkillsMiddleware` is importable on its own — `create_agent(...,
middleware=[FilesystemMiddleware(backend=b), SkillsMiddleware(backend=b,
sources=["./skills/"])])` is the middle path between the two, and takes
`sources=` rather than `skills=`.

## What the trace shows

```
uv run main.py scratch --show-prompt
```

```
LEVEL 1  Metadata only, in the system prompt at startup
  - csv-cleaning: Clean and normalize messy tabular data before analysis — ...
  - report-formatting: Format findings into a standard written report — ...
  - statistical-summary: Summarize a numeric dataset defensibly — ...
  613 characters of metadata describe a library of 12403 characters on disk.

LEVEL 2  Full SKILL.md, pulled in on demand
  > load_skill(skill_name='csv-cleaning')
  > load_skill(skill_name='statistical-summary')
    returned 2299 characters: ...

LEVEL 3  Bundled resource, pulled in only because the skill linked to it
  > read_skill_resource(skill_name='csv-cleaning', relative_path='references/common-issues.md')
```

The default question is about a messy CSV, and the agent loads `csv-cleaning`
and `statistical-summary` — never `report-formatting`, whose 3,627 characters
stay on disk. Ask a different question and the selection changes:

```bash
uv run main.py scratch -p "Turn these findings into a short report: branch 12 handled
  4,100 transactions in Q3 versus 3,900 at branch 7."
```

```
LEVEL 2  > load_skill(skill_name='report-formatting')
LEVEL 3  > read_skill_resource(skill_name='report-formatting', relative_path='assets/report-template.md')
         > load_skill(skill_name='statistical-summary')
```

`--show-prompt` prints the system prompt the model actually received, captured
by a middleware (`prompt_capture.py`) rather than reconstructed — level 1 is a
claim about the prompt, so the demo proves it from the prompt.

## Layout

```
main.py                              CLI and console trace
progressive_disclosure/
  skills.py                          SKILL.md discovery and frontmatter parsing
  from_scratch.py                    Implementation A
  with_deepagents.py                 Implementation B
  prompt_capture.py                  Middleware that records the real system prompt
  trace.py                           Console formatting
skills/                              The skill library both agents read
```

## Running it

```bash
uv run main.py [scratch|deepagents|both] [-p PROMPT] [-m MODEL] [--show-prompt]
```

Defaults to `anthropic:claude-opus-5`; override with `-m` or the `MODEL`
environment variable. `.env` is loaded with `override=True`, and
`LANGSMITH_TRACING=true` there will send full traces to LangSmith if you want
to inspect the token-level effect rather than the character counts printed here.
