"""A middleware that records the system prompt actually sent to the model.

Level 1 of progressive disclosure is a claim about the system prompt, so the
demo proves it by capturing the real prompt rather than reprinting what it
believes was injected.
"""

from __future__ import annotations

from collections.abc import Callable

from langchain.agents.middleware import AgentMiddleware, ModelRequest, ModelResponse


class PromptCaptureMiddleware(AgentMiddleware):
    """Stores the system prompt from the first model call of each run."""

    def __init__(self) -> None:
        super().__init__()
        self.tools = []
        self.system_prompt: str | None = None

    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        if self.system_prompt is None and request.system_message is not None:
            self.system_prompt = str(request.system_message.text)
        return handler(request)
