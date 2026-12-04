#!/usr/bin/env python3
"""Browser (Playwright + Chrome) functional checks for the built site.

Usage:
    python3 build.py
    python3 -m http.server 8801 -d dist &      # any static server rooted at dist/
    python3 tests/e2e_browser.py [--base http://127.0.0.1:8801] [--chrome /usr/bin/google-chrome]

Prints one line per test (PASS/FAIL) with indented details, then a summary.
Exit code 1 if any test fails. Covers AC-02, AC-03, AC-04, AC-06, AC-07,
AC-08, AC-10, FR-11 (theme), NFR-01 (overflow), NFR-08 (no-JS reading).
"""

import functools
import http.server
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, unquote

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"


def arg(name, default):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


BASE = arg("--base", "http://127.0.0.1:8801").rstrip("/")
CHROME = arg("--chrome", "/usr/bin/google-chrome")
LANGS = ["kk", "ru", "en", "uz"]
PAGES = ["index", "education", "learning", "activities", "projects", "plans", "contact"]
WIDTHS = [320, 375, 768, 1366, 1920]
MAX_DETAILS = 12
C = {l: json.loads((CONTENT / f"{l}.json").read_text(encoding="utf-8")) for l in LANGS}

RESULTS = []


def report(name, problems):
    ok = not problems
    RESULTS.append((name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"  ({len(problems)} problem(s))"), flush=True)
    for p in problems[:MAX_DETAILS]:
        print(f"        - {p}")
    if len(problems) > MAX_DETAILS:
        print(f"        ... and {len(problems) - MAX_DETAILS} more")


def run(name, fn, *a):
    try:
        problems = fn(*a) or []
    except Exception as exc:
        problems = [f"exception: {type(exc).__name__}: {str(exc).splitlines()[0]}"]
    report(name, problems)


def url(path):
    return f"{BASE}/{path.lstrip('/')}"


def path_of(u):
    return urlsplit(u).path


# --------------------------------------------------------------------------
# Tests
# --------------------------------------------------------------------------

def t_lang_switch(browser):
    """AC-02: on every English page, choosing Қазақша opens the same page in kk and stores 'lang'."""
    out = []
    ctx = browser.new_context()
    page = ctx.new_page()
    kk_nav = [C["kk"]["ui"]["nav"][s] for s in PAGES]
    for slug in PAGES:
        page.goto(url(f"en/{slug}.html"))
        page.click('.lang-switcher a[data-set-lang="kk"]')
        page.wait_for_load_state()
        if path_of(page.url) != f"/kk/{slug}.html":
            out.append(f"en/{slug}.html -> {path_of(page.url)} (expected /kk/{slug}.html)")
        lang = page.evaluate("document.documentElement.lang")
        if lang != "kk":
            out.append(f"kk/{slug}.html: html lang={lang!r}")
        nav = [t.strip() for t in page.locator("#site-nav a").all_inner_texts()]
        if nav != kk_nav:
            out.append(f"kk/{slug}.html: nav {nav} is not fully Kazakh")
        stored = page.evaluate("localStorage.getItem('lang')")
        if stored != "kk":
            out.append(f"after switching on {slug}: localStorage lang={stored!r}")
    # switch to every other language from one page
    for code in ["ru", "uz", "en"]:
        page.goto(url("kk/projects.html"))
        page.click(f'.lang-switcher a[data-set-lang="{code}"]')
        page.wait_for_load_state()
        if path_of(page.url) != f"/{code}/projects.html" or page.evaluate("localStorage.getItem('lang')") != code:
            out.append(f"kk/projects -> {code}: url {path_of(page.url)}, lang "
                       f"{page.evaluate('localStorage.getItem(\"lang\")')!r}")
    ctx.close()
    return out


def t_root_redirect(browser):
    """AC-03: root goes to the saved language, else navigator language, else default kk."""
    out = []
    # saved language wins over navigator language
    ctx = browser.new_context(locale="en-US")
    page = ctx.new_page()
    page.goto(url("ru/index.html"))
    page.click('.lang-switcher a[data-set-lang="uz"]')
    page.wait_for_load_state()
    page.goto(url("/"))
    try:
        page.wait_for_url("**/uz/index.html", timeout=5000)
    except Exception:
        pass
    if path_of(page.url) != "/uz/index.html":
        out.append(f"saved 'uz' + navigator en-US: root -> {path_of(page.url)}")
    ctx.close()
    # navigator language when nothing saved
    for locale, expected in [("ru-RU", "ru"), ("en-GB", "en"), ("uz-UZ", "uz"), ("kk-KZ", "kk"), ("de-DE", "kk")]:
        ctx = browser.new_context(locale=locale)
        page = ctx.new_page()
        page.goto(url("/"))
        try:
            page.wait_for_url(f"**/{expected}/index.html", timeout=5000)
        except Exception:
            pass
        if path_of(page.url) != f"/{expected}/index.html":
            out.append(f"navigator {locale}: root -> {path_of(page.url)} (expected /{expected}/index.html)")
        ctx.close()
    return out


def t_mobile_menu(browser):
    """AC-04: at 375 px the menu button opens nav with 7 visible links; Escape closes it."""
    out = []
    ctx = browser.new_context(viewport={"width": 375, "height": 740})
    page = ctx.new_page()
    for code in LANGS:
        page.goto(url(f"{code}/education.html"))
        btn = page.locator(".menu-toggle")
        if not btn.is_visible():
            out.append(f"{code}: menu button not visible at 375 px")
            continue
        if page.locator("#site-nav").is_visible():
            out.append(f"{code}: nav already visible before opening the menu")
        btn.click()
        if btn.get_attribute("aria-expanded") != "true":
            out.append(f"{code}: aria-expanded not 'true' after click")
        links = page.locator("#site-nav a")
        visible = [links.nth(i).is_visible() for i in range(links.count())]
        if links.count() != 7 or not all(visible):
            out.append(f"{code}: {links.count()} nav links, visible={visible}")
        # R-09: fixed accessible name ui.menu; only aria-expanded changes
        label = page.locator(".menu-toggle__label").inner_text()
        if label != C[code]["ui"]["menu"]:
            out.append(f"{code}: button label after opening {label!r} != {C[code]['ui']['menu']!r}")
        # reach a page in two taps (NFR-02)
        links.nth(PAGES.index("plans")).click()
        page.wait_for_load_state()
        if path_of(page.url) != f"/{code}/plans.html":
            out.append(f"{code}: tapping Plans went to {path_of(page.url)}")
        page.locator(".menu-toggle").click()
        page.keyboard.press("Escape")
        if page.locator("#site-nav").is_visible():
            out.append(f"{code}: Escape did not close the menu")
        if page.evaluate("document.activeElement.className") != "menu-toggle":
            out.append(f"{code}: focus not returned to the menu button after Escape")
    ctx.close()
    return out


def t_overflow(browser):
    """NFR-01/AC-04: no horizontal overflow at 320/375/768/1366/1920 on every page."""
    out = []
    ctx = browser.new_context()
    page = ctx.new_page()
    paths = [f"{l}/{p}.html" for l in LANGS for p in PAGES] + ["404.html"]
    for w in WIDTHS:
        page.set_viewport_size({"width": w, "height": 900})
        for pth in paths:
            page.goto(url(pth))
            sw, cw = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
            if sw > cw:
                widest = page.evaluate("""() => { let m = null, r = 0;
                    for (const el of document.querySelectorAll('body *')) {
                      const b = el.getBoundingClientRect().right;
                      if (b > r) { r = b; m = el; } }
                    return m ? m.tagName.toLowerCase() + '.' + m.className + ' right=' + Math.round(r) : ''; }""")
                out.append(f"{w}px {pth}: scrollWidth {sw} > clientWidth {cw} (widest: {widest})")
        # also with the mobile menu open
        if w <= 375:
            for code in LANGS:
                page.goto(url(f"{code}/contact.html"))
                page.click(".menu-toggle")
                sw, cw = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
                if sw > cw:
                    out.append(f"{w}px {code}/contact.html (menu open): scrollWidth {sw} > {cw}")
    ctx.close()
    return out


def mailto_capture(page):
    """Record navigations the page requests (mailto: never reaches the network)."""
    captured = []
    cdp = page.context.new_cdp_session(page)
    cdp.send("Page.enable")
    cdp.on("Page.frameRequestedNavigation", lambda p: captured.append(p.get("url", "")))
    return captured


def t_form_invalid(browser):
    """AC-06: localized errors, aria-invalid and focus on first invalid field."""
    out = []
    ctx = browser.new_context()
    page = ctx.new_page()
    for code in LANGS:
        f = C[code]["ui"]["form"]
        page.goto(url(f"{code}/contact.html"))
        captured = mailto_capture(page)
        # 1. everything empty
        page.click("#contact-form button[type=submit]")
        for fid in ["name", "email", "message"]:
            err = page.locator(f"#cf-{fid}-error").inner_text().strip()
            if err != f["required"]:
                out.append(f"{code} empty: #cf-{fid}-error={err!r}, expected {f['required']!r}")
            if page.get_attribute(f"#cf-{fid}", "aria-invalid") != "true":
                out.append(f"{code} empty: #cf-{fid} lacks aria-invalid=true")
        if page.get_attribute("#cf-subject", "aria-invalid") is not None:
            out.append(f"{code} empty: optional subject marked invalid")
        if page.evaluate("document.activeElement.id") != "cf-name":
            out.append(f"{code} empty: focus on {page.evaluate('document.activeElement.id')!r}, expected cf-name")
        status = page.locator("#form-status").inner_text().strip()
        if status != f["error_summary"]:
            out.append(f"{code} empty: status {status!r} != {f['error_summary']!r}")
        # 2. invalid values: name ok, bad e-mail, short message -> focus on e-mail
        page.fill("#cf-name", "Aru")
        page.fill("#cf-email", "not-an-email")
        page.fill("#cf-message", "short")
        page.click("#contact-form button[type=submit]")
        checks = [("name", ""), ("email", f["email_invalid"]), ("message", f["message_short"])]
        for fid, want in checks:
            err = page.locator(f"#cf-{fid}-error").inner_text().strip()
            if err != want:
                out.append(f"{code} invalid: #cf-{fid}-error={err!r}, expected {want!r}")
        if page.get_attribute("#cf-name", "aria-invalid") is not None:
            out.append(f"{code} invalid: valid name still aria-invalid")
        if page.evaluate("document.activeElement.id") != "cf-email":
            out.append(f"{code} invalid: focus on {page.evaluate('document.activeElement.id')!r}, expected cf-email")
        # 3. short name
        page.fill("#cf-name", "A")
        page.fill("#cf-email", "a@b.co")
        page.fill("#cf-message", "A long enough message")
        page.click("#contact-form button[type=submit]")
        if page.locator("#cf-name-error").inner_text().strip() != f["name_short"]:
            out.append(f"{code} short name: error {page.locator('#cf-name-error').inner_text()!r}")
        # 4. too long
        page.fill("#cf-name", "Aru")
        page.fill("#cf-message", "x" * 3001)
        page.click("#contact-form button[type=submit]")
        if page.locator("#cf-message-error").inner_text().strip() != f["too_long"]:
            out.append(f"{code} too long: error {page.locator('#cf-message-error').inner_text()!r}")
        # errors must be wired to fields for screen readers
        for fid in ["name", "email", "message"]:
            if page.get_attribute(f"#cf-{fid}", "aria-describedby") != f"cf-{fid}-error":
                out.append(f"{code}: #cf-{fid} aria-describedby not linked to its error")
        if any(u.startswith("mailto:") for u in captured):
            out.append(f"{code}: mailto navigation attempted with invalid input: {captured}")
    ctx.close()
    return out


def t_form_valid(browser):
    """AC-07: valid input composes a mailto: URL with encoded subject/body; nothing is POSTed."""
    out = []
    ctx = browser.new_context()
    page = ctx.new_page()
    posts = []
    page.on("request", lambda r: posts.append(r.url) if r.method != "GET" else None)
    for code in LANGS:
        f = C[code]["ui"]["form"]
        page.goto(url(f"{code}/contact.html"))
        captured = mailto_capture(page)
        name, email, subj = "Әлия Test", "aliya@example.com", "Сұрақ & ?=#"
        msg = "Сәлем! Line one\nLine two & 100% <b>ok</b>"
        page.fill("#cf-name", name)
        page.fill("#cf-email", email)
        page.fill("#cf-subject", subj)
        page.fill("#cf-message", msg)
        page.click("#contact-form button[type=submit]")
        page.wait_for_timeout(400)
        mailtos = [u for u in captured if u.startswith("mailto:")]
        if len(mailtos) != 1:
            out.append(f"{code}: expected 1 mailto navigation, got {captured}")
            continue
        m = mailtos[0]
        parts = urlsplit(m)
        addr = unquote(m[len("mailto:"):].split("?")[0])
        if addr != "z_shakarbekov@kbtu.kz":
            out.append(f"{code}: mailto address {addr!r}")
        raw_q = parts.query
        if " " in raw_q or "\n" in raw_q or "<" in raw_q:
            out.append(f"{code}: query not percent-encoded: {raw_q[:80]!r}")
        q = parse_qs(raw_q)
        got_subj = q.get("subject", [""])[0]
        got_body = q.get("body", [""])[0]
        want_subj = f"{f['mail_subject_prefix']}: {subj}"
        if got_subj != want_subj:
            out.append(f"{code}: subject {got_subj!r} != {want_subj!r}")
        if msg not in got_body or name not in got_body or email not in got_body:
            out.append(f"{code}: body missing message/name/e-mail: {got_body!r}")
        status = page.locator("#form-status").inner_text().strip()
        if status != f["success"]:
            out.append(f"{code}: success status {status!r}")
        invalid = page.locator("[aria-invalid=true]").count()
        if invalid:
            out.append(f"{code}: {invalid} field(s) still aria-invalid after valid submit")
        # subject empty -> falls back to the name
        page.fill("#cf-subject", "")
        captured.clear()
        page.click("#contact-form button[type=submit]")
        page.wait_for_timeout(300)
        q2 = parse_qs(urlsplit(next((u for u in captured if u.startswith("mailto:")), "mailto:?")).query)
        if q2.get("subject", [""])[0] != f"{f['mail_subject_prefix']}: {name}":
            out.append(f"{code}: empty subject fallback -> {q2.get('subject')}")
    if posts:
        out.append(f"non-GET requests sent (something stored server-side?): {posts}")
    ctx.close()
    return out


def t_skip_link(browser):
    """AC-08: first Tab focuses the skip link (and it moves focus to <main>)."""
    out = []
    ctx = browser.new_context()
    page = ctx.new_page()
    paths = [f"{l}/{p}.html" for l in LANGS for p in PAGES] + ["404.html"]
    for pth in paths:
        page.goto(url(pth))
        page.keyboard.press("Tab")
        info = page.evaluate("""() => { const a = document.activeElement;
            const r = a.getBoundingClientRect();
            return {cls: a.className, href: a.getAttribute('href'), top: r.top, h: r.height,
                    outline: getComputedStyle(a).outlineStyle + ' ' + getComputedStyle(a).outlineWidth}; }""")
        if info["cls"] != "skip-link":
            out.append(f"{pth}: first Tab focused {info['cls']!r}")
            continue
        if info["top"] < 0 or info["h"] == 0:
            out.append(f"{pth}: focused skip link is off-screen (top={info['top']})")
        page.keyboard.press("Enter")
        if page.evaluate("document.activeElement.id") != "main":
            out.append(f"{pth}: activating skip link moved focus to {page.evaluate('document.activeElement.id')!r}")
    ctx.close()
    return out


def t_focus_visible(browser):
    """AC-08 (part): every Tab stop on a page shows a visible focus indicator."""
    out = []
    ctx = browser.new_context()
    page = ctx.new_page()
    for pth in ["en/contact.html", "kk/projects.html"]:
        page.goto(url(pth))
        seen = 0
        for _ in range(60):
            page.keyboard.press("Tab")
            info = page.evaluate("""() => { const a = document.activeElement, s = getComputedStyle(a);
                return {tag: a.tagName, id: a.id, cls: a.className, text: (a.textContent||'').trim().slice(0,30),
                        outline: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0,
                        shadow: s.boxShadow !== 'none'}; }""")
            if info["tag"] == "BODY":
                break
            seen += 1
            if not (info["outline"] or info["shadow"]):
                out.append(f"{pth}: no visible focus on <{info['tag'].lower()} id={info['id']!r} "
                           f"class={info['cls']!r}> {info['text']!r}")
        if seen < 10:
            out.append(f"{pth}: only {seen} Tab stops reached")
    ctx.close()
    return out


def t_theme(browser):
    """FR-11: theme toggle switches data-theme, persists across reload and pages, default follows OS."""
    out = []
    for scheme in ["light", "dark"]:
        ctx = browser.new_context(color_scheme=scheme)
        page = ctx.new_page()
        page.goto(url("en/index.html"))
        if page.evaluate("document.documentElement.getAttribute('data-theme')") is not None:
            out.append(f"{scheme} OS: data-theme set before any choice")
        bg_default = page.evaluate("getComputedStyle(document.body).backgroundColor")
        # R-05: action button, no aria-pressed; visible text (not aria-hidden) names the action
        if page.get_attribute(".theme-toggle", "aria-pressed") is not None:
            out.append(f"{scheme} OS: theme button still has aria-pressed")
        if page.get_attribute(".theme-toggle__text", "aria-hidden") is not None:
            out.append(f"{scheme} OS: theme button text is aria-hidden")
        start = page.locator(".theme-toggle__text").inner_text()
        want_start = C["en"]["ui"]["theme_dark" if scheme == "light" else "theme_light"]
        if start != want_start:
            out.append(f"{scheme} OS: toggle text {start!r} at start, expected action label {want_start!r}")
        page.click(".theme-toggle")
        other = "dark" if scheme == "light" else "light"
        dt = page.evaluate("document.documentElement.getAttribute('data-theme')")
        if dt != other:
            out.append(f"{scheme} OS: after click data-theme={dt!r}, expected {other!r}")
        if page.evaluate("localStorage.getItem('theme')") != other:
            out.append(f"{scheme} OS: localStorage theme not saved")
        bg_after = page.evaluate("getComputedStyle(document.body).backgroundColor")
        if bg_after == bg_default:
            out.append(f"{scheme} OS: background colour did not change ({bg_after})")
        page.reload()
        if page.evaluate("document.documentElement.getAttribute('data-theme')") != other:
            out.append(f"{scheme} OS: theme not persisted after reload")
        page.goto(url("ru/plans.html"))
        if page.evaluate("document.documentElement.getAttribute('data-theme')") != other:
            out.append(f"{scheme} OS: theme not persisted on another page")
        label = page.locator(".theme-toggle__text").inner_text()
        want = C["ru"]["ui"]["theme_light" if other == "dark" else "theme_dark"]
        if label != want:
            out.append(f"{scheme} OS: toggle text {label!r}, expected next-theme label {want!r}")
        page.click(".theme-toggle")
        if page.evaluate("document.documentElement.getAttribute('data-theme')") != scheme:
            out.append(f"{scheme} OS: second click did not switch back")
        ctx.close()
    return out


def t_404(browser):
    """AC-10: 404 page renders Home links for all languages, also when served at a nested unknown URL."""
    out = []
    ctx = browser.new_context()
    page = ctx.new_page()
    body_404 = (ROOT / "dist" / "404.html").read_text(encoding="utf-8")
    # emulate Apache ErrorDocument: unknown URL answered with 404.html content and status 404
    page.route("**/no/such/page.html", lambda r: r.fulfill(status=404, body=body_404,
                                                            content_type="text/html; charset=utf-8"))
    errors = []
    # The document itself is answered with status 404, which Chrome logs as "Failed to load resource"
    # for the page URL; that is expected. Any other console error (CSS/JS/SVG missing) is a defect.
    page.on("console", lambda m: errors.append(f"{m.text} [{m.location.get('url')}]")
            if m.type == "error" and m.location.get("url") != page.url else None)
    for pth in ["404.html", "no/such/page.html"]:
        resp = page.goto(url(pth))
        links = page.locator(".nf-block a")
        hrefs = [links.nth(i).get_attribute("href") for i in range(links.count())]
        for code in LANGS:
            if f"/{code}/index.html" not in hrefs:
                out.append(f"{pth}: no link to /{code}/index.html (got {hrefs})")
        for code in LANGS:
            block = page.locator(f'.nf-block[lang="{code}"]')
            if block.count() != 1 or not block.is_visible():
                out.append(f"{pth}: block for {code} not visible")
            elif C[code]["ui"]["not_found"]["title"] not in block.inner_text():
                out.append(f"{pth}: {code} block not localized")
        css_ok = page.evaluate("getComputedStyle(document.querySelector('.skip-link')).position") == "absolute"
        if not css_ok:
            out.append(f"{pth}: stylesheet not applied (root-absolute asset paths broken?)")
        if pth.startswith("no/") and resp.status != 404:
            out.append(f"{pth}: status {resp.status}")
    page.goto(url("no/such/page.html"))
    page.click('.nf-block a[data-set-lang="ru"]')
    page.wait_for_load_state()
    if path_of(page.url) != "/ru/index.html" or page.evaluate("localStorage.getItem('lang')") != "ru":
        out.append(f"404 -> ru link: url {path_of(page.url)}, lang {page.evaluate('localStorage.getItem(\"lang\")')!r}")
    if errors:
        out.append(f"console errors on 404: {errors}")
    ctx.close()
    return out


def t_console(browser):
    """No console errors, page errors or failed requests on any page (desktop and mobile)."""
    out = []
    for vp in [{"width": 1366, "height": 900}, {"width": 375, "height": 740}]:
        ctx = browser.new_context(viewport=vp)
        page = ctx.new_page()
        current = {"p": ""}
        page.on("console", lambda m: out.append(f"{vp['width']}px {current['p']}: console.{m.type}: {m.text}")
                if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: out.append(f"{vp['width']}px {current['p']}: pageerror: {e}"))
        page.on("requestfailed", lambda r: out.append(f"{vp['width']}px {current['p']}: request failed {r.url}"))
        page.on("response", lambda r: out.append(f"{vp['width']}px {current['p']}: HTTP {r.status} {r.url}")
                if r.status >= 400 else None)
        page.on("request", lambda r: out.append(f"{vp['width']}px {current['p']}: external request {r.url}")
                if not r.url.startswith(BASE) and not r.url.startswith("data:") else None)
        for pth in [f"{l}/{p}.html" for l in LANGS for p in PAGES] + ["404.html", ""]:
            current["p"] = pth or "/"
            page.goto(url(pth))
            page.wait_for_load_state("load")
        ctx.close()
    return out


def t_no_js(browser):
    """NFR-08: with JavaScript disabled pages are readable, nav and language links visible."""
    out = []
    ctx = browser.new_context(java_script_enabled=False, viewport={"width": 375, "height": 740})
    page = ctx.new_page()
    for code in LANGS:
        for slug in PAGES:
            page.goto(url(f"{code}/{slug}.html"))
            vis = page.locator("#site-nav a:visible").count()
            if vis != 7:
                out.append(f"{code}/{slug}.html: {vis} visible nav links without JS")
            if page.locator(".lang-switcher a:visible").count() != 3:
                out.append(f"{code}/{slug}.html: language links not visible without JS")
            if page.locator(".menu-toggle").is_visible() or page.locator(".theme-toggle").is_visible():
                out.append(f"{code}/{slug}.html: JS-only button visible without JS")
            if not page.locator("h1").is_visible():
                out.append(f"{code}/{slug}.html: h1 not visible")
    # language switching without JS
    page.goto(url("en/learning.html"))
    page.click('.lang-switcher a[hreflang="kk"]')
    page.wait_for_load_state()
    if path_of(page.url) != "/kk/learning.html":
        out.append(f"no-JS language switch went to {path_of(page.url)}")
    # root chooser without JS: language list visible exactly once
    page.goto(url("/"))
    names = [C[l]["lang"]["name"] for l in LANGS]
    visible = page.locator("main a:visible").all_inner_texts()
    if sorted(visible) != sorted(names):
        out.append(f"root without JS: visible chooser links {visible}, expected {names}")
    ctx.close()
    return out


FIRST_SCREEN = {
    "kk": ["Жахонгир Шакарбеков", "ҚБТУ", "Ақпараттық жүйелер"],
    "ru": ["Жахонгир Шакарбеков", "КБТУ", "Информационные системы"],
    "en": ["Zhakhongir Shakarbekov", "KBTU", "Information Systems"],
    "uz": ["Jahongir Shakarbekov", "KBTU", "Axborot tizimlari"],
}


def t_first_screen(browser):
    """AC-01: name, KBTU and the programme are visible in the first screen of Home (no scrolling)."""
    out = []
    for vp in [{"width": 375, "height": 667}, {"width": 320, "height": 568}, {"width": 1366, "height": 768}]:
        ctx = browser.new_context(viewport=vp)
        page = ctx.new_page()
        for code in LANGS:
            page.goto(url(f"{code}/index.html"))
            for term in FIRST_SCREEN[code]:
                bottom = page.evaluate("""(term) => {
                    const w = document.createTreeWalker(document.querySelector('main'), NodeFilter.SHOW_TEXT);
                    let n; while ((n = w.nextNode())) { const i = n.data.indexOf(term);
                      if (i >= 0) { const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + term.length);
                        return r.getBoundingClientRect().bottom; } }
                    return null; }""", term)
                if bottom is None:
                    out.append(f"{vp['width']}x{vp['height']} {code}: {term!r} not found in <main>")
                elif bottom > vp["height"]:
                    out.append(f"{vp['width']}x{vp['height']} {code}: {term!r} below the first screen "
                               f"(bottom={round(bottom)}px)")
        ctx.close()
    return out


CONTRAST_JS = """() => {
  function rgb(c) { const m = c.match(/[\\d.]+/g); return m ? m.map(Number) : [0, 0, 0, 0]; }
  function lum(c) { const a = c.slice(0, 3).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
                    return 0.2126 * a[0] + 0.7152 * a[1] + 0.0722 * a[2]; }
  function bg(el) { for (let e = el; e; e = e.parentElement) { const c = rgb(getComputedStyle(e).backgroundColor);
                      if ((c[3] === undefined ? 1 : c[3]) > 0.5) return c; }
                    return rgb(getComputedStyle(document.documentElement).backgroundColor || 'rgb(255,255,255)'); }
  const out = [];
  for (const el of document.querySelectorAll('body *')) {
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.data.trim());
    if (!own) continue;
    const s = getComputedStyle(el), r = el.getBoundingClientRect();
    if (s.visibility === 'hidden' || s.display === 'none' || r.width < 2 || r.height < 2) continue;
    const f = rgb(s.color), b = bg(el);
    const L1 = lum(f), L2 = lum(b), ratio = (Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05);
    const size = parseFloat(s.fontSize), bold = parseInt(s.fontWeight, 10) >= 700;
    const need = (size >= 24 || (bold && size >= 18.66)) ? 3 : 4.5;
    if (ratio < need) out.push(el.tagName.toLowerCase() + '.' + el.className + ' "' + el.textContent.trim().slice(0, 25) +
                               '" ' + ratio.toFixed(2) + ':1 < ' + need);
  }
  return out; }"""


def t_contrast(browser):
    """NFR-03: text contrast >= 4.5:1 (3:1 large text) in light and dark theme."""
    out = []
    for scheme in ["light", "dark"]:
        ctx = browser.new_context(color_scheme=scheme)
        page = ctx.new_page()
        for pth in ["en/index.html", "kk/projects.html", "ru/contact.html", "uz/learning.html", "404.html"]:
            page.goto(url(pth))
            if pth.endswith("contact.html"):
                page.click("#contact-form button[type=submit]")  # show error texts too
            for item in page.evaluate(CONTRAST_JS):
                out.append(f"{scheme} {pth}: {item}")
        ctx.close()
    return out


def t_no_js_form(browser):
    """NFR-08/FR-07: without JS the contact form must not submit empty required fields."""
    out = []
    ctx = browser.new_context(java_script_enabled=False)
    page = ctx.new_page()
    page.goto(url("en/contact.html"))
    captured = mailto_capture(page)
    page.click("#contact-form button[type=submit]")
    page.wait_for_timeout(400)
    sent = [u for u in captured if u.startswith("mailto:")]
    if sent:
        nv = page.locator("#contact-form[novalidate]").count() == 1
        out.append(f"empty form submitted without JS -> {sent[0]} (form has static novalidate={nv}, "
                   "so native required validation is disabled)")
    ctx.close()
    return out


def t_form_no_address(browser):
    """Regression: without site.contact_email the form shows ui.form.no_address and never opens mailto:.

    Builds a copy of the site in a temp directory (content/ is not modified) and
    serves it on a free local port.
    """
    out = []
    tmp = Path(tempfile.mkdtemp(prefix="e2e-noaddr-"))
    server = None
    try:
        shutil.copy2(ROOT / "build.py", tmp / "build.py")
        shutil.copytree(ROOT / "src", tmp / "src")
        shutil.copytree(CONTENT, tmp / "content")
        for l in LANGS:
            f = tmp / "content" / f"{l}.json"
            data = json.loads(f.read_text(encoding="utf-8"))
            (data.get("site") or {}).pop("contact_email", None)
            f.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        res = subprocess.run([sys.executable, "-I", str(tmp / "build.py")], capture_output=True, text=True, cwd=tmp)
        if res.returncode != 0:
            return [f"build without contact_email failed (exit {res.returncode}): {res.stderr.strip()[-300:]}"]
        if "contact_email" not in res.stderr:
            out.append("build without contact_email printed no warning about it")
        class QuietHandler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass

        handler = functools.partial(QuietHandler, directory=str(tmp / "dist"))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{server.server_address[1]}"

        ctx = browser.new_context()
        page = ctx.new_page()
        for code in LANGS:
            # Revised after E04 follow-up: without a recipient the form is not rendered at all
            # (a no-JS submit would otherwise GET the page with the data in the URL).
            page.goto(f"{base}/{code}/contact.html")
            if page.locator("#contact-form").count() != 0:
                out.append(f"{code}: contact form rendered although site.contact_email is missing")
            if page.locator(".contact-links a").count() < 1:
                out.append(f"{code}: contact links missing")
            if "mailto:" in page.content() and "contact-form" in page.content():
                out.append(f"{code}: mailto form action present without address")
        ctx.close()
    finally:
        if server:
            server.shutdown()
            server.server_close()
        shutil.rmtree(tmp, ignore_errors=True)
    return out


def main():
    print(f"Browser checks against {BASE} (Chrome: {CHROME})", flush=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        try:
            browser.new_page().goto(url("/en/index.html"))
        except Exception as exc:
            print(f"FAIL  server not reachable at {BASE}: {exc}")
            return 1
        tests = [
            ("E01 language switch keeps page, Kazakh nav, stores localStorage 'lang' (AC-02)", t_lang_switch),
            ("E02 root redirects to saved language, then navigator language, else kk (AC-03)", t_root_redirect),
            ("E03 375 px: menu button opens nav with 7 links, Escape closes (AC-04, NFR-02)", t_mobile_menu),
            ("E04 no horizontal overflow at 320/375/768/1366/1920 px on all pages (AC-04, NFR-01)", t_overflow),
            ("E05 contact form: localized errors, aria-invalid, focus first invalid (AC-06)", t_form_invalid),
            ("E06 contact form: valid input -> mailto: with encoded subject/body, no POST (AC-07)", t_form_valid),
            ("E07 first Tab focuses the skip link, Enter moves focus to <main> (AC-08)", t_skip_link),
            ("E08 every Tab stop has a visible focus indicator (AC-08)", t_focus_visible),
            ("E09 theme toggle switches data-theme and persists (FR-11)", t_theme),
            ("E10 404 page renders Home links for all languages (AC-10)", t_404),
            ("E11 no console errors / failed or external requests on any page (NFR-06)", t_console),
            ("E12 readable with JavaScript disabled: nav + language links visible (NFR-08)", t_no_js),
            ("E13 Home: name, KBTU and programme visible in the first screen (AC-01)", t_first_screen),
            ("E14 text contrast >= 4.5:1 (3:1 large) in light and dark theme (NFR-03)", t_contrast),
            ("E15 without JS the contact form does not send empty required fields (FR-07, NFR-08)", t_no_js_form),
            ("E16 no site.contact_email: no form rendered, contact links remain (regression)", t_form_no_address),
        ]
        for name, fn in tests:
            run(name, fn, browser)
        browser.close()
    failed = [n for n, ok in RESULTS if not ok]
    print(f"\nSummary: {len(RESULTS) - len(failed)} passed, {len(failed)} failed, {len(RESULTS)} total")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
