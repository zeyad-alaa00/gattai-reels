"""Job-description journey -> screens/jd_states (3840x2160 PNG + manifest.json).

Usage (repo root):  python -m capture.flows.jd                      # seed list create review draft lm versions
                    python -m capture.flows.jd create review draft   # any subset, in this order
Steps:
  seed      3 quick JDs so the list page is not empty (writes to the demo DB)
  list      the JD list, hover "New job description", the new page
  create    type the role title (one frame every 2 chars), Generate, progress, suggestions
  review    "Review each suggestion", hover + Apply the first 3
  draft     Create the draft, drafting progress, doc top / competencies / KPIs / interview / rules, then Approve
            (the approve dialog needs its "I have reviewed this content" checkbox ticked first)
  approve   re-approve an existing draft of the role (if `draft` stopped before approval)
  lm        "Ask the line manager" form filled with a fictional manager (NOT sent)
  versions  make version 2, then the version selector (Version 1 / Version 2 are buttons, not tabs)

Env: GATTAI_JD_ROLE (default "Product Manager": the recorded AI fixtures only match some roles, and
Product Manager is a proven one). Data is fictional (Northwind Group, *.test e-mails).
"""
from __future__ import annotations

import re
import sys
import time

from capture.common import (Cursor, Recorder, app_url, btn, goto, hide_chrome, launch, load_env, login,
                            scroll_to, steps_from, type_snapped, wait_text)

SET = "jd_states"
STEPS = ["seed", "list", "create", "review", "draft", "approve", "lm", "versions"]
DEFAULT = ["seed", "list", "create", "review", "draft", "lm", "versions"]
SEED_ROLES = ["Senior Backend Engineer", "Frontend Developer", "Sales Representative"]
# Fictional line manager for the "Ask the line manager" form (never a real person).
LM = [("Manager name", "Omar Nasser"), ("Department", "Product"),
      ("Manager email", "omar.nasser@northwind-demo.test"), ("Role (optional)", "Product Manager")]


def role() -> str:
    return load_env().get("GATTAI_JD_ROLE", "Product Manager")


def new_jd(rec, page, cur, title, shot=None):
    base = app_url()
    goto(page, "/jd/new", base)
    field = page.get_by_label("Role title")
    if shot:
        rec.snap(page, shot, "empty", field)
        type_snapped(rec, page, field, title, shot)
        g = btn(page, "^Generate Job Description")
        cur.glide(g); rec.snap(page, shot, "hover_generate", g)
        g.click()
    else:
        field.fill(title)
        btn(page, "^Generate Job Description").click()


def approve_dialog(rec, page, cur):
    """Approve -> dialog -> tick the checkbox (required) -> Approve."""
    d = page.locator("[role=dialog]:visible, .cds--modal.is-visible")
    if not d.count():
        return
    rec.snap(page, "I_approve", "dialog", d.first)
    cb = d.first.get_by_text(re.compile("I have reviewed this content", re.I)).first
    cb.click(); page.wait_for_timeout(500); rec.snap(page, "I_approve", "dialog_checked", cb)
    ab = d.first.get_by_role("button", name="Approve")
    cur.glide(ab); rec.snap(page, "I_approve", "dialog_hover_approve", ab)
    ab.click(); page.wait_for_timeout(3000)
    page.evaluate("scrollTo(0,0)"); page.wait_for_timeout(600)
    rec.snap(page, "I_approve", "approved_top", page.get_by_text("Where this stands").first)
    rec.meta("_jd_path", page.url.replace(app_url(), ""))


def run(steps: list[str]) -> None:
    from playwright.sync_api import sync_playwright

    rec = Recorder(SET)
    title = role()
    with sync_playwright() as p:
        browser, ctx, page = launch(p)
        cur = Cursor(page)
        login(page)

        if "seed" in steps:  # throwaway demo DB only
            for t in SEED_ROLES:
                new_jd(rec, page, cur, t)
                wait_text(page, "What Gattai will write|Create the draft")
                btn(page, "^Create the draft").click()
                wait_text(page, "Ready for your review|Approve", 90)
            print("seeded", flush=True)

        if "list" in steps:
            rec.reset("A_list")
            goto(page, "/jd")
            nb = page.get_by_role("button", name=re.compile("^New job description", re.I))
            if not nb.count():
                nb = page.get_by_role("link", name=re.compile("^New job description", re.I))
            nb = nb.first
            cur.park(); rec.snap(page, "A_list", "list", page.locator("main"))
            cur.glide(nb); rec.snap(page, "A_list", "hover_new", nb)
            nb.click(); page.wait_for_load_state("networkidle"); page.wait_for_timeout(1200); hide_chrome(page)
            rec.snap(page, "A_list", "new_page", page.get_by_text("Build a new job description").first)

        if "create" in steps:
            rec.reset("C_create")
            new_jd(rec, page, cur, title, shot="C_create")
            seen, t0 = set(), time.time()
            while time.time() - t0 < 60:
                body = page.locator("main").inner_text()[:4000]
                key = ("write" in body, "Analysing" in body)
                if key not in seen:
                    seen.add(key); rec.snap(page, "C_create", f"progress{len(seen)}", page.locator("main"), settle_ms=60)
                if "What Gattai will write" in body:
                    break
                page.wait_for_timeout(250)
            page.wait_for_timeout(800)
            w = page.get_by_text("What Gattai will write").first
            scroll_to(page, w, 0.12)
            rec.snap(page, "C_create", "suggestions", w)

        if "review" in steps:
            rec.reset("E_review")
            rb = btn(page, "^Review each suggestion")
            scroll_to(page, rb, 0.6); cur.glide(rb); rec.snap(page, "E_review", "hover_review", rb)
            rb.click(); page.wait_for_timeout(1500)
            sr = page.get_by_text("Suggested role details").first
            scroll_to(page, sr, 0.1); rec.snap(page, "E_review", "review_list", sr)
            for i in range(3):
                applies = page.get_by_role("button", name=re.compile("^Apply$", re.I))
                if not applies.count():
                    break
                a = applies.first
                cur.glide(a); rec.snap(page, "E_review", f"hover_apply{i}", a)
                a.click(); page.wait_for_timeout(700); rec.snap(page, "E_review", f"applied{i}", page.locator("main"))
            aa = btn(page, "^Apply all suggestions")
            if aa.count() and aa.is_visible():
                aa.click(); page.wait_for_timeout(1000)

        if "draft" in steps:
            rec.reset("G_draft", "I_approve")
            cd = btn(page, "^Create the draft"); scroll_to(page, cd, 0.6)
            cur.glide(cd); rec.snap(page, "G_draft", "hover_create", cd)
            cd.click()
            t0, last = time.time(), ""
            while time.time() - t0 < 90:
                prog = " ".join(page.locator("main [class*=progress], main ol, main ul").all_inner_texts())[:400]
                if prog != last:
                    last = prog
                    rec.snap(page, "G_draft", f"drafting{int(time.time() - t0):02d}", page.locator("main"), settle_ms=60)
                if page.get_by_role("button", name=re.compile("^Approve$")).count():
                    break
                page.wait_for_timeout(400)
            page.wait_for_timeout(1200)
            dj = page.get_by_text("Draft job description").first
            scroll_to(page, dj, 0.08); rec.snap(page, "G_draft", "doc_top", dj)
            comp = page.get_by_role("heading", name=re.compile("^Competencies$")).first
            if comp.count():
                scroll_to(page, comp, 0.15)
                rec.snap(page, "G_draft", "competencies", comp.locator("xpath=following-sibling::*[1]"))
            kpi = page.get_by_role("heading", name=re.compile("^Key performance indicators$")).first
            if kpi.count():
                scroll_to(page, kpi, 0.25); rec.snap(page, "G_draft", "kpis", kpi)
            for h in ["Interview questions", "Rules check"]:
                hl = page.get_by_role("heading", name=re.compile("^" + h)).first
                if hl.count():
                    scroll_to(page, hl, 0.15); rec.snap(page, "G_draft", h.split()[0].lower(), hl)
            ap = page.get_by_role("button", name=re.compile("^Approve$")).first
            scroll_to(page, ap, 0.6); cur.glide(ap); rec.snap(page, "I_approve", "hover_approve", ap)
            ap.click(); page.wait_for_timeout(2500)
            approve_dialog(rec, page, cur)

        if "approve" in steps:
            rec.reset("I_approve")
            goto(page, "/jd")
            page.get_by_text(title).first.click(); page.wait_for_timeout(2000); hide_chrome(page)
            for role_ in ("link", "button"):
                o = page.get_by_role(role_, name=re.compile("Open the draft"))
                if o.count():
                    o.first.click(); page.wait_for_timeout(2000); break
            ap = page.get_by_role("button", name=re.compile("^Approve$")).first
            scroll_to(page, ap, 0.6); cur.glide(ap); rec.snap(page, "I_approve", "hover_approve", ap)
            ap.click(); page.wait_for_timeout(1500)
            approve_dialog(rec, page, cur)

        if "lm" in steps:
            rec.reset("D_lm")
            goto(page, "/jd/new")
            card = page.get_by_text("Ask the line manager").first
            cur.glide(card); rec.snap(page, "D_lm", "hover_card", card)
            card.click(); page.wait_for_timeout(1500)
            form = page.get_by_text(re.compile(r"Managers \(1 of up to")).first
            scroll_to(page, form, 0.2); rec.snap(page, "D_lm", "form", form)
            for lab, val in LM:
                f = page.get_by_label(lab, exact=True).first
                f.click()
                for i in range(0, len(val), 4):
                    f.press_sequentially(val[i:i + 4], delay=20)
                # same names as the first capture (filled_manager twice) so compose.py image names stay valid
                rec.snap(page, "D_lm", "filled_" + lab.split()[0].lower(), f)
            sendb = page.get_by_role("button", name=re.compile("^Send", re.I)).first
            scroll_to(page, sendb, 0.6); cur.glide(sendb); rec.snap(page, "D_lm", "hover_send", sendb, "not sent")

        if "versions" in steps:
            path = rec.man.get("_jd_path") or rec.man.get("_jd_url", "").replace(app_url(), "")
            if not path:
                raise SystemExit("versions: run the `draft` step first (needs the approved JD path).")
            jd = path.split("/versions")[0].rstrip("/")
            goto(page, jd + "/draft")
            if not page.get_by_text(re.compile("version 2 is ready")).count():
                btn(page, "^Generate job description").click()
            t0 = time.time()
            while time.time() - t0 < 120 and not page.get_by_role("button", name=re.compile("^Approve$")).count():
                for nm in ("^Apply all suggestions", "^Create the draft", "^Generate job description"):
                    bb = page.get_by_role("button", name=re.compile(nm))
                    if bb.count() and bb.first.is_visible() and bb.first.is_enabled():
                        bb.first.click(); page.wait_for_timeout(1500); break
                page.wait_for_timeout(800)
            if page.get_by_role("button", name=re.compile("^Approve$")).count():
                page.get_by_role("button", name=re.compile("^Approve$")).first.click(); page.wait_for_timeout(1500)
                d = page.locator("[role=dialog]:visible, .cds--modal.is-visible").first
                d.get_by_text(re.compile("I have reviewed this content", re.I)).first.click(); page.wait_for_timeout(400)
                d.get_by_role("button", name="Approve").click(); page.wait_for_timeout(3000)
            rec.reset("H_versions")
            goto(page, jd + "/versions")
            v2 = page.get_by_role("button", name=re.compile("^Version 2$")).first
            scroll_to(page, v2, 0.35); rec.snap(page, "H_versions", "versions", v2)
            v1 = page.get_by_role("button", name=re.compile("^Version 1$")).first
            cur.glide(v1); rec.snap(page, "H_versions", "hover_v1", v1)
            v1.click(); page.wait_for_timeout(1200); rec.snap(page, "H_versions", "v1_open", v1)

        browser.close()
    print("done:", rec.out)


def main(argv=None):
    run(steps_from(sys.argv[1:] if argv is None else argv, STEPS, DEFAULT))


if __name__ == "__main__":
    main()
