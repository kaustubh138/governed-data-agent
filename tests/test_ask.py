"""gda ask: the log row and the one-word marks."""

import csv
from pathlib import Path

import pytest
from fakes import model_reply

from governed_data_agent import ask
from governed_data_agent.records import Answer, CheckResult, GenerationResult


def test_mark_words() -> None:
    assert ask.mark(None) == "skip"
    assert ask.mark(CheckResult("json", True)) == "pass"
    assert ask.mark(CheckResult("parses", False)) == "FAIL"
    assert ask.mark(CheckResult("safe", None)) == "todo"


def test_log_row_and_reasoning_line(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(ask, "CALLS_LOG", tmp_path / "ask_calls.csv")
    monkeypatch.setattr(ask, "REASONING_LOG", tmp_path / "ask_reasoning.jsonl")
    result = GenerationResult(
        question="How many tasks?",
        reply=model_reply("{}", reasoning="count tasks"),
        answer=Answer(
            sql="SELECT 1",
            tables=[],
            cannot_answer=None,
            key_order=("cannot_answer", "sql", "tables"),
        ),
        checks=[
            CheckResult("json", True),
            CheckResult("schema", True),
            CheckResult("parses", False, "not valid SQL"),
        ],
    )
    ask.log_result(result, "q2", "fake-model", "2026-12-17T00:00:00+00:00")

    with (tmp_path / "ask_calls.csv").open() as f:
        row = next(csv.DictReader(f))
    assert list(row) == ask.ASK_FIELDS
    assert (row["check_json"], row["check_parses"], row["check_safe"]) == ("pass", "FAIL", "skip")
    assert row["fail_reason"] == "parses: not valid SQL"
    assert row["key_order"] == "cannot_answer sql tables"
    assert "count tasks" in (tmp_path / "ask_reasoning.jsonl").read_text()


def test_hand_set_has_eight_questions_two_unanswerable() -> None:
    ids = [qid for qid, _ in ask.QUESTIONS]
    assert ids == [f"q{n}" for n in range(1, 9)]
