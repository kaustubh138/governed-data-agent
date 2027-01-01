"""runlog: CSV rows with a header, unknown-field guard, custom columns, JSON lines."""

import csv
import json
from pathlib import Path

import pytest

from governed_data_agent.runlog import FIELDS, log_call, log_json_line, utc_now


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open() as f:
        return list(csv.DictReader(f))


def test_header_written_once_and_rows_appended(tmp_path: Path) -> None:
    path = tmp_path / "logs" / "calls.csv"
    log_call({"model_id": "m", "note": "first"}, path)
    log_call({"model_id": "m", "note": "second"}, path)
    rows = read_rows(path)
    assert [r["note"] for r in rows] == ["first", "second"]
    assert list(rows[0]) == FIELDS


def test_missing_fields_are_blank_and_ts_defaults_to_now(tmp_path: Path) -> None:
    path = tmp_path / "calls.csv"
    log_call({"model_id": "m"}, path)
    row = read_rows(path)[0]
    assert row["input_tokens"] == ""
    assert row["ts_utc"].endswith("+00:00")


def test_unknown_field_raises(tmp_path: Path) -> None:
    with pytest.raises(KeyError, match="nope"):
        log_call({"nope": 1}, tmp_path / "calls.csv")


def test_custom_field_list(tmp_path: Path) -> None:
    path = tmp_path / "ask.csv"
    log_call({"question_id": "q1"}, path, fields=["ts_utc", "question_id"])
    assert read_rows(path)[0]["question_id"] == "q1"
    with pytest.raises(KeyError):
        log_call({"model_id": "m"}, path, fields=["ts_utc", "question_id"])


def test_json_lines_keep_long_text_intact(tmp_path: Path) -> None:
    path = tmp_path / "reasoning.jsonl"
    log_json_line({"q": "q1", "reasoning": 'line one\nline two, with "quotes"'}, path)
    log_json_line({"q": "q2", "reasoning": None}, path)
    records = [json.loads(line) for line in path.read_text().splitlines()]
    assert records[0]["reasoning"] == 'line one\nline two, with "quotes"'
    assert records[1]["reasoning"] is None


def test_utc_now_is_iso_seconds() -> None:
    assert len(utc_now()) == len("2026-12-17T11:23:56+00:00")
