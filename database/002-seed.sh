#!/bin/sh
set -eu
psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" --set=demo_password="$DEMO_PASSWORD" <<'SQL'
BEGIN;
INSERT INTO tenants VALUES ('10000000-0000-0000-0000-000000000001','PeopleCore Demo'),('10000000-0000-0000-0000-000000000002','Isolated Demo');
INSERT INTO departments(id,tenant_id,name) VALUES ('20000000-0000-0000-0000-000000000001','10000000-0000-0000-0000-000000000001','Engineering'),('20000000-0000-0000-0000-000000000002','10000000-0000-0000-0000-000000000001','People Operations'),('20000000-0000-0000-0000-000000000003','10000000-0000-0000-0000-000000000001','Finance');
INSERT INTO employees(id,tenant_id,department_id,code,name,email,title,hire_date) VALUES
('30000000-0000-0000-0000-000000000001','10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000002','PC-001','Aarav Mehta','admin@peoplecore.test','Platform Admin','2023-01-12'),
('30000000-0000-0000-0000-000000000002','10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000002','PC-002','Mira Shah','hr@peoplecore.test','HR Officer','2023-04-01'),
('30000000-0000-0000-0000-000000000003','10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000001','PC-003','Rohan Patel','manager@peoplecore.test','Engineering Manager','2024-01-10'),
('30000000-0000-0000-0000-000000000004','10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000001','PC-004','Diya Rao','employee@peoplecore.test','Software Engineer','2025-05-15'),
('30000000-0000-0000-0000-000000000005','10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000003','PC-005','Kabir Jain','payroll@peoplecore.test','Payroll Specialist','2024-08-10'),
('30000000-0000-0000-0000-000000000006','10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000001','PC-006','Ananya Bose','ananya@peoplecore.test','Product Designer','2025-06-12'),
('30000000-0000-0000-0000-000000000007','10000000-0000-0000-0000-000000000002',NULL,'ISO-001','Isolated Employee','isolated@peoplecore.test','Analyst','2025-01-01');
UPDATE employees SET manager_id='30000000-0000-0000-0000-000000000003' WHERE code IN ('PC-004','PC-006');
INSERT INTO users(tenant_id,employee_id,email,password_hash,role) SELECT tenant_id,id,email,crypt(:'demo_password',gen_salt('bf',10)),CASE code WHEN 'PC-001' THEN 'administrator' WHEN 'PC-002' THEN 'hr' WHEN 'PC-003' THEN 'manager' WHEN 'PC-005' THEN 'payroll' ELSE 'employee' END FROM employees;
INSERT INTO salary_components SELECT tenant_id,id,50000+1000*CAST(right(code,1) AS int),8000,4500,350 FROM employees;
INSERT INTO leave_balances SELECT tenant_id,id,extract(year from current_date)::int,18 FROM employees;
INSERT INTO shifts(tenant_id,name,start_time,end_time) VALUES ('10000000-0000-0000-0000-000000000001','General','09:00','18:00'),('10000000-0000-0000-0000-000000000001','Night','22:00','06:00');
INSERT INTO attendance(tenant_id,employee_id,work_date,check_in,check_out) SELECT tenant_id,id,current_date-1,(current_date-1 + time '09:00') AT TIME ZONE 'Asia/Kolkata',(current_date-1+time '18:00') AT TIME ZONE 'Asia/Kolkata' FROM employees WHERE code IN ('PC-001','PC-002','PC-003','PC-004','PC-005');
INSERT INTO reviews(tenant_id,employee_id,period,rating,notes) SELECT tenant_id,id,'2026-H1',4,'Strong collaboration and reliable delivery.' FROM employees WHERE code='PC-004';
INSERT INTO documents(tenant_id,employee_id,title,content) SELECT tenant_id,id,'Onboarding checklist','Complete orientation, system access, and policy acknowledgement.' FROM employees WHERE code='PC-004';
COMMIT;
SQL
