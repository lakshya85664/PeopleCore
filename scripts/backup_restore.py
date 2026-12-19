"""Encrypted PostgreSQL custom dump and restore to a disposable database only."""
import datetime, hashlib, json, os, secrets, subprocess
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
root=Path(__file__).resolve().parents[1]
out=root/"evidence"/"batch03";out.mkdir(parents=True,exist_ok=True)
backups=root/"backups";backups.mkdir(exist_ok=True)
keyfile=Path.home()/".peoplecore-backup-key"
if not keyfile.exists():
    with keyfile.open("xb") as f:f.write(secrets.token_bytes(32))
    try:os.chmod(keyfile,0o600)
    except OSError:pass
key=keyfile.read_bytes()
if len(key)!=32:raise SystemExit("Invalid backup key")
def run(*args,data=None):
    p=subprocess.run(["docker","compose","exec","-T","postgres",*args],cwd=root,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if p.returncode:raise RuntimeError("Backup command failed: "+args[0])
    return p.stdout
def count(database):
    sql="SELECT json_build_object('employees',(SELECT count(*) FROM employees),'leave_requests',(SELECT count(*) FROM leave_requests),'payroll_runs',(SELECT count(*) FROM payroll_runs),'payslips',(SELECT count(*) FROM payslips),'agent_runs',(SELECT count(*) FROM agent_runs))"
    return json.loads(run("psql","-U","peoplecore","-d",database,"-At","-v","ON_ERROR_STOP=1","-c",sql))
stamp=datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
temp="peoplecore_restore_"+secrets.token_hex(5)
before=count("peoplecore");dump=run("pg_dump","-U","peoplecore","-Fc","--no-owner","--no-acl","peoplecore")
nonce=secrets.token_bytes(12);prefix=b"PCBK1";encrypted=prefix+nonce+AESGCM(key).encrypt(nonce,dump,prefix)
path=backups/("peoplecore_"+stamp+".pcbk");path.write_bytes(encrypted)
restored=path.read_bytes()
try:
    AESGCM(secrets.token_bytes(32)).decrypt(restored[5:17],restored[17:],prefix)
    wrong_key=False
except InvalidTag:wrong_key=True
plain=AESGCM(key).decrypt(restored[5:17],restored[17:],prefix)
assert hashlib.sha256(dump).digest()==hashlib.sha256(plain).digest()
created=False
try:
    run("createdb","-U","peoplecore",temp);created=True
    run("pg_restore","-U","peoplecore","--exit-on-error","--no-owner","--no-acl","-d",temp,data=plain)
    after=count(temp)
finally:
    if created:run("dropdb","-U","peoplecore",temp)
result={"encrypted":True,"wrong_key_rejected":wrong_key,"cipher":"AES-256-GCM","backup_bytes":path.stat().st_size,"backup_sha256":hashlib.sha256(encrypted).hexdigest(),"source_counts":before,"restored_counts":after,"restore_database_removed":True,"passed":before==after and wrong_key}
(out/"backup_restore.json").write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
raise SystemExit(0 if result["passed"] else 1)
