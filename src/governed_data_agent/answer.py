"""The answer contract (a strict JSON Schema) and the json and schema checks."""

import json
from typing import cast

from governed_data_agent.records import Answer, CheckResult, JsonObject, ModelReply

ANSWER_KEYS = ["sql", "tables", "cannot_answer"]

# Strict mode requires every property in `required` and `additionalProperties: false`;
# "optional" values are required keys that may be null.
ANSWER_SCHEMA: JsonObject = {
    "type": "object",
    "properties": {
        "sql": {
            "type": ["string", "null"],
            "description": "One PostgreSQL SELECT statement, or null if the question cannot be answered.",
        },
        "tables": {
            "type": "array",
            "items": {"type": "string"},
            "description": "The tables the SQL reads from; empty if there is no SQL.",
        },
        "cannot_answer": {
            "type": ["string", "null"],
            "description": "Why the question cannot be answered from the schema, or null.",
        },
    },
    "required": ANSWER_KEYS,
    "additionalProperties": False,
}

RESPONSE_FORMAT: JsonObject = {
    "type": "json_schema",
    "json_schema": {"name": "sql_answer", "strict": True, "schema": ANSWER_SCHEMA},
}


class AnswerParser:
    """The json and schema checks: the reply finished, parses as JSON, and matches ANSWER_SCHEMA."""

    def parse(self, reply: ModelReply) -> tuple[Answer | None, list[CheckResult]]:
        """Return the Answer (None if a check failed) and one CheckResult per check run.

        Failures are returned, not raised, so a bad reply can still be logged.
        """
        if reply.finish_reason != "stop":
            reason = f"finish_reason={reply.finish_reason!r}: the answer may be cut off"
            return None, [CheckResult("json", False, reason)]

        try:
            data = json.loads(reply.content or "")
        except json.JSONDecodeError as e:
            return None, [CheckResult("json", False, f"JSONDecodeError: {e.msg}")]
        results = [CheckResult("json", True)]

        problem = self._schema_problem(data)
        results.append(CheckResult("schema", problem is None, problem or ""))
        if problem is not None:
            return None, results
        answer = Answer(
            sql=data["sql"],
            tables=data["tables"],
            cannot_answer=data["cannot_answer"],
            key_order=tuple(data),
        )
        return answer, results

    @staticmethod
    def _schema_problem(data: object) -> str | None:
        """Describe the first way `data` breaks ANSWER_SCHEMA, or None if it matches."""
        if not isinstance(data, dict):
            return f"expected an object, got {type(data).__name__}"
        # isinstance cannot see what a dict or list holds; JSON keys are always strings.
        fields = cast(JsonObject, data)
        expected = set(ANSWER_KEYS)
        if set(fields) != expected:
            return f"keys {sorted(fields)} != {sorted(expected)}"
        for key in ("sql", "cannot_answer"):
            if fields[key] is not None and not isinstance(fields[key], str):
                return f"{key} is {type(fields[key]).__name__}, expected string or null"
        tables = fields["tables"]
        if not isinstance(tables, list) or not all(
            isinstance(t, str) for t in cast(list[object], tables)
        ):
            return "tables is not a list of strings"
        return None
