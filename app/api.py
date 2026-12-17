import hashlib
import json
import sqlite3
from uuid import UUID
from fastapi import APIRouter, Request, Response, Header
from . import db, demo
from .models import Budget, Create, Entry, Body
from .domain import summary

router = APIRouter(prefix="/api")


class Problem(Exception):
    def __init__(self, status: int, code: str, message: str, **fields):
        self.status, self.code, self.message, self.fields = status, code, message, fields


def invalid(field: str, message: str):
    raise Problem(422,"invalid","Check the highlighted fields.", **{field:message})


def require(value):
    if not value:
        raise Problem(404,"missing","That item is unavailable. Reload the ledger.")
    return value


def identifier(value: str) -> int:
    if not value.isascii() or not value.isdecimal() or len(value)>16 or not 1<=int(value)<=9007199254740991:
        invalid("id","Check the item ID.")
    return int(value)


def session(r: Request, write: bool = True):
    return db.transaction(r.app.state.path, write)


def snapshot(r: Request, conn: sqlite3.Connection) -> dict:
    return db.ledger(conn,r.state.today,r.app.state.mode)


@router.get("/health")
def health(r: Request):
    with session(r,False) as conn:
        if conn.execute("PRAGMA user_version").fetchone()[0]!=1:
            raise sqlite3.OperationalError()
        conn.execute("SELECT id FROM budget LIMIT 1")
        return {"status":"ok"}


@router.get("/ledger")
def read(r: Request):
    with session(r,False) as conn:
        return snapshot(r,conn)


@router.post("/demo/reset")
def restore(r: Request, body: Body):
    if r.app.state.mode!="demo":
        raise Problem(403,"forbidden","Reset is only available in demo mode.")
    with session(r) as conn:
        demo.reset(conn)
        return snapshot(r,conn)


@router.post("/budgets", status_code=201)
def create(r: Request, body: Create):
    if not "2000-01"<=body.month<=r.state.today.isoformat()[:7]:
        invalid("month","Choose a month from January 2000 through this month.")
    with session(r) as conn:
        conn.execute("INSERT INTO budget(month,name,name_key,limit_paise,threshold_pct) VALUES(?,?,?,?,?)",
                     (body.month,*body.values()))
        return snapshot(r,conn)


@router.put("/budgets/{id}")
def change(r: Request, id: str, body: Budget):
    with session(r) as conn:
        require(conn.execute("UPDATE budget SET name=?,name_key=?,limit_paise=?,threshold_pct=? WHERE id=?",
                             (*body.values(),identifier(id))).rowcount)
        return snapshot(r,conn)


def prospective(r: Request, conn: sqlite3.Connection, body: Entry, exclude: int = 0) -> dict:
    parent = require(conn.execute("SELECT * FROM budget WHERE id=?",(body.budget_id,)).fetchone())
    if body.expense_date>r.state.today.isoformat():
        invalid("expense_date","Choose today or an earlier date.")
    if parent["month"]!=body.expense_date[:7]:
        invalid("budget_id","Choose a budget for the expense month.")
    total = conn.execute("SELECT coalesce(sum(amount_paise),0) FROM expense WHERE budget_id=? AND id<>?",
                         (body.budget_id,exclude)).fetchone()[0]+body.amount_paise
    if total>10000000000:
        raise Problem(409,"total_limit","This would exceed ₹10,00,00,000 in spending. Check the amount.")
    return summary(parent["limit_paise"],parent["threshold_pct"],total,parent["month"],r.state.today)


@router.post("/previews")
def preview(r: Request, body: Entry):
    with session(r,False) as conn:
        result = prospective(r,conn,body)
        return dict(budget_id=body.budget_id, **{k:result[k] for k in ("remaining_paise","over_paise","status")})


@router.post("/expenses", status_code=201)
def add(r: Request, response: Response, body: Entry, idempotency_key: str = Header("")):
    key = idempotency_key
    try:
        if str(UUID(key, version=4))!=key:
            raise ValueError()
    except ValueError:
        invalid("idempotency_key","Use a new UUIDv4 key.")
    digest = hashlib.sha256(json.dumps(body.values(),ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    with session(r) as conn:
        prior = conn.execute("SELECT * FROM receipt WHERE request_key=?",(key,)).fetchone()
        if prior:
            if prior["body_hash"]!=digest:
                raise Problem(409,"key_reused","This save was already used. Check recent entries.")
            created = prior["expense_id"]
            if created is None:
                raise Problem(409,"entry_deleted","That expense was deleted. Start a new entry.")
            response.status_code = 200
        else:
            prospective(r,conn,body)
            created = conn.execute("INSERT INTO expense(budget_id,amount_paise,expense_date,note) VALUES(?,?,?,?)",
                                   body.values()).lastrowid
            conn.execute("INSERT INTO receipt VALUES(?,?,?)",(key,digest,created))
        return dict(created_id=created,replayed=bool(prior),ledger=snapshot(r,conn))


@router.put("/expenses/{id}")
def edit(r: Request, id: str, body: Entry):
    eid = identifier(id)
    with session(r) as conn:
        require(conn.execute("SELECT id FROM expense WHERE id=?",(eid,)).fetchone())
        prospective(r,conn,body,eid)
        conn.execute("UPDATE expense SET budget_id=?,amount_paise=?,expense_date=?,note=? WHERE id=?",
                     (*body.values(),eid))
        return snapshot(r,conn)


@router.delete("/expenses/{id}")
def delete(r: Request, id: str):
    with session(r) as conn:
        require(conn.execute("DELETE FROM expense WHERE id=?",(identifier(id),)).rowcount)
        return snapshot(r,conn)
