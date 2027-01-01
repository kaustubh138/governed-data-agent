"""Hello-world: three streamed model calls, each timed and logged to logs/calls.csv.

The provider is set by PROVIDER in .env: `bedrock` (Converse API via boto3)
or `groq` (OpenAI-compatible Chat Completions API). Run it with `gda hello`.
"""

import os
import time
from collections.abc import Callable
from functools import partial
from typing import Any, Protocol, cast

import boto3  # pyright: ignore[reportMissingTypeStubs]  (boto3 ships without types)
from openai import OpenAI

from governed_data_agent.runlog import log_call, utc_now

SYSTEM_PROMPT = "You are a concise assistant. Answer in at most three sentences."
EVENT_TYPES = {
    "messageStart",
    "contentBlockStart",
    "contentBlockDelta",
    "contentBlockStop",
    "messageStop",
    "metadata",
}
GROQ_BASE_URL = "https://api.groq.com/openai/v1"
PROMPT = "In two sentences: what is the difference between prefill and decode in LLM inference?"

# Any: token counts, seconds and text share one row, as the provider reported them.
type CallRow = dict[str, Any]


class BedrockClient(Protocol):
    """The one call used from boto3's Bedrock client, which has no types of its own."""

    def converse_stream(self, **kwargs: Any) -> dict[str, Any]:  # Any: boto3's own JSON shapes
        ...


def call_once(client: BedrockClient, model_id: str, prompt: str) -> CallRow:
    """Make one streamed Bedrock Converse call, print the answer and return its measurements.

    Timings are client-side, measured from just before the request: time to the first
    stream event, time to the first answer text, and total time. Token counts and the
    server latency come from the stream's final metadata event.
    """
    t0 = time.perf_counter()
    response = client.converse_stream(
        modelId=model_id,
        system=[{"text": SYSTEM_PROMPT}],
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": 1024},
    )

    ttft_first_event_s = None
    ttft_first_text_s = None
    input_tokens = None
    output_tokens = None
    server_latency_ms = None
    stop_reason = None
    answer_text = ""

    for event in response["stream"]:
        if len(event) != 1 or next(iter(event)) not in EVENT_TYPES:
            raise ValueError(f"unexpected event: {event}")
        if ttft_first_event_s is None:
            ttft_first_event_s = time.perf_counter() - t0
        if "contentBlockDelta" in event:
            delta = event["contentBlockDelta"]["delta"]
            if "text" in delta:
                if ttft_first_text_s is None:
                    ttft_first_text_s = time.perf_counter() - t0
                answer_text += delta["text"]
        elif "messageStop" in event:
            stop_reason = event["messageStop"]["stopReason"]
        elif "metadata" in event:
            input_tokens = event["metadata"]["usage"]["inputTokens"]
            output_tokens = event["metadata"]["usage"]["outputTokens"]
            server_latency_ms = event["metadata"]["metrics"]["latencyMs"]
    total_latency_s = time.perf_counter() - t0

    print(answer_text)

    return {
        "model_id": model_id,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_latency_s": total_latency_s,
        "ttft_first_event_s": ttft_first_event_s,
        "ttft_first_text_s": ttft_first_text_s,
        "server_latency_ms": server_latency_ms,
        "stop_reason": stop_reason,
    }


def call_once_groq(client: OpenAI, model_id: str, prompt: str) -> CallRow:
    """Make the same measured call through an OpenAI-compatible API (Groq).

    Reasoning and answer text arrive as separate delta fields; usage, including
    reasoning tokens and Groq's server-side timings, arrives at the end of the stream.
    """
    t0 = time.perf_counter()
    stream = client.chat.completions.create(
        model=model_id,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        max_completion_tokens=1024,
        stream=True,
        stream_options={"include_usage": True},
    )

    ttft_first_event_s = None
    ttft_first_text_s = None
    usage: CallRow | None = None
    stop_reason = None
    answer_text = ""

    for chunk in stream:
        if ttft_first_event_s is None:
            ttft_first_event_s = time.perf_counter() - t0
        if chunk.choices:
            choice = chunk.choices[0]
            text = choice.delta.content
            if text:
                if ttft_first_text_s is None:
                    ttft_first_text_s = time.perf_counter() - t0
                answer_text += text
            if choice.finish_reason:
                stop_reason = choice.finish_reason
        if chunk.usage:
            usage = chunk.usage.model_dump()
    total_latency_s = time.perf_counter() - t0

    print(answer_text)

    usage = usage or {}
    details: CallRow = usage.get("completion_tokens_details") or {}
    server_total_s = usage.get("total_time")
    return {
        "model_id": model_id,
        "input_tokens": usage.get("prompt_tokens"),
        "output_tokens": usage.get("completion_tokens"),
        "reasoning_tokens": details.get("reasoning_tokens"),
        "total_latency_s": total_latency_s,
        "ttft_first_event_s": ttft_first_event_s,
        "ttft_first_text_s": ttft_first_text_s,
        # Groq reports total_time as prompt + completion time, excluding queue time.
        "server_latency_ms": None if server_total_s is None else round(server_total_s * 1000),
        "stop_reason": stop_reason,
    }


def run() -> None:
    call: Callable[[str, str], CallRow]
    provider = os.environ.get("PROVIDER", "bedrock")
    if provider == "bedrock":
        region = os.environ["AWS_REGION"]
        model_id = os.environ["BEDROCK_MODEL_ID"]
        # boto3 has no types, so the cast states the one method used here.
        bedrock = cast(
            BedrockClient,
            boto3.client("bedrock-runtime", region_name=region),  # pyright: ignore[reportUnknownMemberType]
        )
        call = partial(call_once, bedrock)
    elif provider == "groq":
        region = "groq"
        model_id = os.environ["GROQ_MODEL_ID"]
        groq = OpenAI(base_url=GROQ_BASE_URL, api_key=os.environ["GROQ_API_KEY"])
        call = partial(call_once_groq, groq)
    else:
        raise SystemExit(f"unknown PROVIDER: {provider!r} (use bedrock or groq)")

    for run in range(1, 4):
        started = utc_now()
        row = call(model_id, PROMPT)
        log_call({**row, "ts_utc": started, "region": region, "note": f"hello-world run {run}"})
        print(
            f"run {run}: in={row['input_tokens']} out={row['output_tokens']} "
            f"reasoning={row.get('reasoning_tokens', '-')} "
            f"total={format_seconds(row['total_latency_s'])} "
            f"first_event={format_seconds(row['ttft_first_event_s'])} "
            f"first_text={format_seconds(row['ttft_first_text_s'])} server={row['server_latency_ms']}ms "
            f"stop={row['stop_reason']}"
        )


def format_seconds(value: float | None) -> str:
    """Format a duration in seconds for the summary line; a missing clock prints as '-'."""
    return "-" if value is None else f"{value:.2f}s"
