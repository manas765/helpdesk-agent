CREATE TABLE employees(id text PRIMARY KEY, name text, department text, leave_total int, leave_used int);
INSERT INTO employees VALUES
 ('E101','Asha','HR',24,5), ('E102','Ravi','IT',20,13), ('E103','Meera','Sales',22,22);
CREATE TABLE tickets(id serial PRIMARY KEY, employee_id text REFERENCES employees(id), issue text, status text DEFAULT 'open');