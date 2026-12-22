"""Platform overview ("The Future of HR Has Arrived") -> screens/future_states. READ-ONLY.

After login every non-GET request (except the auth token refresh) is aborted, so nothing can be created,
approved, marked read or deleted. Hover-only on buttons that would write (Notify me, Approve, Send...).
Run this AFTER the jd and oma flows so the workspace has an approved JD (v2) and a confirmed OMA report.

Usage (repo root):  python -m capture.flows.future                 # all steps
                    python -m capture.flows.future home nav locked
Steps: home nav locked jd oma approvals feed admin
Env: GATTAI_JD_ID / GATTAI_OMA_ID pin a specific JD / assessment (otherwise found from the list pages).
"""
from __future__ import annotations

import re
import sys

from capture.common import (Cursor, Recorder, app_url, goto, hide_chrome, launch, load_env, login, read_only,
                            scroll_to, settle, steps_from, txt, up)

SET = "future_states"
STEP_SHOT = {"home": "D_home", "nav": "N_nav", "locked": "M_locked", "jd": "J_jd", "oma": "O_oma",
             "approvals": "A_approvals", "feed": "F_feed", "admin": "X_admin"}
STEPS = list(STEP_SHOT)
LOCKED = ["/recruiter", "/interviews", "/lifecycle", "/performance", "/tna", "/talent", "/hr-strategy", "/leave", "/payroll"]
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def first_id(page, prefix: str, env_key: str, row_text: str | None = None) -> str | None:
    """A JD / assessment id: env override, else the first matching row link on the list page."""
    pinned = load_env().get(env_key)
    if pinned:
        return pinned
    links = page.locator(f"main a[href^='{prefix}']")
    if row_text:
        links = page.locator("main tr", has_text=row_text).locator(f"a[href^='{prefix}']")
    for i in range(links.count()):
        m = UUID.search(links.nth(i).get_attribute("href") or "")
        if m:
            return m.group(0)
    return None


def run(steps: list[str]) -> None:
    from playwright.sync_api import sync_playwright

    rec = Recorder(SET)
    with sync_playwright() as p:
        browser, ctx, page = launch(p)
        cur = Cursor(page)
        login(page)
        blocked = read_only(page)  # from here on nothing can be written
        rec.reset(*[STEP_SHOT[s] for s in steps])

        def go(route):
            goto(page, route); cur.park()

        if "home" in steps:
            go("/")
            rec.snap(page, "D_home", "full", page.locator("main"), txt(page.locator("main h1").first) if page.locator("main h1").count() else "")
            cards = page.locator('main a[href="/jd"], main a[href="#home-drafts"], main a[href="#home-attention"], main a[href="#home-notifications"]')
            for i in range(cards.count()):
                c = cards.nth(i)
                rec.snap(page, "D_home", "metric_" + re.sub(r"\W+", "_", txt(c).split(" ")[0].lower()) + f"{i}", c, txt(c))
            att = page.locator('main a[href="#home-attention"]').first
            if att.count():
                cur.glide(att); rec.snap(page, "D_home", "hover_needs_attention", att, "hover: " + txt(att)); cur.park()
            hb = up(page.locator("main").get_by_text("Create a job description").first, "Create a job description", "Start a maturity assessment")
            rec.snap(page, "D_home", "header_actions", hb, "Create a job description | Start a maturity assessment")
            appr = page.get_by_text(re.compile(r"^Awaiting your approval")).first.locator(
                "xpath=ancestor::*[self::section or self::div][.//a[contains(.,'Review')]][1]")
            rec.snap(page, "D_home", "awaiting_approval_panel", appr, txt(appr)[:200])
            notif = page.get_by_text(re.compile(r"^Unread notifications \(")).first.locator(
                "xpath=ancestor::*[self::section or self::div][.//a[contains(@href,'/report') or contains(@href,'/jd/')]][1]")
            rec.snap(page, "D_home", "notifications_widget", notif, txt(notif)[:400])
            nl = notif.locator("a[href^='/oma'], a[href^='/jd']")
            for i in range(min(nl.count(), 5)):
                row = up(nl.nth(i), txt(nl.nth(i)), "ago", max_w=520)
                rec.snap(page, "D_home", f"notif_item{i}", row, row["text"] if row else txt(nl.nth(i)))
            drafts = page.get_by_role("heading", name=re.compile("^Unfinished drafts")).first.locator(
                "xpath=ancestor::*[self::section or self::div][.//table][1]")
            rec.snap(page, "D_home", "unfinished_drafts", drafts, "Unfinished drafts - " + txt(drafts)[:160])
            ra = page.get_by_text(re.compile("^Recent assessments$")).first
            if ra.count():
                scroll_to(page, ra, 0.3)
                rab = up(ra, "Recent assessments", max_w=560)
                rec.snap(page, "D_home", "recent_assessments", rab, rab["text"][:200] if rab else "")
            plan = page.get_by_text(re.compile("^Your plan$")).first
            if plan.count():
                scroll_to(page, plan, 0.75)
                pb = up(plan, "Your plan", "used", max_w=1700)
                rec.snap(page, "D_home", "plan_card", pb, pb["text"] if pb else "")

        if "nav" in steps:
            go("/")
            nav = page.locator("nav.cds--side-nav__navigation, nav").filter(has=page.locator('a[href="/payroll"]')).first
            items = page.evaluate("""() => [...document.querySelectorAll('a.cds--side-nav__link')].map(a => {
                const s = a.querySelector('.cds--side-nav__link-text'); const r = a.getBoundingClientRect();
                const lbl = s ? [...s.childNodes].filter(n => n.nodeType === 3).map(n => n.nodeValue).join('').trim() : a.innerText.trim();
                const t = s ? s.getBoundingClientRect() : r;
                return {label: lbl, href: a.getAttribute('href'), locked: a.className.includes('locked'),
                        bbox: {x: r.x, y: r.y, width: r.width, height: r.height},
                        label_bbox: {x: Math.round(t.x), y: Math.round(t.y), width: Math.round(t.width), height: Math.round(t.height)}}; })""")
            groups = page.evaluate("""() => [...document.querySelectorAll('nav *')].filter(e => e.children.length === 0 && /^(WORKSPACE|TALENT|GOVERNANCE|PEOPLE|SETTINGS)$/i.test((e.textContent||'').trim()))
                .map(e => { const r = e.getBoundingClientRect(); return {label: (e.innerText||e.textContent).trim(), bbox: {x: r.x, y: r.y, width: r.width, height: r.height}}; })""")
            rec.snap(page, "N_nav", "sidebar", nav, "Sidebar: " + " | ".join(i["label"] for i in items), items=items, groups=groups)
            for href in ["/jd", "/recruiter", "/oma", "/hr-strategy", "/performance", "/payroll"]:
                a = page.locator(f'a.cds--side-nav__link[href="{href}"]').first
                if not a.count():
                    continue
                cur.glide(a, ms=400); page.wait_for_timeout(300)
                lbl = next((i["label"] for i in items if i["href"] == href), href)
                rec.snap(page, "N_nav", "hover_" + href.strip("/").replace("-", "_"), a, f"hover: {lbl}")
            cur.park()
            a = page.locator('a.cds--side-nav__link[href="/recruiter"]').first
            if a.count():
                a.focus(); rec.snap(page, "N_nav", "focus_recruiter", a, "keyboard focus ring: Gattai Recruiter (locked)")

        if "locked" in steps:
            for r in LOCKED:
                go(r)
                hero = page.get_by_text("Coming soon", exact=True).first.locator("xpath=ancestor::*[self::section or self::div][.//h1][1]")
                h1 = txt(page.locator("main h1").first)
                rec.snap(page, "M_locked", r.strip("/").replace("-", "_"), hero, f"{h1} - {txt(hero)[:220]}")
            go("/recruiter")
            nb = page.get_by_role("button", name=re.compile("Notify me")).first
            if nb.count():
                cur.glide(nb); rec.snap(page, "M_locked", "recruiter_hover_notify", nb, "hover only (clicking would write)")

        if "jd" in steps:
            go("/jd")
            tbl = page.locator("main table").first
            rec.snap(page, "J_jd", "list", tbl, "Job descriptions list")
            row = page.locator("main tbody tr", has_text="v2").first
            if not row.count():
                row = page.locator("main tbody tr").first
            cur.glide(row); rec.snap(page, "J_jd", "hover_approved_row", row, txt(row))
            jd_id = first_id(page, "/jd/", "GATTAI_JD_ID", "v2") or first_id(page, "/jd/", "GATTAI_JD_ID")
            if jd_id:
                go(f"/jd/{jd_id}")
            else:
                row.click(); page.wait_for_timeout(2000); hide_chrome(page); cur.park()
            ws = page.get_by_text("Where this stands").first.locator("xpath=ancestor::*[self::section or self::div][.//*[contains(.,'Approved')]][2]")
            rec.snap(page, "J_jd", "approved_detail", ws, txt(ws)[:240])
            prog = page.get_by_text(re.compile("^Progress$")).first
            if prog.count():
                scroll_to(page, prog, 0.3)
                pb = prog.locator("xpath=ancestor::*[self::section or self::div][.//*[contains(.,'HR review')]][1]")
                rec.snap(page, "J_jd", "agent_progress", pb, txt(pb)[:300])
            go("/jd")
            mr = page.get_by_role("link", name=re.compile("^Manager requests")).or_(page.get_by_role("button", name=re.compile("^Manager requests"))).first
            if mr.count():
                mr.click(); page.wait_for_timeout(1500); hide_chrome(page); cur.park()
                rec.snap(page, "J_jd", "manager_requests", page.locator("main h1, main h2").first, txt(page.locator("main"))[:240])

        if "oma" in steps:
            go("/oma")
            rec.snap(page, "O_oma", "list", page.locator("main table").first, "Maturity assessments list")
            oma_id = first_id(page, "/oma/", "GATTAI_OMA_ID")
            if not oma_id:
                raise SystemExit("oma: no assessment found; run `python -m capture.flows.oma` first.")
            go(f"/oma/{oma_id}/report")
            nx = page.get_by_text("Publish the results").first.locator("xpath=..")
            if nx.count():
                rec.snap(page, "O_oma", "report_next_hr_strategy", nx, txt(nx))
            ov = page.get_by_text(re.compile("^Overall maturity$", re.I)).first
            scroll_to(page, ov, 0.35)
            rec.snap(page, "O_oma", "overall_maturity", ov.locator("xpath=ancestor::*[contains(.,'Stage')][1]"), "overall maturity card")
            for lab in ("Organizational maturity", "AI maturity"):
                c = page.get_by_text(re.compile(f"^{lab}$", re.I)).first.locator("xpath=..")
                rec.snap(page, "O_oma", "score_" + lab.split()[0].lower(), c, txt(c))
            ks = page.get_by_text(re.compile("^Key strengths$")).first
            if ks.count():
                scroll_to(page, ks, 0.15); rec.snap(page, "O_oma", "key_strengths", ks.locator("xpath=.."), txt(ks.locator("xpath=.."))[:300])
            go(f"/oma/{oma_id}/report")
            rt = page.get_by_role("tab", name=re.compile("^Results$")).first
            if rt.count():
                rt.click(); page.wait_for_timeout(2000); cur.park(); settle(page)
                hd = page.locator("main h2, main h3").filter(has_text=re.compile("result|area|maturity", re.I)).first
                if hd.count():
                    scroll_to(page, hd, 0.15)
                rec.snap(page, "O_oma", "results_tab", hd if hd.count() else page.locator("main"), "Results tab")

        if "approvals" in steps:
            go("/approvals")
            tab = page.get_by_role("tab", name=re.compile("Awaiting review")).first
            rec.snap(page, "A_approvals", "awaiting", tab, "Approvals - Awaiting review")
            cards = page.locator("main").get_by_role("link", name=re.compile("Review draft")).or_(
                page.locator("main").get_by_role("button", name=re.compile("Review draft")))
            if cards.count():
                card = cards.first.locator("xpath=ancestor::*[.//*[contains(.,'Action required')]][1]")
                rec.snap(page, "A_approvals", "card_oma", card, txt(card)[:200])
                rd = cards.nth(min(1, cards.count() - 1))
                cur.glide(rd); rec.snap(page, "A_approvals", "hover_review_draft", rd, "hover only: Review draft"); cur.park()
            hist = page.get_by_role("tab", name=re.compile("Approval history"))
            if hist.count():
                hist.first.click(); page.wait_for_timeout(1500); cur.park()
                h = page.get_by_text(re.compile("Decided by")).first.locator("xpath=ancestor::*[.//*[contains(.,'Approve')]][1]")
                rec.snap(page, "A_approvals", "history", h, txt(h)[:200])

        if "feed" in steps:
            go("/")
            page.locator("header [aria-label*=otif i]").first.click(); page.wait_for_timeout(1500)
            panel = page.locator("[role=dialog]:visible, aside:visible, .cds--header-panel--expanded").filter(has_text="unread").first
            rec.snap(page, "F_feed", "bell_panel", panel, txt(panel)[:400])
            items = panel.get_by_text(re.compile("^(Assessment results confirmed|Your maturity report is ready for review|"
                                                 "Job description approved|Your job description is ready for review)$"))
            for i in range(min(items.count(), 6)):
                it = items.nth(i).locator("xpath=ancestor::*[.//*[contains(.,'Mark as read')]][1]")
                rec.snap(page, "F_feed", f"bell_item{i}", it, txt(it))
            page.keyboard.press("Escape"); page.wait_for_timeout(500)
            go("/")
            page.get_by_role("button", name=re.compile("Ask Gattai")).first.click(); page.wait_for_timeout(1500); cur.park()
            ask = page.get_by_text("What would you like to know?").first.locator("xpath=ancestor::*[.//*[contains(.,'Example questions')]][1]")
            rec.snap(page, "F_feed", "ask_gattai", ask, txt(ask)[:400])
            q = page.get_by_role("button", name=re.compile("How is the maturity score calculated")).first
            if q.count():
                cur.glide(q); rec.snap(page, "F_feed", "ask_hover_question", q, "hover only (not sent)")
            go("/audit")
            tbl = page.locator("main table").first
            rec.snap(page, "F_feed", "audit_log", tbl, "Audit log. " + txt(tbl)[:400])
            rows = page.locator("main tbody tr")
            chain = [txt(rows.nth(i).locator("td").nth(2)) for i in range(min(rows.count(), 8))]
            rec.snap(page, "F_feed", "audit_actions_column", page.locator("main tbody").first, " -> ".join(reversed(chain)))

        if "admin" in steps:
            go("/documents")
            rec.snap(page, "X_admin", "documents", page.locator("main h1, main h2").first, txt(page.locator("main"))[:240])
            go("/people")
            rec.snap(page, "X_admin", "members", page.locator("main table").first, "Members")
            go("/settings/usage")
            u = page.get_by_text(re.compile("AI usage this month")).first
            rec.snap(page, "X_admin", "plan_usage", u.locator("xpath=ancestor::*[self::section or self::div][1]") if u.count() else page.locator("main"), "Plan & usage")
            go("/settings")
            rec.snap(page, "X_admin", "settings_profile", page.locator("main form").first, "Settings")

        rec.meta("_blocked_requests", blocked)
        print("blocked (should only be non-GET attempts):", blocked, flush=True)
        browser.close()
    print("done:", rec.out)


def main(argv=None):
    run(steps_from(sys.argv[1:] if argv is None else argv, STEPS))


if __name__ == "__main__":
    main()
