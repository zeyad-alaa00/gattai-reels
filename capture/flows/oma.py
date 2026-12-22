"""Organisational Maturity Assessment journey -> screens/oma_states (3840x2160 PNG + manifest.json).

Usage (repo root):  python -m capture.flows.oma                       # list new answer results report
                    python -m capture.flows.oma seed list new answer results report
Steps:
  seed     an earlier "Q3 2026 baseline" assessment, answered one level lower, so the list is not empty
  rename   reuse an untouched DRAFT assessment and give it the main name through the product's own PATCH
           endpoint (only needed when the Free plan's 2-assessment cap is already used up)
  list     the list page, its table, hover "New assessment", the new page
  new      the form typed in: name, type select (incl. one SYNTHETIC frame of the open select), description,
           hover Continue. If no main assessment exists yet the form is submitted and becomes the main one.
  answer   wizard: "Suggest levels with AI", accept, manual level picks, review table, submit
  results  score tiles, strengths / improvements, maturity profile table rows, generate-report panel
  report   executive report, roadmap priorities, strategic recommendation, fact check, Confirm dialog
           (tick its checkbox first), confirmed state, hover "Download PDF"

The Free plan allows 2 assessments per organisation. Data is fictional (Northwind Group).
"""
from __future__ import annotations

import json
import re
import sys
import time

from capture.common import (Cursor, Recorder, app_url, bbox, goto, hide_chrome, launch, login, scroll_to,
                            steps_from, type_words, wait_for)

SET = "oma_states"
STEPS = ["seed", "rename", "list", "new", "answer", "results", "report"]
DEFAULT = ["list", "new", "answer", "results", "report"]
DESC = ("Northwind Group is a 300-person distribution company. Leadership sets annual goals and reviews them "
        "quarterly. Budgets are set yearly. Customer feedback is collected after each project. A few analysts use "
        "AI tools, with no shared policy. Training is mostly on the job.")
MAIN_NAME = "Q4 2026 maturity assessment"
INDUSTRY, SIZE = "Distribution & logistics", "201-500"
# Varied, realistic levels per area so the maturity profile is not flat (wizard order).
LEVELS = {
    "leadership-maturity": 3, "culture-of-trust-accountability-maturity": 3, "financial-maturity": 2,
    "customer-experience-maturity": 4, "measurement-maturity": 2, "process-orientation-maturity": 3,
    "tools-technology-maturity": 3, "innovation-growth-maturity": 2, "training-maturity": 3,
    "ai-strategy-governance-maturity": 1, "ai-adoption-workforce-readiness-maturity": 2, "data-ai-readiness": 1,
}


def tile(page, area, lvl):
    return page.locator(f"label[for='{area}-{lvl}']")


def answer_rest(page, levels=LEVELS):
    for _ in range(6):
        names = page.evaluate("() => [...new Set([...document.querySelectorAll('main input[type=radio]')].map(e=>e.name))]")
        for n in names:
            if not page.locator(f"input[name='{n}']:checked").count() or n in levels:
                tile(page, n, levels.get(n, 2)).click(); page.wait_for_timeout(150)
        nx = page.get_by_role("button", name=re.compile("^Next$"))
        if not names or not nx.count():
            break
        nx.click(); page.wait_for_timeout(1200)


def submit(page):
    page.get_by_role("button", name=re.compile("^Review")).first.click(); page.wait_for_timeout(1000)
    page.get_by_role("button", name="Submit answers").click()
    page.wait_for_url(re.compile(r"/results"), timeout=30000); page.wait_for_timeout(1500)
    hide_chrome(page)


def create(rec, page, cur, name, kind="initial", desc=DESC, shot=None, submit_form=True):
    goto(page, "/oma/new")
    name_f, typ, ctx_f = page.locator("#a-name"), page.locator("#a-type"), page.locator("#a-context")
    if shot:
        rec.snap(page, shot, "empty", page.locator("main form").first if page.locator("main form").count() else page.locator("main"))
        name_f.click()
        for i in range(0, len(name), 3):
            name_f.press_sequentially(name[i:i + 3], delay=20)
        rec.snap(page, shot, "name_typed", name_f)
        cur.glide(typ); rec.snap(page, shot, "type_hover_initial", typ, "native <select>; value = A first assessment")
        typ.focus(); typ.select_option("reassessment"); page.wait_for_timeout(400)
        help_ = page.get_by_text(re.compile("reassess", re.I)).last
        rec.snap(page, shot, "type_reassessment", typ, "value = A reassessment (+ help text below)",
                 help_bbox=bbox(help_) if help_.count() else None)
        # Native dropdown popups cannot be screenshotted headless: show both real options with size=2.
        typ.evaluate("e => { e.setAttribute('size','2'); e.style.height='auto'; }"); page.wait_for_timeout(300)
        rec.snap(page, shot, "type_options_open_SYNTHETIC", typ,
                 "SYNTHETIC: select forced to size=2 to show both real options. Use only if needed.")
        typ.evaluate("e => { e.removeAttribute('size'); e.style.height=''; }")
        typ.select_option(kind); page.wait_for_timeout(300)
        n_words = len(desc.split(" "))
        for i in type_words(ctx_f, desc, 6):
            if i % 12 == 0 or i + 6 >= n_words:
                rec.snap(page, shot, f"desc{i:02d}", ctx_f)
        page.locator("#a-industry").fill(INDUSTRY)
        page.locator("#a-size").select_option(SIZE)
        c = page.get_by_role("button", name="Continue")
        scroll_to(page, c, 0.6); cur.glide(c); rec.snap(page, shot, "hover_continue", c)
        if not submit_form:
            return None
        c.click()
    else:
        name_f.fill(name); typ.select_option(kind); ctx_f.fill(desc)
        page.get_by_role("button", name="Continue").click()
    page.wait_for_url(re.compile(r"/oma/[0-9a-f-]+/answer"), timeout=30000)
    page.wait_for_load_state("networkidle"); page.wait_for_timeout(1000)
    hide_chrome(page)
    return page.url.split("/oma/")[1].split("/")[0]


def run(steps: list[str]) -> None:
    from playwright.sync_api import sync_playwright

    rec = Recorder(SET)
    base = app_url()
    with sync_playwright() as p:
        browser, ctx, page = launch(p)
        cur = Cursor(page)
        login(page)

        if "rename" in steps:
            hdrs = {}
            page.on("request", lambda r: hdrs.update({k: v for k, v in r.headers.items()
                                                      if k.lower() in ("authorization", "x-gattai-org")})
                    if "/api/v1/oma/assessments" in r.url else None)
            goto(page, "/oma"); page.wait_for_timeout(800)
            lst = page.request.get(f"{base}/api/v1/oma/assessments/", headers=hdrs).json()
            rows = lst.get("results", lst) if isinstance(lst, dict) else lst
            draft = [a for a in rows if a.get("status") == "draft"]
            if draft:
                a = draft[0]
                det = page.request.get(f"{base}/api/v1/oma/assessments/{a['id']}/", headers=hdrs).json()
                r = page.request.patch(f"{base}/api/v1/oma/assessments/{a['id']}/",
                                       headers={**hdrs, "If-Match": f'W/"{det["lock_version"]}"', "Content-Type": "application/json"},
                                       data=json.dumps({"name": MAIN_NAME, "description": DESC, "industry": INDUSTRY, "company_size": SIZE}))
                print("rename:", r.status, flush=True)
                rec.meta("_main_id", a["id"])
            else:
                print("rename: no draft assessment found", flush=True)

        if "seed" in steps:
            aid0 = create(rec, page, cur, "Q3 2026 baseline assessment", "initial")
            answer_rest(page, {k: max(1, v - 1) for k, v in LEVELS.items()})
            submit(page)
            rec.meta("_baseline_id", aid0); print("seeded baseline", flush=True)

        if "list" in steps:
            rec.reset("O1_list")
            goto(page, "/oma"); cur.park()
            nb = page.get_by_role("link", name=re.compile("^New assessment", re.I))
            if not nb.count():
                nb = page.get_by_role("button", name=re.compile("^New assessment", re.I))
            nb = nb.first
            xr = [bbox(r) for r in page.locator("main tr", has_text="Explore test").all()]
            hide = dict(hide_rows=xr, hide_note="leftover exploration row; crop or mask it") if xr else {}
            rec.snap(page, "O1_list", "list", page.locator("main"), **hide)
            tbl = page.locator("main table").first
            if tbl.count():
                rec.snap(page, "O1_list", "list_table", tbl, **hide)
            cur.glide(nb); rec.snap(page, "O1_list", "hover_new", nb, **hide)
            nb.click(); page.wait_for_load_state("networkidle"); page.wait_for_timeout(1000); hide_chrome(page)
            rec.snap(page, "O1_list", "new_page", page.get_by_role("heading", name=re.compile("New maturity assessment")).first)

        if "new" in steps:
            rec.reset("O2_new")
            have_main = bool(rec.man.get("_main_id"))
            aid = create(rec, page, cur, MAIN_NAME, "initial", shot="O2_new", submit_form=not have_main)
            if aid:
                rec.meta("_main_id", aid)
            goto(page, f"/oma/{rec.man['_main_id']}/answer")
            rec.snap(page, "O2_new", "wizard_landing", page.get_by_role("heading", name=MAIN_NAME).first,
                     "after Continue: the wizard of the main assessment")

        if "answer" in steps:
            rec.reset("O3_answer", "O4_results")
            aid = rec.man["_main_id"]
            goto(page, f"/oma/{aid}/answer")
            bar = page.get_by_role("button", name=re.compile("Organizational maturity . part 1")).first
            rec.snap(page, "O3_answer", "wizard_top", bar.locator("xpath=..") if bar.count() else page.locator("main"))
            sug = page.get_by_role("button", name=re.compile("Suggest levels with AI"))
            cur.glide(sug); rec.snap(page, "O3_answer", "hover_suggest_ai", sug)
            sug.click()
            t0, took = time.time(), 0
            while time.time() - t0 < 60:
                if page.get_by_role("button", name="Accept").count():
                    break
                if took < 3:
                    rec.snap(page, "O3_answer", f"suggesting{took}", sug, settle_ms=60); took += 1
                page.wait_for_timeout(350)
            page.wait_for_timeout(900)
            acc = page.get_by_role("button", name="Accept")
            scroll_to(page, page.get_by_text("AI suggestion").first, 0.18)
            rec.snap(page, "O3_answer", "ai_suggestion1",
                     acc.first.locator("xpath=ancestor::*[.//*[normalize-space()='AI suggestion']][1]"))
            a = acc.first; cur.glide(a); rec.snap(page, "O3_answer", "hover_accept1", a)
            a.click(); page.wait_for_timeout(900)
            rec.snap(page, "O3_answer", "accepted1", tile(page, "leadership-maturity", 3)
                     if page.locator("input[name='leadership-maturity']:checked").count() else page.locator("main"))
            h2 = page.get_by_role("heading", name=re.compile("^Culture of Trust")).first
            scroll_to(page, h2, 0.12)
            rec.snap(page, "O3_answer", "area2", h2.locator("xpath=ancestor::*[.//label][1]"))
            for lv in (2, 3):
                t = tile(page, "culture-of-trust-accountability-maturity", lv); cur.glide(t)
                rec.snap(page, "O3_answer", f"area2_hover{lv}", t)
            t.click(); page.wait_for_timeout(600); rec.snap(page, "O3_answer", "area2_selected3", t)
            h3 = page.get_by_role("heading", name=re.compile("^Financial Maturity")).first
            scroll_to(page, h3, 0.12)
            t = tile(page, "financial-maturity", 2); cur.glide(t); rec.snap(page, "O3_answer", "area3_hover2", t)
            t.click(); page.wait_for_timeout(600); rec.snap(page, "O3_answer", "area3_selected2", t)
            nx = page.get_by_role("button", name=re.compile("^Next$")); scroll_to(page, nx, 0.6)
            cur.glide(nx); rec.snap(page, "O3_answer", "hover_next", nx)
            answer_rest(page)
            page.get_by_role("button", name=re.compile("^Review")).first.click(); page.wait_for_timeout(1200)
            page.evaluate("scrollTo(0,0)"); page.wait_for_timeout(300)
            rv = page.locator("main table").first
            scroll_to(page, rv, 0.15); rec.snap(page, "O3_answer", "review_table", rv)
            sb = page.get_by_role("button", name="Submit answers"); scroll_to(page, sb, 0.6)
            cur.glide(sb); rec.snap(page, "O3_answer", "hover_submit", sb)
            sb.click()
            page.wait_for_url(re.compile(r"/results"), timeout=30000); hide_chrome(page)
            for i in range(3):  # results appear while the narrative is still being written
                page.wait_for_timeout(500 if i else 200)
                rec.snap(page, "O4_results", f"just_submitted{i}", page.locator("main"), settle_ms=60)

        if "results" in steps:
            rec.man["O4_results"] = [e for e in rec.man.get("O4_results", []) if e["name"].startswith("just_submitted")]
            rec.save()
            aid = rec.man["_main_id"]
            goto(page, f"/oma/{aid}/results")
            wait_for(page, lambda: page.get_by_text(re.compile("Open the report", re.I)).count() > 0, 180, 1000)
            goto(page, f"/oma/{aid}/results"); cur.park()
            prep = page.get_by_role("heading", name="Preparing your report").first
            if prep.count():
                scroll_to(page, prep, 0.1)
                rec.snap(page, "O4_results", "report_ready_tracker", prep.locator("xpath=ancestor::section[1]")
                         if prep.locator("xpath=ancestor::section[1]").count() else prep)
            ov = page.get_by_text("OVERALL MATURITY", exact=False).first
            row = ov.locator("xpath=ancestor::*[.//*[contains(translate(text(),'ai','AI'),'AI MATURITY') or contains(text(),'AI maturity')]][1]")
            scroll_to(page, ov, 0.2)
            rec.snap(page, "O4_results", "score_tiles", row if row.count() else ov)
            t0 = ov.locator("xpath=ancestor::*[.//*[contains(text(),'Stage')]][1]")
            rec.snap(page, "O4_results", "score_overall", t0 if t0.count() else ov)
            ks = page.get_by_role("heading", name="Key strengths").first
            ki = page.get_by_role("heading", name="Key improvement areas").first
            scroll_to(page, ks, 0.25)
            rec.snap(page, "O4_results", "strengths_improvements",
                     ks.locator("xpath=ancestor::*[.//*[normalize-space()='Key improvement areas']][1]"))
            rec.snap(page, "O4_results", "improvements", ki.locator("xpath=.."))
            mp = page.get_by_role("heading", name="Maturity profile").first
            tbl = page.locator("main table").first
            scroll_to(page, mp, 0.06)
            rec.snap(page, "O4_results", "maturity_profile", tbl, "per-area score table with heat colours")
            for nm in ("Measurement Maturity", "AI Strategy & Governance Maturity", "Customer Experience Maturity"):
                r = tbl.locator("tr", has_text=nm).first
                cur.glide(r); rec.snap(page, "O4_results", "row_" + nm.split()[0].lower(), r)
            g = page.get_by_role("heading", name="Generate the executive report").first
            if g.count():
                scroll_to(page, g, 0.4); rec.snap(page, "O4_results", "generate_report_panel", g.locator("xpath=.."))
            body = page.locator("main").inner_text()
            if "OVERALL MATURITY" in body:
                rec.meta("_scores", body.split("OVERALL MATURITY")[1][:120].replace("\n", " "))

        if "report" in steps:
            rec.reset("O5_plan")
            aid = rec.man["_main_id"]
            goto(page, f"/oma/{aid}/results")
            orep = page.get_by_role("link", name=re.compile("Open the report", re.I))
            if not orep.count():
                orep = page.get_by_role("button", name=re.compile("Open the report", re.I))
            orep = orep.first
            cur.glide(orep); rec.snap(page, "O5_plan", "hover_open_report", orep)
            orep.click(); page.wait_for_timeout(2000); hide_chrome(page)
            wait_for(page, lambda: page.get_by_text("Priority improvement roadmap").count() > 0, 120, 1000)
            page.wait_for_timeout(800); cur.park()
            er = page.get_by_role("heading", name=re.compile("^Executive report")).first
            scroll_to(page, er, 0.06)
            rec.snap(page, "O5_plan", "exec_summary", er.locator("xpath=following::*[normalize-space()='Executive summary'][1]/.."))
            ki = page.get_by_text("Key improvement areas").last
            scroll_to(page, ki, 0.12); rec.snap(page, "O5_plan", "improvement_areas", ki.locator("xpath=.."))
            rm = page.get_by_text("Priority improvement roadmap").first
            scroll_to(page, rm, 0.06); rec.snap(page, "O5_plan", "roadmap_top", rm)
            for i, item in enumerate(page.get_by_text(re.compile(r"^Priority \d \(")).all()[:4]):
                scroll_to(page, item, 0.2); rec.snap(page, "O5_plan", f"priority{i + 1}", item.locator("xpath=.."))
            sr = page.get_by_text("Strategic recommendation").first
            scroll_to(page, sr, 0.3); rec.snap(page, "O5_plan", "strategic_recommendation", sr.locator("xpath=.."))
            fc = page.get_by_role("heading", name="Fact check").first
            scroll_to(page, fc, 0.3); rec.snap(page, "O5_plan", "fact_check", fc.locator("xpath=.."))
            cf = page.get_by_role("button", name=re.compile("^Confirm$")).first
            scroll_to(page, cf, 0.6); cur.glide(cf); rec.snap(page, "O5_plan", "hover_confirm", cf)
            cf.click(); page.wait_for_timeout(1500)
            d = page.locator("[role=dialog]:visible, .cds--modal.is-visible")
            if d.count():
                mc = d.first.locator(".cds--modal-container")
                rec.snap(page, "O5_plan", "confirm_dialog", mc.first if mc.count() else d.first)
                cb = d.first.locator("label").filter(has_text=re.compile("review", re.I))
                if cb.count():
                    cb.first.click(); page.wait_for_timeout(400); rec.snap(page, "O5_plan", "confirm_checked", cb.first)
                ok = d.first.get_by_role("button", name=re.compile("^Confirm", re.I)).last
                cur.glide(ok); rec.snap(page, "O5_plan", "confirm_dialog_hover", ok)
                ok.click(); page.wait_for_timeout(3000)
            hide_chrome(page)
            page.evaluate("scrollTo(0,0)"); page.wait_for_timeout(600); cur.park()
            ws = page.get_by_text("Where this stands").first
            sec = ws.locator("xpath=ancestor::section[1]")
            rec.snap(page, "O5_plan", "confirmed_top", sec if sec.count() else ws)
            dl = page.get_by_role("button", name=re.compile("Download", re.I))
            if dl.count():
                scroll_to(page, dl.first, 0.3); cur.glide(dl.first); rec.snap(page, "O5_plan", "hover_download_pdf", dl.first)

        browser.close()
    print("done:", rec.out)


def main(argv=None):
    run(steps_from(sys.argv[1:] if argv is None else argv, STEPS, DEFAULT))


if __name__ == "__main__":
    main()
