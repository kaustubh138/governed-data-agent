# governed-data-agent

Ask a question about your company's database in plain English. The goal is an agent that answers from only the data you are allowed to see, and says when that isn't everything.

**How the demo will behave.** Asha may see only her own hours. She asks, "How many hours did we log last week?" The agent will add up her own hours, and say that the answer covers only hers. Her manager, Meera, will ask the same question and get the whole team's total.

The access rules will be enforced by Postgres itself, not by asking the model to follow them.

## Status

**Early.** The agent turns a question into SQL and checks it. It doesn't connect to a database yet.

| Part | State |
|---|---|
| Question to SQL, in a strict answer format | Built |
| SQL checks: one valid statement, read-only, allowed tables only | Built. A check on which functions may be used is still to come |
| Access control for each person | Next |
| Running the query, and a labelled answer | Planned for the demo |
| Web page and live demo | Planned for the demo |
| Measured accuracy, charts and a designed web app | Planned after the demo |

The [product specification](docs/spec.md) describes the whole product. The demo will use Odoo's public demo data.

## Run it locally

Requires [uv](https://docs.astral.sh/uv/), and an API key for Groq.

```bash
cp .env.example .env      # set PROVIDER=groq and the Groq key and model; .env is git-ignored
uv run gda ask            # turns eight sample questions into SQL and checks each one
```

Each call is logged in `logs/`, with its tokens and timings. `uv run gda hello` is a smaller test of the connection, and also works with Amazon Bedrock.

## Load the demo data

Requires Docker and `make`.

```bash
make data         # starts Postgres 18 in a container and loads data/demo.sql
make test-data    # tests the data, in a separate container
make data-stop    # stops Postgres and deletes its data
```

The database is called `demo`, on `127.0.0.1:5433`. If that port is taken, choose another: `GDA_DB_PORT=5434 make data`. Running `make data` again replaces the data.

The data is a small part of Odoo's public demo company, under Odoo's LGPL-3 licence. [data/README.md](data/README.md) states where it came from and what was changed.

## Components

| Module | Role |
|---|---|
| `records.py` | The data passed between the other modules |
| `llm.py` | Talks to the model provider |
| `prompt.py` | Turns a question into the messages sent to the model |
| `answer.py` | Defines the answer's format, and checks each reply against it |
| `validate.py` | Checks the SQL, one class per check |
| `generator.py` | Puts the steps in order: prompt, model, answer, checks |
| `cli.py`, `ask.py`, `hello.py` | The `gda` command |

## Development

```bash
uv run ruff format        # format the code
uv run ruff check         # lint
uv run pyright            # check types
uv run pytest             # run the tests; no model calls and no Docker
```

- [Product specification](docs/spec.md): what the product must do
- [Coding standards](docs/conventions.md): how the code is written
- [AGENTS.md](AGENTS.md): how AI assistants work on this project

**Built with AI assistance.** Much of the code is written by AI. The author decides the design, and approves every specification and commit. New code that affects safety must also pass a separate AI review, and tests that try to break it.
