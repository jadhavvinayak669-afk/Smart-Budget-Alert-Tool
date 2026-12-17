"""Explicit one-time copy from an original live ledger into an unused account."""
from pathlib import Path
from datetime import datetime
from getpass import getpass
import json, secrets
from . import portal
from .portal import ROOT, IST, password
from .db import transaction, ledger
from .finance import budget, entry, COLORS


def migrate(src:Path,email:str,phrase:str):
    today=datetime.now(IST).date()
    with transaction(src) as old:
        if old.execute("PRAGMA user_version").fetchone()[0]!=1:
            raise ValueError("Expected original v1 SQLite schema")
        data=ledger(old,today,"live")
    with transaction(portal.DB,True) as db:
        u=db.execute("SELECT * FROM users WHERE email=?",(email.casefold().strip(),)).fetchone()
        if not u or not secrets.compare_digest(password(phrase,u["salt"]),u["pw"]):
            raise ValueError("Invalid credentials")
        b=json.loads(u["book"])
        if b["ready"] or b["entries"] or b["budgets"]:
            raise ValueError("Choose a newly registered account before onboarding")
        ids={}
        for i,a in enumerate(data["budgets"]):
            ids[a["id"]]=budget(b,dict(month=a["month"],name=a["name"],limit=a["limit_paise"],
                threshold=a["threshold_pct"],color=COLORS[i%len(COLORS)]),today)["id"]
        for e in reversed(data["expenses"]):
            entry(b,dict(kind="Expense",category=ids[e["budget_id"]],date=e["expense_date"],note=e["note"],
                         method="Unspecified",amount=e["amount_paise"],allow=True),today)
        b.update(ready=True,name="Ledger owner",limit=min(100000000,sum(a["limit"] for a in b["budgets"]
                 if a["month"]==str(today)[:7])) or 500000)
        db.execute("UPDATE users SET book=?,version=version+1 WHERE id=?",(json.dumps(b),u["id"]))


if __name__=="__main__":
    migrate(ROOT/"data"/"live.sqlite3",input("New account email: "),getpass("Account password: "))
    print("Imported. Check your spending limit in Settings.")
