"""Server-side cold-start proxy, excludes browser render and input readiness."""
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

if __name__ == "__main__":
    if len(sys.argv)>1:
        from .support import serve
        with serve(Path(sys.argv[1])) as call:
            assert call("GET","ledger")["budgets"][0]["spent_paise"]==350000
            print("ready",flush=True)
    else:
        with tempfile.TemporaryDirectory() as folder:
            timings=[]
            for _ in range(5):
                start=time.perf_counter()
                with subprocess.Popen([sys.executable,"-m","tests.startup",folder],
                                      stdout=subprocess.PIPE,text=True) as process:
                    assert process.stdout.readline().strip()=="ready"
                    timings.append(round(time.perf_counter()-start,3))
            print("Launch to complete demo ledger response, seconds",json.dumps(timings))
