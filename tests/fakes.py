"""Stand-ins for the model API, so tests make no network calls."""

from types import SimpleNamespace
from typing import Any

from governed_data_agent.records import JsonObject, Message, ModelReply


def chat_response(
    content: str | None,
    reasoning: str | None = None,
    finish_reason: str = "stop",
    usage: JsonObject | None = None,
) -> SimpleNamespace:
    """Shaped like an openai ChatCompletion object, with only the fields the code reads."""
    message = SimpleNamespace(content=content, reasoning=reasoning)
    usage_obj = SimpleNamespace(model_dump=lambda: usage) if usage is not None else None
    return SimpleNamespace(
        choices=[SimpleNamespace(message=message, finish_reason=finish_reason)], usage=usage_obj
    )


class FakeCompletions:
    """Records each create() call and returns a fixed response."""

    def __init__(self, response: SimpleNamespace) -> None:
        self.response = response
        self.calls: list[dict[str, Any]] = []  # Any: whatever the code passes to the API

    def create(self, **kwargs: Any) -> SimpleNamespace:  # Any: as above
        self.calls.append(kwargs)
        return self.response


def fake_openai(response: SimpleNamespace) -> tuple[SimpleNamespace, FakeCompletions]:
    completions = FakeCompletions(response)
    return SimpleNamespace(chat=SimpleNamespace(completions=completions)), completions


def model_reply(
    content: str | None, finish_reason: str = "stop", reasoning: str | None = None
) -> ModelReply:
    return ModelReply(
        content=content,
        reasoning=reasoning,
        finish_reason=finish_reason,
        input_tokens=10,
        output_tokens=20,
        reasoning_tokens=5,
        total_latency_s=0.5,
        server_latency_ms=300,
    )


class FakeModelClient:
    """A ModelClient that returns a fixed reply and remembers what it was sent."""

    model_id = "fake-model"

    def __init__(self, reply: ModelReply) -> None:
        self.reply = reply
        self.sent: list[tuple[list[Message], JsonObject | None]] = []

    def complete(
        self, messages: list[Message], response_format: JsonObject | None = None
    ) -> ModelReply:
        self.sent.append((messages, response_format))
        return self.reply
