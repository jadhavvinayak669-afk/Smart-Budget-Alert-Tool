"""Optional isolated Edge startup, persistence and HTTP checks."""
from contextlib import contextmanager
from http.client import HTTPConnection
from pathlib import Path
from tempfile import TemporaryDirectory
import json,os,secrets,subprocess,sys,time,socket
from playwright.sync_api import sync_playwright


@contextmanager
def backend(folder):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port=sock.getsockname()[1]
    start=time.perf_counter()
    proc=subprocess.Popen([sys.executable,"-m","uvicorn","app.main:app","--port",str(port),
                           "--no-access-log","--log-level","warning"],env=dict(os.environ,LEDGER_HOME=folder))
    try:
        for _ in range(500):
            if proc.poll() is not None:raise RuntimeError("Server exited")
            try:
                with socket.create_connection(("127.0.0.1",port),timeout=.01):break
            except OSError:time.sleep(.01)
        yield port,start
    finally:
        proc.terminate()
        proc.wait(timeout=10)


if __name__=="__main__":
    with TemporaryDirectory() as folder,sync_playwright() as playwright:
        browser=playwright.chromium.launch(channel="msedge",headless=True)
        with backend(folder) as (port,start):
            api=browser.new_context().request
            base=f"http://127.0.0.1:{port}/api/"
            def post(op,p):
                r=api.post(base+op,data=p,headers={"X-Ledger":"1"})
                assert r.ok
                return r.json()
            post("register",dict(email="qa@example.test",password=secrets.token_hex(20)))
            data=post("sample",dict(version=0))
            post("entry",dict(version=1,date=data["today"],kind="Expense",amount=70000,
                              category=data["budgets"][0]["id"]))
            cookie=api.storage_state()["cookies"][0]
        timings=[]
        for run in range(5):
            context=browser.new_context(viewport={"width":1366,"height":768})
            context.add_cookies([cookie])
            page=context.new_page()
            with backend(folder) as (port,start):
                page.goto(f"http://127.0.0.1:{port}/dashboard")
                page.locator('#pace').wait_for(timeout=5000)
                page.get_by_text("₹800 left",exact=True).first.wait_for()
                assert page.get_by_text("Add transaction",exact=True).is_enabled()
                page.evaluate("document.fonts.ready.then(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))))")
                timings.append(round((time.perf_counter()-start)*1000))
                if not run:
                    conn=HTTPConnection("127.0.0.1",port)
                    for path in ("state","preview"):
                        samples=[]
                        for i in range(110):
                            headers={"Cookie":cookie["name"]+"="+cookie["value"],"X-Ledger":"1","Content-Type":"application/json"}
                            body=json.dumps(dict(version=2,date=data["today"],kind="Expense",amount=100000,
                                             category=data["budgets"][0]["id"]))
                            then=time.perf_counter()
                            conn.request("GET" if path=="state" else "POST","/api/"+path,None if path=="state" else body,headers)
                            resp=conn.getresponse()
                            assert resp.status==200
                            json.loads(resp.read())
                            if i>=10:samples.append(1000*(time.perf_counter()-then))
                        print(path,"p95",round(sorted(samples)[94],2),"ms")
                    conn.close()
            context.close()
        print("process to authenticated dashboard ms",timings)
        browser.close()
