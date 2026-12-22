"""Smoke test: each question -> SqlGenerator -> every check (json, schema, parses, safe).

Prints the model's reasoning, the answer and every check; logs one row per call
to logs/ask_calls.csv and the reasoning text to logs/ask_reasoning.jsonl.
"""

from pathlib import Path

from dotenv import load_dotenv

from governed_data_agent.generator import SqlGenerator
from governed_data_agent.llm import GroqClient
from governed_data_agent.prompt import ALLOWED_TABLES, PromptBuilder
from governed_data_agent.records import CheckResult, GenerationResult
from governed_data_agent.runlog import log_call, log_json_line, utc_now
from governed_data_agent.validate import ParsesCheck, SafeCheck, SqlValidator

CALLS_LOG = Path("logs/ask_calls.csv")
REASONING_LOG = Path("logs/ask_reasoning.jsonl")

ASK_FIELDS = [
    "ts_utc", "model_id", "question_id", "question",
    "input_tokens", "output_tokens", "reasoning_tokens",
    "total_latency_s", "server_latency_ms", "finish_reason",
    "key_order",            # order the keys came back in (schema order is not promised)
    "check_json", "check_schema", "check_parses", "check_safe",
    "fail_reason",          # name and reason of the first failed check, if any
    "sql", "cannot_answer", "note",
]

# Hand set for the smoke test: the last two cannot be answered from the schema slice.
QUESTIONS = [
    ("q1", "Which projects have more than 5 overdue tasks?"),
    ("q2", "How many tasks does each project have?"),
    ("q3", "List the high-priority tasks due in the next 7 days."),
    ("q4", "Which active projects have no tasks?"),
    ("q5", "What is the name of the project with the most tasks?"),
    ("q6", "How many tasks have no deadline?"),
    ("q7", "What was our revenue from invoices last month?"),
    ("q8", "Who is assigned to the most tasks?"),
]


def build_generator() -> SqlGenerator:
    validator = SqlValidator([ParsesCheck(), SafeCheck(ALLOWED_TABLES)])
    return SqlGenerator(client=GroqClient.from_env(), prompt=PromptBuilder(), validator=validator)


def log_result(result: GenerationResult, question_id: str, model_id: str, started: str) -> None:
    reply, answer, failed = result.reply, result.answer, result.first_failure
    row = {
        "ts_utc": started,
        "model_id": model_id,
        "question_id": question_id,
        "question": result.question,
        "input_tokens": reply.input_tokens,
        "output_tokens": reply.output_tokens,
        "reasoning_tokens": reply.reasoning_tokens,
        "total_latency_s": round(reply.total_latency_s, 3),
        "server_latency_ms": reply.server_latency_ms,
        "finish_reason": reply.finish_reason,
        "key_order": " ".join(answer.key_order) if answer else "",
        **{f"check_{name}": mark(result.check(name))
           for name in ("json", "schema", "parses", "safe")},
        "fail_reason": f"{failed.name}: {failed.reason}" if failed else "",
        "sql": answer.sql if answer else "",
        "cannot_answer": answer.cannot_answer if answer else "",
        "note": "smoke test",
    }
    log_call(row, CALLS_LOG, ASK_FIELDS)
    log_json_line({"ts_utc": started, "question_id": question_id,
                   "reasoning": reply.reasoning}, REASONING_LOG)


def mark(result: CheckResult | None) -> str:
    """pass / FAIL / skip (check not run, e.g. no SQL) / todo (check not written)."""
    if result is None:
        return "skip"
    return {True: "pass", False: "FAIL", None: "todo"}[result.passed]


def show(question_id: str, result: GenerationResult) -> None:
    reply = result.reply
    print(f"\n=== {question_id}: {result.question}")
    print(f"--- thinking ({reply.reasoning_tokens} reasoning tokens)")
    print(reply.reasoning or "(none returned)")
    print("--- answer")
    print(result.answer if result.answer is not None else reply.content)
    for c in result.checks:
        print(f"{c.name:<7} {mark(c):<4} {c.reason}")
    print(f"in={reply.input_tokens} out={reply.output_tokens} "
          f"total={reply.total_latency_s:.2f}s finish={reply.finish_reason}")


def main() -> None:
    load_dotenv()
    generator = build_generator()
    for question_id, question in QUESTIONS:
        started = utc_now()
        result = generator.run(question)
        log_result(result, question_id, generator.client.model_id, started)
        show(question_id, result)


if __name__ == "__main__":
    main()
