"""gda hello (the streamed hello-world): both providers, with fake streams."""

from collections.abc import Iterator
from types import SimpleNamespace
from typing import Any, cast

import pytest
from openai import OpenAI

from governed_data_agent import hello
from governed_data_agent.records import JsonObject


class FakeBedrock:
    def __init__(self, events: list[dict[str, Any]]) -> None:  # Any: boto3's JSON shapes
        self.events = events

    def converse_stream(self, **kwargs: Any) -> dict[str, Any]:  # Any: as above
        return {"stream": iter(self.events)}


BEDROCK_EVENTS: list[dict[str, Any]] = [  # Any: as above
    {"messageStart": {"role": "assistant"}},
    {"contentBlockDelta": {"delta": {"reasoningContent": {"text": "thinking"}}}},
    {"contentBlockDelta": {"delta": {"text": "Prefill reads "}}},
    {"contentBlockDelta": {"delta": {"text": "the prompt."}}},
    {"contentBlockStop": {}},
    {"messageStop": {"stopReason": "end_turn"}},
    {"metadata": {"usage": {"inputTokens": 30, "outputTokens": 40}, "metrics": {"latencyMs": 700}}},
]


def test_bedrock_call_reads_events_into_a_row(capsys: pytest.CaptureFixture[str]) -> None:
    row = hello.call_once(FakeBedrock(BEDROCK_EVENTS), "model-x", "hi")
    assert capsys.readouterr().out.strip() == "Prefill reads the prompt."
    assert (row["input_tokens"], row["output_tokens"], row["server_latency_ms"]) == (30, 40, 700)
    assert row["stop_reason"] == "end_turn"
    assert row["ttft_first_event_s"] <= row["ttft_first_text_s"] <= row["total_latency_s"]


def test_bedrock_unknown_event_fails_loudly() -> None:
    with pytest.raises(ValueError, match="unexpected event"):
        hello.call_once(FakeBedrock([{"surprise": {}}]), "model-x", "hi")


def chunk(
    content: str | None = None,
    finish_reason: str | None = None,
    usage: JsonObject | None = None,
) -> SimpleNamespace:
    choices = [SimpleNamespace(delta=SimpleNamespace(content=content), finish_reason=finish_reason)]
    usage_obj = SimpleNamespace(model_dump=lambda: usage) if usage else None
    return SimpleNamespace(choices=choices if usage is None else [], usage=usage_obj)


class FakeGroq:
    def __init__(self, chunks: list[SimpleNamespace]) -> None:
        def create(**kwargs: object) -> Iterator[SimpleNamespace]:
            return iter(chunks)

        completions = SimpleNamespace(create=create)
        self.chat = SimpleNamespace(completions=completions)


def test_groq_call_reads_chunks_into_a_row(capsys: pytest.CaptureFixture[str]) -> None:
    chunks = [
        chunk(content=None),  # reasoning-only chunk: no answer text yet
        chunk(content="Decode writes "),
        chunk(content="tokens.", finish_reason="stop"),
        chunk(
            usage={
                "prompt_tokens": 80,
                "completion_tokens": 110,
                "total_time": 0.23,
                "completion_tokens_details": {"reasoning_tokens": 44},
            }
        ),
    ]
    row = hello.call_once_groq(cast(OpenAI, FakeGroq(chunks)), "openai/gpt-oss-120b", "hi")
    assert capsys.readouterr().out.strip() == "Decode writes tokens."
    assert (row["input_tokens"], row["output_tokens"], row["reasoning_tokens"]) == (80, 110, 44)
    assert row["server_latency_ms"] == 230
    assert row["stop_reason"] == "stop"
    assert row["ttft_first_event_s"] <= row["ttft_first_text_s"]


def test_format_seconds_shows_missing_clock_as_dash() -> None:
    assert hello.format_seconds(None) == "-"
    assert hello.format_seconds(1.234) == "1.23s"
