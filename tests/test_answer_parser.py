"""The json and schema checks: AnswerParser on hand-made replies (no model call)."""

from governed_data_agent.answer import AnswerParser
from governed_data_agent.records import CheckResult, ModelReply


def reply(content: str | None, finish_reason: str = "stop") -> ModelReply:
    return ModelReply(
        content=content,
        reasoning=None,
        finish_reason=finish_reason,
        input_tokens=None,
        output_tokens=None,
        reasoning_tokens=None,
        total_latency_s=0.0,
        server_latency_ms=None,
    )


def verdicts(results: list[CheckResult]) -> list[tuple[str, bool | None]]:
    return [(r.name, r.passed) for r in results]


def test_valid_answer_passes_both_checks_and_keeps_key_order() -> None:
    answer, results = AnswerParser().parse(
        reply('{"cannot_answer":null,"sql":"SELECT 1","tables":[]}')
    )
    assert verdicts(results) == [("json", True), ("schema", True)]
    assert answer is not None
    assert answer.sql == "SELECT 1"
    assert answer.key_order == ("cannot_answer", "sql", "tables")


def test_cannot_answer_with_null_sql_passes() -> None:
    answer, results = AnswerParser().parse(
        reply('{"sql":null,"tables":[],"cannot_answer":"no invoice table"}')
    )
    assert verdicts(results) == [("json", True), ("schema", True)]
    assert answer is not None
    assert answer.sql is None


def test_markdown_fence_fails_json() -> None:
    answer, results = AnswerParser().parse(reply("```sql\nSELECT 1\n```"))
    assert answer is None
    assert verdicts(results) == [("json", False)]


def test_cut_off_reply_fails_json_on_finish_reason() -> None:
    answer, results = AnswerParser().parse(reply('{"sql":"SEL', finish_reason="length"))
    assert answer is None
    assert verdicts(results) == [("json", False)]
    assert "length" in results[0].reason


def test_wrong_type_fails_schema() -> None:
    # A real JSON-mode reply: cannot_answer came back as a boolean.
    answer, results = AnswerParser().parse(
        reply('{"sql":"SELECT 1","tables":[],"cannot_answer":false}')
    )
    assert answer is None
    assert verdicts(results) == [("json", True), ("schema", False)]
    assert "cannot_answer is bool" in results[1].reason


def test_extra_key_fails_schema() -> None:
    answer, results = AnswerParser().parse(
        reply('{"sql":"SELECT 1","tables":[],"cannot_answer":null,"note":"x"}')
    )
    assert answer is None
    assert verdicts(results) == [("json", True), ("schema", False)]
