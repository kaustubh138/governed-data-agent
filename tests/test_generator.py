"""SqlGenerator: wires prompt -> client -> parser -> validator, with stand-ins."""

from fakes import FakeModelClient, model_reply

from governed_data_agent.answer import RESPONSE_FORMAT
from governed_data_agent.generator import SqlGenerator
from governed_data_agent.records import CheckResult, GenerationResult, Message
from governed_data_agent.validate import ParsesCheck, SqlValidator


class EchoPrompt:
    def build(self, question: str) -> list[Message]:
        return [{"role": "user", "content": question}]


class PassSafe:
    name = "safe"

    def check(self, sql: str) -> CheckResult:
        return CheckResult("safe", True)


def generator(content: str, finish_reason: str = "stop") -> tuple[SqlGenerator, FakeModelClient]:
    client = FakeModelClient(model_reply(content, finish_reason))
    validator = SqlValidator([ParsesCheck(), PassSafe()])
    return SqlGenerator(client=client, prompt=EchoPrompt(), validator=validator), client


def verdicts(result: GenerationResult) -> list[tuple[str, bool | None]]:
    return [(c.name, c.passed) for c in result.checks]


def test_prompt_and_strict_format_reach_the_client() -> None:
    gen, client = generator('{"sql":"SELECT 1","tables":[],"cannot_answer":null}')
    gen.run("how many?")
    messages, response_format = client.sent[0]
    assert messages == [{"role": "user", "content": "how many?"}]
    assert response_format is RESPONSE_FORMAT


def test_sql_answer_passes_all_four_checks() -> None:
    gen, _ = generator('{"sql":"SELECT 1","tables":[],"cannot_answer":null}')
    result = gen.run("q")
    assert verdicts(result) == [("json", True), ("schema", True), ("parses", True), ("safe", True)]
    assert result.first_failure is None


def test_cannot_answer_skips_the_sql_checks() -> None:
    gen, _ = generator('{"sql":null,"tables":[],"cannot_answer":"no such table"}')
    result = gen.run("q")
    assert verdicts(result) == [("json", True), ("schema", True)]
    assert result.check("parses") is None
    assert result.answer is not None
    assert result.answer.cannot_answer == "no such table"


def test_bad_sql_stops_at_parses() -> None:
    gen, _ = generator('{"sql":"Sure! SELECT 1","tables":[],"cannot_answer":null}')
    result = gen.run("q")
    assert verdicts(result) == [("json", True), ("schema", True), ("parses", False)]
    assert result.first_failure is not None
    assert result.first_failure.name == "parses"


def test_cut_off_reply_stops_at_json() -> None:
    gen, _ = generator('{"sql":"SEL', finish_reason="length")
    result = gen.run("q")
    assert verdicts(result) == [("json", False)]
    assert result.answer is None
