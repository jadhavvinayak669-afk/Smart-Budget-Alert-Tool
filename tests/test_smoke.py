from datetime import datetime, timezone
import hashlib
import re

from app.main import ROOT, IST
from app import db
import pytest


def test_t05_midnight():
    assert [datetime(2026,3,31,18,m,tzinfo=timezone.utc).astimezone(IST).date().isoformat()
            for m in (29,30)]==["2026-03-31","2026-04-01"]


def test_unknown_version_preserved(tmp_path):
    path=tmp_path/"test.sqlite3"
    with db.transaction(path,True,True) as conn:
        conn.execute("PRAGMA user_version=2")
    with pytest.raises(RuntimeError):
        db.initialize(path,"demo")
    with db.transaction(path) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0]==2


def test_local_files():
    static=ROOT/"static"
    html=(static/"index.html").read_text(encoding="utf-8")
    css=(static/"styles.css").read_text(encoding="utf-8")
    js=(static/"app.js").read_text(encoding="utf-8")
    for link in re.findall(r'(?:src|href)="([^"]+)"',html):
        if link not in ("data:,","/api/health"):
            assert link.startswith("/static/") and (ROOT/link[1:]).is_file()
    for font in re.findall(r"url\((.*?)\)",css):
        assert (static/font).is_file()
    assert not re.search("https?://|@import",html+css+js)
    assert 'fetch(\'/api/\'' in js


def test_dependencies():
    seen=set()
    for line in (ROOT/"checksums.sha256").read_text().splitlines():
        digest,path=line.split("  ")
        seen.add(path)
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest().upper()==digest
    staged={p.relative_to(ROOT).as_posix() for directory in ("wheelhouse","static/vendor")
            for p in (ROOT/directory).glob("*") if p.is_file()}
    assert seen==staged


def test_local_scripts_and_accessible_fallback():
    html=(ROOT/"static/index.html").read_text(encoding="utf-8")
    assert "enable JavaScript" in html and 'href="/api/health"' in html
    assert 'role="status" aria-atomic="true"' in html
    assert 'aria-labelledby="title"' in html
    assert "available budget" in (ROOT/"static/charts.js").read_text(encoding="utf-8").lower()
