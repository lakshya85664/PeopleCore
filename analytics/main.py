from decimal import Decimal, ROUND_HALF_UP
import os, secrets
from fastapi import FastAPI, Header, HTTPException, Depends
from pydantic import BaseModel, Field
app = FastAPI(title="PeopleCore Payroll & Analytics", version="1.0")
def service_auth(x_service_key: str = Header(default="")):
    expected = os.getenv("SERVICE_KEY", "")
    if not expected or not secrets.compare_digest(x_service_key, expected):
        raise HTTPException(401, "Service unauthorized")
class PayrollInput(BaseModel):
    base: Decimal = Field(ge=0, le=1000000000)
    allowances: Decimal = Field(ge=0)
    deductions: Decimal = Field(ge=0)
    overtime_rate: Decimal = Field(ge=0)
    overtime_hours: Decimal = Field(ge=0, le=744)
    unpaid_days: int = Field(ge=0, le=31)
    period_days: int = Field(ge=28, le=31)
def money(x: Decimal) -> Decimal:
    return x.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
def calculate(p: PayrollInput):
    if p.unpaid_days > p.period_days:
        raise ValueError("Unpaid days exceed period")
    gross = money(p.base + p.allowances + p.overtime_hours * p.overtime_rate)
    unpaid = money(p.base / p.period_days * p.unpaid_days)
    deductions = money(p.deductions + unpaid)
    if deductions > gross:
        raise ValueError("Deductions exceed gross pay")
    return {"gross": str(gross), "deductions": str(deductions), "net": str(money(gross-deductions)), "rule_version": "synthetic-calendar-v1"}
@app.get("/health")
def health():
    return {"status":"healthy"}
@app.post("/payroll/calculate", dependencies=[Depends(service_auth)])
def payroll(p: PayrollInput):
    try: return calculate(p)
    except ValueError as e: raise HTTPException(422, str(e)) from e
class WorkforceInput(BaseModel):
    headcount: int = Field(ge=0)
    present: int = Field(ge=0)
    leave_used: int = Field(ge=0)
    leave_total: int = Field(ge=0)
    hires: int = Field(ge=0)
    exits: int = Field(ge=0)
    opening_headcount: int = Field(ge=0)
@app.post("/workforce/summary", dependencies=[Depends(service_auth)])
def summary(p: WorkforceInput):
    if p.present > p.headcount or p.leave_used > p.leave_total:
        raise HTTPException(422, "Invalid population totals")
    pct=lambda a,b: round(100*a/b,2) if b else 0
    return {**p.model_dump(),"attendance_rate":pct(p.present,p.headcount),"leave_utilization":pct(p.leave_used,p.leave_total),"attrition_rate":pct(p.exits,(p.opening_headcount+p.headcount)/2)}

from knowledge import router
app.include_router(router(service_auth))
