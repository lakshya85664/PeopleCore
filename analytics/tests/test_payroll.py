import os
os.environ["SERVICE_KEY"]="test"
from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from main import app, calculate, PayrollInput
client=TestClient(app)
BASE=dict(base="29000", allowances="2000", deductions="1000", overtime_rate="120", overtime_hours="2.5", unpaid_days=1, period_days=29)
def test_leap_year():
    r=calculate(PayrollInput(**BASE))
    assert r["gross"]=="31300.00" and r["net"]=="29300.00"
def test_rounding():
    assert calculate(PayrollInput(**{**BASE,"base":"1.005","allowances":0,"deductions":0,"unpaid_days":0,"overtime_hours":0}))["net"]=="1.01"
def test_negative():
    assert client.post("/payroll/calculate",json={**BASE,"base":-1},headers={"X-Service-Key":"test"}).status_code==422
def test_auth():
    assert client.post("/payroll/calculate",json=BASE).status_code==401
def test_deductions():
    assert client.post("/payroll/calculate",json={**BASE,"deductions":999999},headers={"X-Service-Key":"test"}).status_code==422
def test_summary():
    r=client.post("/workforce/summary",json=dict(headcount=10,present=8,leave_used=5,leave_total=20,hires=2,exits=1,opening_headcount=9),headers={"X-Service-Key":"test"})
    assert r.json()["attendance_rate"]==80
