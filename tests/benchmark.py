"""Run with python -m tests.benchmark. Never touches personal or sample files."""
import time
import tempfile
from pathlib import Path
from uuid import uuid4
from .support import BUDGET, ENTRY, serve
from app.db import transaction


def run(path: Path, large: bool):
    samples={}
    with serve(path) as call:
        for iteration in range(110):
            call("POST","demo/reset",{})
            if large:
                with transaction(path/"demo.sqlite3",True) as conn:
                    conn.executemany("INSERT INTO expense(budget_id,expense_date,amount_paise) VALUES(1,'2026-04-01',?)",
                                     [(1,)]*497)
            def measure(method,route,*args):
                start=time.perf_counter()
                call(method,route,*args)
                if iteration>=10:
                    samples.setdefault(method+" "+route,[]).append((time.perf_counter()-start)*1000)
            measure("GET","health")
            measure("GET","ledger")
            measure("POST","previews",ENTRY)
            measure("POST","expenses",ENTRY,str(uuid4()),201)
            measure("PUT","expenses/1",ENTRY)
            measure("DELETE","expenses/1")
            measure("POST","budgets",dict(BUDGET,name="Travel"),None,201)
            measure("PUT","budgets/1",dict(name="Food",limit_paise=500000,threshold_pct=80))
            measure("POST","demo/reset",{})
    print("500 entries" if large else "Demo sample")
    samples["pooled"]=sum(samples.values(),[])
    for name,times in samples.items():
        print(name,round(sorted(times)[len(times)*95//100-1],2),"ms")


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as tmp:
        for large in (False,True):
            run(Path(tmp),large)
