"""Verify publicly reachable HTTPS gateway using normal certificate validation."""
import sys, urllib.request, urllib.parse, json, ssl
from pathlib import Path
url=sys.argv[1].rstrip("/") if len(sys.argv)==2 else ""
u=urllib.parse.urlparse(url)
if u.scheme!="https" or not u.hostname or u.username or u.password or u.query or u.fragment or u.path:raise SystemExit("Usage: python scripts/https_check.py https://your-host")
headers={"ngrok-skip-browser-warning":"true","User-Agent":"PeopleCore-Release-Verification"}
results={}
for path in ("/","/api/v1/health","/api/v1/ready"):
    req=urllib.request.Request(url+path,headers=headers)
    with urllib.request.urlopen(req,timeout=25,context=ssl.create_default_context()) as r:
        body=r.read(200000)
        ok=r.status==200 and r.url.startswith("https://") and urllib.parse.urlparse(r.url).hostname==u.hostname
        if path=="/":ok=ok and b"PeopleCore" in body
        else:ok=ok and json.loads(body)["data"]["status"] in ("healthy","ready")
        results[path]={"status":r.status,"passed":ok}
report={"url":url,"tls_certificate_verified":True,"checks":results,"passed":all(x["passed"] for x in results.values())}
path=Path(__file__).resolve().parents[1]/"evidence"/"batch03"/"https.json";path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
raise SystemExit(0 if report["passed"] else 1)
