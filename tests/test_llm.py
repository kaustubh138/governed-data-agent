"""GroqClient: the request it sends and how it maps the response into a ModelReply."""

from types import SimpleNamespace
from typing import cast

from fakes import FakeCompletions, chat_response, fake_openai
from openai import OpenAI, omit

from governed_data_agent.answer import RESPONSE_FORMAT
from governed_data_agent.llm import GroqClient
from governed_data_agent.records import JsonObject

USAGE: JsonObject = {
    "prompt_tokens": 306,
    "completion_tokens": 219,
    "total_time": 0.54,
    "completion_tokens_details": {"reasoning_tokens": 144},
}


def client_with(response: SimpleNamespace) -> tuple[GroqClient, FakeCompletions]:
    fake, completions = fake_openai(response)
    # The fake has only the part of the OpenAI client that GroqClient uses.
    client = GroqClient(
        api_key="test-key", model_id="openai/gpt-oss-120b", client=cast(OpenAI, fake)
    )
    return client, completions


def test_request_is_non_streamed_strict_and_greedy() -> None:
    client, completions = client_with(chat_response('{"sql":null}', usage=USAGE))
    messages = [{"role": "user", "content": "hi"}]
    client.complete(messages, RESPONSE_FORMAT)
    sent = completions.calls[0]
    assert sent["model"] == "openai/gpt-oss-120b"
    assert sent["messages"] == messages
    assert sent["temperature"] == 0
    assert sent["response_format"]["json_schema"]["strict"] is True
    assert "stream" not in sent


def test_no_response_format_sends_none() -> None:
    client, completions = client_with(chat_response("hello", usage=USAGE))
    client.complete([{"role": "user", "content": "hi"}])
    assert completions.calls[0]["response_format"] is omit


def test_reply_fields_are_mapped() -> None:
    client, _ = client_with(chat_response('{"a":1}', reasoning="thinking...", usage=USAGE))
    reply = client.complete([])
    assert reply.content == '{"a":1}'
    assert reply.reasoning == "thinking..."
    assert reply.finish_reason == "stop"
    assert (reply.input_tokens, reply.output_tokens, reply.reasoning_tokens) == (306, 219, 144)
    assert reply.server_latency_ms == 540
    assert reply.total_latency_s >= 0


def test_missing_usage_gives_none_not_a_crash() -> None:
    client, _ = client_with(chat_response("x", usage=None))
    reply = client.complete([])
    assert reply.input_tokens is None and reply.server_latency_ms is None
