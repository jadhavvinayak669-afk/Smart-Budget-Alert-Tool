import os
import json
import time
import sqlite3
import logging
from pathlib import Path
from contextlib import asynccontextmanager
from datetime import datetime, date, timezone, timedelta
from uuid import uuid4
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from app import db
from app.api import router, Problem

ROOT = Path(__file__).resolve().parent.parent
IST = timezone(timedelta(hours=5,minutes=30))
log = logging.getLogger("uvicorn.error")


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError()
    return dict(pairs)


def error(r: Request, exc: Problem):
    r.state.code = exc.code
    return JSONResponse(dict(error=dict(code=exc.code,message=exc.message,fields=exc.fields,
                                        request_id=r.state.rid)),status_code=exc.status)


def create_app(directory: Path, mode: str) -> FastAPI:
    if mode not in ("demo","live"):
        raise RuntimeError("Invalid ledger mode")
    path = directory.absolute() / (mode+".sqlite3")
    other = directory.absolute() / ("live.sqlite3" if mode=="demo" else "demo.sqlite3")
    if path.is_symlink() or path.resolve()==other.resolve() or (path.exists() and path.stat().st_nlink>1):
        raise RuntimeError("Ambiguous database path")

    @asynccontextmanager
    async def lifespan(app):
        db.initialize(path,mode)
        app.state.ready = True
        yield

    app = FastAPI(lifespan=lifespan,openapi_url=None)
    app.state.path, app.state.mode = path, mode
    app.include_router(router)
    app.mount("/static", StaticFiles(directory=ROOT/"static"))
    app.add_exception_handler(Problem,error)

    @app.get("/")
    def page():
        return FileResponse(ROOT/"static/index.html")

    @app.exception_handler(HTTPException)
    async def http(r, exc):
        return error(r,Problem(exc.status_code,"method" if exc.status_code==405 else "missing",
                               "Request unsupported. Reload the ledger."))

    @app.exception_handler(RequestValidationError)
    async def validation(r, exc):
        hints = {"name":"Use 1 to 40 characters for the category.",
                 "note":"Use at most 160 characters for the note.",
                 "threshold_pct":"Enter a whole percentage from 1 to 100.",
                 "expense_date":"Enter a valid date on or before "+r.state.today.isoformat()+".",
                 "budget_id":"Choose a budget for the expense month.",
                 "amount_paise":"Enter ₹0.01 to ₹10,00,000.", "limit_paise":"Enter ₹0.01 to ₹10,00,000."}
        fields = {}
        for item in exc.errors():
            key = str(item["loc"][-1])
            fields[key] = ("Remove control characters." if "control characters" in item["msg"]
                           else hints.get(key,"Check "+key+"."))
        return error(r,Problem(422,"invalid","Check the highlighted fields.",**fields))

    @app.middleware("http")
    async def handle(r: Request, call_next):
        start = time.perf_counter()
        r.state.rid = uuid4().hex
        r.state.today = date(2026,4,18) if mode=="demo" else datetime.now(IST).date()
        try:
            host = r.headers.get("host","")
            if host.split(":")[0] not in ("127.0.0.1","localhost") or (
                r.method!="GET" and r.headers.get("origin","http://"+host)!="http://"+host):
                raise Problem(403,"forbidden","This action is unavailable in this session.")
            if r.url.path.startswith("/api/") and r.query_params:
                raise Problem(422,"invalid","Unexpected query parameters.")
            if r.method in ("POST","PUT"):
                if r.headers.get("content-type","").split(";")[0]!="application/json":
                    raise Problem(415,"media","Expected JSON.")
                try:
                    json.loads((await r.body()).decode(),object_pairs_hook=unique)
                except ValueError:
                    raise Problem(400,"bad_json","Invalid JSON.")
            result = await call_next(r)
        except Problem as exc:
            result = error(r,exc)
        except sqlite3.IntegrityError:
            result = error(r,Problem(409,"duplicate_name","That category already exists in this month.",
                                     name="Edit that budget or change the name."))
        except sqlite3.OperationalError:
            result = error(r,Problem(503,"unavailable","Ledger unavailable. Retry shortly."))
        except Exception:
            result = error(r,Problem(500,"internal","Could not complete the request. Check the ledger."))
        result.headers["Cache-Control"]="no-store"
        result.headers["X-Frame-Options"]="DENY"
        log.info(json.dumps(dict(timestamp=datetime.now(timezone.utc).isoformat(),request_id=r.state.rid,
            route=getattr(r.scope.get("route"),"path","static"),method=r.method,status=result.status_code,
            mode=mode,duration_ms=round((time.perf_counter()-start)*1000,2),code=getattr(r.state,"code",None))))
        return result

    return app





