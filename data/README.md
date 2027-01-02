# Demo data

`demo.sql` holds a small part of the demo company that comes with Odoo. Every person, project and figure in it is made up.

**Source:** Odoo 20.0 (build 20261223), with the timesheet module `hr_timesheet` and its demo data. Created on 2 January 2027 by `create.sh`.

**Licence:** LGPL-3, the same as Odoo. The text is in [LICENSE](LICENSE). Copyright Odoo S.A.

## What was changed

- Six tables are kept: five from Odoo, and `demo_info`, which is added here.
- Only some columns of each table are kept. Employees' personal details are left out.
- Tasks and timesheet lines that belong to no project are left out, and so are stages that no kept task uses.
- A link to a row that isn't kept is set to empty.
- `demo_info.today` is the date of the latest timesheet line. Use it in place of the real date.

No value in a kept row was changed, apart from such links.

## Files

| File | Use |
|---|---|
| `demo.sql` | the data |
| `checksums.txt` | one checksum for each table. A load that doesn't match is refused |
| `checksums.sql` | the query that works them out |
| `load.sh` | run by `make data` |
| `create.sh`, `keep.sql` | run by `make data-create`, which makes the data again from Odoo |

Odoo dates its demo data relative to the day it is created, so `make data-create` gives different data each time. Normal use never needs it.
