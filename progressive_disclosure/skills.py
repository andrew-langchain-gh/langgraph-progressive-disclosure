"""Discovery and parsing of Agent Skills on disk.

A skill is a directory containing a `SKILL.md` with YAML frontmatter:

    skills/
      csv-cleaning/
        SKILL.md                     <- frontmatter (level 1) + body (level 2)
        references/common-issues.md  <- bundled resource (level 3)

Both demos in this project read the same directory, so the from-scratch agent
and the Deep Agents agent are working from an identical skill library.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = PROJECT_ROOT / "skills"


@dataclass(frozen=True)
class Skill:
    """One skill on disk, split into its three disclosure levels."""

    name: str
    description: str
    directory: Path
    body: str

    @property
    def skill_md(self) -> Path:
        return self.directory / "SKILL.md"

    def resources(self) -> list[str]:
        """Paths of bundled files, relative to the skill directory."""
        return sorted(
            path.relative_to(self.directory).as_posix()
            for path in self.directory.rglob("*")
            if path.is_file() and path.name != "SKILL.md"
        )

    def read_resource(self, relative_path: str) -> str:
        """Read a bundled file, refusing anything outside the skill directory."""
        target = (self.directory / relative_path).resolve()
        if not target.is_relative_to(self.directory.resolve()):
            raise ValueError(f"{relative_path!r} escapes the {self.name} skill directory")
        if not target.is_file():
            available = ", ".join(self.resources()) or "none"
            raise FileNotFoundError(
                f"{relative_path!r} not found in skill {self.name!r}. Available: {available}"
            )
        return target.read_text()

    @property
    def metadata_size(self) -> int:
        """Characters the agent pays for at startup (level 1)."""
        return len(self.name) + len(self.description)

    @property
    def full_size(self) -> int:
        """Characters this skill would cost if fully inlined (levels 1-3)."""
        return (
            self.metadata_size
            + len(self.body)
            + sum(len(self.read_resource(name)) for name in self.resources())
        )


def _split_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        raise ValueError("SKILL.md must begin with YAML frontmatter delimited by ---")
    _, frontmatter, body = text.split("---", 2)
    return yaml.safe_load(frontmatter) or {}, body.lstrip("\n")


def discover_skills(skills_dir: Path = SKILLS_DIR) -> dict[str, Skill]:
    """Parse every skill under `skills_dir`, keyed by skill name."""
    skills: dict[str, Skill] = {}
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        metadata, body = _split_frontmatter(skill_md.read_text())
        name = metadata.get("name")
        description = metadata.get("description")
        if not name or not description:
            raise ValueError(f"{skill_md} frontmatter needs both `name` and `description`")
        if name != skill_md.parent.name:
            raise ValueError(f"{skill_md} declares name {name!r} but lives in {skill_md.parent.name!r}")
        skills[name] = Skill(
            name=name,
            description=description,
            directory=skill_md.parent,
            body=body,
        )
    if not skills:
        raise FileNotFoundError(f"no skills found under {skills_dir}")
    return skills
