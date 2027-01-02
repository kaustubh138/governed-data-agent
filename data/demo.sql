--
-- PostgreSQL database dump
--

\restrict Yu0vbD2TTUQbXCKdzKUEH7X3qgMDumwGYggpUNGBirfzgdJfx7lp4SBtLEasRde

-- Dumped from database version 18.7 (Debian 18.7-1.pgdg13+5)
-- Dumped by pg_dump version 18.7 (Debian 18.7-1.pgdg13+5)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: account_analytic_line; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.account_analytic_line (
    id integer NOT NULL,
    name character varying,
    date date NOT NULL,
    unit_amount double precision,
    employee_id integer,
    project_id integer NOT NULL,
    task_id integer,
    amount numeric NOT NULL
);


--
-- Name: demo_info; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.demo_info (
    today date NOT NULL
);


--
-- Name: hr_employee; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.hr_employee (
    id integer NOT NULL,
    name character varying,
    active boolean,
    parent_id integer,
    hourly_cost numeric
);


--
-- Name: project_project; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.project_project (
    id integer NOT NULL,
    name jsonb NOT NULL,
    active boolean,
    is_template boolean,
    date_start date,
    date date
);


--
-- Name: project_task; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.project_task (
    id integer NOT NULL,
    name character varying NOT NULL,
    project_id integer NOT NULL,
    stage_id integer,
    parent_id integer,
    priority character varying,
    state character varying NOT NULL,
    active boolean,
    date_deadline timestamp without time zone,
    allocated_hours double precision,
    effective_hours double precision,
    subtask_effective_hours double precision,
    total_hours_spent double precision,
    remaining_hours double precision,
    progress double precision,
    overtime double precision
);


--
-- Name: project_task_type; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.project_task_type (
    id integer NOT NULL,
    name jsonb NOT NULL,
    sequence integer
);


--
-- Data for Name: account_analytic_line; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.account_analytic_line (id, name, date, unit_amount, employee_id, project_id, task_id, amount) FROM stdin;
1	Requirements analysis	2027-01-01	2	1	2	\N	-200.00
2	Design	2027-01-01	1	1	2	\N	-100.00
3	Quality analysis	2027-01-01	3	1	2	\N	-300.00
4	Quality analysis	2027-01-01	1	1	2	\N	-100.00
5	Delivery	2027-01-01	1	1	2	\N	-100.00
6	Requirements analysis	2027-01-01	1	3	1	26	-75.00
7	Delivery	2027-01-01	1	9	1	26	-35.00
8	Training	2026-12-27	3	6	1	26	-105.00
9	Presentation	2026-12-25	1	21	1	26	-40.00
10	On Site Visit	2026-12-21	2	3	1	26	-150.00
11	Quality analysis	2026-12-20	2	15	1	26	-30.00
12	On Site Visit	2026-12-18	1	9	1	26	-35.00
13	Sprint	2026-12-16	1	7	1	26	-10.00
14	Quality analysis	2026-12-14	1	19	1	26	-15.00
15	Quality analysis	2026-12-13	1	17	1	26	-65.00
16	Design	2026-12-09	1	6	1	26	-35.00
17	Training	2026-12-07	1	12	1	26	-25.00
18	Quality analysis	2026-12-06	3	11	1	26	-135.00
19	Quality analysis	2026-12-05	2	1	1	26	-200.00
20	Requirements analysis	2026-12-05	3	15	1	26	-45.00
21	Delivery	2026-12-01	1	13	1	26	-45.00
22	Design	2026-11-29	2	14	1	26	-50.00
23	Training	2026-11-28	2	6	1	26	-70.00
24	Presentation	2026-11-26	1	15	1	26	-15.00
25	Quality analysis	2026-11-25	2	7	1	26	-20.00
26	Call	2026-11-15	2	5	1	26	-100.00
27	Design	2026-11-14	2	12	1	26	-50.00
28	On Site Visit	2026-11-13	3	20	1	26	-105.00
29	Quality analysis	2026-11-12	1	18	1	26	-20.00
30	Design	2026-11-08	2	14	1	26	-50.00
31	Sprint	2026-12-31	1	15	1	27	-15.00
32	Presentation	2026-12-30	2	20	1	27	-70.00
33	Quality analysis	2026-12-28	2	9	1	27	-70.00
34	Call	2026-12-21	2	14	1	27	-50.00
35	Delivery	2026-12-21	1	2	1	27	-40.00
36	On Site Visit	2026-12-19	3	13	1	27	-135.00
37	Design	2026-12-14	1	20	1	27	-35.00
38	Training	2026-12-13	1	13	1	27	-45.00
39	Design	2026-12-10	1	11	1	27	-45.00
40	Training	2026-12-08	1	20	1	27	-35.00
41	Delivery	2026-12-05	1	8	1	27	-50.00
42	On Site Visit	2026-12-03	1	10	1	27	-55.00
43	Quality analysis	2026-12-02	3	20	1	27	-105.00
44	Sprint	2026-11-29	3	10	1	27	-165.00
45	Presentation	2026-11-28	1	3	1	27	-75.00
46	Training	2026-11-27	3	14	1	27	-75.00
47	Delivery	2026-11-25	1	8	1	27	-50.00
48	Training	2026-11-24	1	16	1	27	-45.00
49	Training	2026-11-21	1	20	1	27	-35.00
50	On Site Visit	2026-11-17	1	14	1	27	-25.00
51	Presentation	2026-11-14	3	20	1	27	-105.00
52	On Site Visit	2026-11-10	1	18	1	27	-20.00
53	Requirements analysis	2026-11-10	2	10	1	27	-110.00
54	Call	2026-11-03	1	10	1	27	-55.00
55	Presentation	2026-12-31	1	9	1	30	-35.00
56	Sprint	2026-12-29	1	13	1	30	-45.00
57	Sprint	2026-12-29	1	20	1	30	-35.00
58	Requirements analysis	2026-12-29	2	13	1	30	-90.00
59	Call	2026-12-25	1	21	1	30	-40.00
60	Requirements analysis	2026-12-24	3	13	1	30	-135.00
61	On Site Visit	2026-12-22	1	16	1	30	-45.00
62	Quality analysis	2026-12-18	1	13	1	30	-45.00
63	Training	2026-12-16	1	14	1	30	-25.00
64	Presentation	2026-12-15	1	12	1	30	-25.00
65	Call	2026-12-13	2	17	1	30	-130.00
66	Requirements analysis	2026-12-08	1	5	1	30	-50.00
67	Quality analysis	2026-12-06	1	20	1	30	-35.00
68	Quality analysis	2026-12-06	2	2	1	30	-80.00
69	Delivery	2026-12-02	2	8	1	30	-100.00
70	Training	2026-11-26	1	19	1	30	-15.00
71	Delivery	2026-11-26	1	2	1	30	-40.00
72	Training	2026-11-25	1	12	1	30	-25.00
73	Presentation	2026-11-24	2	5	1	30	-100.00
74	Requirements analysis	2026-11-23	1	10	1	30	-55.00
75	Design	2026-11-23	2	15	1	30	-30.00
76	Call	2026-11-22	3	11	1	30	-135.00
77	Call	2026-11-19	1	12	1	30	-25.00
78	Design	2026-11-19	2	21	1	30	-80.00
79	Call	2026-11-18	3	3	1	30	-225.00
80	Sprint	2026-11-18	2	12	1	30	-50.00
81	Design	2026-11-17	3	6	1	30	-105.00
82	Presentation	2026-11-16	1	18	1	30	-20.00
83	Call	2026-11-15	2	14	1	30	-50.00
84	Delivery	2026-11-13	1	1	1	30	-100.00
85	On Site Visit	2026-11-05	3	15	1	30	-45.00
86	Requirements analysis	2026-12-28	1	18	1	31	-20.00
87	Quality analysis	2026-12-27	1	9	1	31	-35.00
88	Delivery	2026-12-26	1	5	1	31	-50.00
89	Presentation	2026-12-26	2	8	1	31	-100.00
90	Call	2026-12-25	3	18	1	31	-60.00
91	Design	2026-12-23	1	5	1	31	-50.00
92	Quality analysis	2026-12-22	1	15	1	31	-15.00
93	Presentation	2026-12-20	1	11	1	31	-45.00
94	On Site Visit	2026-12-20	1	18	1	31	-20.00
95	Design	2026-12-17	1	6	1	31	-35.00
96	Quality analysis	2026-12-17	2	14	1	31	-50.00
97	Design	2026-12-12	3	18	1	31	-60.00
98	Delivery	2026-12-11	3	13	1	31	-135.00
99	Training	2026-12-10	1	9	1	31	-35.00
100	Training	2026-12-07	1	12	1	31	-25.00
101	Design	2026-12-04	1	1	1	31	-100.00
102	Training	2026-11-27	1	13	1	31	-45.00
103	Sprint	2026-11-24	1	17	1	31	-65.00
104	Design	2026-11-23	2	6	1	31	-70.00
105	Quality analysis	2026-11-22	2	17	1	31	-130.00
106	Delivery	2026-11-20	3	18	1	31	-60.00
107	On Site Visit	2026-11-15	1	1	1	31	-100.00
108	Delivery	2026-11-09	1	18	1	31	-20.00
109	Delivery	2026-11-05	2	5	1	31	-100.00
110	Presentation	2026-11-04	1	18	1	31	-20.00
111	Delivery	2026-11-03	3	6	1	31	-105.00
112	On Site Visit	2026-12-30	1	14	1	32	-25.00
113	Quality analysis	2026-12-27	3	10	1	32	-165.00
114	Presentation	2026-12-23	3	19	1	32	-45.00
115	Requirements analysis	2026-12-23	2	7	1	32	-20.00
116	Training	2026-12-19	3	5	1	32	-150.00
117	Requirements analysis	2026-12-16	1	18	1	32	-20.00
118	Call	2026-12-14	1	13	1	32	-45.00
119	On Site Visit	2026-12-12	3	14	1	32	-75.00
120	Design	2026-12-11	3	2	1	32	-120.00
121	Design	2026-12-10	2	6	1	32	-70.00
122	Quality analysis	2026-12-08	2	8	1	32	-100.00
123	Call	2026-12-04	1	15	1	32	-15.00
124	Presentation	2026-12-03	2	21	1	32	-80.00
125	Presentation	2026-12-03	2	10	1	32	-110.00
126	Delivery	2026-12-02	1	2	1	32	-40.00
127	Call	2026-11-28	2	18	1	32	-40.00
128	Delivery	2026-11-22	1	8	1	32	-50.00
129	Sprint	2026-11-21	1	14	1	32	-25.00
130	Delivery	2026-11-19	1	16	1	32	-45.00
131	Sprint	2026-11-18	1	18	1	32	-20.00
132	Presentation	2026-11-16	3	17	1	32	-195.00
133	Delivery	2026-11-12	1	15	1	32	-15.00
134	On Site Visit	2026-11-06	1	3	1	32	-75.00
135	Sprint	2027-01-01	1	13	1	33	-45.00
136	On Site Visit	2026-12-31	1	14	1	33	-25.00
137	Quality analysis	2026-12-28	2	17	1	33	-130.00
138	Design	2026-12-24	3	9	1	33	-105.00
139	Training	2026-12-24	1	13	1	33	-45.00
140	On Site Visit	2026-12-22	1	21	1	33	-40.00
141	Call	2026-12-18	3	12	1	33	-75.00
142	Presentation	2026-12-17	1	14	1	33	-25.00
143	Training	2026-12-15	1	17	1	33	-65.00
144	On Site Visit	2026-12-11	2	2	1	33	-80.00
145	Presentation	2026-12-09	2	16	1	33	-90.00
146	Call	2026-12-07	1	11	1	33	-45.00
147	Sprint	2026-11-30	2	16	1	33	-90.00
148	Quality analysis	2026-11-30	1	21	1	33	-40.00
149	Requirements analysis	2026-11-29	3	15	1	33	-45.00
150	Presentation	2026-11-27	1	20	1	33	-35.00
151	Call	2026-11-21	3	2	1	33	-120.00
152	Training	2026-11-20	1	9	1	33	-35.00
153	Call	2026-11-20	2	17	1	33	-130.00
154	Requirements analysis	2026-11-17	1	16	1	33	-45.00
155	Call	2026-11-16	1	3	1	33	-75.00
156	Training	2026-11-13	2	18	1	33	-40.00
157	Presentation	2026-11-12	2	14	1	33	-50.00
158	Requirements analysis	2026-11-11	1	12	1	33	-25.00
159	Requirements analysis	2026-11-11	1	21	1	33	-40.00
160	Training	2026-11-11	1	13	1	33	-45.00
161	Training	2026-11-08	1	13	1	33	-45.00
162	Training	2026-11-07	3	19	1	33	-45.00
163	Sprint	2026-11-07	1	12	1	33	-25.00
164	Training	2026-11-06	2	6	1	33	-70.00
165	Presentation	2026-11-05	2	3	1	33	-150.00
166	Quality analysis	2026-11-04	1	3	1	33	-75.00
167	Training	2026-12-30	1	9	1	34	-35.00
168	Call	2026-12-26	1	13	1	34	-45.00
169	Design	2026-12-19	1	21	1	34	-40.00
170	Delivery	2026-12-15	3	16	1	34	-135.00
171	On Site Visit	2026-12-12	2	2	1	34	-80.00
172	Quality analysis	2026-12-09	1	21	1	34	-40.00
173	Sprint	2026-12-04	1	6	1	34	-35.00
174	Training	2026-12-01	1	18	1	34	-20.00
175	Requirements analysis	2026-12-01	1	18	1	34	-20.00
176	Quality analysis	2026-11-30	1	19	1	34	-15.00
177	Call	2026-11-14	1	6	1	34	-35.00
178	Quality analysis	2026-11-10	1	10	1	34	-55.00
179	Delivery	2026-11-09	3	9	1	34	-105.00
180	Presentation	2026-11-09	1	6	1	34	-35.00
181	Presentation	2026-11-08	1	14	1	34	-25.00
182	Requirements analysis	2026-11-07	2	2	1	34	-80.00
183	On Site Visit	2026-11-06	2	11	1	34	-90.00
184	Requirements analysis	2026-11-04	1	20	1	34	-35.00
185	Requirements analysis	2026-11-03	1	3	1	34	-75.00
186	Call	2026-12-26	1	7	1	38	-10.00
187	Call	2026-12-26	1	9	1	38	-35.00
188	Meeting	2026-12-19	2	2	1	40	-80.00
189	Summary Writing	2026-12-19	2	15	1	41	-30.00
190	Preparation	2026-12-19	2	13	1	42	-90.00
191	Presentation	2026-12-18	1	18	2	51	-20.00
192	Design	2026-12-18	2	2	2	51	-80.00
193	Call	2026-12-18	2	12	2	51	-50.00
194	Call	2026-12-19	2	15	2	51	-30.00
195	Presentation	2026-12-19	3	2	2	51	-120.00
196	Requirements analysis	2026-12-19	1	14	2	51	-25.00
197	On Site Visit	2026-12-19	3	15	2	51	-45.00
198	On Site Visit	2026-12-19	2	19	2	51	-30.00
199	Call	2026-12-19	2	5	2	51	-100.00
200	Call	2026-12-19	1	14	2	51	-25.00
201	Call	2026-12-19	3	8	2	51	-150.00
202	Design	2026-12-19	2	16	2	51	-90.00
203	Delivery	2026-12-19	1	8	2	51	-50.00
204	On Site Visit	2026-12-19	1	13	2	51	-45.00
205	Quality analysis	2026-12-19	1	2	2	51	-40.00
206	Training	2026-12-19	1	12	2	51	-25.00
207	Delivery	2026-12-19	3	18	2	51	-60.00
208	Presentation	2026-12-19	1	21	2	51	-40.00
209	Call	2026-12-19	1	2	2	51	-40.00
210	Presentation	2026-12-20	1	9	2	51	-35.00
211	On Site Visit	2026-12-20	3	20	2	51	-105.00
212	Requirements analysis	2026-12-20	3	11	2	51	-135.00
213	On Site Visit	2026-12-20	1	15	2	51	-15.00
214	Requirements analysis	2026-12-21	3	7	2	52	-30.00
215	Call	2026-12-21	3	13	2	52	-135.00
216	Design	2026-12-21	1	11	2	52	-45.00
217	Quality analysis	2026-12-22	1	5	2	52	-50.00
218	Presentation	2026-12-23	2	20	2	52	-70.00
219	Call	2026-12-23	2	9	2	52	-70.00
220	Delivery	2026-12-23	1	11	2	52	-45.00
221	Requirements analysis	2026-12-23	2	2	2	52	-80.00
222	Call	2026-12-23	1	15	2	52	-15.00
223	Delivery	2026-12-23	2	5	2	52	-100.00
224	Presentation	2026-12-23	2	3	2	52	-150.00
225	Sprint	2026-12-23	2	8	2	52	-100.00
226	On Site Visit	2026-12-23	1	10	2	52	-55.00
227	Call	2026-12-24	1	13	2	52	-45.00
228	Sprint	2026-12-24	1	14	2	52	-25.00
229	Requirements analysis	2026-12-25	1	5	2	53	-50.00
230	Quality analysis	2026-12-25	1	8	2	53	-50.00
231	Sprint	2026-12-25	2	14	2	53	-50.00
232	Requirements analysis	2026-12-25	2	3	2	53	-150.00
233	Delivery	2026-12-25	1	17	2	53	-65.00
234	Call	2026-12-25	2	8	2	53	-100.00
235	Design	2026-12-25	1	11	2	53	-45.00
236	Quality analysis	2026-12-26	1	11	2	53	-45.00
237	On Site Visit	2026-12-26	1	10	2	53	-55.00
238	Call	2026-12-26	2	10	2	53	-110.00
239	Design	2026-12-26	1	10	2	53	-55.00
240	Delivery	2026-12-26	2	1	2	53	-200.00
241	Quality analysis	2026-12-26	3	10	2	53	-165.00
242	On Site Visit	2026-12-26	3	17	2	53	-195.00
243	Training	2026-12-26	1	20	2	53	-35.00
244	Training	2026-12-26	1	8	2	53	-50.00
245	Sprint	2026-12-26	1	13	2	53	-45.00
246	Call	2026-12-26	2	12	2	53	-50.00
247	Delivery	2026-12-26	3	17	2	53	-195.00
248	Requirements analysis	2026-12-26	1	6	2	53	-35.00
249	Design	2026-12-27	1	19	2	53	-15.00
250	Sprint	2026-12-27	2	19	2	53	-30.00
251	Requirements analysis	2026-12-27	1	14	2	53	-25.00
252	Quality analysis	2026-12-27	3	8	2	53	-150.00
253	Design	2026-12-27	3	11	2	53	-135.00
254	Requirements analysis	2026-12-27	1	1	2	53	-100.00
255	Requirements analysis	2026-12-27	1	20	2	53	-35.00
256	Requirements analysis	2026-12-29	1	17	2	54	-65.00
257	Delivery	2026-12-29	3	1	2	54	-300.00
258	On Site Visit	2026-12-29	1	16	2	54	-45.00
259	Presentation	2026-12-29	1	20	2	54	-35.00
260	Design	2026-12-29	3	21	2	54	-120.00
261	Presentation	2026-12-30	3	17	2	54	-195.00
262	On Site Visit	2026-12-30	1	9	2	54	-35.00
263	Requirements analysis	2026-12-30	1	7	2	54	-10.00
264	Requirements analysis	2026-12-30	2	10	2	54	-110.00
265	Presentation	2026-12-30	2	3	2	54	-150.00
266	Call	2026-12-31	2	8	2	54	-100.00
267	Requirements analysis	2026-12-31	1	2	2	54	-40.00
268	Training	2026-12-31	3	19	2	54	-45.00
269	On Site Visit	2026-12-31	3	2	2	54	-120.00
270	On Site Visit	2026-12-31	1	2	2	54	-40.00
271	Sprint	2026-12-31	2	15	2	54	-30.00
272	Requirements analysis	2026-12-31	1	9	2	54	-35.00
273	On Site Visit	2027-01-01	1	3	2	54	-75.00
274	Delivery	2027-01-01	2	9	2	54	-70.00
275	Call	2027-01-01	3	5	2	54	-150.00
276	Design	2026-12-28	1	13	2	55	-45.00
277	Presentation	2026-12-28	1	3	2	55	-75.00
278	Quality analysis	2026-12-28	1	9	2	55	-35.00
279	Delivery	2026-12-29	2	12	2	55	-50.00
280	Requirements analysis	2026-12-29	1	9	2	55	-35.00
281	On Site Visit	2026-12-30	2	19	2	55	-30.00
282	Call	2026-12-30	3	17	2	55	-195.00
283	On Site Visit	2026-12-30	1	13	2	55	-45.00
284	Quality analysis	2026-12-30	1	9	2	55	-35.00
285	On Site Visit	2026-12-30	1	8	2	55	-50.00
286	Delivery	2026-12-30	2	17	2	55	-130.00
287	Training	2026-12-31	1	2	2	55	-40.00
288	Delivery	2026-12-31	1	2	2	55	-40.00
289	Delivery	2027-01-01	3	5	2	55	-150.00
290	Quality analysis	2027-01-01	1	15	2	55	-15.00
291	Training	2027-01-02	1	13	2	55	-45.00
292	Training	2027-01-03	1	11	2	55	-45.00
293	On Site Visit	2027-01-03	1	21	2	55	-40.00
294	On Site Visit	2027-01-03	1	11	2	55	-45.00
295	Delivery	2027-01-04	3	7	2	55	-30.00
296	Presentation	2027-01-04	1	9	2	55	-35.00
297	Delivery	2027-01-04	1	20	2	55	-35.00
298	On Site Visit	2026-12-30	2	6	2	56	-70.00
299	Delivery	2026-12-30	1	13	2	56	-45.00
300	On Site Visit	2026-12-30	1	15	2	56	-15.00
301	Presentation	2026-12-30	1	2	2	56	-40.00
302	Call	2026-12-31	1	21	2	56	-40.00
303	Sprint	2026-12-31	1	10	2	56	-55.00
304	Presentation	2026-12-31	3	8	2	56	-150.00
305	Requirements analysis	2026-12-31	1	14	2	56	-25.00
306	Delivery	2026-12-31	3	21	2	56	-120.00
307	Requirements analysis	2027-01-01	1	6	2	56	-35.00
308	Requirements analysis	2027-01-01	3	21	2	56	-120.00
309	Design	2027-01-01	2	11	2	56	-90.00
310	Sprint	2027-01-02	1	20	2	56	-35.00
311	Presentation	2027-01-02	2	9	2	56	-70.00
312	Delivery	2027-01-02	1	13	2	56	-45.00
313	Delivery	2027-01-02	2	5	2	56	-100.00
314	Sprint	2027-01-02	1	15	2	56	-15.00
315	Delivery	2027-01-02	1	17	2	56	-65.00
316	Quality analysis	2027-01-01	1	1	2	56	-100.00
317	Requirements analysis	2027-01-03	3	19	2	56	-45.00
318	Delivery	2027-01-03	1	7	2	56	-10.00
319	Delivery	2027-01-03	1	21	2	56	-40.00
320	Design	2027-01-03	1	3	2	56	-75.00
321	On Site Visit	2027-01-04	1	21	2	56	-40.00
322	Training	2027-01-04	2	21	2	56	-80.00
323	Quality analysis	2026-12-28	2	2	2	57	-80.00
324	Requirements analysis	2026-12-28	2	17	2	57	-130.00
325	Quality analysis	2026-12-28	1	19	2	57	-15.00
326	Presentation	2026-12-29	3	8	2	57	-150.00
327	On Site Visit	2026-12-29	3	1	2	57	-300.00
328	Quality analysis	2026-12-30	1	14	2	57	-25.00
329	Quality analysis	2026-12-30	1	1	2	57	-100.00
330	Call	2026-12-30	1	13	2	57	-45.00
331	Design	2026-12-30	1	18	2	57	-20.00
332	Design	2026-12-30	1	17	2	57	-65.00
333	Training	2026-12-31	2	3	2	57	-150.00
334	Sprint	2026-12-31	3	3	2	57	-225.00
335	Delivery	2026-12-31	1	5	2	57	-50.00
336	Requirements analysis	2026-12-31	1	2	2	57	-40.00
337	Presentation	2027-01-01	3	18	2	57	-60.00
338	Call	2027-01-01	1	20	2	57	-35.00
339	Call	2027-01-01	1	3	2	57	-75.00
340	Delivery	2027-01-01	1	3	2	57	-75.00
341	Sprint	2027-01-01	1	15	2	57	-15.00
342	Requirements analysis	2027-01-02	1	12	2	57	-25.00
343	Delivery	2027-01-02	2	7	2	57	-20.00
344	Analysis	2027-01-02	0	1	8	85	0.00
345	Analysis	2027-01-02	0	1	8	86	0.00
\.


--
-- Data for Name: demo_info; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.demo_info (today) FROM stdin;
2027-01-04
\.


--
-- Data for Name: hr_employee; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.hr_employee (id, name, active, parent_id, hourly_cost) FROM stdin;
1	Mitchell Admin	t	\N	100.00
2	Jeffrey Kelly	t	1	40.00
3	Marc Demo	t	1	75.00
4	Monica Light	t	1	55.00
5	Ronnie Hart	t	3	50.00
6	Tina Williamson	t	1	35.00
7	Abigail Peterson	t	2	10.00
8	Audrey Peterson	t	2	50.00
9	Eli Lambert	t	2	35.00
10	Rachel Perry	t	2	55.00
11	Keith Byrd	t	5	45.00
12	Doris Cole	t	6	25.00
13	Ernest Reed	t	6	45.00
14	Toni Jimenez	t	6	25.00
15	Anita Oliver	t	11	15.00
16	Sharlene Rhodes	t	3	45.00
17	Randall Lewis	t	5	65.00
18	Jennie Fletcher	t	11	20.00
19	Paul Williams	t	3	15.00
20	Walter Horton	t	19	35.00
21	Beth Evans	t	19	40.00
22	Barty McBly	t	\N	\N
\.


--
-- Data for Name: project_project; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.project_project (id, name, active, is_template, date_start, date) FROM stdin;
1	{"en_US": "Office Design"}	t	\N	2026-10-31	2027-01-15
2	{"en_US": "Research & Development"}	t	\N	\N	\N
3	{"en_US": "Renovations"}	t	\N	2026-11-02	2026-12-28
4	{"en_US": "Home Make Over"}	f	\N	2026-12-02	2026-12-28
5	{"en_US": "Home Construction"}	t	\N	2026-11-02	2026-12-28
6	{"en_US": "Product Launch Campaign"}	t	t	2025-06-01	2025-06-30
7	{"en_US": "Kitchen Assembly"}	t	t	\N	\N
8	{"en_US": "Internal"}	t	\N	\N	\N
\.


--
-- Data for Name: project_task; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.project_task (id, name, project_id, stage_id, parent_id, priority, state, active, date_deadline, allocated_hours, effective_hours, subtask_effective_hours, total_hours_spent, remaining_hours, progress, overtime) FROM stdin;
1	Market Analysis	6	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
2	Define Target Audience	6	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
3	Write Press Release	6	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
4	Design Visual Assets	6	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
5	Publish Landing Page	6	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
6	Send Press Kit	6	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
7	Social Media Follow-up	6	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
8	Collect Customer Feedback	6	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
9	Campaign Performance Review	6	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
10	Project Coordination	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
11	Define project scope and objectives with [Customer Name]	7	1	10	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
12	Kitchen Design	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
13	Gather design requirements and preferences from [Customer Name]	7	1	12	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
14	Delivery & Inventory Check	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
15	Prepare Kitchen Area	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
16	Infrastructure Setup	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
17	Install or relocate electrical wiring, sockets, lighting circuits [Electrician/Vendor Name]	7	1	16	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
18	Verify and connect gas pipelines for [Oven/Stove]	7	1	16	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
19	Structural & Surface Installation	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
20	Equipment & Appliance Installation	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
21	Lighting & Electrical Fixtures	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
22	Finishing Touches & Safety	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
23	Customer Inspection & Documents	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
24	Conduct a walkthrough with [Customer Name] to review features and functionality	7	1	23	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
25	Feedback Gathering	7	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
26	Office planning	1	3	\N	0	01_in_progress	t	\N	20	42	0	42	-22	2.1	22
27	Lunch Room: kitchen	1	3	\N	0	01_in_progress	t	\N	32	38	0	38	-6	1.19	6
28	Noise Reduction	1	3	\N	0	01_in_progress	t	2027-01-24 00:00:00	10	0	0	0	10	0	0
29	Modifications asked by the customer	1	3	\N	1	01_in_progress	t	\N	8	0	0	0	8	0	0
30	Energy Certificate	1	2	\N	1	01_in_progress	t	2027-01-04 11:11:01.855715	15	50	0	50	-35	3.33	35
31	Room 1: Decoration	1	2	\N	0	03_approved	t	2027-01-02 00:00:00	76	41	0	41	35	0.54	0
32	Room 2: Decoration	1	2	\N	1	01_in_progress	t	2027-01-08 11:11:01.885302	24	41	0	41	-17	1.71	17
33	Black Chairs for managers	1	2	\N	0	02_changes_requested	t	2027-01-19 00:00:00	60	51	0	51	9	0.85	0
34	Meeting Room Furniture	1	2	\N	0	01_in_progress	t	\N	40	26	0	26	14	0.65	0
35	Kitchen Assembly	4	1	\N	0	01_in_progress	f	\N	\N	0	0	0	0	0	0
36	Furniture Delivery	4	1	\N	0	01_in_progress	f	\N	\N	0	0	0	0	0	0
37	Ceiling fan	4	1	\N	0	01_in_progress	f	\N	\N	0	0	0	0	0	0
38	Customer review	1	2	\N	0	01_in_progress	t	\N	20	2	6	8	12	0.4	0
39	Daily stand-up meeting - Send minutes	1	2	\N	0	01_in_progress	t	\N	0.25	0	0	0	0.25	0	0
40	Customer Meeting	1	2	38	0	01_in_progress	t	\N	8	2	4	6	2	0.75	0
41	Daily Meetings summary	1	2	40	0	01_in_progress	t	\N	2	2	0	2	0	1	0
42	Preparation	1	2	40	0	01_in_progress	t	\N	2	2	0	2	0	1	0
43	Minutes	1	2	40	0	01_in_progress	t	\N	2	0	0	0	2	0	0
44	Chair Cabinet	1	3	\N	0	01_in_progress	t	2027-01-08 11:11:01.983113	24	0	0	0	24	0	0
45	Plywood requirement	1	3	44	0	01_in_progress	t	\N	2	0	0	0	2	0	0
46	[Room Name] Layout Planning	1	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
47	[Vendor Name] Furniture Coordination	1	1	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
48	Confirm Order and Delivery Date	1	1	47	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
49	Prepare Site for Delivery	1	1	47	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
50	Log Delivery and Report Issues	1	1	47	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
51	Customer analysis + Architecture	2	3	\N	0	1_done	t	\N	12	41	0	41	-29	3.42	29
52	Basic outline	2	3	\N	0	1_done	t	\N	24	25	0	25	-1	1.04	1
53	Planning and budget	2	2	\N	1	03_approved	t	2026-12-29 11:11:02.060662	40	44	0	44	-4	1.1	4
54	User interface improvements	2	2	\N	1	03_approved	t	2027-01-03 11:11:02.077311	16	37	0	37	-21	2.31	21
55	Social network integration	2	2	\N	1	01_in_progress	t	2027-01-07 11:11:02.087389	38	31	0	31	7	0.82	0
56	Create new components	2	2	\N	0	01_in_progress	t	2027-01-06 11:11:02.097077	42	38	0	38	4	0.9	0
57	New portal system	2	3	\N	0	1_done	t	\N	22	33	0	33	-11	1.5	11
58	Usability review	2	2	\N	0	01_in_progress	t	2027-01-11 11:11:02.116661	14	0	0	0	14	0	0
59	Document management	2	1	\N	1	1_canceled	t	2027-01-17 11:11:02.128908	18	0	0	0	18	0	0
60	Unit Testing	2	1	\N	0	01_in_progress	t	2027-01-17 11:11:02.13986	35	0	0	0	35	0	0
61	Code Documentation	2	4	\N	0	01_in_progress	f	\N	20	0	0	0	20	0	0
62	Entry Hall	3	3	\N	0	01_in_progress	t	\N	40	0	0	0	40	0	0
63	Check Lift	3	3	\N	0	01_in_progress	t	2026-12-23 11:11:02.159502	10	0	0	0	10	0	0
64	Room 1: Paint	3	3	\N	0	1_done	t	2026-12-28 11:11:02.173154	24	0	0	0	24	0	0
65	Bathroom	3	3	\N	1	01_in_progress	t	\N	76	0	0	0	76	0	0
66	Room 2: Paint	3	4	\N	1	01_in_progress	f	\N	40	0	0	0	40	0	0
85	Training	8	19	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
86	Meeting	8	19	\N	0	01_in_progress	t	\N	\N	0	0	0	0	0	0
\.


--
-- Data for Name: project_task_type; Type: TABLE DATA; Schema: public; Owner: -
--

COPY public.project_task_type (id, name, sequence) FROM stdin;
1	{"en_US": "New"}	1
2	{"en_US": "In Progress"}	10
3	{"en_US": "Done"}	20
4	{"en_US": "Cancelled"}	30
19	{"en_US": "Internal"}	1
\.


--
-- Name: account_analytic_line account_analytic_line_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_analytic_line
    ADD CONSTRAINT account_analytic_line_pkey PRIMARY KEY (id);


--
-- Name: demo_info demo_info_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.demo_info
    ADD CONSTRAINT demo_info_pkey PRIMARY KEY (today);


--
-- Name: hr_employee hr_employee_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.hr_employee
    ADD CONSTRAINT hr_employee_pkey PRIMARY KEY (id);


--
-- Name: project_project project_project_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project_project
    ADD CONSTRAINT project_project_pkey PRIMARY KEY (id);


--
-- Name: project_task project_task_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project_task
    ADD CONSTRAINT project_task_pkey PRIMARY KEY (id);


--
-- Name: project_task_type project_task_type_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project_task_type
    ADD CONSTRAINT project_task_type_pkey PRIMARY KEY (id);


--
-- Name: account_analytic_line account_analytic_line_employee_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_analytic_line
    ADD CONSTRAINT account_analytic_line_employee_id_fkey FOREIGN KEY (employee_id) REFERENCES public.hr_employee(id);


--
-- Name: account_analytic_line account_analytic_line_project_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_analytic_line
    ADD CONSTRAINT account_analytic_line_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.project_project(id);


--
-- Name: account_analytic_line account_analytic_line_task_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.account_analytic_line
    ADD CONSTRAINT account_analytic_line_task_id_fkey FOREIGN KEY (task_id) REFERENCES public.project_task(id);


--
-- Name: hr_employee hr_employee_parent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.hr_employee
    ADD CONSTRAINT hr_employee_parent_id_fkey FOREIGN KEY (parent_id) REFERENCES public.hr_employee(id);


--
-- Name: project_task project_task_parent_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project_task
    ADD CONSTRAINT project_task_parent_id_fkey FOREIGN KEY (parent_id) REFERENCES public.project_task(id);


--
-- Name: project_task project_task_project_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project_task
    ADD CONSTRAINT project_task_project_id_fkey FOREIGN KEY (project_id) REFERENCES public.project_project(id);


--
-- Name: project_task project_task_stage_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.project_task
    ADD CONSTRAINT project_task_stage_id_fkey FOREIGN KEY (stage_id) REFERENCES public.project_task_type(id);


--
-- PostgreSQL database dump complete
--

\unrestrict Yu0vbD2TTUQbXCKdzKUEH7X3qgMDumwGYggpUNGBirfzgdJfx7lp4SBtLEasRde

