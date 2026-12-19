import json,time,os
from knowledge import Source,embedding,mock
from pathlib import Path
dataset=json.loads((Path(__file__).parent/"evaluation.json").read_text())
sources=[Source(id=x["id"],title=x["id"],text=x["text"],vector=embedding(x["text"])) for x in dataset["sources"]]
results=[]
for item in dataset["cases"]:
    start=time.perf_counter()
    result=mock(item["question"],sources)
    passed=result.outcome==item["outcome"] and set(item.get("citations",[]))<=set(result.citations)
    results.append({"case":item["id"],"passed":passed,"outcome":result.outcome,"citations":result.citations,"ms":round((time.perf_counter()-start)*1000,3),"provider_tokens":0})
report={"version":"1.0","provider":"deterministic","threshold":1.0,"passed":sum(x["passed"] for x in results),"total":len(results),"results":results}
print(json.dumps(report,indent=2))
raise SystemExit(0 if all(x["passed"] for x in results) else 1)
