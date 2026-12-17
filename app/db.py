import sqlite3
from contextlib import contextmanager, closing
from pathlib import Path
from datetime import date
from . import demo
from .domain import summary


@contextmanager
def transaction(path: Path, write: bool = False, init: bool = False):
    with closing(sqlite3.connect(path if init else path.as_uri()+"?mode=rw",
                                 uri=True, timeout=1, isolation_level=None)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        with db:
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield db


def initialize(path: Path, mode: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with transaction(path, True, True) as db:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version == 1:
            return
        if version or db.execute("SELECT 1 FROM sqlite_master").fetchone():
            raise RuntimeError("Unrecognized ledger version")
        for stmt in Path(__file__).with_name("schema.sql").read_text().split(";"):
            if stmt.strip():
                db.execute(stmt)
        if mode == "demo":
            demo.reset(db)
        db.execute("PRAGMA user_version=1")


def ledger(db: sqlite3.Connection, today: date, mode: str) -> dict:
    budgets = []
    for row in db.execute("""SELECT b.*, coalesce(sum(e.amount_paise),0) AS total
            FROM budget b LEFT JOIN expense e ON b.id=e.budget_id
            GROUP BY b.id ORDER BY b.month DESC,b.id"""):
        item = dict(row)
        del item["name_key"]
        item.update(summary(row["limit_paise"], row["threshold_pct"], item.pop("total"),
                            row["month"], today))
        budgets.append(item)
    expenses = db.execute("SELECT * FROM expense ORDER BY expense_date DESC,id DESC")
    return dict(today=today.isoformat(), mode=mode, budgets=budgets, expenses=list(map(dict,expenses)))
