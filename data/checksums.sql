-- One checksum for each table, with its rows read in the order of their key.
SELECT 'account_analytic_line', md5(string_agg(t::text, E'\n' ORDER BY id)) FROM public.account_analytic_line AS t
UNION ALL
SELECT 'demo_info', md5(string_agg(t::text, E'\n' ORDER BY today)) FROM public.demo_info AS t
UNION ALL
SELECT 'hr_employee', md5(string_agg(t::text, E'\n' ORDER BY id)) FROM public.hr_employee AS t
UNION ALL
SELECT 'project_project', md5(string_agg(t::text, E'\n' ORDER BY id)) FROM public.project_project AS t
UNION ALL
SELECT 'project_task', md5(string_agg(t::text, E'\n' ORDER BY id)) FROM public.project_task AS t
UNION ALL
SELECT 'project_task_type', md5(string_agg(t::text, E'\n' ORDER BY id)) FROM public.project_task_type AS t
ORDER BY 1;
