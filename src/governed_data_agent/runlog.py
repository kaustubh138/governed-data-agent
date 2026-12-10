"""Append one row per model call to a CSV log."""

import csv
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path("logs/calls.csv")

FIELDS = [
    "ts_utc",               # call start time (UTC, ISO 8601)
    "model_id",
    "region",             # AWS region, or the provider name for non-AWS providers
    "input_tokens",         # from the response's usage, as billed
    "output_tokens",        # includes reasoning tokens, even if not shown
    "reasoning_tokens",     # part of output_tokens spent on reasoning, when the provider reports it
    "total_latency_s",      # client clock: request sent -> stream finished
    "ttft_first_event_s",   # client clock: request sent -> first stream event of any kind
    "ttft_first_text_s",    # client clock: request sent -> first visible answer text
    "server_latency_ms",    # server-side latency reported by the provider
    "stop_reason",
    "note",
]


def utc_now() -> str:
    """Current UTC time as ISO 8601, to the second."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def log_call(row: dict, path: Path = LOG_PATH) -> None:
    """Append `row` to the CSV at `path`, writing the header if the file is new.

    Missing fields are left blank; unknown keys raise KeyError.
    """
    unknown = set(row) - set(FIELDS)
    if unknown:
        raise KeyError(f"unknown log fields: {sorted(unknown)}")
    row = {"ts_utc": utc_now(), **row}  # callers pass ts_utc taken before the call
    path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not path.exists()
    with path.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(row)
