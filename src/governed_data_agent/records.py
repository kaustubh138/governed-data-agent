"""Data passed between the parts of the question -> SQL pipeline."""

from dataclasses import dataclass

type Message = dict[str, str]  # one chat message: {"role": ..., "content": ...}
type JsonObject = dict[str, object]


@dataclass(frozen=True)
class ModelReply:
    """One model response, before any checking."""

    content: str | None  # the answer text (JSON under structured output)
    reasoning: str | None  # the model's thinking, when the provider returns it
    finish_reason: str | None  # "stop" if the model finished; "length" if cut off
    input_tokens: int | None
    output_tokens: int | None  # includes reasoning tokens
    reasoning_tokens: int | None
    total_latency_s: float  # client clock: request sent -> response received
    server_latency_ms: int | None  # provider-reported processing time


@dataclass(frozen=True)
class Answer:
    """A reply that matched the answer schema."""

    sql: str | None
    tables: list[str]
    cannot_answer: str | None
    key_order: tuple[str, ...] = ()  # order the keys arrived in; not promised by the schema


@dataclass(frozen=True)
class CheckResult:
    """The verdict of one named check."""

    name: str  # "json", "schema", "parses", "safe"
    passed: bool | None  # None: the check is not written yet
    reason: str = ""


@dataclass(frozen=True)
class GenerationResult:
    """Everything one question produced: the reply, the parsed answer and every check."""

    question: str
    reply: ModelReply
    answer: Answer | None  # None if the json or schema check failed
    checks: list[CheckResult]

    def check(self, name: str) -> CheckResult | None:
        """The result of the check called `name`, or None if it was not run."""
        return next((c for c in self.checks if c.name == name), None)

    @property
    def first_failure(self) -> CheckResult | None:
        return next((c for c in self.checks if c.passed is False), None)
