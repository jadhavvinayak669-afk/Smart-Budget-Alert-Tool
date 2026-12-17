from sqlite3 import Connection


def reset(db: Connection) -> None:
    db.execute("DELETE FROM receipt")
    db.execute("DELETE FROM expense")
    db.execute("DELETE FROM budget")
    db.execute("DELETE FROM sqlite_sequence WHERE name='expense'")
    db.execute("INSERT INTO budget VALUES(1,?,?,?,?,?)", ("2026-04","Food","food",500000,80))
    db.executemany("INSERT INTO expense VALUES(?,1,?,?,?)", [
        (1,180000,"2026-04-02","Groceries"),
        (2,95000,"2026-04-08","Canteen lunches"),
        (3,75000,"2026-04-15","Vegetables and fruit")])
