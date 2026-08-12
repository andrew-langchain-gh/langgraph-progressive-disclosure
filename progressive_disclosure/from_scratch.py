"""Progressive disclosure built from scratch on `create_agent`.

No Deep Agents dependency. The whole mechanism is three pieces:

  Level 1  a middleware appends `name: description` for every skill to the
           system prompt on each model call — a few hundred characters total.
  Level 2  a `load_skill` tool returns the full SKILL.md body, and only for the
           skill the model asked for.
  Level 3  a `read_skill_resource` tool returns a file bundled with a skill,
           reachable only because the SKILL.md body linked to it.

The model never sees a skill body it did not ask for.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse
from langchain.messages import SystemMessage
from langchain.tools import tool

from progressive_disclosure.skills import Skill, discover_skills

SYSTEM_PROMPT = """You are a data assistant.

Answer the user's question by following the procedures your skills define — do \
not improvise a procedure when a skill covers the task. Load a skill before you \
rely on it, and load only the skills the task actually needs."""

SKILLS_INSTRUCTIONS = """
## Available skills

Each entry below is a name and a description only. The full instructions live \
on disk and are not in your context yet.

{catalog}

Call `load_skill` to read the full instructions for a skill whose description \
matches the task. A loaded skill may point you at bundled reference files; read \
those with `read_skill_resource` when its instructions tell you to.
"""

class SkillDiscoveryMiddleware(AgentMiddleware):
    """Puts skill metadata in the prompt and skill bodies behind tools."""

    def __init__(self, skills: dict[str, Skill]) -> None:
        super().__init__()
        self.skills = skills
        self.tools = [self._load_skill_tool(), self._read_resource_tool()]

    @property
    def catalog(self) -> str:
        return "\n".join(f"- **{s.name}**: {s.description}" for s in self.skills.values())

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        addendum = SKILLS_INSTRUCTIONS.format(catalog=self.catalog)
        existing: list[str | dict] = (
            [dict(block) for block in request.system_message.content_blocks]
            if request.system_message
            else []
        )
        return handler(
            request.override(
                system_message=SystemMessage(
                    content=[*existing, {"type": "text", "text": addendum}]
                )
            )
        )

    def _load_skill_tool(self):
        skills = self.skills

        @tool
        def load_skill(skill_name: str) -> str:
            """Load the full instructions for one skill into context.

            Call this once the skill catalog in your system prompt shows a skill
            whose description matches the task at hand.

            Args:
                skill_name: The exact name of the skill, as listed in the catalog.
            """
            skill = skills.get(skill_name)
            if skill is None:
                available = ", ".join(skills)
                return f"No skill named {skill_name!r}. Available skills: {available}."
            resources = skill.resources()
            listing = (
                "\n\nFiles bundled with this skill, readable with read_skill_resource:\n"
                + "\n".join(f"- {name}" for name in resources)
                if resources
                else ""
            )
            return f"# Skill: {skill.name}\n\n{skill.body}{listing}"

        return load_skill

    def _read_resource_tool(self):
        skills = self.skills

        @tool
        def read_skill_resource(skill_name: str, relative_path: str) -> str:
            """Read a file bundled with a skill.

            Only call this when a skill you have already loaded refers you to the
            file by path.

            Args:
                skill_name: The skill that owns the file.
                relative_path: The file's path relative to the skill directory,
                    exactly as the skill's instructions wrote it.
            """
            skill = skills.get(skill_name)
            if skill is None:
                return f"No skill named {skill_name!r}. Available skills: {', '.join(skills)}."
            try:
                content = skill.read_resource(relative_path)
            except (FileNotFoundError, ValueError) as exc:
                return str(exc)
            return content

        return read_skill_resource


def build_agent(
    model: str,
    skills: dict[str, Skill] | None = None,
    extra_middleware: Sequence[AgentMiddleware] = (),
):
    """Compile the agent. `extra_middleware` lets the demo inspect the real prompt."""
    middleware = SkillDiscoveryMiddleware(skills or discover_skills())
    return create_agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        middleware=[middleware, *extra_middleware],
    )
