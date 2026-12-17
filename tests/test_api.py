import sqlite3
from uuid import uuid4
from concurrent.futures import ThreadPoolExecutor
import pytest
from app import db, demo
from .legacy import create_app
from .support import serve, ENTRY, BUDGET


@pytest.fixture(scope="module")
def service(tmp_path_factory):
    path=tmp_path_factory.mktemp("ledger")
    with serve(path) as call:
        yield call,path/"demo.sqlite3"


@pytest.fixture
def api(service):
    call,_=service
    call("POST","demo/reset",{})
    return call


def test_e01_t07_t10_t13_t15(api):
    start=api("GET","ledger")
    assert start==api("POST","demo/reset",{})
    def check(data,s,left,pct,state,daily,estimate,guidance):
        b=data["budgets"][0]
        assert (b["spent_paise"],b["remaining_paise"],b["usage_bp"],b["status"],
                b["daily_paise"],b["projected_paise"],b["guidance"])==(s,left,pct,state,daily,estimate,guidance)
        assert b["over_paise"]==max(0,-left)
    check(start,350000,150000,7000,"safe",11538,583333,"daily")
    first=api("POST","expenses",ENTRY,str(uuid4()),201)
    assert first["created_id"]==4
    check(first["ledger"],420000,80000,8400,"near",6153,700000,"daily")
    body=dict(ENTRY,amount_paise=100000)
    assert api("POST","previews",body)==dict(budget_id=1,remaining_paise=-20000,over_paise=20000,status="over")
    assert api("GET","ledger")==first["ledger"]
    second=api("POST","expenses",body,str(uuid4()),201)
    check(second["ledger"],520000,-20000,10400,"over",0,866667,"review")
    assert api("DELETE","expenses/5")==first["ledger"]
    api("DELETE","expenses/5",status=404)


def test_t01_t02_t05_t06(api):
    api("POST","budgets",dict(BUDGET,name="  fOoD "),status=409)
    travel=api("POST","budgets",dict(BUDGET,month="2026-03",limit_paise=100000),status=201)
    assert travel["budgets"][1]["threshold_pct"]==80
    edit=dict(name="Meals",limit_paise=300000,threshold_pct=70)
    assert api("PUT","budgets/1",edit)["budgets"][0]["over_paise"]==50000
    api("PUT","budgets/1",dict(edit,month="2026-01"),status=422)
    api("DELETE","budgets/1",status=405)
    api("PUT","expenses/2",dict(ENTRY,budget_id=2),status=422)
    api("PUT","expenses/2",dict(ENTRY,budget_id=99),status=404)
    moved=api("PUT","expenses/2",dict(ENTRY,budget_id=2,expense_date="2026-03-31",note="<b>O'Brien</b>"))
    assert [b["spent_paise"] for b in moved["budgets"]]==[255000,70000]
    assert moved["budgets"][1]["days_left"]==0 and moved["budgets"][1]["pace"] is None
    assert moved["expenses"][-1]["note"]=="<b>O'Brien</b>"


@pytest.mark.parametrize("patch",[dict(name=x) for x in ("","x"*41,"a\tb")]+
                         [dict(threshold_pct=x) for x in (0,101,80.5,True)]+
                         [dict(limit_paise=x) for x in (0,-1,100000001,"12",1.1)])
def test_bad_budget(api,patch):
    api("POST","budgets",dict(BUDGET,**patch),status=422)


@pytest.mark.parametrize("patch",[dict(amount_paise=x) for x in (0,-1,100000001,1.005,"1",True)]+
                         [dict(expense_date=x) for x in ("2026-04-19","2026-02-30","2026-03-01")]+
                         [dict(note="a"*161)])
def test_t03(api,patch):
    api("POST","expenses",dict(ENTRY,**patch),str(uuid4()),422)


def test_t08(api):
    key=str(uuid4())
    def add(_):
        return api("POST","expenses",ENTRY,key,None)
    with ThreadPoolExecutor(2) as pool:
        results=list(pool.map(add,range(2)))
    assert sorted(x["replayed"] for x in results)==[False,True]
    assert all(x["created_id"]==4 for x in results)
    api("POST","expenses",dict(ENTRY,note="other"),key,409)
    changed=api("PUT","expenses/4",dict(ENTRY,amount_paise=1))
    assert api("POST","expenses",ENTRY,key)["ledger"]==changed
    api("DELETE","expenses/4")
    api("POST","expenses",ENTRY,key,409)
    api("POST","expenses",ENTRY,status=422)


def test_t09(tmp_path):
    key=str(uuid4())
    with serve(tmp_path) as call:
        saved=call("POST","expenses",ENTRY,key,201)
    with serve(tmp_path) as call:
        assert call("GET","ledger")==saved["ledger"]
        assert call("POST","expenses",ENTRY,key)["replayed"]
    with serve(tmp_path,"live") as live:
        live("POST","demo/reset",{},status=403)
        assert not live("GET","ledger")["budgets"]
    with pytest.raises(RuntimeError):
        create_app(tmp_path,"bad")


def test_t16(api,service,monkeypatch):
    assert api("GET","health")=={"status":"ok"}
    api("POST","expenses",b'{"a":1,"a":2}',status=400)
    api("POST","expenses",ENTRY,status=403,Origin="https://example.org")
    api("POST","expenses",ENTRY,status=415,**{"Content-Type":"text/plain"})
    api("GET","ledger?x=y",status=422)
    before=api("GET","ledger")
    with db.transaction(service[1],True) as conn:
        api("POST","demo/reset",{},status=503)
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute("DELETE FROM budget")
    def broken(conn):
        conn.execute("DELETE FROM expense")
        raise RuntimeError()
    monkeypatch.setattr(demo,"reset",broken)
    api("POST","demo/reset",{},status=500)
    assert api("GET","ledger")==before


def test_limit(api,service):
    with db.transaction(service[1],True) as conn:
        conn.execute("DELETE FROM expense")
        conn.executemany("INSERT INTO expense(budget_id,expense_date,amount_paise) VALUES(1,'2026-04-01',?)",
                         [(100000000,)]*100)
    api("POST","expenses",dict(ENTRY,amount_paise=1),str(uuid4()),409)


def test_precision_and_round_trip(api):
    api("POST","budgets",dict(BUDGET,name="Travel",limit_paise=1),status=201)
    for amount in (10,20):
        result=api("POST","expenses",dict(ENTRY,budget_id=2,amount_paise=amount),str(uuid4()),201)
    assert result["ledger"]["budgets"][1]["spent_paise"]==30
    assert [row["id"] for row in result["ledger"]["expenses"][:2]]==[5,4]
    patch=dict(name="Travel",threshold_pct=100,limit_paise=100000000)
    api("PUT","budgets/2",patch)
    result=api("POST","expenses",dict(ENTRY,budget_id=2,amount_paise=100000000),str(uuid4()),201)
    assert result["ledger"]["budgets"][1]["over_paise"]==30


def test_rollback_before_receipt_retry(api,monkeypatch):
    key=str(uuid4())
    before=api("GET","ledger")
    with monkeypatch.context() as m:
        def fail(*args):
            raise RuntimeError("Snapshot failed")
        m.setattr(db,"ledger",fail)
        api("POST","expenses",ENTRY,key,500)
        api("PUT","expenses/1",ENTRY,status=500)
    assert api("GET","ledger")==before
    assert api("POST","expenses",ENTRY,key,201)["created_id"]==4


@pytest.mark.parametrize("amount,status,over",[(50000,"near",0),(150000,"near",0),(150001,"over",1)])
def test_t04_http(api,amount,status,over):
    response=api("POST","expenses",dict(ENTRY,amount_paise=amount),str(uuid4()),201)
    food=response["ledger"]["budgets"][0]
    assert (food["status"],food["over_paise"])==(status,over)

