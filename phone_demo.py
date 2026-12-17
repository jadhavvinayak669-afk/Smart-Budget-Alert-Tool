"""Temporary, password-protected phone access to the presentation ledger."""
import base64
import logging
import os
from pathlib import Path
import re
import secrets
import socket
import threading
import time
import tkinter as tk
from tkinter import simpledialog
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import segno
import uvicorn
from pyngrok import conf, ngrok

ROOT = Path(__file__).resolve().parent


def verify(url, credentials):
    headers = {"ngrok-skip-browser-warning": "1"}
    try:
        with urlopen(Request(url + "/login", headers=headers), timeout=12):
            raise RuntimeError("Missing password challenge")
    except HTTPError as exc:
        if exc.code != 401 or "Basic" not in exc.headers.get("WWW-Authenticate", ""):
            raise
    headers["Authorization"] = "Basic " + base64.b64encode(credentials.encode()).decode()
    with urlopen(Request(url + "/login", headers=headers), timeout=12) as response:
        if b"BudgetLedger" not in response.read():
            raise RuntimeError("Login page unavailable")
    headers.update({"Origin": url, "X-Ledger": "1", "Content-Type": "application/json"})
    try:
        with urlopen(Request(url + "/api/login", b"{}", headers), timeout=12):
            raise RuntimeError("Unexpected login response")
    except HTTPError as exc:
        if exc.code != 400 or b"Enter a valid email" not in exc.read():
            raise


def main():
    os.environ["LEDGER_HOME"] = str(ROOT / "data" / "presentation")
    from app.main import app
    window = tk.Tk()
    window.withdraw()
    window.title("BudgetLedger phone demo")
    config = Path(os.environ["LOCALAPPDATA"]) / "ngrok" / "ngrok.yml"
    if not os.getenv("NGROK_AUTHTOKEN") and not (
        config.exists() and re.search(r"authtoken:\s*\S+", config.read_text())
    ):
        token = simpledialog.askstring("Connect ngrok", "Paste your ngrok authtoken for this session only.\n"
                                      "dashboard.ngrok.com/get-started/your-authtoken", show="*")
        if not token:
            return
        os.environ["NGROK_AUTHTOKEN"] = token.strip()
    logging.getLogger("pyngrok").setLevel(logging.CRITICAL)
    cfg = conf.PyngrokConfig(config_version="2")
    password = secrets.token_hex(6)
    credentials = "demo:" + password
    qr = ROOT / "data" / "presentation" / "phone.png"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, access_log=False, proxy_headers=False))
        try:
            tunnel = ngrok.connect(str(sock.getsockname()[1]), "http", pyngrok_config=cfg,
                                   schemes=["https"], basic_auth=[credentials], inspect=False)
            url = tunnel.public_url.rstrip("/")
            if not url.startswith("https://"):
                raise RuntimeError("HTTPS required")
            app.state.phone_host = urlsplit(url).netloc
            worker = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
            worker.start()
            for _ in range(100):
                if server.started:
                    break
                time.sleep(.05)
            verify(url, credentials)
            segno.make_qr(url).save(str(qr), scale=10, border=4)
            image = tk.PhotoImage(file=str(qr))
            tk.Label(window, image=image).pack()
            tk.Label(window, text=url).pack()
            tk.Label(window, text=f"Username   demo      Password   {password}", font=("Consolas", 14)).pack(pady=10)
            tk.Label(window, text="Then sign in to BudgetLedger. Close this window to stop sharing.").pack(padx=16,pady=12)
            window.deiconify()
            window.lift()
            window.mainloop()
        finally:
            server.should_exit = True
            ngrok.kill(pyngrok_config=cfg)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        code = re.search(r"ERR_NGROK_\d+", str(exc))
        raise SystemExit("Demo stopped. " + (code.group() if code else type(exc).__name__) +
                         " Check the ngrok account and network connection.") from None
