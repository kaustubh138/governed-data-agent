"""Append one row per model call to a CSV log."""

import csv
import json
from collections.abc import Mapping
from datetime import UTC, datetime
from pathlib import Path

LOG_PATH = Path("logs/calls.csv")

FIELDS = [
    "ts_utc",  # call start time (UTC, ISO 8601)
    "model_id",
    "region",  # AWS region, or the provider name for non-AWS providers
    "input_tokens",  # from the response's usage, as billed
    "output_tokens",  # includes reasoning tokens, even if not shown
    "reasoning_tokens",  # part of output_tokens spent on reasoning, when the provider reports it
    "total_latency_s",  # client clock: request sent -> stream finished
    "ttft_first_event_s",  # client clock: request sent -> first stream event of any kind
    "ttft_first_text_s",  # client clock: request sent -> first visible answer text
    "server_latency_ms",  # server-side latency reported by the provider
    "stop_reason",
    "note",
]


def utc_now() -> str:
    """Current UTC time as ISO 8601, to the second."""
    return datetime.now(UTC).isoformat(timespec="seconds")


def log_call(row: Mapping[str, object], path: Path = LOG_PATH, fields: list[str] = FIELDS) -> None:
    """Append `row` to the CSV at `path`, writing the header if the file is new.

    `fields` is the column list for that file. Missing fields are left blank;
    unknown keys raise KeyError.
    """
    unknown = set(row) - set(fields)
    if unknown:
        raise KeyError(f"unknown log fields: {sorted(unknown)}")
    row = {"ts_utc": utc_now(), **row}  # callers pass ts_utc taken before the call
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    with path.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if is_new:
            writer.writeheader()
        writer.writerow(row)


def log_json_line(record: Mapping[str, object], path: Path) -> None:
    """Append `record` as one JSON line, for long text that does not fit a CSV cell."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
