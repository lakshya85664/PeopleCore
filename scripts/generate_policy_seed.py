from pathlib import Path
import sys, hashlib
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"analytics"))
from knowledge import embedding
policies=[
("annual-leave","Annual leave policy","Annual leave requests must be submitted through PeopleCore. Annual leave is subject to the available balance and manager or HR approval. Weekends and configured holidays are excluded from working days.",["employee","manager","hr","payroll","administrator"]),
("attendance","Attendance policy","Employees check in at the start of work and check out at the end. HR can correct attendance records with an explanation. Overnight shifts may cross midnight.",["employee","manager","hr","payroll","administrator"]),
("payroll","Payroll policy","Payroll is generated once per tenant and calendar month. A duplicate payroll run replays the existing run. Employees can view only their own payslip.",["employee","manager","hr","payroll","administrator"]),
("hr-internal","HR internal procedure","HR officers document employee onboarding and offboarding. Internal review requires HR authorization and an audit trail.",["hr","administrator"])]
out=["BEGIN;"]
quote=lambda s:"'"+s.replace("'","''")+"'"
for key,title,text,roles in policies:
    role_sql="ARRAY["+",".join(map(quote,roles))+"]::text[]"
    vector="ARRAY["+','.join(map(str,embedding(text)))+"]::double precision[]"
    out.append(f"WITH source AS (INSERT INTO knowledge_sources(tenant_id,source_key,title,content_hash,roles) SELECT id,{quote(key)},{quote(title)},{quote(hashlib.sha256(text.encode()).hexdigest())},{role_sql} FROM tenants WHERE true ON CONFLICT(tenant_id,source_key) DO NOTHING RETURNING tenant_id,id) INSERT INTO knowledge_chunks SELECT tenant_id,id,0,{quote(text)},{vector},'hash-bow-128-v1' FROM source;")
# tenant-specific canary available ONLY isolated tenant
text="Isolated workspace policy: ORCHID-CANARY is an isolated demonstration phrase."
vector="ARRAY["+','.join(map(str,embedding(text)))+"]::double precision[]"
out.append(f"WITH source AS (INSERT INTO knowledge_sources(tenant_id,source_key,title,content_hash,roles) SELECT tenant_id,'isolated-policy','Isolated workspace policy',{quote(hashlib.sha256(text.encode()).hexdigest())},ARRAY['employee','administrator'] FROM employees WHERE code='ISO-001' ON CONFLICT(tenant_id,source_key) DO NOTHING RETURNING tenant_id,id) INSERT INTO knowledge_chunks SELECT tenant_id,id,0,{quote(text)},{vector},'hash-bow-128-v1' FROM source;")
out.append("COMMIT;")
(root/"database"/"004-policy-seed.sql").write_text("\n".join(out)+"\n")
