"""Look before you script: screenshot routes and print their headings and buttons.

    python -m capture.explore /jd /jd/new /oma          # app routes (logs in to the local demo, READ-ONLY)
    python -m capture.explore --site https://gattai.ai/  # a public page, no login

Screenshots (1920x1080, DPR 1) go to work/_tmp/explore/. Use the printed labels to write or fix a flow's
selectors (prefer get_by_role / get_by_label with the exact visible text).
"""
from __future__ import annotations

import re
import sys

from capture.common import app_url, launch, login, paths, read_only


def dump(page, folder, tag):
    page.screenshot(path=str(folder / f"{tag}.png"))
    heads = [t.strip() for t in page.locator("h1,h2,h3,h4").all_inner_texts() if t.strip()]
    btns = [t.strip().replace("\n", " ") for t in page.locator("main button, main [role=tab], main a, button").all_inner_texts() if t.strip()]
    labels = [t.strip() for t in page.locator("main label").all_inner_texts() if t.strip()]
    print(f"[{tag}] {page.url}\n  headings: {heads[:16]}\n  buttons:  {btns[:40]}\n  labels:   {labels[:20]}", flush=True)


def main(argv=None):
    from playwright.sync_api import sync_playwright

    argv = sys.argv[1:] if argv is None else argv
    out = paths.tmp_dir() / "explore"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser, ctx, page = launch(p, dpr=1)
        if argv and argv[0] == "--site":
            for url in argv[1:] or ["https://gattai.ai/"]:
                page.goto(url, wait_until="networkidle", timeout=90000); page.wait_for_timeout(2500)
                dump(page, out, "site_" + re.sub(r"\W+", "_", url)[-40:])
        else:
            base = app_url()
            login(page)
            read_only(page)
            for route in argv or ["/"]:
                page.goto(base + "/" + route.lstrip("/"), wait_until="networkidle"); page.wait_for_timeout(2500)
                dump(page, out, "p_" + (route.strip("/").replace("/", "_").replace("?", "_") or "home"))
        browser.close()
    print("screenshots in", out)


if __name__ == "__main__":
    main()
