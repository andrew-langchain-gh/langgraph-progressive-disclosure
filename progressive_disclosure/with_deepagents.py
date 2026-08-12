"""The same progressive disclosure, using the Deep Agents `SkillsMiddleware`.

`create_deep_agent(skills=[...])` wires up `SkillsMiddleware`, which scans the
skill paths at startup, parses each SKILL.md frontmatter, and injects only
`name` and `description` into the system prompt (level 1). The agent reads the
full SKILL.md with the built-in `read_file` tool when it decides a skill
applies (level 2), and follows the links inside it to bundled files (level 3).

Same three levels as `from_scratch.py`; the difference is that the framework
owns levels 1 and 2 instead of your own middleware and tool.
"""

from __future__ import annotations

from collections.abc import Sequence

from deepagents import create_deep_agent
from deepagents.backends import FilesystemBackend
from langchain.agents.middleware import AgentMiddleware

from progressive_disclosure.skills import PROJECT_ROOT, SKILLS_DIR

SYSTEM_PROMPT = """You are a data assistant.

Answer the user's question by following the procedures your skills define — do \
not improvise a procedure when a skill covers the task. Read a skill's SKILL.md \
before you rely on it, and read only the skills the task actually needs. You do \
not need to write a todo list for a single-question task."""


def build_agent(model: str, extra_middleware: Sequence[AgentMiddleware] = ()):
    """A deep agent whose skills are read straight off disk."""
    return create_deep_agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        backend=FilesystemBackend(root_dir=PROJECT_ROOT, virtual_mode=True),
        skills=[f"/{SKILLS_DIR.relative_to(PROJECT_ROOT).as_posix()}/"],
        middleware=list(extra_middleware),
    )
