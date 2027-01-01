"""Model clients: one interface, one class per provider."""

import os
import time
from typing import Any, Protocol, cast

from openai import OpenAI, omit
from openai.types.chat import ChatCompletionMessageParam
from openai.types.chat.completion_create_params import ResponseFormat

from governed_data_agent.records import JsonObject, Message, ModelReply


class ModelClient(Protocol):
    """Anything that can send chat messages to a model and return a ModelReply."""

    model_id: str

    def complete(
        self, messages: list[Message], response_format: JsonObject | None = None
    ) -> ModelReply:
        """Send `messages` once, non-streamed, and return the reply."""
        ...


class GroqClient:
    """Groq's OpenAI-compatible Chat Completions API."""

    BASE_URL = "https://api.groq.com/openai/v1"

    def __init__(
        self,
        api_key: str,
        model_id: str,
        temperature: float = 0,
        max_tokens: int = 2048,
        client: OpenAI | None = None,
    ) -> None:
        """`client` is an already-built OpenAI client; when None, one is made for Groq's API."""
        self.model_id = model_id
        self.temperature = temperature
        self.max_tokens = max_tokens
        self._client = client or OpenAI(base_url=self.BASE_URL, api_key=api_key)

    @classmethod
    def from_env(cls) -> "GroqClient":
        """Build from GROQ_API_KEY and GROQ_MODEL_ID (load .env first)."""
        return cls(api_key=os.environ["GROQ_API_KEY"], model_id=os.environ["GROQ_MODEL_ID"])

    def complete(
        self, messages: list[Message], response_format: JsonObject | None = None
    ) -> ModelReply:
        # The rest of the project uses plain dicts in the chat format, so it does not depend
        # on one provider's library; the casts mark the one place they become OpenAI's types.
        sdk_messages = cast(list[ChatCompletionMessageParam], messages)
        sdk_format = cast(ResponseFormat, response_format) if response_format is not None else omit
        t0 = time.perf_counter()
        response = self._client.chat.completions.create(
            model=self.model_id,
            messages=sdk_messages,
            temperature=self.temperature,
            max_completion_tokens=self.max_tokens,
            response_format=sdk_format,  # `omit` leaves the field out of the request entirely
        )
        total_latency_s = time.perf_counter() - t0

        choice = response.choices[0]
        # Any: the provider adds its own fields (Groq: total_time) to the usage it reports.
        usage: dict[str, Any] = response.usage.model_dump() if response.usage else {}
        details: dict[str, Any] = usage.get("completion_tokens_details") or {}
        server_total_s = usage.get("total_time")
        return ModelReply(
            content=choice.message.content,
            # gpt-oss returns its thinking in a separate field, next to the answer.
            reasoning=getattr(choice.message, "reasoning", None),
            finish_reason=choice.finish_reason,
            input_tokens=usage.get("prompt_tokens"),
            output_tokens=usage.get("completion_tokens"),
            reasoning_tokens=details.get("reasoning_tokens"),
            total_latency_s=total_latency_s,
            # Groq reports total_time as prompt + completion time, excluding queue time.
            server_latency_ms=None if server_total_s is None else round(server_total_s * 1000),
        )
