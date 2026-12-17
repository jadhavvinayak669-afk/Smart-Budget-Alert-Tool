"""HTTP regression on a real temporary loopback service."""
import json
import socket
import threading
import time
from http.client import HTTPConnection
from http.cookies import SimpleCookie
import pytest
import uvicorn
from app import portal,db,migrate
from app.finance import change,account,view,occurrence
from datetime import date


@pytest.fixture
def service(tmp_path,monkeypatch):
    monkeypatch.setattr(portal,"DB",tmp_path/"accounts.sqlite3")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        server=uvicorn.Server(uvicorn.Config(portal.app,log_level="warning",access_log=False))
        t=threading.Thread(target=server.run,kwargs={"sockets":[sock]},daemon=True)
        t.start()
        for _ in range(500):
            if server.started:break
            time.sleep(.01)
        assert server.started
        yield sock.getsockname()[1]
        server.should_exit=True
        t.join(5)


class Client:
    def __init__(self,port,email):
        self.port=port
        self.cookie=""
        self.creds=dict(email=email+"@example.test",password="local-12345")
        self.version=0

    def call(self,op,status=200,headers=None,**body):
        conn=HTTPConnection("127.0.0.1",self.port,timeout=8)
        try:
            h={"Content-Type":"application/json","X-Ledger":"1","Cookie":self.cookie,**(headers or {})}
            get=op=="state"
            conn.request("GET" if get else "POST","/api/"+op,None if get else json.dumps({"version":self.version,**body}),h)
            resp=conn.getresponse()
            result=json.loads(resp.read())
            assert resp.status==status,(op,resp.status,result.get("error"))
            if resp.getheader("Set-Cookie"):
                val=resp.getheader("Set-Cookie")
                self.cookie=val.split(";")[0]
                if op!="logout":assert "HttpOnly" in val and "SameSite=strict" in val
            self.version=result.get("version",self.version)
            return result
        finally:conn.close()

    def register(self):
        return self.call("register",**self.creds)["code"]


def test_phone_origin(service,monkeypatch):
    client=Client(service,"phone")
    host="phone.example.test"
    headers={"Host":host,"X-Forwarded-Proto":"https","Origin":"https://"+host}
    client.call("login",403,headers=headers)
    monkeypatch.setattr(portal.app.state,"phone_host",host,raising=False)
    for field,value in [("Host","other.example.test"),("Origin","http://"+host),
                        ("Origin","https://other.example.test"),("X-Forwarded-Proto","http")]:
        client.call("login",403,headers={**headers,field:value})
    client.call("register",headers=headers,**client.creds)
    client.call("state",headers=headers)


def test_session(service):
    a=Client(service,"one")
    a.call("state",401)
    a.call("register",403,headers={"Origin":"https://example.org"},**a.creds)
    a.call("register",403,headers={"X-Ledger":""},**a.creds)
    code=a.register()
    stale=a.cookie
    a.call("recover",code=code,**a.creds)
    a.call("recover",401,code=code,**a.creds)
    a.call("state",401,headers={"Cookie":stale})
    stale=a.cookie
    a.call("password",current=a.creds["password"],password="changed-12345")
    a.call("state",401,headers={"Cookie":stale})
    a.call("logout")
    a.call("state",401)
    a.creds["password"]="changed-12345"
    a.call("login",remember=True,**a.creds)
    with db.transaction(portal.DB,True) as conn:
        assert conn.execute("SELECT expires FROM sessions").fetchone()[0]>time.time()+86400
        conn.execute("UPDATE sessions SET expires=0")
    a.call("state",401)
    a.call("login",**a.creds)
    a.call("delete",400,confirm="no",current="changed-12345")
    a.call("delete",confirm="DELETE",current="changed-12345")
    a.call("state",401)


def test_throttle(service):
    a=Client(service,"slow")
    for _ in range(6):a.call("login",401,email=a.creds["email"],password="x")
    a.call("login",429,**a.creds)


def test_two_accounts_and_retry(service):
    a,b=Client(service,"alice"),Client(service,"bob")
    a.register()
    b.register()
    assert not a.call("state")["entries"]
    data=a.call("sample")
    budget=data["budgets"][0]
    assert budget["spent_paise"]==350000
    b.call("remove",400,id=data["entries"][0]["id"])
    b.call("archive",400,collection="budgets",id=budget["id"])
    assert not b.call("state")["budgets"]
    e=dict(category=budget["id"],kind="Expense",date="2026-04-18",amount=70000)
    assert a.call("preview",**e)["budgets"][0]["status"]=="near"
    assert a.call("state")==data
    first=a.call("entry",**e)
    a.call("entry",409,version=data["version"],**e)
    a.call("entry",400,**e)
    over=a.call("entry",**dict(e,amount=100000))
    assert over["budgets"][0]["over_paise"]==20000
    restored=a.call("remove",id=over["entries"][0]["id"])
    assert restored["entries"]==first["entries"]
    assert restored["budgets"][0]["remaining_paise"]==80000


def test_onboarding_goals_transfers_schedules(service):
    a=Client(service,"plan")
    a.register()
    today=a.call("state")["today"]
    alloc=[dict(name=name,month=today[:7],limit=500000) for name in ["Food","Transport"]]
    state=a.call("setup",name="Test",income=6000000,limit=1000000,target=300000,theme="dark",allocations=alloc)
    assert not state["entries"] and state["months"][today[:7]]["rate"] is None
    a.call("sample",400)
    x,y=state["budgets"]
    state=a.call("transfer",id=x["id"],to=y["id"],amount=70000)
    assert [b["limit"] for b in state["budgets"]]==[430000,570000]
    goal=a.call("goal",name="Trip",target=50000,date=today,saved=0,icon="plane",color="#7047eb")["goals"][0]
    result=a.call("move",id=goal["id"],amount=50000)
    assert result["goals"][0]["complete"] and not result["entries"]
    a.call("move",id=goal["id"],amount=100,withdraw=True)
    bill=a.call("bill",name="Lunch",date=today,category="Food",amount=3000,frequency="Monthly")["bills"][0]
    p=dict(amount=3000,date=today,category=x["id"],bill=bill["id"],kind="Expense")
    state=a.call("entry",**p)
    assert state["due"][0]["paid"]
    a.call("entry",400,allow=True,**p)
    assert state["entries"]==a.call("state")["entries"]


def test_device_csv(service):
    a=Client(service,"upi")
    a.register()
    a.call("sample")
    a.call("rule",keyword="cafe",category="Food")
    key=a.call("pair",current=a.creds["password"])["code"]
    device=Client(service,"device")
    headers={"Authorization":"Bearer "+key}
    p=dict(reference="bank-01",merchant="Cafe",amount=1000)
    device.call("ingest",401,**p)
    device.call("ingest",headers=headers,**p)
    device.call("ingest",400,headers=headers,**p)
    assert a.call("state")["queue"][0]["suggestion"]=="Food"
    a.call("unpair",current=a.creds["password"])
    device.call("ingest",401,headers=headers,**p)
    row=dict(date="2026-04-01",amount=1000,category="Food",kind="Expense")
    before=a.call("state")
    a.call("csv",400,rows=[row,row])
    assert a.call("state")==before
    assert a.call("csv",rows=[row])["entries"][0]["amount"]==1000


def test_migration(service,tmp_path):
    a=Client(service,"owner")
    a.register()
    old=tmp_path/"old.sqlite3"
    db.initialize(old,"demo")
    orig=old.read_bytes()
    migrate.migrate(old,a.creds["email"],a.creds["password"])
    assert len(a.call("state")["entries"])==3
    assert old.read_bytes()==orig
    with pytest.raises(ValueError):migrate.migrate(old,a.creds["email"],a.creds["password"])


def test_repeat_month_end():
    rule=dict(date="2024-01-31",frequency="Monthly",archived=False)
    assert occurrence(rule,date(2024,2,29))
    assert occurrence(rule,date(2025,2,28))
    assert not occurrence(rule,date(2025,3,28))
def test_auto_import_is_explicit_and_ambiguous_stays_pending(service):
    a=Client(service,"paired")
    a.register()
    a.call("sample")
    key=a.call("pair",current=a.creds["password"])["code"]
    d=Client(service,"mobile")
    h={"Authorization":"Bearer "+key}
    body=dict(merchant="Lunch counter",amount=6500,date="2026-04-18",time="13:30")
    assert d.call("ingest",headers=h,reference="1",**body)["queued"]
    a.call("state")
    a.call("automatic",auto=True)
    assert not d.call("ingest",headers=h,reference="2",**body)["queued"]
    assert d.call("ingest",headers=h,reference="3",**body)["queued"]
    assert d.call("ingest",headers=h,reference="4",**dict(body,merchant="Cinema restaurant"))["queued"]
    result=a.call("state")
    assert result["budgets"][0]["spent_paise"]==356500
    assert len(result["queue"])==3 and not result["queue"][-1]["suggestion"]
