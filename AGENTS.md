# AGENTS instructions

governed-data-agent answers plain-English questions about a company's database. Each person gets only the data they may see, and is told when that isn't everything.

## Principles

In order of priority. When two conflict, the higher one wins, even if a question then goes unanswered.

1. **Safety.** A person must never receive data their policy doesn't allow: not in an answer, an error, a log they can see, or a hint such as a row count. If the system can't decide, it must refuse.
2. **Honesty.** Every answer must state what data it covers. Never present a partial result as complete, or hidden data as "none".
3. **Accuracy.** An answer must be correct for the question asked. Never claim accuracy without a measurement.
4. **Repeatability.** The same setup steps must work on a new database, and the same tests must give the same result on any machine.

## Environment setup

- Install the locked dependencies: `uv sync`
- Copy `.env.example` to `.env` and fill it in. Only `gda hello` and `gda ask` need it; the tests don't.
- **Never install a database or another service on the host.** Run it in a Docker container.
- If Docker can't run, stop and say which command failed. Don't build a substitute.

## Commands

- **Run all tests:** `uv run pytest` (no model calls)
- **Run one test file:** `uv run pytest tests/test_validate.py`
- **Run one test:** `uv run pytest tests/test_validate.py::<test_name>`
- **Load the demo database:** `make data` (needs Docker; listens on port 5433)
- **Test the demo data:** `make test-data` (needs Docker; uses its own container)
- **Format the code:** `uv run ruff format`
- **Lint:** `uv run ruff check`
- **Check types:** `uv run pyright`
- **Ask the sample questions:** `uv run gda ask` (calls the model, and uses up quota)

CI runs the formatting check, the linter, the type check and the tests on pushes to `main` and on pull requests. A second job loads and tests the demo data.

## Repository structure

- `src/governed_data_agent/`: the package
  - `generator.py`: turns a question into checked SQL, using the modules below
  - `prompt.py`: builds the model's messages
  - `llm.py`: model clients, one class per provider
  - `answer.py`: the format of the model's answer, and its parser
  - `validate.py`: the SQL checks, one class per check
  - `records.py`: the data passed between modules
  - `cli.py`, `ask.py`, `hello.py`, `runlog.py`: the `gda` command and its logs
- `tests/`: tests, with stand-ins for the model in `fakes.py`
- `data/`: the demo data, and the scripts that create and load it
- `docs/spec.md`: what the product must do
- `docs/specs/`: one page per piece of work
- `docs/conventions.md`: how code is written

## Architecture boundaries

These hold for all code, including code not written yet.

1. **The database enforces who sees what.** The SQL checks are a second layer. A prompt is never a safety measure.
2. The agent connects as the person asking, **never as a superuser, a table owner, or a login that can skip row rules**.
3. Anything not listed is refused: tables, columns, functions and type changes.
4. The model step that writes SQL **never receives result rows**. The model step that writes the answer **has no tools**.
5. Raw database errors, query plans and the number of hidden rows **never reach the model or the person**.
6. Queries never read the real clock. Code passes in "today".

Section 7 of the spec lists the known limits. Don't report those as new findings.

## Development process

Complete each step before starting the next. Only the owner can approve, and approving one step doesn't approve the next.

1. **Specify.** Write the piece's page in `docs/specs/`: requirements, exclusions and tests. *The owner approves the page.*
2. **Test.** Write the tests the page names, and see them fail for the expected reason. For a safety rule, show that the attack works without the protection.
3. **Build.** Write only what the page requires, until every check passes. Never change a test to make it pass.
4. **Review.** A fresh subagent reviews every safety-related change. *Every finding is fixed, or accepted by the owner.*
5. **Report.** State what was built, what the tests showed, every failure and every choice made. *The owner approves the code.*
6. **Commit.** Propose the message, then commit. *The owner approves the message. Pushing needs its own approval.*

**What needs a page:** only code that is part of the product. Set-up work needs none: loading demo data, containers, CI and tools. Say what will be done first, show that it works, and get the commit approved as usual. Anything that decides who can see what is never set-up work.

**What counts as safety-related:** anything that affects who can see what (the policy, permissions, row rules, logins), which queries may run (the SQL checks), or what the model receives (the prompt, schema, results, errors). If it isn't clear, it counts.

**How the review works**
- The agent that wrote the code must not review it. The subagent starts without this conversation.
- Give it only the page, the changed files and `docs/conventions.md`. Don't tell it that the change is safe, or why it was written that way.
- It must not change any file. It reports each problem with the file and line.
- Pass all its findings to the owner, including any you disagree with.
- A review without findings isn't evidence of safety. Passing attack tests are.

## Coding and testing standards

- Read `docs/conventions.md` before writing or reviewing code.
- If a choice isn't covered there and will come up again, propose a line for it. Don't just pick one.

## Commits

- One commit does one thing. Its message is one plain line starting with a verb: "Add the gda command".
- Never mix reformatting with a change in behaviour.

## Boundaries

- **Ask first**
  - Anything that isn't on the approved page, including a new dependency.
  - Any change to an approved page or to the spec. Change it before the code, never after.
  - A requirement that is unclear or contradictory.
- **Never**
  - Write product code when no page in `docs/specs/` has the status **approved, in progress**.
  - Settle a disagreement between the spec, a page and the code by quietly changing one of them. The spec overrides the page, and both override the code; stop and report it.
  - Say that something works without showing the output that proves it.
  - Commit or print secrets. They live in `.env`, which Git ignores.
  - Put a real company's data, names or credentials in the code, tests or logs.

## References

- [`docs/spec.md`](docs/spec.md): read before changing any behaviour
- [`docs/specs/`](docs/specs/): read the page in progress before writing any test or code
- [`docs/conventions.md`](docs/conventions.md)
- [`README.md`](README.md)
