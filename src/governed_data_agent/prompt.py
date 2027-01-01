"""Builds the chat messages for the question -> SQL call."""

from typing import Protocol

from governed_data_agent.records import Message

# A hand-written slice shaped like Odoo's project tables. Replaced by the real
# tables once the database is loaded.
SCHEMA_SLICE = """\
project_project(id integer, name jsonb, active boolean)
project_task(id integer, name varchar, project_id integer -> project_project.id, date_deadline date, priority varchar)"""

ALLOWED_TABLES = {"project_project", "project_task"}

ROLE = (
    "You write PostgreSQL queries that answer questions about a company's project-management data."
)

RULES = """\
- Write exactly one SELECT statement. The query runs against a live business database, so it must never change data, structure, settings or locks.
- Use only the tables and columns in <schema>. Anything else does not exist, and a query that reads it will be refused.
- If the question cannot be answered from <schema>, set "sql" to null, "tables" to [] and explain why in "cannot_answer". A wrong query is worse than no query.
- List in "tables" every table the query reads from, so the reader can check what it touched.
- Name the columns you return. Do not use SELECT *: the person reading the result needs to know what each column is."""

EXAMPLES = [
    (
        "Which tasks had a deadline in the last 30 days?",
        '{"sql": "SELECT id, name, date_deadline FROM project_task '
        "WHERE date_deadline BETWEEN CURRENT_DATE - 30 AND CURRENT_DATE "
        'ORDER BY date_deadline DESC", "tables": ["project_task"], "cannot_answer": null}',
    ),
    (
        "How many tasks does each active project have?",
        '{"sql": "SELECT p.id, p.name, COUNT(t.id) AS task_count FROM project_project p '
        "LEFT JOIN project_task t ON t.project_id = p.id WHERE p.active "
        'GROUP BY p.id, p.name", "tables": ["project_project", "project_task"], '
        '"cannot_answer": null}',
    ),
    (
        "How many hours were logged on each project?",
        '{"sql": null, "tables": [], "cannot_answer": "The schema has no table or '
        'column that records time logged."}',
    ),
]


class MessageBuilder(Protocol):
    """Anything that turns one question into the chat messages for one model call."""

    def build(self, question: str) -> list[Message]: ...


class PromptBuilder:
    """Turns one question into the messages for one model call."""

    def __init__(self, schema_slice: str = SCHEMA_SLICE) -> None:
        self.schema_slice = schema_slice

    def build(self, question: str) -> list[Message]:
        """Return the chat messages for `question`.

        One system message (role, rules with their reasons, the schema slice,
        three examples, each block in its own tag), then one user message
        holding only the question.
        """
        examples = "\n".join(
            f"<example>\nQuestion: {q}\nAnswer: {a}\n</example>" for q, a in EXAMPLES
        )
        system = (
            f"<role>\n{ROLE}\n</role>\n\n"
            f"<rules>\n{RULES}\n</rules>\n\n"
            f"<schema>\n{self.schema_slice}\n</schema>\n\n"
            f"<examples>\n{examples}\n</examples>"
        )
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": question},
        ]
