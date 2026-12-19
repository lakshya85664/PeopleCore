"""Run against the isolated synthetic PeopleCore database, never real payroll."""
import json, os, sys, urllib.request, urllib.error, datetime
from pathlib import Path
root=Path(__file__).resolve().parents[1]
cfg=dict(line.split("=",1) for line in (root/".env").read_text().splitlines() if "=" in line and not line.startswith("#"))
base="http://localhost:"+cfg.get("PEOPLECORE_PORT","8077")+"/api/v1/"
results=[]
def req(path,method="GET",body=None,token=None):
    hdr={"Content-Type":"application/json"}
    if token: hdr["Authorization"]="Bearer "+token
    request=urllib.request.Request(base+path,headers=hdr,method=method,data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(request,timeout=40) as r: return r.status,json.load(r)
    except urllib.error.HTTPError as e: return e.code,json.load(e)
def check(name,condition):
    results.append({"test":name,"passed":bool(condition)})
    print(("PASS" if condition else "FAIL"),name)
def login(role):
    status,d=req("auth/login","POST",{"email":role+"@peoplecore.test","password":cfg["DEMO_PASSWORD"]})
    check("login "+role,status==200)
    return d["data"]
try:
    check("health",req("health")[0]==200)
    check("readiness",req("ready")[0]==200)
    check("unauthenticated",req("employees")[0]==401)
    admin=login("admin"); emp=login("employee"); manager=login("manager"); isolated=login("isolated"); hr=login("hr"); pay=login("payroll")
    a=admin["access_token"]; e=emp["access_token"]; m=manager["access_token"]; i=isolated["access_token"]; h=hr["access_token"]; p=pay["access_token"]
    s,d=req("employees",token=a); check("tenant directory",s==200 and len(d["data"])>=6 and all(x["code"]!="ISO-001" for x in d["data"]))
    s,d=req("employees",token=e);check("own employee",s==200 and len(d["data"])==1 and d["data"][0]["code"]=="PC-004")
    s,d=req("employees",token=m);check("manager resource scope",s==200 and {x["code"] for x in d["data"]}=={"PC-003","PC-004","PC-006"})
    s,d=req("employees",token=i);check("isolated tenant",s==200 and len(d["data"])==1 and d["data"][0]["code"]=="ISO-001")
    check("employee cannot view salary",req("salary",token=e)[0]==403)
    check("HR cannot view salary",req("salary",token=h)[0]==403)
    check("payroll cannot view audit",req("audit",token=p)[0]==403)
    check("employee cannot create department",req("departments","POST",{"name":"No"},e)[0]==403)
    check("invalid month",req("payroll","POST",{"period":"2026-13"},p)[0]==400)
    period="2026-11"
    s,first=req("payroll","POST",{"period":period},p); check("payroll completed",s==200 and first["data"]["status"]=="completed")
    s,second=req("payroll","POST",{"period":period},p); check("payroll idempotent replay",s==200 and second["data"]["replayed"] and second["data"]["id"]==first["data"]["id"])
    s,d=req("payslips",token=p);slips=[x for x in d["data"] if str(x["period"]).startswith(period)];check("unique payslips",s==200 and len(slips)==len(set(x["employee_id"] for x in slips)) and len(slips)>0)
    s,d=req("payslips",token=e);check("payslip own only",s==200 and all(x["employee_id"]==emp["user"]["employee_id"] for x in d["data"]))
    s,d=req("payslips",token=i);check("payslip tenant isolated",s==200 and len(d["data"])==0)
    check("analytics service connected",req("analytics",token=a)[0]==200)
    check("invalid leave dates",req("leave","POST",{"start_date":"2026-12-20","end_date":"2026-12-18","kind":"annual","reason":"Synthetic"},e)[0]==400)
    s,d=req("auth/refresh","POST",{"refresh_token":emp["refresh_token"]});check("refresh rotates",s==200)
    check("old refresh revoked",req("auth/refresh","POST",{"refresh_token":emp["refresh_token"]})[0]==401)
    check("logout",req("auth/logout","POST",{},d["data"]["access_token"])[0]==200)
    check("revoked token",req("employees",token=d["data"]["access_token"])[0]==401)
except Exception as exc:
    check("integration execution",False); print(type(exc).__name__,str(exc))
finally:
    out=root/"evidence"/"batch01"/"integration.json"
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(results,indent=2))
    print(f"{sum(x['passed'] for x in results)}/{len(results)} passed")
    sys.exit(0 if results and all(x["passed"] for x in results) else 1)
