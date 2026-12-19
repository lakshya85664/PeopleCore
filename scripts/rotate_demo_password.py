"""Rotate synthetic account credentials before any public tunnel. Never print password."""
import secrets, subprocess, os
from pathlib import Path
root=Path(__file__).resolve().parents[1];env=root/".env"
old=env.read_text()
secret=secrets.token_hex(24)
lines=old.splitlines();new="\n".join("DEMO_PASSWORD="+secret if l.startswith("DEMO_PASSWORD=") else l for l in lines)+"\n"
if not any(l.startswith("DEMO_PASSWORD=") for l in lines):raise SystemExit("DEMO_PASSWORD missing")
staged=root/".env.rotation"
staged.write_text(new)
# generated hex cannot introduce SQL syntax. Use stdin, never command-line credentials.
sql=f"BEGIN; UPDATE users SET password_hash=crypt('{secret}',gen_salt('bf',10)) WHERE email LIKE '%@peoplecore.test'; UPDATE sessions SET revoked=true WHERE user_id IN (SELECT id FROM users WHERE email LIKE '%@peoplecore.test'); COMMIT;"
proc=subprocess.run(["docker","compose","exec","-T","postgres","psql","-U","peoplecore","-d","peoplecore","-v","ON_ERROR_STOP=1"],cwd=root,input=sql.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
if proc.returncode:staged.unlink(missing_ok=True);raise SystemExit("Rotation failed; original .env preserved.")
os.replace(staged,env);print("Synthetic account passwords rotated and existing sessions revoked. Open .env privately for the new DEMO_PASSWORD. Do not share or commit it.")
