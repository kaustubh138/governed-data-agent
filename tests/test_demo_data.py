"""Checks the demo database that `make data` loads.

Runs in its own container, on its own port, so the database in use isn't touched.
"""

import os
import signal
import socket
import subprocess
import time
from collections.abc import Iterator
from datetime import date
from pathlib import Path
from typing import LiteralString

import psycopg
import pytest
from psycopg import sql

pytestmark = pytest.mark.db

ROOT = Path(__file__).parents[1]
DEMO_SQL = ROOT / "data" / "demo.sql"
CHECKSUMS_SQL = ROOT / "data" / "checksums.sql"
CHECKSUMS = ROOT / "data" / "checksums.txt"
COMMAND_LIMIT_S = 120

ASHA, BEN, MEERA = 13, 12, 6  # Ernest Reed, Doris Cole and Tina Williamson

CLOSED_COLUMNS = {
    "project_task": [
        "effective_hours",
        "subtask_effective_hours",
        "total_hours_spent",
        "remaining_hours",
        "progress",
        "overtime",
    ],
    "hr_employee": ["hourly_cost"],
    "account_analytic_line": ["amount"],
}

OPEN_COLUMNS = {
    "project_project": ["id", "name", "active", "is_template", "date_start", "date"],
    "project_task_type": ["id", "name", "sequence"],
    "project_task": [
        "id",
        "name",
        "project_id",
        "stage_id",
        "parent_id",
        "priority",
        "state",
        "active",
        "date_deadline",
        "allocated_hours",
    ],
    "hr_employee": ["id", "name", "active", "parent_id"],
    "account_analytic_line": [
        "id",
        "name",
        "date",
        "unit_amount",
        "employee_id",
        "project_id",
        "task_id",
    ],
    "demo_info": ["today"],
}

FOREIGN_KEYS = {
    ("project_task", "project_id", "project_project"),
    ("project_task", "stage_id", "project_task_type"),
    ("project_task", "parent_id", "project_task"),
    ("hr_employee", "parent_id", "hr_employee"),
    ("account_analytic_line", "employee_id", "hr_employee"),
    ("account_analytic_line", "project_id", "project_project"),
    ("account_analytic_line", "task_id", "project_task"),
}


class DemoServer:
    """The project's own commands, pointed at a separate container."""

    def __init__(self, port: int) -> None:
        self.port = port
        self.env = os.environ | {
            "COMPOSE_PROJECT_NAME": "governed-data-agent-test",
            "GDA_DB_PORT": str(port),
        }

    def run(self, *command: str, **extra_env: str) -> subprocess.CompletedProcess[str]:
        """Run a command from the project's folder and return what it printed."""
        return subprocess.run(  # noqa: S603 - only this file's own commands
            command,
            cwd=ROOT,
            env=self.env | extra_env,
            capture_output=True,
            text=True,
            timeout=COMMAND_LIMIT_S,
        )

    def load(self) -> None:
        """Load the demo data, as a user would."""
        result = self.run("make", "data")
        assert result.returncode == 0, result.stderr

    def connect(self, database: str = "demo") -> psycopg.Connection:
        """Open a connection as the set-up login."""
        return psycopg.connect(
            host="127.0.0.1",
            port=self.port,
            user="postgres",
            password="postgres",  # noqa: S106 - the local demo container's published password
            dbname=database,
            autocommit=True,
        )

    def has_database(self, name: str) -> bool:
        """Say whether the server has a database with this name."""
        with self.connect("postgres") as connection:
            found = connection.execute("SELECT 1 FROM pg_database WHERE datname = %s", (name,))
            return found.fetchone() is not None


def _find_free_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return int(listener.getsockname()[1])


@pytest.fixture(scope="module")
def server() -> Iterator[DemoServer]:
    """A separate server with the demo data loaded, removed afterwards."""
    demo_server = DemoServer(_find_free_port())
    try:
        demo_server.load()
        yield demo_server
    finally:
        demo_server.run("make", "data-stop")


@pytest.fixture
def db(server: DemoServer) -> Iterator[psycopg.Connection]:
    """A connection to the loaded demo database."""
    with server.connect() as connection:
        yield connection


def _fetch_number(db: psycopg.Connection, query: LiteralString) -> int:
    row = db.execute(query).fetchone()
    assert row is not None
    return int(row[0])


# T1
def test_loading_twice_gives_the_saved_checksums(server: DemoServer) -> None:
    saved = CHECKSUMS.read_text(encoding="utf-8").split()
    query = CHECKSUMS_SQL.read_bytes()
    for _ in range(2):
        server.load()
        with server.connect() as connection:
            rows = connection.execute(query).fetchall()
        assert [f"{table}|{checksum}" for table, checksum in rows] == saved


# T2
def test_tables_and_columns_are_exactly_the_agreed_ones(db: psycopg.Connection) -> None:
    rows = db.execute(
        "SELECT table_name, column_name FROM information_schema.columns "
        "WHERE table_schema NOT IN ('pg_catalog', 'information_schema')"
    ).fetchall()
    expected = {
        (table, column)
        for columns_by_table in (OPEN_COLUMNS, CLOSED_COLUMNS)
        for table, columns in columns_by_table.items()
        for column in columns
    }
    assert set(rows) == expected


# T3
@pytest.mark.parametrize(
    ("table", "column"),
    [(table, column) for table, columns in CLOSED_COLUMNS.items() for column in columns],
)
def test_column_to_be_closed_has_something_to_hide(
    db: psycopg.Connection, table: str, column: str
) -> None:
    query = sql.SQL("SELECT count(*) FROM {} WHERE {} <> 0").format(
        sql.Identifier(table), sql.Identifier(column)
    )
    row = db.execute(query).fetchone()
    assert row is not None
    assert row[0] > 0


# T4
def test_hours_stored_on_a_task_equal_its_timesheet_lines(db: psycopg.Connection) -> None:
    wrong_tasks = db.execute(
        "SELECT task.id FROM project_task AS task "
        "LEFT JOIN account_analytic_line AS line ON line.task_id = task.id "
        "GROUP BY task.id "
        "HAVING abs(coalesce(task.effective_hours, 0) - coalesce(sum(line.unit_amount), 0)) > 0.001"
    ).fetchall()
    assert wrong_tasks == []


# T5
@pytest.mark.parametrize("employee_id", [ASHA, BEN, MEERA])
def test_person_has_hours_on_both_projects(db: psycopg.Connection, employee_id: int) -> None:
    rows = db.execute(
        "SELECT project_id FROM account_analytic_line WHERE employee_id = %s "
        "GROUP BY project_id HAVING sum(unit_amount) > 0 ORDER BY project_id",
        (employee_id,),
    ).fetchall()
    assert rows == [(1,), (2,)]


def test_people_are_the_agreed_employees(db: psycopg.Connection) -> None:
    rows = db.execute(
        "SELECT id, name, parent_id FROM hr_employee WHERE id = ANY(%s) ORDER BY id",
        ([ASHA, BEN, MEERA],),
    ).fetchall()
    assert rows == [
        (MEERA, "Tina Williamson", 1),
        (BEN, "Doris Cole", MEERA),
        (ASHA, "Ernest Reed", MEERA),
    ]


# T6
def test_stored_today_is_the_latest_timesheet_date(db: psycopg.Connection) -> None:
    stored = db.execute("SELECT today FROM demo_info").fetchall()
    latest = db.execute("SELECT max(date) FROM account_analytic_line").fetchall()
    assert stored == latest
    assert isinstance(stored[0][0], date)


# T7
def test_every_table_has_a_primary_key(db: psycopg.Connection) -> None:
    rows = db.execute(
        "SELECT conrelid::regclass::text FROM pg_constraint "
        "WHERE contype = 'p' AND connamespace = 'public'::regnamespace"
    ).fetchall()
    assert {table for (table,) in rows} == set(OPEN_COLUMNS)


def test_every_agreed_link_is_a_foreign_key(db: psycopg.Connection) -> None:
    rows = db.execute(
        "SELECT conrelid::regclass::text, attname, confrelid::regclass::text "
        "FROM pg_constraint JOIN pg_attribute ON attrelid = conrelid AND attnum = ANY(conkey) "
        "WHERE contype = 'f' AND connamespace = 'public'::regnamespace"
    ).fetchall()
    assert set(rows) == FOREIGN_KEYS


# T8
def test_interrupted_load_fails_and_the_next_one_succeeds(
    server: DemoServer, tmp_path: Path
) -> None:
    # A pipe that stays open holds the load halfway, so the interruption isn't a race.
    pipe = tmp_path / "half.sql"
    os.mkfifo(pipe)
    load = subprocess.Popen(  # noqa: S603 - the project's own script
        [str(ROOT / "data" / "load.sh"), str(pipe)],
        cwd=ROOT,
        env=server.env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    text = DEMO_SQL.read_text(encoding="utf-8")
    with pipe.open("w", encoding="utf-8") as half_written:
        half_written.write(text[: len(text) // 2])
        half_written.flush()
        _wait_until_partly_loaded(server)
        os.killpg(load.pid, signal.SIGINT)
        _, errors = load.communicate(timeout=COMMAND_LIMIT_S)
    assert load.returncode != 0
    assert "Error:" in errors
    assert not server.has_database("demo")

    server.load()
    assert server.has_database("demo")


def _wait_until_partly_loaded(server: DemoServer) -> None:
    deadline = time.monotonic() + COMMAND_LIMIT_S
    while time.monotonic() < deadline:
        if server.has_database("demo_loading"):
            with server.connect("demo_loading") as connection:
                if _fetch_number(
                    connection, "SELECT count(*) FROM pg_tables WHERE schemaname = 'public'"
                ):
                    return
        time.sleep(0.1)
    raise TimeoutError("the load never started")


def test_cut_off_file_is_never_ready(server: DemoServer, tmp_path: Path) -> None:
    # The file ends early but without a mistake in it, so only the checksums can tell.
    text = DEMO_SQL.read_text(encoding="utf-8")
    cut_file = tmp_path / "cut.sql"
    cut_file.write_text(text[: text.index("COPY public.demo_info")], encoding="utf-8")
    result = server.run("data/load.sh", str(cut_file))
    assert result.returncode != 0
    assert "no demo database" in result.stderr
    assert not server.has_database("demo")
    server.load()


def test_taken_port_is_named(server: DemoServer) -> None:
    result = server.run("make", "data", COMPOSE_PROJECT_NAME="governed-data-agent-port-test")
    server.run("make", "data-stop", COMPOSE_PROJECT_NAME="governed-data-agent-port-test")
    assert result.returncode != 0
    assert f"port {server.port} is taken" in result.stderr


def test_missing_docker_is_named(server: DemoServer) -> None:
    result = server.run("make", "data", DOCKER_HOST="tcp://127.0.0.1:1")
    assert result.returncode != 0
    assert "Docker isn't running" in result.stderr
