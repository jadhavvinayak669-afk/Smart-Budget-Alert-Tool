import json
import socket
import threading
import time
from contextlib import contextmanager
from http.client import HTTPConnection
from pathlib import Path
import uvicorn
from .legacy import create_app


@contextmanager
def serve(path: Path, mode="demo"):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        port = sock.getsockname()[1]
        app = create_app(path,mode)
        server = uvicorn.Server(uvicorn.Config(app,log_level="warning",access_log=False))
        thread = threading.Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
        thread.start()
        for _ in range(500):
            if server.started:
                break
            time.sleep(.01)
        assert server.started

        def call(method, route, body=None, key=None, status=200, **headers):
            client = HTTPConnection("127.0.0.1",port,timeout=4)
            if body is not None:
                headers.setdefault("Content-Type","application/json")
            if key:
                headers["Idempotency-Key"]=key
            try:
                client.request(method,"/api/"+route,body if isinstance(body,bytes) or body is None
                               else json.dumps(body),headers)
                res=client.getresponse()
                data=json.loads(res.read())
                if status:
                    assert status==res.status,(status,res.status,data)
                if res.status>=400:
                    assert set(data["error"])=={"code","message","fields","request_id"}
                return data
            finally:
                client.close()
        try:
            yield call
        finally:
            server.should_exit=True
            thread.join(timeout=5)


ENTRY=dict(amount_paise=70000,expense_date="2026-04-18",budget_id=1)
BUDGET=dict(month="2026-04",limit_paise=500000,name="Food")

