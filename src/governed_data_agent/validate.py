"""Checks on the SQL inside an answer, one class per check, run in order by SqlValidator."""

from dataclasses import dataclass
from typing import Protocol

import sqlglot
from sqlglot import expressions as exp
from sqlglot.dialects.dialect import Dialect
from sqlglot.errors import ParseError
from sqlglot.optimizer.scope import traverse_scope

from governed_data_agent.records import CheckResult


@dataclass(frozen=True)
class SqlDialect:
    """The facts about one database that the checks need; the checks themselves stay generic."""

    name: str  # sqlglot dialect name
    default_schema: str  # the schema a table name without one resolves to

    def fold(self, identifier: object) -> str:
        """A name as this database resolves it (e.g. Postgres lowercases unquoted names)."""
        if not isinstance(identifier, exp.Identifier):
            return ""
        return Dialect.get_or_raise(self.name).normalize_identifier(identifier.copy()).name

    def qualify(self, table: str) -> tuple[str, str]:
        """An allowed-list entry as (schema, table): 'project_task' -> ('public', 'project_task')."""
        parsed = exp.to_table(table, dialect=self.name)
        return (self.fold(parsed.args.get("db")) or self.default_schema, self.fold(parsed.this))


POSTGRES = SqlDialect(name="postgres", default_schema="public")


class SqlCheck(Protocol):
    """One check on the SQL text: takes the SQL, returns a verdict."""

    name: str

    def check(self, sql: str) -> CheckResult: ...


class ParsesCheck:
    """`sql` is valid SQL and exactly one statement (counted from the parse tree)."""

    name = "parses"

    def __init__(self, dialect: SqlDialect = POSTGRES) -> None:
        self.dialect = dialect

    def check(self, sql: str) -> CheckResult:
        try:
            trees = [t for t in sqlglot.parse(sql, read=self.dialect.name) if t is not None]
        except ParseError as e:
            first_line = str(e).splitlines()[0]
            return CheckResult(self.name, False, f"not valid SQL: {first_line}")

        if len(trees) != 1:
            return CheckResult(self.name, False, f"expected 1 statement, got {len(trees)}")
        return CheckResult(self.name, True)


class SafeCheck:
    """The one statement is read-only and reads only from `allowed_tables`.

    Runs only after ParsesCheck passed.
    """

    name = "safe"

    # Nodes that make a query write, create or lock, wherever they appear in the tree.
    WRITE_NODES = (exp.Insert, exp.Update, exp.Delete, exp.Merge, exp.Into, exp.Lock)

    def __init__(self, allowed_tables: set[str], dialect: SqlDialect = POSTGRES) -> None:
        self.allowed_tables = allowed_tables
        self.dialect = dialect
        self.allowed = {dialect.qualify(table) for table in allowed_tables}

    def check(self, sql: str) -> CheckResult:
        tree = sqlglot.parse_one(sql, read=self.dialect.name)

        if not isinstance(tree, exp.Query):
            return CheckResult(self.name, False, f"not a query: {tree.key.upper()} statement")

        unsafe = tree.find(*self.WRITE_NODES)
        if unsafe is not None:
            return CheckResult(self.name, False, f"not read-only: contains {unsafe.key.upper()}")

        cte_refs = self._cte_references(tree)
        for table in tree.find_all(exp.Table):
            if isinstance(table.this, exp.Func) or id(table) in cte_refs:
                continue
            schema = self.dialect.fold(table.args.get("db")) or self.dialect.default_schema
            if (schema, self.dialect.fold(table.this)) not in self.allowed:
                written = ".".join(part for part in (table.db, table.name) if part)
                return CheckResult(self.name, False, f"table not allowed: {written}")

        return CheckResult(self.name, True)

    @staticmethod
    def _cte_references(tree: exp.Query) -> set[int]:
        """Table nodes that name a CTE visible where they stand, by scope (not just by name).

        A same-named table outside the CTE's scope, or inside a non-recursive CTE's own body,
        is the real table and stays checked.
        """
        refs: set[int] = set()
        for scope in traverse_scope(tree):
            for table in scope.tables:
                if not table.db and table.name in scope.cte_sources:
                    refs.add(id(table))
        return refs


class SqlValidator:
    """Runs SQL checks in the order given (cheapest first) and stops at the first failure."""

    def __init__(self, checks: list[SqlCheck]) -> None:
        self.checks = list(checks)

    def validate(self, sql: str) -> list[CheckResult]:
        results: list[CheckResult] = []
        for check in self.checks:
            try:
                result = check.check(sql)
            except NotImplementedError:
                result = CheckResult(check.name, None, "check not written yet")
            results.append(result)
            if result.passed is False:
                break
        return results
