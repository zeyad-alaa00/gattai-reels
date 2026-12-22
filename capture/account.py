"""Create the fictional test account on YOUR LOCAL demo (never anywhere else).

    python -m capture.account signup     # sign up + verify through local Mailpit + finish onboarding
    python -m capture.account onboard    # only finish onboarding for an existing account

If capture/.env has no GATTAI_EMAIL / GATTAI_PASSWORD yet, a fictional identity is generated
(first.last.<random>@northwind-demo.test, random password) and written to capture/.env (gitignored).
The password is never printed. The verification code (format XXXX-XXXX) is read from Mailpit
(GATTAI_MAILPIT_URL, default http://127.0.0.1:8028 = the gattai-e2e project's Mailpit).
Only local hosts are accepted here, even with GATTAI_ALLOW_REMOTE=1.
"""
from __future__ import annotations

import json
import re
import secrets
import sys
import time
import urllib.request
from urllib.parse import urlparse

from capture.common import ENV_FILE, app_url, is_local_host, launch, load_env, paths

FICTION = {"GATTAI_FIRST": "Sara", "GATTAI_LAST": "Haddad", "GATTAI_COMPANY": "Northwind Group"}


def _local_only(url: str, what: str) -> None:
    host = urlparse(url).hostname or ""
    if not is_local_host(host):
        raise SystemExit(f"{what} must be a local host (localhost/127.0.0.1/*.test), got '{host}'.")


def ensure_identity() -> dict:
    env = load_env()
    if env.get("GATTAI_EMAIL") and env.get("GATTAI_PASSWORD") and not env["GATTAI_PASSWORD"].startswith("change-me"):
        return env
    ident = {**FICTION,
             "GATTAI_EMAIL": f"sara.haddad.{secrets.token_hex(3)}@northwind-demo.test",
             "GATTAI_PASSWORD": "Nw" + secrets.token_urlsafe(12).replace("-", "a").replace("_", "b") + "9Z"}
    lines = ENV_FILE.read_text(encoding="utf-8").splitlines() if ENV_FILE.exists() else []
    lines = [l for l in lines if l.split("=", 1)[0].strip() not in ident]
    lines += [f"{k}={v}" for k, v in ident.items()]
    ENV_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"generated a fictional test identity in {ENV_FILE.name} ({ident['GATTAI_EMAIL']})", flush=True)
    return load_env()


def _mail_json(mailpit: str, path: str):
    return json.load(urllib.request.urlopen(f"{mailpit}{path}", timeout=10))


def verification_code(mailpit: str, email: str, tries: int = 30) -> str | None:
    for _ in range(tries):
        for m in _mail_json(mailpit, "/api/v1/messages").get("messages", []):
            if any(email == t["Address"] for t in m["To"]):
                body = _mail_json(mailpit, f"/api/v1/message/{m['ID']}")
                mm = re.search(r"\b([A-Z0-9]{4}-[A-Z0-9]{4})\b", body.get("Text", ""))
                if mm:
                    return mm.group(1)
        time.sleep(2)
    return None


def sign_in(page, base, env):
    page.goto(f"{base}/login", wait_until="networkidle")
    if "/login" in page.url:
        _local_only(page.url, "login page")
        page.get_by_label(re.compile("email", re.I)).first.fill(env["GATTAI_EMAIL"])
        page.get_by_label("Password", exact=True).fill(env["GATTAI_PASSWORD"])
        page.get_by_role("button", name=re.compile("sign in|log in", re.I)).first.click()
        page.wait_for_timeout(5000)


def onboard(page, env):
    """Click through the onboarding wizard with the fictional organisation name."""
    for step in range(12):
        if "/onboarding" not in page.url:
            break
        inp = page.locator("input[type=text]:visible, input:not([type]):visible")
        for i in range(inp.count()):
            if not inp.nth(i).input_value():
                inp.nth(i).fill(env.get("GATTAI_COMPANY", "Northwind Group") if step == 0 else "Northwind")
        clicked = False
        for name in ["Create organization", "Continue", "Next", "Save and continue", "Get started", "Finish", "Skip", "Go to", "Done"]:
            bt = page.get_by_role("button", name=re.compile("^" + name, re.I))
            if bt.count() and bt.first.is_enabled():
                bt.first.click(); clicked = True; print("  onboarding:", name, flush=True); break
        if not clicked:
            r = page.locator("[role=radio], input[type=radio]")
            if r.count():
                r.first.check(force=True); continue
            break
        page.wait_for_timeout(3500)
    print("after onboarding:", page.url.replace(app_url(), ""), flush=True)


def main(argv=None):
    from playwright.sync_api import sync_playwright

    argv = sys.argv[1:] if argv is None else argv
    mode = argv[0] if argv else "signup"
    base = app_url()
    _local_only(base, "GATTAI_APP_URL")
    mailpit = load_env().get("GATTAI_MAILPIT_URL", "http://127.0.0.1:8028").rstrip("/")
    _local_only(mailpit, "GATTAI_MAILPIT_URL")
    env = ensure_identity()
    shots = paths.tmp_dir() / "account"
    shots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser, ctx, page = launch(p, dpr=1)
        if mode == "signup":
            page.goto(f"{base}/signup", wait_until="networkidle")
            _local_only(page.url, "signup page")
            page.get_by_label("First name").fill(env.get("GATTAI_FIRST", "Sara"))
            page.get_by_label("Last name").fill(env.get("GATTAI_LAST", "Haddad"))
            page.get_by_label("Work email").fill(env["GATTAI_EMAIL"])
            page.get_by_label("Password", exact=True).fill(env["GATTAI_PASSWORD"])
            for lab in ("Company name", "Organization name", "Company"):
                loc = page.get_by_label(lab)
                if loc.count():
                    loc.first.fill(env.get("GATTAI_COMPANY", "Northwind Group")); break
            for cb in page.locator("input[type=checkbox]").all():  # local test form consent boxes
                try:
                    cb.check(force=True)
                except Exception:
                    pass
            page.get_by_role("button", name=re.compile("create|sign up", re.I)).first.click()
            page.wait_for_timeout(4000)
            page.screenshot(path=str(shots / "after_signup.png"))
        sign_in(page, base, env)
        if "verify-email" in page.url:
            code = verification_code(mailpit, env["GATTAI_EMAIL"])
            print("verification code found:", bool(code), flush=True)
            if not code:
                raise SystemExit("No verification e-mail in Mailpit. Is the gattai-e2e Mailpit on 8028 running?")
            page.get_by_label("Verification code").fill(code)
            page.get_by_role("button", name=re.compile("verify", re.I)).click()
            page.wait_for_timeout(5000)
            if "/login" in page.url:
                sign_in(page, base, env)
        onboard(page, env)
        page.screenshot(path=str(shots / "home.png"))
        browser.close()
    print("account ready; screenshots in", shots)


if __name__ == "__main__":
    main()
