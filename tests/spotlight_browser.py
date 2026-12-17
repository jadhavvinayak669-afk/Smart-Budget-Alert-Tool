"""Optional mobile smoke test. Run python -m tests.spotlight_browser with Playwright and Edge."""
import socket
import tempfile
import threading
import time
import uuid
from pathlib import Path

import uvicorn
from playwright.sync_api import expect, sync_playwright

from app import portal


def check(browser, base):
    page = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True)
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(base + "/static/spotlight.html")
    expect(page.locator("#message")).to_contain_text("Sign in")
    api = page.context.request
    headers = {"X-Ledger": "1", "Origin": base}
    account = {"email": uuid.uuid4().hex+"@example.test", "password": uuid.uuid4().hex}
    assert api.post(base+"/api/register", data=account, headers=headers).ok
    assert api.post(base+"/api/sample", data={"version": 0}, headers=headers).ok
    before = api.get(base+"/api/state").json()
    writes = []
    page.on("request", lambda req: writes.append(req.url) if req.method != "GET" else None)
    loc = page.locator
    page.goto(base+"/dashboard")
    expect(loc("#pace")).to_be_visible()
    expect(loc("#ring")).to_be_visible()
    loc(".dashboard-tools").scroll_into_view_if_needed()
    page.screenshot(path="data/qa/dashboard-tools.png")
    loc("[data-id=replay]").tap()
    expect(loc("#spent")).to_have_text("₹27,970")
    loc("#peak").tap()
    expect(loc("#spent")).to_have_text("₹16,300")
    loc("#play").click()
    page.keyboard.press("Escape")
    expect(loc("dialog")).not_to_be_visible()
    loc("[data-id=rescue]").tap()
    loc("[data-cost='18000']").tap()
    expect(loc("#result")).to_have_text("₹1,869")
    page.screenshot(path="data/qa/dashboard-rescue.png")
    loc("dialog [data-act=close]").tap()
    loc("#month").fill("2026-03")
    loc("[data-id=replay]").tap()
    expect(loc("#finish")).to_contain_text("31 Mar")
    loc("#rescue").tap()
    expect(loc("#source")).to_contain_text("18 Apr")
    page.keyboard.press("Escape")
    expect(loc("#month")).to_have_value("2026-03")
    loc("#month").fill("2026-04")
    for action in ("sim", "add"):
        loc('[data-act="'+action+'"]').first.click()
        expect(loc("dialog input").first).to_be_visible()
        page.keyboard.press("Escape")
    assert page.url == base+"/dashboard"
    page.goto(base+"/static/spotlight.html")
    expect(loc("#spent")).to_have_text("₹27,970")
    loc("#peak").tap()
    expect(loc("#spent")).to_have_text("₹16,300")
    expect(loc("#purchases")).to_contain_text("Rent")
    loc("#day").press("Home")
    expect(loc("#spent")).to_have_text("₹0")
    loc("#play").tap()
    expect(loc("#spent")).to_have_text("₹16,300")
    loc("#rescue").tap()
    expect(loc("#result")).to_have_text("₹1,240.84")
    loc("[data-cost='18000']").tap()
    expect(loc("#result")).to_have_text("₹1,869")
    expect(loc("#plan")).to_contain_text("Defer ₹8,369")
    loc("#minimum").press("Home")
    expect(loc("#plan")).to_contain_text("Defer ₹1,869")
    loc("#reserve").uncheck()
    expect(loc("#result")).to_have_text("₹970")
    loc("#cost").fill("-1")
    expect(loc("#error")).to_be_visible()
    loc("#reset").click()
    expect(loc("#result")).to_have_text("₹1,240.84")
    assert before == api.get(base+"/api/state").json()
    for theme in ("light", "dark"):
        data = dict(before, theme=theme)
        page.route("**/api/state", lambda route: route.fulfill(json=data))
        page.goto(base+"/dashboard")
        for width in (320, 360, 390, 430, 768, 1366):
            page.set_viewport_size({"width": width, "height": 844})
            loc("[data-id=replay]").tap()
            expect(loc("#spent")).to_be_visible()
            assert page.evaluate("document.querySelector('dialog').scrollWidth <= document.querySelector('dialog').clientWidth")
            loc("#rescue").tap()
            expect(loc("#cost")).to_be_visible()
            assert page.evaluate("document.querySelector('dialog').scrollWidth <= document.querySelector('dialog').clientWidth")
            loc("dialog [data-act=close]").tap()
        page.goto(base+"/static/spotlight.html#rescue")
        for width in (320, 360, 390, 430, 768, 1366):
            page.set_viewport_size({"width": width, "height": 844})
            for panel in ("replay", "rescue"):
                loc("#"+panel).click()
                expect(loc("#"+panel)).to_have_attribute("aria-pressed", "true")
                assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
                if width == 390 and theme == "light":
                    page.screenshot(path="data/qa/"+panel+".png")
    data.update(entries=[], budgets=[], due=[], target=0, today="2026-04-01")
    page.reload()
    expect(loc("#result")).to_have_text("₹0")
    loc("#replay").click()
    expect(loc("#play")).to_be_disabled()
    expect(loc("#spent")).to_have_text("₹0")
    assert not writes and not errors, (writes, errors)
    print("PASS: replay, rescue, empty ledger, 6 widths, 2 themes, no writes")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, socket.socket() as sock, sync_playwright() as pw:
        portal.DB = Path(folder)/"test.sqlite3"
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(portal.app, access_log=False, log_level="warning"))
        thread = threading.Thread(target=server.run, kwargs={"sockets":[sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(100):
                if server.started:
                    break
                time.sleep(.05)
            browser = pw.chromium.launch(channel="msedge", headless=True)
            check(browser, "http://127.0.0.1:"+str(sock.getsockname()[1]))
            browser.close()
        finally:
            server.should_exit = True
            thread.join(5)
