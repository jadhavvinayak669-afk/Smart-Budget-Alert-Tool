import hashlib, json, logging, os, re, secrets, sqlite3, time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from .db import transaction
from .finance import account, change, view, import_payment

ROOT = Path(__file__).resolve().parents[1]
DB = Path(os.getenv("LEDGER_HOME",ROOT/"data")).resolve()/"accounts.sqlite3"
IST = timezone(timedelta(hours=5,minutes=30))
PAGES = "onboarding dashboard transactions budgets analytics goals recurring calendar notifications settings profile".split()
COOKIE="ledger_session"
log=logging.getLogger("uvicorn.error")


def digest(value:str)->str:
    return hashlib.sha256(value.encode()).hexdigest()


def password(value:str,salt:str)->str:
    if not isinstance(value,str) or not 10<=len(value)<=256:
        raise ValueError("Use a password of 10 to 256 characters.")
    return hashlib.scrypt(value.encode(),salt=bytes.fromhex(salt),n=131072,r=8,p=1,maxmem=256*1024*1024).hex()


def setup(path:Path):
    path.parent.mkdir(parents=True,exist_ok=True)
    with transaction(path,True,True) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT,email TEXT UNIQUE NOT NULL,salt TEXT NOT NULL,
          pw TEXT NOT NULL,recovery TEXT UNIQUE,device TEXT UNIQUE,version INTEGER DEFAULT 0,
          book TEXT NOT NULL CHECK(json_valid(book)))""")
        db.execute("""CREATE TABLE IF NOT EXISTS sessions(
          token TEXT PRIMARY KEY,uid INTEGER REFERENCES users(id) ON DELETE CASCADE,expires INTEGER)""")
        db.execute("CREATE TABLE IF NOT EXISTS attempts(email TEXT,stamp INTEGER)")
        db.execute("PRAGMA user_version=2")


@asynccontextmanager
async def lifespan(app):
    setup(DB)
    yield


app=FastAPI(lifespan=lifespan,openapi_url=None)
app.mount("/static",StaticFiles(directory=ROOT/"static"))


def fail(msg,status=400):
    return JSONResponse({"error":msg},status_code=status)


@app.middleware("http")
async def guard(r:Request,call_next):
    start=time.monotonic()
    host=r.headers.get("host","")
    public_host=getattr(app.state,"phone_host",None)
    if public_host:
        if host!=public_host or r.headers.get("x-forwarded-proto","").split(",")[-1].strip()!="https":
            return fail("Invalid demo host or scheme",403)
    elif not re.fullmatch(r"(localhost|127\.0\.0\.1)(:\d+)?",host):
        return fail("Invalid host",403)
    if r.method=="POST":
        origin=("https://" if public_host else "http://")+host
        if r.headers.get("origin","" if public_host else origin)!=origin or r.headers.get("x-ledger")!="1":
            return fail("Invalid origin or request header.",403)
        if not r.headers.get("content-type","").startswith("application/json"):
            return fail("Expected JSON.",415)
        if len(await r.body())>1500000:
            return fail("File too large.",413)
    try:
        response=await call_next(r)
    except sqlite3.OperationalError:
        return fail("Storage unavailable. Retry shortly.",503)
    except Exception:
        return fail("Could not complete request.",500)
    response.headers.update({"Cache-Control":"no-store","X-Frame-Options":"DENY","Referrer-Policy":"no-referrer",
        "Content-Security-Policy":"default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; form-action 'self'"})
    log.info(json.dumps(dict(route=getattr(r.scope.get("route"),"path","asset"),status=response.status_code,
                             ms=round((time.monotonic()-start)*1000))))
    return response


def user(db,r):
    return db.execute("""SELECT users.* FROM users JOIN sessions ON users.id=sessions.uid
                       WHERE token=? AND expires>?""",(digest(r.cookies.get(COOKIE,"")),int(time.time()))).fetchone()


@app.get("/api/health")
def health():
    with transaction(DB) as db:
        db.execute("SELECT id FROM users LIMIT 1")
    return {"status":"ok"}


@app.get("/")
@app.get("/{page}")
def page(r:Request,page:str=""):
    with transaction(DB) as db:
        u=user(db,r)
    if page not in PAGES+["login","register",""]:
        return fail("Page not found",404)
    target=("dashboard" if json.loads(u["book"])["ready"] else "onboarding") if u else "login"
    if not page or (not u and page in PAGES) or (u and page in ["login","register"]) or (target=="onboarding" and page!="onboarding"):
        return RedirectResponse("/"+target)
    return FileResponse(ROOT/"static/index.html")


def login(db,uid,remember,**extra):
    token=secrets.token_urlsafe(32)
    ttl=2592000 if remember else 43200
    db.execute("INSERT INTO sessions VALUES(?,?,?)",(digest(token),uid,int(time.time())+ttl))
    out=JSONResponse(dict(ok=True,**extra))
    out.set_cookie(COOKIE,token,max_age=ttl if remember else None,httponly=True,samesite="strict",
                   secure=bool(getattr(app.state,"phone_host",None)))
    return out


def authenticate(db,op,p):
    email=str(p.get("email","")).strip().casefold()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",email) or len(email)>254:
        return fail("Enter a valid email.")
    now=int(time.time())
    db.execute("DELETE FROM attempts WHERE stamp<?",(now-300,))
    db.execute("DELETE FROM sessions WHERE expires<=?",(now,))
    if db.execute("SELECT count(*) FROM attempts WHERE email=?",(email,)).fetchone()[0]>=6:
        return fail("Too many attempts. Try again in five minutes.",429)
    u=db.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
    pw=p.get("password","")
    if op=="register":
        if u:return fail("Email already registered.",409)
        code=secrets.token_hex(16)
        salt=secrets.token_hex(16)
        uid=db.execute("INSERT INTO users(email,salt,pw,recovery,book) VALUES(?,?,?,?,?)",
            (email,salt,password(pw,salt),digest(code),json.dumps(account()))).lastrowid
        return login(db,uid,False,code=code)
    valid=False
    if op=="recover":
        valid=u and secrets.compare_digest(digest(str(p.get("code",""))),u["recovery"])
    elif isinstance(pw,str) and 10<=len(pw)<=256:
        check=password(pw,u["salt"] if u else "00"*16)
        valid=u and secrets.compare_digest(check,u["pw"])
    if not valid:
        db.execute("INSERT INTO attempts VALUES(?,?)",(email,now))
        return fail("Invalid credentials.",401)
    db.execute("DELETE FROM attempts WHERE email=?",(email,))
    if op=="recover":
        return rotate(db,u,pw)
    return login(db,u["id"],p.get("remember")==True)


def rotate(db,u,pw):
    salt=secrets.token_hex(16)
    code=secrets.token_hex(16)
    db.execute("UPDATE users SET salt=?,pw=?,recovery=?,device=NULL WHERE id=?",
               (salt,password(pw,salt),digest(code),u["id"]))
    db.execute("DELETE FROM sessions WHERE uid=?",(u["id"],))
    return login(db,u["id"],False,code=code)


@app.get("/api/state")
def state(r:Request):
    with transaction(DB) as db:
        u=user(db,r)
        if not u:return fail("Sign in again.",401)
        return output(u,json.loads(u["book"]))


def output(u,b,version=None):
    now=date(2026,4,18) if b["sample"] else datetime.now(IST).date()
    return dict(view(b,now),email=u["email"],paired=bool(u["device"]),
                version=u["version"] if version is None else version)


@app.post("/api/{op}")
def write(r:Request,op:str,p:dict):
    try:
        with transaction(DB,True) as db:
            if op in ("register","login","recover"):return authenticate(db,op,p)
            device=op=="ingest"
            if device:
                auth=r.headers.get("authorization","")
                u=db.execute("SELECT * FROM users WHERE device=?",(digest(auth.removeprefix("Bearer ")),)).fetchone() if auth.startswith("Bearer ") else None
            else:u=user(db,r)
            if not u:return fail("Sign in again.",401)
            uid=u["id"]
            if op=="logout":
                db.execute("DELETE FROM sessions WHERE token=?",(digest(r.cookies[COOKIE]),))
                out=JSONResponse({"ok":True})
                out.delete_cookie(COOKIE)
                return out
            if op in ("password","delete","pair","unpair"):
                if not secrets.compare_digest(password(p.get("current",""),u["salt"]),u["pw"]):
                    return fail("Check your current password.")
                if op=="password":return rotate(db,u,p["password"])
                if op=="delete":
                    if p.get("confirm")!="DELETE":return fail("Type DELETE to confirm.")
                    db.execute("DELETE FROM users WHERE id=?",(uid,))
                    return {"ok":True}
                key=secrets.token_urlsafe(32) if op=="pair" else None
                db.execute("UPDATE users SET device=? WHERE id=?",(digest(key) if key else None,uid))
                return {"code":key}
            b=json.loads(u["book"])
            if device:
                before=len(b["queue"])
                import_payment(b,p,date(2026,4,18) if b["sample"] else datetime.now(IST).date())
            else:
                if p.get("version")!=u["version"]:return fail("Ledger changed. Refresh before retrying.",409)
                today=date(2026,4,18) if b["sample"] else datetime.now(IST).date()
                change(b,op,p,today)
                if op=="preview":return output(u,b)
            db.execute("UPDATE users SET book=?,version=version+1 WHERE id=?",(json.dumps(b),uid))
            return {"queued":len(b["queue"])>before} if device else output(u,b,u["version"]+1)
    except (ValueError,KeyError,TypeError,OverflowError,AttributeError,IndexError) as e:
        return fail(str(e) if type(e)==ValueError else "Check the submitted fields.")
