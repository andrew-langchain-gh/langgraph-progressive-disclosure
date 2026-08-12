"""Demonstrate progressive disclosure of skills in a LangGraph agent.

    uv run main.py                 # both implementations, default question
    uv run main.py scratch         # hand-rolled middleware + load_skill tool
    uv run main.py deepagents      # Deep Agents SkillsMiddleware
    uv run main.py both -p "..."   # your own question
    uv run main.py scratch --show-prompt

Both implementations read the same `skills/` directory, so the difference you
see in the trace is the mechanism, not the content.
"""

from __future__ import annotations

import argparse
import os
import sys

from dotenv import load_dotenv

load_dotenv(override=True)

from langchain.messages import AIMessage, ToolCall, ToolMessage  # noqa: E402

from progressive_disclosure import discover_skills  # noqa: E402
from progressive_disclosure import from_scratch, trace, with_deepagents  # noqa: E402
from progressive_disclosure.prompt_capture import PromptCaptureMiddleware  # noqa: E402

DEFAULT_PROMPT = (
    "I have a CSV export of monthly transaction counts per branch. The date "
    "column has values like 03/04/2026 and the amount column has values like "
    '"1,204.50". What should I do before I can compare branches?'
)

DEFAULT_MODEL = os.getenv("MODEL", "anthropic:claude-opus-5")

LEVEL_TITLES = {
    2: "Full SKILL.md, pulled in on demand",
    3: "Bundled resource, pulled in only because the skill linked to it",
}


def disclosure_level(call: ToolCall) -> int | None:
    """Which disclosure level a tool call represents, if any.

    The from-scratch agent has one tool per level. The Deep Agents agent uses
    `read_file` for both, so the path decides: a SKILL.md is level 2, anything
    else under a skill directory is level 3.
    """
    name = call["name"]
    if name == "load_skill":
        return 2
    if name == "read_skill_resource":
        return 3
    if name == "read_file":
        path = str(call["args"].get("file_path", ""))
        if "/skills/" not in path:
            return None
        return 2 if path.endswith("SKILL.md") else 3
    return None


def show_level_one(system_prompt: str | None = None) -> None:
    skills = discover_skills()
    metadata_chars = sum(skill.metadata_size for skill in skills.values())
    full_chars = sum(skill.full_size for skill in skills.values())

    trace.level(1, "Metadata only, in the system prompt at startup")
    for skill in skills.values():
        trace.bullet(f"{skill.name}: {skill.description}")
    trace.note(
        f"{metadata_chars} characters of metadata describe a library of "
        f"{full_chars} characters on disk."
    )
    if system_prompt is not None:
        trace.note("System prompt actually sent to the model:")
        print()
        print("\n".join(f"    {line}" for line in system_prompt.splitlines()))
        print()


def run(agent, prompt: str, capture: PromptCaptureMiddleware, show_prompt: bool) -> None:
    print()
    trace.note(f"Question: {prompt}")

    def level_one() -> None:
        show_level_one(capture.system_prompt if show_prompt else None)

    printed_level_one = False
    seen_levels: set[int] = set()
    final = ""

    stream = agent.stream(
        {"messages": [{"role": "user", "content": prompt}]},
        {"recursion_limit": 40},
        stream_mode="updates",
    )
    for chunk in stream:
        for update in chunk.values():
            if not isinstance(update, dict):
                continue
            for message in update.get("messages", []) or []:
                if not printed_level_one and capture.system_prompt is not None:
                    level_one()
                    printed_level_one = True

                if isinstance(message, AIMessage):
                    for call in message.tool_calls:
                        level = disclosure_level(call)
                        if level is not None and level not in seen_levels:
                            seen_levels.add(level)
                            trace.level(level, LEVEL_TITLES[level])
                        args = ", ".join(f"{k}={v!r}" for k, v in call["args"].items())
                        trace.event(f"{call['name']}({args})")
                    if message.text and not message.tool_calls:
                        final = str(message.text)

                elif isinstance(message, ToolMessage):
                    content = str(message.content)
                    trace.note(f"  returned {len(content)} characters:")
                    trace.excerpt(content)

    if not printed_level_one:
        level_one()
    trace.answer(final or "(no final answer)")


def demo_scratch(prompt: str, model: str, show_prompt: bool) -> None:
    trace.banner("From scratch — create_agent + custom middleware + load_skill tool")
    capture = PromptCaptureMiddleware()
    agent = from_scratch.build_agent(model=model, extra_middleware=[capture])
    run(agent, prompt, capture, show_prompt)


def demo_deepagents(prompt: str, model: str, show_prompt: bool) -> None:
    trace.banner("Deep Agents — create_deep_agent(skills=[...]) + SkillsMiddleware")
    capture = PromptCaptureMiddleware()
    agent = with_deepagents.build_agent(model=model, extra_middleware=[capture])
    run(agent, prompt, capture, show_prompt)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "which",
        nargs="?",
        default="both",
        choices=["scratch", "deepagents", "both"],
        help="which implementation to run (default: both)",
    )
    parser.add_argument("-p", "--prompt", default=DEFAULT_PROMPT)
    parser.add_argument("-m", "--model", default=DEFAULT_MODEL)
    parser.add_argument(
        "--show-prompt",
        action="store_true",
        help="print the full system prompt the model received",
    )
    args = parser.parse_args()

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("ANTHROPIC_API_KEY is not set — copy .env.example to .env first.", file=sys.stderr)
        return 1

    if args.which in ("scratch", "both"):
        demo_scratch(args.prompt, args.model, args.show_prompt)
    if args.which in ("deepagents", "both"):
        demo_deepagents(args.prompt, args.model, args.show_prompt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
