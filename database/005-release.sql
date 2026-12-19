BEGIN;
ALTER TABLE leave_requests ADD COLUMN IF NOT EXISTS manager_reviewer uuid REFERENCES users;
ALTER TABLE leave_requests ADD COLUMN IF NOT EXISTS manager_recommended_at timestamptz;
CREATE TABLE IF NOT EXISTS scheduled_jobs(
 job_key text PRIMARY KEY,kind text NOT NULL,status text NOT NULL CHECK(status IN ('completed','failed')),attempts int NOT NULL DEFAULT 1,affected int NOT NULL DEFAULT 0,error_code text,updated_at timestamptz NOT NULL DEFAULT now());
COMMIT;
