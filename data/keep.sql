-- Copies the kept tables, columns and rows out of a full Odoo 20 database.
-- Run by create.sh. Afterwards the schema "public" holds only what is kept.

CREATE SCHEMA kept;

CREATE TABLE kept.project_project (
    id integer PRIMARY KEY,
    name jsonb NOT NULL,
    active boolean,
    is_template boolean,
    date_start date,
    date date
);

CREATE TABLE kept.project_task_type (
    id integer PRIMARY KEY,
    name jsonb NOT NULL,
    sequence integer
);

CREATE TABLE kept.project_task (
    id integer PRIMARY KEY,
    name varchar NOT NULL,
    project_id integer NOT NULL REFERENCES kept.project_project,
    stage_id integer REFERENCES kept.project_task_type,
    parent_id integer REFERENCES kept.project_task,
    priority varchar,
    state varchar NOT NULL,
    active boolean,
    date_deadline timestamp,
    allocated_hours double precision,
    effective_hours double precision,
    subtask_effective_hours double precision,
    total_hours_spent double precision,
    remaining_hours double precision,
    progress double precision,
    overtime double precision
);

CREATE TABLE kept.hr_employee (
    id integer PRIMARY KEY,
    name varchar,
    active boolean,
    parent_id integer REFERENCES kept.hr_employee,
    hourly_cost numeric
);

CREATE TABLE kept.account_analytic_line (
    id integer PRIMARY KEY,
    name varchar,
    date date NOT NULL,
    unit_amount double precision,
    employee_id integer REFERENCES kept.hr_employee,
    project_id integer NOT NULL REFERENCES kept.project_project,
    task_id integer REFERENCES kept.project_task,
    amount numeric NOT NULL
);

CREATE TABLE kept.demo_info (
    today date PRIMARY KEY
);

INSERT INTO kept.project_project
SELECT id, name, active, is_template, date_start, date
FROM public.project_project
ORDER BY id;

INSERT INTO kept.project_task_type
SELECT id, name, sequence
FROM public.project_task_type
WHERE id IN (SELECT stage_id FROM public.project_task WHERE project_id IS NOT NULL)
ORDER BY id;

-- A parent without a project isn't kept, so the link to it is set to empty.
INSERT INTO kept.project_task
SELECT task.id, task.name, task.project_id, task.stage_id, parent.id,
       task.priority, task.state, task.active, task.date_deadline, task.allocated_hours,
       task.effective_hours, task.subtask_effective_hours, task.total_hours_spent,
       task.remaining_hours, task.progress, task.overtime
FROM public.project_task AS task
LEFT JOIN public.project_task AS parent
    ON parent.id = task.parent_id AND parent.project_id IS NOT NULL
WHERE task.project_id IS NOT NULL
ORDER BY task.id;

INSERT INTO kept.hr_employee
SELECT id, name, active, parent_id, hourly_cost
FROM public.hr_employee
ORDER BY id;

INSERT INTO kept.account_analytic_line
SELECT line.id, line.name, line.date, line.unit_amount, line.employee_id,
       line.project_id, task.id, line.amount
FROM public.account_analytic_line AS line
LEFT JOIN kept.project_task AS task ON task.id = line.task_id
WHERE line.project_id IS NOT NULL
ORDER BY line.id;

INSERT INTO kept.demo_info
SELECT max(date) FROM kept.account_analytic_line;

ALTER SCHEMA public RENAME TO odoo;
ALTER SCHEMA kept RENAME TO public;
