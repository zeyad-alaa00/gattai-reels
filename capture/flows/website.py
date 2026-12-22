"""Public website B-roll (https://gattai.ai) -> screens/web_states. READ-ONLY, no login.

No form input, no sign-in, no clicks except declining a cookie banner (most private option). Every
non-GET request is aborted. Desktop stills are 3840x2160 (1920x1080 @2), mobile ones 2160x3840 (1080x1920 @2).

Usage (repo root):  python -m capture.flows.website                      # all steps
                    python -m capture.flows.website hero stages mobile
Steps: hero modules stages scroll cta extra mobile fullpage
Env: GATTAI_SITE_URL (default https://gattai.ai/). The selectors below match the site as of Dec 2026;
if the site changes, run `python -m capture.explore --site <url>` and update them.
"""
from __future__ import annotations

import re
import sys

from capture.common import (Cursor, Recorder, bbox, center_on, hide_chrome, launch, load_env, steps_from, txt)

SET = "web_states"
STEPS = ["hero", "modules", "stages", "scroll", "cta", "extra", "mobile", "fullpage"]
STAGES = ["oma", "strategy", "jd", "recruiter", "lifecycle", "performance", "tna", "payroll"]


def site_url() -> str:
    return load_env().get("GATTAI_SITE_URL", "https://gattai.ai/")


def get_only(page) -> list:
    blocked = []

    def guard(route):
        if route.request.method in ("GET", "HEAD", "OPTIONS"):
            return route.continue_()
        blocked.append(route.request.method + " " + route.request.url)
        return route.abort()

    page.route("**/*", guard)
    return blocked


def decline_cookies(page) -> bool:
    for pat in (r"^(decline|reject)( all)?$", r"necessary only|essential only|only necessary|reject non-essential"):
        b = page.get_by_role("button", name=re.compile(pat, re.I))
        if b.count() and b.first.is_visible():
            b.first.click(); page.wait_for_timeout(600)
            return True
    return False


def reveal(page):
    """Scroll the whole page once so lazy / scroll-triggered sections render, then back to top."""
    h = page.evaluate("document.documentElement.scrollHeight")
    y = 0
    while y < h:
        page.evaluate(f"scrollTo(0,{y})"); page.wait_for_timeout(160); y += 250
        h = page.evaluate("document.documentElement.scrollHeight")
    page.wait_for_timeout(800)
    page.evaluate("scrollTo(0,0)"); page.wait_for_timeout(1200)
    page.mouse.move(5, page.viewport_size["height"] - 5)


def open_page(page, url, slow=True):
    page.goto(url, wait_until="networkidle", timeout=90000)
    hide_chrome(page)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(1500)
    decline_cookies(page)
    if slow:
        reveal(page)


def scroll_to(page, loc, y_frac=0.3):
    page.evaluate("(el)=>el.scrollIntoView({block:'start'})", loc.element_handle())
    page.wait_for_timeout(100)
    page.evaluate(f"window.scrollBy(0, {-page.viewport_size['height'] * y_frac})")
    page.wait_for_timeout(900)


def center_union(page, locs, top_pad=110):
    """Centre the union of the elements vertically (top-aligned under the header if too tall)."""
    bs = [b for b in (l.bounding_box() for l in locs) if b]
    top = min(b["y"] for b in bs); bot = max(b["y"] + b["height"] for b in bs)
    vh = page.viewport_size["height"]
    dy = top - top_pad if bot - top > vh - top_pad - 40 else (top + bot) / 2 - (vh + top_pad) / 2
    page.evaluate(f"window.scrollBy(0, {dy})"); page.wait_for_timeout(900)


def run_desktop(p, rec, steps, url):
    browser, ctx, page = launch(p)
    get_only(page)
    cur = Cursor(page, start=(5, 1075))

    if "hero" in steps:
        rec.reset("W1_hero")
        page.goto(url, wait_until="commit", timeout=90000)
        page.wait_for_selector("h1", timeout=60000)
        hide_chrome(page)
        h1 = page.locator("h1").first
        for i, ms in enumerate([0, 300, 500, 700, 1000]):  # mid-animation frames of the hero entrance
            path = rec.out / f"W1_hero__{i:02d}_anim{i}.png"
            page.wait_for_timeout(ms)
            page.screenshot(path=str(path))
            rec.man.setdefault("W1_hero", []).append({"img": path.name, "name": f"anim{i}", "focus": bbox(h1),
                                                     "scrollY": 0, "url": "", "note": "hero entrance frame", "pii": []})
            rec.save()
        page.wait_for_load_state("networkidle"); page.evaluate("document.fonts.ready"); page.wait_for_timeout(3000)
        decline_cookies(page)
        page.mouse.move(5, 1075)
        sub = page.get_by_text("From hiring to payroll").first
        rec.snap(page, "W1_hero", "hero", h1, txt(h1), subline_bbox=bbox(sub) if sub.count() else None)
        reveal(page)
    else:
        open_page(page, url)

    if "modules" in steps:
        rec.reset("W2_modules")
        h2 = page.locator("h2", has_text="Eight Modules:").first
        scroll_to(page, h2, 0.12)
        rec.snap(page, "W2_modules", "headline", h2, txt(h2))
        titles = page.locator("h3[class*='_title']")
        grid = titles.first.locator("xpath=ancestor::*[count(.//h3)>=8][1]")
        center_on(page, grid)
        cards = []
        for i in range(titles.count()):
            t = titles.nth(i)
            nxt = t.locator("xpath=following-sibling::*[1]")
            cards.append({"name": txt(t), "bbox": bbox(t.locator("xpath=ancestor::*[count(.//h3)=1][last()]")),
                          "title_bbox": bbox(t), "desc": txt(nxt) if nxt.count() else ""})
        rec.snap(page, "W2_modules", "grid", grid, " | ".join(c["name"] for c in cards), cards=cards)
        core = page.get_by_text("Gattai Core").first
        center_on(page, core)
        ring = core.locator("xpath=ancestor::*[count(.//text()[contains(.,'PAYROLL')])>0][1]")
        for i in range(3):
            rec.snap(page, "W2_modules", f"core{i}", ring, "Gattai Core - ONE CONNECTED SYSTEM", settle_ms=700)
        k = page.locator("h2", has_text="Eight Modules.").first
        if k.count():
            scroll_to(page, k, 0.15); rec.snap(page, "W2_modules", "kicker", k, txt(k))

    if "stages" in steps:
        for n, s in enumerate(STAGES, start=3):
            shot = f"W{n}_{s}"
            rec.reset(shot)
            h = page.locator(f"#journey-stage-{s}")
            if not h.count():
                print(f"  stage {s}: not on the page any more, skipped", flush=True)
                continue
            img = h.locator("xpath=ancestor::*[.//img][1]").locator("img").first
            scroll_to(page, h, 0.3)
            center_union(page, [h, img, h.locator("xpath=..")])
            rec.snap(page, shot, "headline", h, txt(h), visual_bbox=bbox(img))
            center_on(page, img)
            rec.snap(page, shot, "visual", img, txt(h), headline_bbox=bbox(h))

    if "scroll" in steps:
        rec.reset("S_scroll")
        end = page.evaluate("() => { const h=document.querySelector('#journey-stage-payroll'); if(!h) return document.documentElement.scrollHeight-1080;"
                            " const e=h.closest('section')||h; const r=e.getBoundingClientRect(); return Math.max(Math.round(r.bottom+scrollY-1080), Math.round(h.getBoundingClientRect().top+scrollY)); }")
        n = 24
        for i in range(n):
            y = round(end * i / (n - 1))
            page.evaluate(f"scrollTo(0,{y})")
            heads = page.evaluate("""() => [...document.querySelectorAll('h1,h2,h3')].filter(e=>{const r=e.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight&&r.width>0}).map(e=>e.innerText.replace(/\\s+/g,' ').trim()).slice(0,4).join(' | ')""")
            rec.snap(page, "S_scroll", f"y{y:05d}", None, heads, settle_ms=500)

    if "cta" in steps:
        rec.reset("W_cta")
        page.evaluate("scrollTo(0,0)"); page.wait_for_timeout(900)
        hero_cta = page.locator("a[class*='ctaPrim']").first
        rec.snap(page, "W_cta", "hero_try_free", hero_cta, txt(hero_cta))
        cur.glide(hero_cta); rec.snap(page, "W_cta", "hero_try_free_hover", hero_cta, txt(hero_cta), settle_ms=500)
        sec = page.locator("a[class*='ctaSecondary']").first
        cur.glide(sec); rec.snap(page, "W_cta", "hero_enterprise_hover", sec, txt(sec), settle_ms=500)
        cur.move_to(5, 1075, ms=0)
        page.evaluate("scrollTo(0,1400)"); page.wait_for_timeout(900)
        hdr = page.locator("a[class*='pillCta']:not([class*='Secondary'])").first
        if hdr.count() and hdr.is_visible():
            rec.snap(page, "W_cta", "header_try_free", hdr, txt(hdr))
            cur.glide(hdr); rec.snap(page, "W_cta", "header_try_free_hover", hdr, txt(hdr), settle_ms=500)
            cur.move_to(5, 1075, ms=0)
        tg = page.locator("h2[class*='tagline']").first
        if tg.count():
            scroll_to(page, tg, 0.15); rec.snap(page, "W_cta", "footer_tagline", tg, txt(tg))
        rq = page.get_by_role("button", name=re.compile("Request the session", re.I)).first
        if rq.count():
            rec.snap(page, "W_cta", "footer_request_session", rq, txt(rq))
            cur.glide(rq); rec.snap(page, "W_cta", "footer_request_session_hover", rq, txt(rq), settle_ms=500)
            cur.move_to(5, 1075, ms=0)

    if "extra" in steps:
        rec.reset("W_extra")
        # CSS-module class fragments as of Dec 2026; a missing one is skipped.
        for sel, nm in [("h3[class*='FMYEIq_statement']", "statement_one_system"),
                        ("h3[class*='JX3mWW_statement']", "statement_shaped"),
                        ("h2[class*='F0aHLW_headline']", "workflow"),
                        ("h3[class*='PvG8za_statement']", "statement_next"),
                        ("h2[class*='_0yqdBq_headline']", "oma_preview"),
                        ("#payroll-heading", "salary_calculator"),
                        ("h2[class*='snHQfW_eyebrow']", "supported_by")]:
            l = page.locator(sel).first
            if l.count():
                scroll_to(page, l, 0.3 if "statement" in nm else 0.12)
                rec.snap(page, "W_extra", nm, l, txt(l))
    browser.close()


def run_mobile(p, rec, url):
    rec.reset("M_mobile")
    browser, ctx, page = launch(p, mobile=True)
    get_only(page)
    open_page(page, url)
    h1 = page.locator("h1").first
    rec.snap(page, "M_mobile", "hero", h1, txt(h1))
    h2 = page.locator("h2", has_text="Eight Modules:").first
    scroll_to(page, h2, 0.06)
    titles = page.locator("h3[class*='_title']")
    cards = [{"name": txt(titles.nth(i)), "bbox": bbox(titles.nth(i).locator("xpath=ancestor::*[count(.//h3)=1][last()]"))}
             for i in range(titles.count())]
    rec.snap(page, "M_mobile", "modules_grid", h2, " | ".join(c["name"] for c in cards), cards=cards)
    core = page.get_by_text("Gattai Core").first
    if core.count() and core.is_visible():
        center_on(page, core); rec.snap(page, "M_mobile", "core", core, "Gattai Core - ONE CONNECTED SYSTEM")
    for s in STAGES:
        h = page.locator(f"#journey-stage-{s}")
        if not h.count():
            continue
        img = h.locator("xpath=ancestor::*[.//img][1]").locator("img").first
        scroll_to(page, h, 0.3)
        center_union(page, [h, img, h.locator("xpath=..")])
        rec.snap(page, "M_mobile", f"stage_{s}", h, txt(h), visual_bbox=bbox(img))
    rq = page.get_by_role("button", name=re.compile("Request the session", re.I)).first
    if rq.count():
        center_on(page, rq); rec.snap(page, "M_mobile", "cta_request_session", rq, txt(rq))
    browser.close()


def run_fullpage(p, rec, url):
    browser, ctx, page = launch(p, dpr=1)
    get_only(page)
    open_page(page, url)
    page.screenshot(path=str(rec.out / "fullpage.png"), full_page=True)
    print("  fullpage.png (shows the company contact footer; crop it out if not wanted)", flush=True)
    browser.close()


def run(steps: list[str]) -> None:
    from playwright.sync_api import sync_playwright

    url = site_url()
    rec = Recorder(SET, base=url.rstrip("/"))
    with sync_playwright() as p:
        if any(s in steps for s in ["hero", "modules", "stages", "scroll", "cta", "extra"]):
            run_desktop(p, rec, steps, url)
        if "mobile" in steps:
            run_mobile(p, rec, url)
        if "fullpage" in steps:
            run_fullpage(p, rec, url)
    rec.save()
    print("done:", rec.out)


def main(argv=None):
    run(steps_from(sys.argv[1:] if argv is None else argv, STEPS))


if __name__ == "__main__":
    main()
