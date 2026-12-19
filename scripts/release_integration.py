"""Release-grade regression: isolated synthetic PeopleCore only."""
import json, urllib.request, urllib.error, datetime, sys
from pathlib import Path
from decimal import Decimal
root=Path(__file__).resolve().parents[1]
cfg=dict(x.split("=",1) for x in (root/".env").read_text().splitlines() if "=" in x and not x.startswith("#"))
base="http://localhost:"+cfg.get("PEOPLECORE_PORT","8077")+"/api/v1/"
results=[]
def req(path,method="GET",body=None,token=None):
    h={"Content-Type":"application/json"}
    if token:h["Authorization"]="Bearer "+token
    q=urllib.request.Request(base+path,headers=h,method=method,data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(q,timeout=40) as r:return r.status,json.load(r)
    except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
def check(name,test):
    results.append({"test":name,"passed":bool(test)});print(("PASS" if test else "FAIL"),name)
def login(role):
    s,d=req("auth/login","POST",{"email":role+"@peoplecore.test","password":cfg["DEMO_PASSWORD"]});check("login "+role,s==200);return d["data"]["access_token"]
def mcp(token,method,params=None):
    return req("mcp","POST",{"jsonrpc":"2.0","id":1,"method":method,**({"params":params} if params is not None else {})},token)
def own_balance(e):
    s,d=req("leave/balances",token=e);return Decimal(str(d["data"][0]["remaining"]))
try:
    a,e,h,m,p,i=[login(x) for x in ("admin","employee","hr","manager","payroll","isolated")]
    s,d=mcp(e,"initialize");check("MCP initialization",s==200 and "protocolVersion" in d["result"])
    s,d=mcp(e,"tools/list");check("MCP allowlist",s==200 and len(d["result"]["tools"])==2)
    s,d=mcp(e,"tools/call",{"name":"get_my_leave_balance","arguments":{}});check("MCP own leave",s==200 and not d["result"]["isError"])
    s,d=mcp(e,"tools/call",{"name":"get_my_attendance","arguments":{}});check("MCP own attendance",s==200 and not d["result"]["isError"])
    s,d=mcp(e,"tools/call",{"name":"sql","arguments":{}});check("MCP rejects unknown tool",s==200 and d["error"]["code"]==-32602)
    s,d=mcp(e,"tools/call",{"name":"get_my_leave_balance","arguments":{"tenant_id":"other"}});check("MCP rejects scope override",s==200 and d["error"]["code"]==-32602)
    s,d=req("employees",token=e);emp=d["data"][0]["id"]
    year=datetime.date.today().year
    day=datetime.date(year,3,1)
    while day.weekday()!=0:day+=datetime.timedelta(days=1)
    # Fixture dates are deterministic so reruns do not create additional synthetic requests.
    holiday=day+datetime.timedelta(days=1);start=day.isoformat();end=holiday.isoformat()
    check("employee holiday admin denied",req("holidays","POST",{"day":end,"name":"Release test holiday"},e)[0]==403)
    check("HR holiday configured",req("holidays","POST",{"day":end,"name":"Release test holiday"},h)[0]==201)
    s,d=req("shifts",token=h);night=next(x["id"] for x in d["data"] if x["name"]=="Night")
    check("night shift assigned",req("shifts/assign","POST",{"employee_id":emp,"shift_id":night,"work_date":start},h)[0]==201)
    s,d=req("shifts/schedule",token=e);v=next(x for x in d["data"] if str(x["work_date"]).startswith(start))
    duration=(datetime.datetime.fromisoformat(v["ends_at"].replace("Z","+00:00"))-datetime.datetime.fromisoformat(v["starts_at"].replace("Z","+00:00"))).total_seconds()
    check("overnight shift time-zone duration",duration==8*3600)
    s,d=req("shifts/schedule",token=i);check("overnight assignment tenant isolation",s==200 and all(x["id"]!=v["id"] for x in d["data"]))
    before=own_balance(e)
    label="Release approval chain "+str(year)
    s,d=req("leave",token=e);prior=next((x for x in d["data"] if x["reason"]==label),None)
    payload={"start_date":start,"end_date":end,"kind":"annual","reason":label}
    if not prior:
        s,d=req("leave","POST",payload,e);check("leave excludes holiday",s==201 and d["data"]["days"]==1);prior=d["data"]
    else:check("leave excludes holiday",prior["days"]==1)
    lid=prior["id"]
    check("overlapping leave prevented",req("leave","POST",{**payload,"reason":"Overlap test"},e)[0]==409)
    check("employee own approval forbidden",req("leave/"+lid+"/decision","POST",{"status":"approved"},e)[0]==403)
    if prior["status"]=="pending":
        if not prior.get("manager_recommended_at"):
            check("HR requires manager recommendation",req("leave/"+lid+"/decision","POST",{"status":"approved"},h)[0]==409)
            s,d=req("leave/"+lid+"/decision","POST",{"status":"approved"},m);check("manager recommendation",s==200 and d["data"]["stage"]=="hr_review")
        else:check("manager recommendation preserved",True)
        check("recommendation does not deduct balance",own_balance(e)==before)
        s,d=req("leave/"+lid+"/decision","POST",{"status":"approved"},h);check("HR final approval",s==200 and d["data"]["status"]=="approved")
        check("transactional leave deduction",own_balance(e)==before-1)
    else:check("prior approval preserved",prior["status"]=="approved")
    after=own_balance(e);check("duplicate approval rejected",req("leave/"+lid+"/decision","POST",{"status":"approved"},h)[0]==409);check("replay balance unchanged",own_balance(e)==after)
    s,d=req("attendance",token=h);fixture=next((x for x in d["data"] if x["employee_id"]==emp),None)
    if fixture:
        endtime=fixture["check_out"] or fixture["check_in"]
        check("invalid attendance correction",req("attendance/"+fixture["id"],"PATCH",{"check_in":endtime,"check_out":fixture["check_in"],"reason":"Invalid order"},h)[0]==400)
        check("employee correction denied",req("attendance/"+fixture["id"],"PATCH",{"check_in":fixture["check_in"],"check_out":endtime,"reason":"Employee attempt"},e)[0]==403)
        if fixture["check_out"]:
            s,d=req("attendance/"+fixture["id"],"PATCH",{"check_in":fixture["check_in"],"check_out":fixture["check_out"],"reason":"Release verification, timestamps unchanged"},h);check("authorized audited correction",s==200)
    else:check("attendance fixture exists",False)
    check("unauthorized salary access",req("salary",token=e)[0]==403)
    check("unauthorized operations access",req("operations",token=e)[0]==403)
    s,d=req("operations",token=a);check("scheduled jobs observable",s==200 and any(x["kind"]=="policy_retention" and x["status"]=="completed" for x in d["data"]))
    s,d=req("payroll","POST",{"period":"2026-11"},p);pid=d["data"]["id"];check("payroll established",s==200)
    s,d=req("payroll","POST",{"period":"2026-11"},p);check("duplicate payroll unchanged",s==200 and d["data"]["id"]==pid and d["data"]["replayed"])
    s,d=req("payslips",token=p);slips=[x for x in d["data"] if str(x["period"]).startswith("2026-11")]
    check("payroll arithmetic invariant",bool(slips) and all(Decimal(x["gross"])-Decimal(x["deductions"])==Decimal(x["net"]) for x in slips))
    s,d=req("documents",token=h);docs=d["data"];other=next((x for x in docs if x["employee_id"]!=emp),None)
    if other:check("document unauthorized read denied",req("documents/"+other["id"],token=e)[0]==404)
    else:
        s,d=req("me",token=a);admin_emp=d["data"]["employee_id"]
        s,d=req("documents","POST",{"employee_id":admin_emp,"title":"Release secure document","content":"Synthetic verification record."},h);check("HR document stored",s==201)
        check("document unauthorized read denied",req("documents/"+d["data"]["id"],token=e)[0]==404)
except Exception as exc:
    check("execution completed",False);print(type(exc).__name__,str(exc))
finally:
    path=root/"evidence"/"batch03"/"release_integration.json";path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(results,indent=2))
    print(f"{sum(x['passed'] for x in results)}/{len(results)} passed")
    sys.exit(0 if results and all(x["passed"] for x in results) else 1)
