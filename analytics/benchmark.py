"""Synthetic Decimal calculation benchmark; timing is machine-specific."""
from main import PayrollInput, calculate
from time import perf_counter
import json
p=PayrollInput(base="50000",allowances="8000",deductions="4500",overtime_rate="350",overtime_hours="10.5",unpaid_days=2,period_days=31)
n=10000
start=perf_counter()
for _ in range(n):
    result=calculate(p)
elapsed=perf_counter()-start
print(json.dumps({"records":n,"elapsed_seconds":round(elapsed,4),"calculations_per_second":round(n/elapsed),"sample":result,"scope":"pure calculation only, not API/database throughput"},indent=2))
