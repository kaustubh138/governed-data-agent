# Product specification

This document states what the product must do. It doesn't describe what is built so far; the README does that.

**How to read it**
- **Must** and **must not** mark requirements. Everything else explains them.
- Safety rules are numbered **S1** to **S17** and honesty rules **H1** to **H9**. Each piece's page in [`specs/`](specs/) names the rules it builds and the tests that prove them.

**How it changes**
- It changes only with the owner's approval, and before the code does.
- Each stage in section 8 is specified in full before work on it starts. Until then, it has one line.
- It states only what is required now. Reasons and history are kept elsewhere.

## 1. Product

**Purpose.** A person asks a question about their company's database in plain English. The product must answer from only the data that person may see, and must say when that isn't everything.

**Users**

| User | What they do |
|---|---|
| Data owner | Sets up a database once: reviews the schema file, and writes the definitions and the policy |
| Staff member | Asks questions. Never needs to know a table name |

**Out of scope.** The product must not change any data. It doesn't replace dashboards. It must not be described as supporting a database that hasn't passed the safety tests.

**Databases.** Postgres is the first. Everything specific to one database must sit in an adapter, so that another can be added without changing the rest.

**Example used throughout.** Asha is a team member and may see only her own hours. Ben is a colleague. Meera is a manager and may see everyone's hours.

## 2. Configuration

Three files describe a database to the product:

| File | Written by | Contains |
|---|---|---|
| `schema.generated.yaml` | code, from the database | tables, columns, types, links, and the values of approved columns |
| `definitions.yaml` | a person | the meaning of business words, formulas, and code labels |
| `policy.yaml` | a person | who may see which tables, columns and rows |

**What is in the files is approved.** The product must treat everything in `definitions.yaml` and `policy.yaml` as final. Anything not yet approved must stay out of both files.

**Form of the policy file.** Names in `<angle brackets>` are filled in for each database:

```yaml
<role>:
  <table>:
    columns: [<column>, <column>, ...]
    rows:    <row rule>
    say:     "<what these rows cover, in plain words>"

share_values: [<table>.<column>, ...]

closed:
  <table>:          <silent | may be named>
  <table>.<column>: <silent | may be named>
```

| Key | Meaning |
|---|---|
| `<role>` | a group of people with the same access. It may list any number of tables |
| `columns` | the columns this role may read |
| `rows` | the rows this role may read, as one of the three rules below |
| `say` | the words an answer uses to state its scope |
| `share_values` | the columns whose values the model may see, for every role |
| `closed` | tables and columns known to be closed. `silent`: never mentioned. `may be named`: an answer may say it exists, but is closed |

| Row rule | Written as |
|---|---|
| All rows | `all` |
| A column equals something about the person | `{<column>: person.<attribute>}` |
| A column is in a list belonging to the person | `{<column>: in person.<list>}` |

**Example.** Asha is a `team_member` and Meera is a `manager`:

```yaml
team_member:
  timesheet:
    columns: [employee_id, project_id, date, hours]
    rows:    {employee_id: person.employee_id}
    say:     "your own hours"

manager:
  timesheet:
    columns: [employee_id, project_id, date, hours]
    rows:    all
    say:     "everyone's hours"

share_values: [task_stage.name]

closed:
  timesheet.cost: may be named
  payroll:        silent
```

Both may read the same columns, but Asha gets only the rows with her own employee number. If she asks about cost, she is told that it exists and is closed to her. If she asks about payroll, she gets the same reply as for a table that doesn't exist.

**Requirements**
- **S1. Closed by default.** A table, column or row that the policy doesn't open must stay closed.
- **S2. Three kinds of row rule.** A rule that isn't one of the three above must be rejected as an error. The column a rule uses must be listed in `columns`.
- **S3. One role per person.** A person with two roles must be rejected as an error.
- **S4. No side doors.** A column that summarises a restricted table must stay closed. Odoo, for example, stores everyone's total hours on each task.
- **S5. Values stay private.** Values may be copied from a column into the model's prompt only if the policy's `share_values` list names that column.
- **S6. Closed names stay private.** A closed table must get the same reply as one that doesn't exist, unless the policy marks it `may be named`. One that the policy doesn't list at all is treated as `silent`.
- **H1. Scope in words.** Every row rule must have a `say` line that describes what it covers. Whoever changes a rule must check its `say` line too.

## 3. Access control

**The database enforces access.** Code must turn the policy into Postgres permissions and row rules in four steps: check the policy, show the changes, apply them in one transaction, then read them back and compare. The comparison must run again at every start, and a mismatch must stop the product.

- **S7. One login per person.** It must not be a superuser, a table owner, or a login that can skip row rules. The product must refuse to start with one that is.
- **S8. One source of identity.** Every row rule must ask a single function who is asking. The function must use the login name, a fixed search path with temporary tables last, and full table names. Nobody may create temporary tables in the demo database.
- **S9. Rules can't be widened.** Each row rule must have a second, restricting copy, so that a rule added later can't open more rows.
- **S10. Columns are closed by permission.** Views must not be used for this.

**Checks before the database.** These are a second layer and never replace the first. A query must be refused unless it passes all of them:

- **S11. Shape.** One `SELECT` statement that reads only tables and columns open to this person. System tables are refused.
- **S12. Functions.** Only these are allowed. A refused function must be logged by name, and is added only with the owner's approval.

| Use | Allowed functions |
|---|---|
| Totals | `sum` `count` `avg` `min` `max` |
| Numbers | `round` `abs` `ceil` `floor` |
| Empty values and choices | `coalesce` `nullif` `greatest` `least` |
| Dates | `date_trunc` `extract` `date_part` `to_char` `age` (with two dates) |
| Text | `lower` `upper` `trim` `length` |
| Ranking | `row_number` `rank` `dense_rank` |

- **S13. Type changes.** Only to number, text, true/false, date and time types.
- **S14. No clock.** A query must not read the real date or time in any form, including the words now, today, tomorrow and yesterday as text. Code passes in "today".
- **S15. Limits.** Every query must run in a read-only transaction, with a time limit and a row limit. Both are settings. The row limit starts at 200. The time limit is set in piece 1.3, from measured queries.
- **S16. Failure means refusal.** A check that crashes, or can't decide, counts as failed.

## 4. Answering a question

| Step | Done by | Receives |
|---|---|---|
| 1. Write the SQL | model | the question, the tables and columns open to this person, the person's own key, and "today" |
| 2. Check it | code | the SQL |
| 3. Run it | Postgres, as that person | the checked SQL |
| 4. Work out the facts | code | the result |
| 5. Write the answer | model, without tools | the facts from step 4, and the result only if it has fewer than ten rows |
| 6. Check the answer | code | the sentence and the result |

- **S17. The model's two steps are separate.** The step that writes SQL must never receive result rows. The step that writes the answer must have no tools.
- In the demo, each question goes through these steps once, with no second attempt.

**Labels.** Code, never the model, must give every answer one of three labels. They are tried in this order:

| Order | Label | Given when |
|---|---|---|
| 1 | Outside the data you can see | Postgres proves that only hidden rows could match |
| 2 | Complete | Postgres proves that no hidden row could change the answer, or the query reads no table with rows hidden from this person |
| 3 | May be partial | neither is proved |

- **H2. Proof is only for simple queries.** When rows are hidden, the first two labels may be given only to a plain `SELECT` with inner joins that reads each restricted table once.
- **H3. The label states its scope.** It must never appear without saying what it covers.
- **H4. Who writes the sentence.** The model does, from the facts in step 4. Code must write it for a zero, for a question that needs data the person can't see, and for a saved example question.
- **H5. Numbers come from the result.** A number in the sentence must be in the result, apart from rounding. A number found only in the question doesn't count.
- **H6. The SQL is available.** Every answer must be able to show the query behind it.
- **H7. Hidden data stays hidden.** Query plans and the number of hidden rows must never be shown.
- **H8. Errors aren't answers.** An error must never be presented as a result. Raw database errors must never reach the person or the model.

**Replies**

| Situation | What the person reads |
|---|---|
| Complete | "You logged 15 hours." *Complete for: your own hours* |
| Some rows are hidden | The answer, naming what it covers. *May be partial* |
| It needs data the person can't see | "I can't see other people's hours, so I can't work that out." The number is held back |
| The data is closed and `silent`, or doesn't exist | The same reply for both |
| The data is closed and `may be named` | That it exists but is closed to them, and whom to ask |
| A list was cut | "Showing 200 of 3,412 rows", counting only rows this person may see |
| The result is zero | A sentence that says which it is: a code that doesn't exist, hidden rows, or a true zero |
| The checks refused the query | "I couldn't turn that into a query I'm allowed to run. Try asking it another way." The reason is logged |
| A step timed out or failed | Which of the two happened, and that there is no answer |

## 5. Proof

| Command | Needs | Must show |
|---|---|---|
| `make prove` | Docker, no model key | every role, table and column behaves as the policy says, and every attack below fails |
| `make prove-llm` | a model key | the same questions, asked through a real model |

**Attacks.** Each must first be shown to work without the protection:
1. Functions that reveal row counts or table names.
2. Queries that look complete and aren't, such as "what share of the hours are mine?"
3. Every known way of reading the clock.
4. A fake lookup table that claims to be someone else.
5. Two databases that differ only in hidden rows. Both must give the same answers.

- **H9. Results are published in full.** Failures and known limits must be included. Accuracy is measured from stage 2, on questions with checked answers, and must be reported separately from safety.

## 6. Live demo

| Topic | Requirement |
|---|---|
| Interface | A `gda` command and a plain web page. The server returns data, and the page only displays it |
| Hosting | The server on AWS Lambda (ARM), the database on Neon |
| Daily limit | 10 questions per visitor and 40 in total. If the count can't be read, new questions must be refused |
| Count | Kept in Neon, behind a login that can only add one |
| Example questions | Run checked queries on live data, without a model |
| Privacy | Visitors' addresses must be stored scrambled and cleared daily. The page must not ask for personal details |
| Off switch | One setting must stop new questions |
| Set-up login | Must never be on the server |
| Dates | Tests use frozen data and a fixed "today". The live demo's dates move forward by whole weeks, and its "today" is the real date |

## 7. Known limits

These are accepted for now and must be stated publicly.

1. Every login can read table names, column names and approximate row counts from Postgres's own catalog. Only the checks in section 3 stand in the way.
2. Gaps in row numbers, and timing, can hint at hidden rows.
3. The label judges the query, not the question. If the model answers a narrower question than the one asked, the label can still say "complete"; it shows what was covered.
4. Results are limited in rows and time, but not in size.
5. One login per person doesn't suit thousands of people.
6. Only Odoo's demo data has been tested.

## 8. Stages

| Stage | Adds | Specified |
|---|---|---|
| 1. Demo | Sections 1 to 7 of this document | yes |
| 2. Measured | Accuracy, on questions with checked answers | before it starts |
| 3. Loop and charts | A second attempt when a query fails, and charts | before it starts |
| 4. Interface | A designed web app | before it starts |
| 5. Search | Finding the right tables and definitions in a large database | before it starts |
| 6. MCP and trust | Use from other AI tools, and a wider set of attacks | before it starts |
| 7. Speed and cost | Faster and cheaper answers, measured | before it starts |
| 8. Any company | Set-up on a second, different database | before it starts |

**Stage 1 is built in six pieces,** once the demo database is set up. Set-up work isn't specified here, because it isn't part of the product. The access control must be built and tested before the agent connects to the database.

| Piece | Must deliver |
|---|---|
| 1.1 Access control | the policy file, a login for each person, and attacks that fail |
| 1.2 Schema and definitions | the two files, cut to what one person may see |
| 1.3 SQL step | a question turned into a checked query, run as that person |
| 1.4 Answer | a labelled sentence that says what it covers |
| 1.5 Web page | the same answer in a browser |
| 1.6 Deployment | the page online, with its limits and off switch |
