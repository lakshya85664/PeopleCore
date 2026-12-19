"""Generate OpenAPI 3.0 and importable Postman collection from explicit release contract."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
S=lambda **kwargs:{"type":"string",**kwargs}
U=S(format="uuid"); D=S(format="date"); T=S(format="date-time"); N={"type":"number","minimum":0}; B={"type":"boolean"}
E=lambda *v:S(enum=list(v))
obj=lambda props,required=None:{"type":"object","properties":props,"required":list(props) if required is None else required}
routes=[]
def add(method,path,scope,summary,body=None,example=None,public=False):
    routes.append((method,path,scope,summary,body,example,public))
add("get","/health","public","Liveness",public=True);add("get","/ready","public","Database readiness",public=True)
add("post","/auth/login","public","Synthetic account sign in",obj({"email":S(format="email"),"password":S(minLength=8,maxLength=128)}),{"email":"employee@peoplecore.test","password":"{{demoPassword}}"},True)
add("post","/auth/refresh","public","Rotate refresh token",obj({"refresh_token":S(minLength=32)}),{"refresh_token":"{{refreshToken}}"},True)
add("post","/auth/logout","authenticated","Revoke session");add("get","/me","authenticated","Current actor")
for p,scope,summary in [
("/employees","tenant/own/direct reports","Employee directory"),("/departments","tenant","Departments"),("/shifts","tenant","Shift definitions"),("/shifts/schedule","own/manager/HR","Timezone-aware assigned shifts"),("/holidays","tenant","Holiday calendar"),("/attendance","own/manager/HR","Attendance records"),("/leave","own/manager/HR","Leave requests"),("/leave/balances","own/manager/HR","Annual balances"),("/salary","payroll/admin","Salary components"),("/payroll","payroll/admin","Payroll runs"),("/payslips","own or payroll/admin","Payslips"),("/reviews","own/manager/HR","Performance reviews"),("/documents","own/HR/admin","Document metadata"),("/documents/{id}","own/HR/admin","Authorized document content"),("/audit","HR/admin","Audit history"),("/analytics","manager/HR/admin","Workforce metrics"),("/operations","admin","Scheduled job status"),("/ai/tools","authenticated","AI tool registry"),("/ai/knowledge","HR/admin","Knowledge source status"),("/ai/agents","own","Persisted proposals"),("/ai/metrics","HR/admin","AI latency/usage/outcomes"),("/integrations/outbox","own/HR/admin","Simulated outbox")]:
    add("get",p,scope,summary)
add("post","/departments","HR/admin","Create department",obj({"name":S(minLength=2,maxLength=80)}),{"name":"Design"})
add("post","/employees","HR/admin","Onboard employee",obj({"code":S(),"name":S(),"email":S(format="email"),"title":S(),"department_id":U,"manager_id":U,"hire_date":D},["code","name","email","title","department_id","hire_date"]),{"code":"PC-NEW","name":"Synthetic Employee","email":"new@peoplecore.test","title":"Associate","department_id":"{{departmentId}}","hire_date":"2026-12-01"})
add("patch","/employees/{id}/status","HR/admin","Activate or offboard",obj({"status":E("active","offboarded")}),{"status":"active"})
add("post","/shifts/assign","HR/admin","Assign shift",obj({"employee_id":U,"shift_id":U,"work_date":D}),{"employee_id":"{{employeeId}}","shift_id":"{{shiftId}}","work_date":"2027-01-04"})
add("post","/holidays","HR/admin","Create/update holiday",obj({"day":D,"name":S()}),{"day":"2027-01-26","name":"Synthetic holiday"})
add("post","/attendance/check-in","own","Record check-in");add("post","/attendance/check-out","own","Record check-out")
add("patch","/attendance/{id}","HR/admin","Correct attendance with reason",obj({"check_in":T,"check_out":T,"reason":S(minLength=5)}),{"check_in":"2027-01-04T09:00:00+05:30","check_out":"2027-01-04T18:00:00+05:30","reason":"Synthetic correction"})
leave={"start_date":D,"end_date":D,"kind":E("annual","unpaid"),"reason":S(minLength=3,maxLength=500)}
leave_example={"start_date":"2027-01-04","end_date":"2027-01-04","kind":"annual","reason":"Synthetic leave"}
add("post","/leave","own","Submit leave with overlap and working day validation",obj(leave),leave_example)
add("post","/leave/{id}/decision","manager/HR/admin","Manager recommends; HR final decision; admin exception",obj({"status":E("approved","rejected")}),{"status":"approved"})
add("put","/salary/{id}","payroll/admin","Upsert salary",obj({"base":N,"allowances":N,"deductions":N,"overtime_rate":N}),{"base":30000,"allowances":2000,"deductions":1000,"overtime_rate":150})
add("post","/payroll","payroll/admin","Idempotent tenant/month payroll",obj({"period":S(pattern="^20[0-9]{2}-(0[1-9]|1[0-2])$")}),{"period":"2026-11"})
add("post","/reviews","manager/HR/admin","Create performance review",obj({"employee_id":U,"period":S(),"rating":{"type":"integer","minimum":1,"maximum":5},"notes":S()}),{"employee_id":"{{employeeId}}","period":"2026 Q4","rating":4,"notes":"Synthetic review"})
add("post","/documents","HR/admin","Store synthetic document",obj({"employee_id":U,"title":S(),"content":S(maxLength=10000)}),{"employee_id":"{{employeeId}}","title":"Handbook","content":"Synthetic policy"})
add("post","/ai/assistant","authenticated, own, authorized policies","Grounded assistant (60 requests/minute per user)",obj({"question":S(minLength=3,maxLength=500),"tool":E("auto","policy_search","my_leave_balance","my_attendance")},["question"]),{"question":"What is annual leave policy?","tool":"auto"})
add("post","/ai/feedback","own response","Record helpful/incorrect feedback",obj({"ai_request_id":U,"rating":E("helpful","incorrect")}),{"ai_request_id":"{{aiRequestId}}","rating":"helpful"})
add("post","/ai/knowledge","HR/admin","Index or replace authorized policy",obj({"source_key":S(),"title":S(),"content":S(),"roles":{"type":"array","items":E("employee","manager","hr","payroll","administrator")},"retention_until":T},["source_key","title","content","roles"]),{"source_key":"demo-policy","title":"Demo","content":"Approved synthetic leave policy.","roles":["hr","administrator"]})
add("delete","/ai/knowledge/{id}","HR/admin","Revoke source and remove chunks")
add("post","/ai/agents/leave","own","Create idempotent approval proposal",obj({**leave,"client_key":U}),{**leave_example,"client_key":"{{clientKey}}"})
add("post","/ai/agents/{id}/decision","own proposal","Confirm or reject; never auto-approve HR leave",obj({"decision":E("approve","reject")}),{"decision":"approve"})
add("post","/integrations/payroll-export","payroll/admin","Confirmed simulated CSV; no bank instructions",obj({"run_id":U,"confirm":{"type":"boolean","enum":[True]}}),{"run_id":"{{runId}}","confirm":True})
add("post","/mcp","authenticated own records","Read-only MCP-compatible JSON-RPC tools",obj({"jsonrpc":E("2.0"),"id":{},"method":S(),"params":{}},["jsonrpc","method"]),{"jsonrpc":"2.0","id":1,"method":"tools/list"})
spec={"openapi":"3.0.3","info":{"title":"PeopleCore HRMS API","version":"1.0.0","description":"Synthetic workforce application. API uses bearer JWT and tenant scope; generated AI answers are advisory. Mock integrations never send real data."},"servers":[{"url":"http://localhost:8077/api/v1"}],"components":{"securitySchemes":{"bearerAuth":{"type":"http","scheme":"bearer","bearerFormat":"JWT"}}},"paths":{}}
collection={"info":{"name":"PeopleCore HRMS release","schema":"https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},"auth":{"type":"bearer","bearer":[{"key":"token","value":"{{accessToken}}","type":"string"}]},"variable":[{"key":"baseUrl","value":"http://localhost:8077/api/v1"},{"key":"demoPassword","value":""},{"key":"accessToken","value":""},{"key":"refreshToken","value":""}]+[{"key":k,"value":""} for k in ("employeeId","departmentId","shiftId","runId","aiRequestId","clientKey","id")],"item":[]}
for method,path,scope,summary,body,example,public in routes:
    result={"summary":summary,"description":"Authorization: "+scope+". The server derives tenant and actor from the session. Invalid inputs fail safely; duplicate actions may replay or return a conflict.","security":[] if public else [{"bearerAuth":[]}],"responses":{str(code):{"description":desc} for code,desc in [(200,"Successful response"),(201,"Created"),(400,"Invalid input"),(401,"Authentication required"),(403,"Denied"),(404,"Not found or outside scope"),(409,"Conflict"),(429,"Rate limited"),(503,"Unavailable")]}}
    params=[{"name":x,"in":"path","required":True,"schema":U} for x in re.findall(r"\{([^}]+)\}",path)]
    if method=="get" and path in ("/employees","/attendance","/leave","/payslips","/documents","/reviews","/audit","/shifts/schedule"):params += [{"name":"limit","in":"query","schema":{"type":"integer","minimum":1,"maximum":100,"default":50}},{"name":"offset","in":"query","schema":{"type":"integer","minimum":0}}]
    if params:result["parameters"]=params
    if body:result["requestBody"]={"required":True,"content":{"application/json":{"schema":body}}}
    spec["paths"].setdefault(path,{})[method]=result
    request={"method":method.upper(),"url":"{{baseUrl}}"+path.replace("{id}","{{id}}"),"header":[{"key":"Content-Type","value":"application/json"}],"description":scope}
    if public:request["auth"]={"type":"noauth"}
    if example:request["body"]={"mode":"raw","raw":json.dumps(example,indent=2)}
    item={"name":summary,"request":request}
    if path=="/auth/login":item["event"]=[{"listen":"test","script":{"exec":["if (pm.response.code === 200) { const d=pm.response.json().data; pm.collectionVariables.set('accessToken',d.access_token); pm.collectionVariables.set('refreshToken',d.refresh_token); }"],"type":"text/javascript"}}]
    collection["item"].append(item)
(root/"docs/api/openapi.json").write_text(json.dumps(spec,indent=2))
(root/"docs/api/PeopleCore.postman_collection.json").write_text(json.dumps(collection,indent=2))
print("Documented",len(routes),"operations")
