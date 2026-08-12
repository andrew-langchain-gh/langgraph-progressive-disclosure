"""Console tracing so the disclosure boundaries are visible while the agent runs."""

from __future__ import annotations

import os
import shutil
import textwrap

_COLOR = os.getenv("NO_COLOR") is None and os.getenv("TERM") != "dumb"


def _paint(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m" if _COLOR else text


def _width() -> int:
    return min(shutil.get_terminal_size((100, 24)).columns, 100)


def banner(title: str) -> None:
    line = "=" * _width()
    print(f"\n{_paint(line, '90')}\n{_paint(title, '1;36')}\n{_paint(line, '90')}")


def level(number: int, title: str, note: str = "") -> None:
    """Announce one of the three progressive-disclosure levels."""
    label = _paint(f"LEVEL {number}", "1;33")
    suffix = f"  {_paint(note, '90')}" if note else ""
    print(f"\n{label}  {_paint(title, '1')}{suffix}")


def bullet(text: str, indent: int = 2) -> None:
    prefix = " " * indent + _paint("-", "90") + " "
    wrapped = textwrap.fill(
        text,
        width=_width(),
        initial_indent=prefix,
        subsequent_indent=" " * (indent + 2),
    )
    print(wrapped)


def event(label: str, detail: str = "") -> None:
    """A single step in the agent's run."""
    suffix = f" {_paint(detail, '90')}" if detail else ""
    print(f"  {_paint('>', '32')} {_paint(label, '32')}{suffix}")


def note(text: str) -> None:
    print(f"  {_paint(text, '90')}")


def excerpt(text: str, lines: int = 6, indent: int = 4) -> None:
    """Show the first few lines of something the agent just pulled into context."""
    body = [line for line in text.strip().splitlines() if line.strip()][:lines]
    pad = " " * indent
    for line in body:
        print(_paint(f"{pad}| {line[: _width() - indent - 2]}", "90"))
    print(_paint(f"{pad}| ...", "90"))


def answer(text: str) -> None:
    print(f"\n{_paint('ANSWER', '1;35')}")
    print(textwrap.indent(text.strip(), "  "))
