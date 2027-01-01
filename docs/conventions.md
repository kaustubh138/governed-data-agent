# Python Coding Standards

This document is the source of truth for how code is written in this project. It applies to `src/` and `tests/`.

The exact settings of the formatter, linter and type checker live in `pyproject.toml`. This document covers what those tools can't decide.

## Requirement Levels

- **MUST** and **MUST NOT** define requirements.
- **SHOULD** and **SHOULD NOT** define the expected default. Doing otherwise needs a stated reason.
- **MAY** marks an acceptable option.

New and changed code MUST follow these standards. Older code may not yet; don't copy a pattern from it only because it exists. A choice that will come up again MUST be proposed to the owner and added here.

## Engineering Priorities

When two goals compete, use this order:

1. Safety and correctness
2. Readability
3. Measured performance

## Design Principles

### Pragmatic SOLID

Code SHOULD follow the SOLID principles pragmatically. **Pragmatic means: apply a principle to solve a problem the code has now, never one it might have later.**

Start with the simplest code that works. Apply a principle when at least one of these is true:

- The code has a second responsibility, so two unrelated reasons could make it change.
- It is too complicated to understand or test in one go.
- A second version really exists, such as a second database, or a fake used in tests.
- One change keeps forcing edits in several places.

Otherwise, leave it simple. Code MUST NOT add a class, interface or setting for a need that doesn't exist yet.

| Principle | How it applies here |
|---|---|
| Single responsibility | `ParsesCheck` only parses. `SafeCheck` only decides what may be read |
| Open/closed | A new check is a new class in the list. `SqlValidator` doesn't change |
| Liskov substitution | Every model client returns the same `ModelReply`, so one can replace another |
| Interface segregation | `SqlCheck` asks for a name and one method, and nothing more |
| Dependency inversion | `SqlGenerator` is given its model client, so a test can pass a fake |

```python
# Preferred: one version exists, so use it directly
class PolicyLoader:
    def load(self, path: Path) -> Policy: ...


# Avoid: an interface for a second version that nobody needs
class PolicyLoaderProtocol(Protocol):
    def load(self, path: Path) -> Policy: ...
```

### Composition and Reuse

- Classes SHOULD be combined by passing one to another, not by inheritance.
- Base classes MUST be limited to `Protocol`, Pydantic's model, enums and exceptions.
- Look for an existing helper or constant before adding one. Repeated logic SHOULD be extracted on its second use.
- Unused parameters, functions and scaffolding MUST be removed.

## Code Layout

### Responsibilities

Each kind of code MUST call only the kinds below it. Any of them may use records.

| Kind | Responsible for | MUST NOT |
|---|---|---|
| Interface: `cli.py`, `ask.py` | reading input and showing results | hold rules |
| Flow: `generator.py` | putting the steps in order | know about one provider or database |
| Rules: `validate.py`, `answer.py` | deciding, and returning a verdict | print, or open connections |
| Adapters: `llm.py`, the database adapter | talking to one provider or database | decide who can see what |
| Records: `records.py` | holding data passed between the others | do work |

Only an adapter may import a provider's library or `psycopg`.

### Placing a New Class

1. Put it in the module that already has that job. A new check goes in `validate.py`.
2. If no module has that job, create one, named for the job.
3. When a module grows past about 400 lines, it SHOULD become a folder with one file per part.

Modules MUST NOT be called `utils`, `helpers` or `common`. Those names don't describe a job.

### Order Within a File

1. Docstring that states the file's one job
2. Imports
3. Constants
4. Records and interfaces
5. Classes
6. Functions

### Order Within a Class

```python
class SafeCheck:
    """What the class does, in one line."""

    name = "safe"                                                   # 1. constants

    def __init__(self, allowed_tables: set[str]) -> None: ...       # 2. construction

    @classmethod
    def from_policy(cls, policy: Policy) -> "SafeCheck": ...        # 3. other ways to build it

    def check(self, sql: str) -> CheckResult: ...                   # 4. public methods

    def _find_writes(self, tree: exp.Query) -> list[str]: ...       # 5. private methods
```

## Classes and Functions

- A class SHOULD be used when something holds settings or has more than one version. Otherwise, write a function.
- A `Protocol` SHOULD be used only when there is a second version, counting a test fake.
- A class MUST receive what it depends on through `__init__`. Only a `from_env()` method may read environment variables.
- Records MUST be frozen dataclasses. Pydantic is used only for data from outside, such as a YAML file.
- Functions MUST return results, not print them. Only the interface prints.

## Type Annotations

- Every parameter and return value MUST be annotated, in `src/` and in `tests/`, including `-> None`.
- Class attributes MUST be annotated where the type isn't obvious from the value. Local variables follow the same rule.
- Collections MUST state their contents: `dict[str, int]`, not `dict`.
- Code MUST use `str | None` and `list[str]`, not `Optional[str]` and `List[str]`.
- A small, fixed set of values MUST be an `Enum`, not loose text.
- `None` MUST have one meaning, stated where the field is defined. "Not run", "failed" and "empty" are different things.
- All code MUST pass Pyright in strict mode. When it complains, fix the type first. `Any`, `cast` and `# type: ignore` MUST have a comment giving the reason.

```python
# Preferred
def find_closed_columns(policy: Policy, role: str) -> list[str]: ...


# Avoid
def find_closed_columns(policy, role): ...
```

## Naming

| Kind | Form | Example |
|---|---|---|
| Module, folder | `snake_case` noun | `records.py` |
| Class | `PascalCase` noun | `PromptBuilder` |
| Check | `PascalCase` + `Check` | `SafeCheck` |
| Model client | provider + `Client` | `GroqClient` |
| Exception | `PascalCase` + `Error` | `PolicyError` |
| Function, method | `snake_case`, starting with a verb | `build_generator` |
| Yes/no value or function | starts with `is_`, `has_` or `can_` | `is_closed` |
| Variable, attribute | `snake_case` noun | `allowed_tables` |
| Constant | `UPPER_SNAKE_CASE` | `WRITE_NODES` |
| Enum and its members | `PascalCase`, `UPPER_SNAKE_CASE` | `Label.COMPLETE` |
| Private name | leading underscore | `_schema_problem` |
| Test | `test_` + the expected behaviour | `test_forbidden_table_anywhere_fails` |

- Names MUST use whole words. A short name MAY be used inside a line or two.
- Collections SHOULD be plural: `checks`, not `check_list`.
- Units MUST be in the name: `total_latency_s`.
- Names MUST use the specification's words: policy, row rule, label, scope. One idea has one name.
- A variable MUST be renamed when its meaning grows.

## Error Handling

- Expected problems MUST be returned. A model writing bad SQL is expected, so it gives a `CheckResult` with a reason.
- Broken setups MUST be raised. A missing policy file stops the program.
- A check that crashes, or can't decide, MUST count as failed.
- Code MUST catch the narrowest error, around the fewest lines. It MUST NOT use a bare `except` or hide an error.
- Use a built-in exception where one fits, and a named one otherwise. Code MUST NOT raise plain `Exception`.
- A translated error MUST keep its cause: `raise PolicyError(...) from exc`.
- A message MUST say what was wrong and what to do about it. It MUST NOT contain a secret, a result row or a hidden name.
- Raw database errors MUST stop at the database adapter. They go to the log, never to the model or the person.

## SQL and Database Access

- Values MUST be passed as parameters. Table and column names MUST go through `psycopg.sql.Identifier`.
- The model's SQL MUST run only after the validator, in a read-only transaction, as the person asking.
- SQL MUST be read with `sqlglot`, never with a regular expression.
- Rules MUST list what is allowed, not what is forbidden.
- Connections and transactions MUST be opened with `with`, so that they always close.
- SQL keywords are in capitals, and names are in lower case. SQL longer than three lines SHOULD go in a `.sql` file.

```python
# Preferred
cursor.execute("SELECT name FROM project_task WHERE id = %s", (task_id,))

# Avoid
cursor.execute(f"SELECT name FROM project_task WHERE id = {task_id}")
```

## Time, Numbers and Settings

- Code MUST NOT look up today's date on its own. "Today" is passed in.
- Times in logs MUST be UTC.
- Money and hours that are compared or added in Python MUST use `Decimal`, not `float`.
- Limits and settings MUST have a name and one home. A bare `200` MUST NOT appear inside a function.
- Text files MUST be opened with `encoding="utf-8"`.

## Logging

- Code MUST use the `logging` module.
- Logs SHOULD record what was decided and why: the check, its verdict and the rule's number.
- Logs MUST NOT contain secrets, result rows or a visitor's address.

## Comments and Docstrings

- Every public class and function MUST have a docstring: one line saying what it does, then only what the caller must know.
- A comment MUST give a reason the code can't show. If it says *what* a line does, rename something instead.
- Commented-out code MUST NOT be kept.

## Testing

- Test files MUST mirror the source: `validate.py` is tested in `test_validate.py`, or in `test_validate_<topic>.py` when there are many tests.
- Tests MUST be plain functions, and SHOULD check one behaviour each.
- Tests MUST check what comes out, not how it was done inside.
- Many inputs for the same behaviour SHOULD use `parametrize`, with a short note on why each is there.
- Every safety rule MUST have a test that tries to break it. The test's comment gives the rule's number, such as `S11`.
- Database rules MUST be tested on a real Postgres in a container, never on a fake.
- Tests MUST NOT call a model. Fakes live in `tests/fakes.py`.
- A known gap MUST be marked `xfail(strict=True)` with its reason, so that fixing it is noticed.
- A test MUST NOT be weakened or deleted to make it pass. If it is wrong, stop and ask the owner.

## Dependencies and Commits

- A new package MUST have a stated reason and the owner's approval. `uv.lock` is committed with it.
- A commit MUST do one thing. Its message is one plain line starting with a verb: "Add the gda command".
- Reformatting MUST NOT be mixed with a change in behaviour.

## Required Checks

| Command | Checks |
|---|---|
| `uv run ruff format` | layout |
| `uv run ruff check` | unused code, import order, likely bugs, security slips |
| `uv run pyright` | types |
| `uv run pytest` | behaviour |

All four MUST pass before a commit, and CI runs them again.
