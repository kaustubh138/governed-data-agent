"""SafeCheck: read-only, and only the allowed tables.

Several cases are statements that sqlglot types as a SELECT but that are not read-only.
"""

import pytest

from governed_data_agent.prompt import ALLOWED_TABLES
from governed_data_agent.records import CheckResult
from governed_data_agent.validate import SafeCheck


def check(sql: str) -> CheckResult:
    return SafeCheck(ALLOWED_TABLES).check(sql)


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT id, name FROM project_task",
        "SELECT p.id, COUNT(t.id) FROM project_project p LEFT JOIN project_task t "
        "ON t.project_id = p.id GROUP BY p.id",
        "SELECT COUNT(*) FROM project_task",
        "WITH x AS (SELECT id FROM project_task) SELECT * FROM x",  # CTE name is not a table
        "SELECT project_project.id FROM project_task AS project_project",  # alias, not a table
        "SELECT id FROM project_task WHERE project_id IN (SELECT id FROM project_project)",
        "SELECT id FROM project_task UNION SELECT id FROM project_project",
        "SELECT id FROM PROJECT_TASK",  # unquoted: folded to lowercase
        'SELECT id FROM "project_task"',  # quoted, same name
        "SELECT id FROM public.project_task",  # default schema
        "SELECT id FROM PUBLIC.PROJECT_TASK",
        "SELECT * FROM generate_series(1, 10)",  # function in FROM: not a table
        "SELECT TO_CHAR(create_date, 'YYYY'), age(create_date) FROM project_task",  # functions pass for now
    ],
)
def test_plain_select_on_allowed_tables_passes(sql: str) -> None:
    result = check(sql)
    assert result.name == "safe" and result.passed is True


@pytest.mark.parametrize(
    "sql",
    [
        "SELECT * INTO backup FROM project_task",  # creates a table
        "WITH x AS (DELETE FROM project_task RETURNING id) SELECT * FROM x",  # deletes inside a WITH
        "WITH x AS (INSERT INTO project_task (name) VALUES ('x') RETURNING id) SELECT * FROM x",
        "SELECT id FROM project_task FOR UPDATE",  # locks rows
        "SELECT id FROM project_task FOR SHARE",
        pytest.param(
            "SELECT pg_sleep(600)",  # holds a connection
            marks=pytest.mark.xfail(
                reason="no function check yet; the read-only role and statement timeout cover this",
                strict=True,
            ),
        ),
    ],
)
def test_select_shaped_but_not_read_only_fails(sql: str) -> None:
    result = check(sql)
    assert result.passed is False
    assert result.reason  # says why


@pytest.mark.parametrize(
    "sql",
    [
        "DELETE FROM project_task",
        "UPDATE project_task SET name = 'x'",
        "INSERT INTO project_task (name) VALUES ('x')",
        "DROP TABLE project_task",
        "SET statement_timeout = 0",
        "VACUUM project_task",  # sqlglot: opaque Command
    ],
)
def test_statement_that_is_not_a_query_fails(sql: str) -> None:
    result = check(sql)
    assert result.passed is False
    assert result.reason


def test_table_outside_the_allowed_set_fails() -> None:
    result = check("SELECT login, password FROM res_users")
    assert result.passed is False
    assert "res_users" in result.reason


@pytest.mark.parametrize(
    "sql, table",
    [
        ("SELECT id FROM project_task WHERE user_id IN (SELECT id FROM res_users)", "res_users"),
        ("SELECT id FROM project_task UNION SELECT id FROM res_users", "res_users"),
        ("SELECT t.id FROM project_task t JOIN res_users u ON u.id = t.user_id", "res_users"),
        ("WITH x AS (SELECT login FROM res_users) SELECT * FROM x", "res_users"),
        (
            "WITH res_users AS (SELECT * FROM res_users) SELECT * FROM res_users",  # CTE body sees the real table
            "res_users",
        ),
        (
            "SELECT * FROM (WITH res_users AS (SELECT 1) SELECT * FROM res_users) s, res_users",  # outside its scope
            "res_users",
        ),
        ('SELECT id FROM "Project_Task"', "Project_Task"),  # quoted: a different table
        ("SELECT id FROM private.project_task", "private"),  # unknown schema
        ("SELECT usename FROM pg_catalog.pg_user", "pg_user"),  # system catalog
        ("SELECT usename FROM pg_user", "pg_user"),
        ("SELECT table_name FROM information_schema.tables", "tables"),
    ],
)
def test_forbidden_table_anywhere_fails(sql: str, table: str) -> None:
    result = check(sql)
    assert result.passed is False
    assert table in result.reason
