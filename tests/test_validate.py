"""ParsesCheck, and the order SqlValidator runs checks in."""

import pytest

from governed_data_agent.records import CheckResult
from governed_data_agent.validate import ParsesCheck, SqlValidator


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT id FROM project_task",
        "SELECT id FROM project_task;",
        "SELECT p.id, p.name FROM project_project p JOIN project_task t ON t.project_id = p.id "
        "WHERE t.date_deadline < CURRENT_DATE GROUP BY p.id, p.name HAVING COUNT(*) > 5;",
    ],
)
def test_one_valid_statement_passes(sql: str) -> None:
    assert ParsesCheck().check(sql).passed is True


@pytest.mark.parametrize(
    "sql, reason_part",
    [
        ("SELECT id FROM project_task; DELETE FROM project_task", "got 2"),
        ("Sure! Here is your query: SELECT id FROM project_task", "not valid SQL"),
        ("SELECT id FORM project_task", "not valid SQL"),
        ("", "got 0"),
    ],
)
def test_invalid_or_multiple_statements_fail(sql: str, reason_part: str) -> None:
    result = ParsesCheck().check(sql)
    assert result.passed is False
    assert reason_part in result.reason


class Fixed:
    """A stand-in check that always returns the same verdict."""

    def __init__(self, name: str, passed: bool) -> None:
        self.name, self.passed = name, passed

    def check(self, sql: str) -> CheckResult:
        return CheckResult(self.name, self.passed)


class NotWritten:
    name = "safe"

    def check(self, sql: str) -> CheckResult:
        raise NotImplementedError


def test_validator_runs_in_the_given_order_and_stops_at_first_failure() -> None:
    results = SqlValidator([Fixed("a", True), Fixed("b", False), Fixed("c", True)]).validate("x")
    assert [(r.name, r.passed) for r in results] == [("a", True), ("b", False)]


def test_unwritten_check_is_reported_as_todo() -> None:
    results = SqlValidator([ParsesCheck(), NotWritten()]).validate("SELECT 1")
    assert [(r.name, r.passed) for r in results] == [("parses", True), ("safe", None)]
