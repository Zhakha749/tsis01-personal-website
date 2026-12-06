#!/usr/bin/env python3
"""Static checks over the built site (dist/). Standard library only.

Usage:  python3 build.py && python3 tests/check_site.py [--dist PATH]

Prints one line per test (PASS/FAIL), indented details for failures, and a
summary. Exit code 1 if any test fails.
Covers AC-01 (h1), AC-05 (external rel), AC-08 (skip link, alt), AC-09
(privacy scan), AC-10 (404 links), AC-12 (head metadata), NFR-05 (CSP-safe
markup, .htaccess headers), NFR-06 (page weight), NFR-07 (content parity,
release gate).
"""

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
CONTENT = ROOT / "content"
if "--dist" in sys.argv:
    DIST = Path(sys.argv[sys.argv.index("--dist") + 1]).resolve()

LANGS = ["kk", "ru", "en", "uz"]
DEFAULT_LANG = "kk"
PAGES = ["index", "education", "learning", "activities", "projects", "plans", "contact"]
WEIGHT_LIMIT = 150 * 1024
MAX_DETAILS = 12

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}


# --------------------------------------------------------------------------
# HTML model
# --------------------------------------------------------------------------

class Node:
    def __init__(self, tag, attrs, line, parent):
        self.tag = tag
        self.attrs = dict(attrs)
        self.attr_list = attrs
        self.line = line
        self.parent = parent
        self.children = []
        self.text = []  # direct text chunks

    def get(self, name, default=None):
        return self.attrs.get(name, default)

    def iter(self):
        yield self
        for c in self.children:
            yield from c.iter()

    def text_content(self):
        out = list(self.text)
        for c in self.children:
            out.append(c.text_content())
        return "".join(out)


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", [], 0, None)
        self.cur = self.root
        self.doctype = None
        self.texts = []  # (line, text) of visible-ish text
        self.inline_scripts = []  # (line, tag)

    def handle_decl(self, decl):
        if self.doctype is None:
            self.doctype = decl

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.getpos()[0], self.cur)
        self.cur.children.append(node)
        if tag not in VOID:
            self.cur = node

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, attrs, self.getpos()[0], self.cur)
        self.cur.children.append(node)

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.text.append(data)
        if data.strip():
            self.texts.append((self.getpos()[0], data))


class Page:
    def __init__(self, path):
        self.path = path
        self.rel = path.relative_to(DIST).as_posix()
        self.raw = path.read_text(encoding="utf-8")
        p = Parser()
        p.feed(self.raw)
        p.close()
        self.doctype = p.doctype
        self.root = p.root
        self.texts = p.texts
        self.nodes = list(self.root.iter())[1:]
        parts = self.rel.split("/")
        self.lang_folder = parts[0] if len(parts) == 2 else None
        self.slug = Path(parts[-1]).stem if len(parts) == 2 else None

    def find(self, tag):
        return [n for n in self.nodes if n.tag == tag]

    def first(self, tag):
        f = self.find(tag)
        return f[0] if f else None

    def ids(self):
        return {n.get("id") for n in self.nodes if n.get("id")}

    def line_of(self, needle):
        idx = self.raw.find(needle)
        return self.raw.count("\n", 0, idx) + 1 if idx >= 0 else 0


# --------------------------------------------------------------------------
# Test runner
# --------------------------------------------------------------------------

RESULTS = []


def test(name):
    def deco(fn):
        def run():
            try:
                problems = fn() or []
            except Exception as exc:  # a crashing test is a failure, not a crash of the suite
                problems = [f"exception: {type(exc).__name__}: {exc}"]
            ok = not problems
            RESULTS.append((name, ok))
            print(f"{'PASS' if ok else 'FAIL'}  {name}" + ("" if ok else f"  ({len(problems)} problem(s))"))
            for note in NOTES:
                print(f"        ({note})")
            NOTES.clear()
            for p in problems[:MAX_DETAILS]:
                print(f"        - {p}")
            if len(problems) > MAX_DETAILS:
                print(f"        ... and {len(problems) - MAX_DETAILS} more")
        run.__name__ = fn.__name__
        TESTS.append(run)
        return run
    return deco


TESTS = []
NOTES = []  # informational lines printed under the current test


def expected_files():
    files = [f"{l}/{p}.html" for l in LANGS for p in PAGES]
    files += ["index.html", "404.html", "assets/css/style.css", "assets/js/main.js",
              "assets/img/monogram.svg", ".htaccess"]
    return files


def load_contents():
    return {l: json.loads((CONTENT / f"{l}.json").read_text(encoding="utf-8")) for l in LANGS}


CONTENTS = {}
PAGES_ALL = []  # Page objects for every .html in dist


def html_pages():
    return PAGES_ALL


def lang_pages():
    return [p for p in PAGES_ALL if p.lang_folder]


def expected_lang(page):
    return page.lang_folder or DEFAULT_LANG


# --------------------------------------------------------------------------
# Tests
# --------------------------------------------------------------------------

@test("T01 expected files exist (28 pages + index.html + 404.html + assets + .htaccess)")
def t_files():
    return [f"missing: {f}" for f in expected_files() if not (DIST / f).is_file()]


@test("T02 every page starts with <!DOCTYPE html>")
def t_doctype():
    return [f"{p.rel}:1 starts with {p.raw[:20]!r}" for p in html_pages()
            if not p.raw.lstrip().lower().startswith("<!doctype html>")]


@test("T03 <html lang> matches folder (root/404 = default 'kk')")
def t_lang():
    out = []
    for p in html_pages():
        h = p.first("html")
        got = h.get("lang") if h else None
        if got != expected_lang(p):
            out.append(f"{p.rel}:{h.line if h else 0} lang={got!r}, expected {expected_lang(p)!r}")
    return out


@test("T04 <meta charset=\"utf-8\"> and viewport meta present in <head>")
def t_meta():
    out = []
    for p in html_pages():
        metas = p.find("meta")
        if not any((m.get("charset") or "").lower() == "utf-8" for m in metas):
            out.append(f"{p.rel}: no <meta charset=utf-8>")
        vp = [m for m in metas if m.get("name") == "viewport"]
        if not vp or "width=device-width" not in (vp[0].get("content") or ""):
            out.append(f"{p.rel}: no viewport meta with width=device-width")
    return out


@test("T05 non-empty localized <title> and meta description (AC-12)")
def t_title_desc():
    out = []
    for p in html_pages():
        t = p.first("title")
        title = (t.text_content().strip() if t else "")
        d = [m for m in p.find("meta") if m.get("name") == "description"]
        desc = (d[0].get("content") or "").strip() if d else ""
        if not title:
            out.append(f"{p.rel}: empty/missing <title>")
        if not desc:
            out.append(f"{p.rel}: empty/missing meta description")
        if p.lang_folder:
            page_data = CONTENTS[p.lang_folder]["pages"][p.slug]
            if title != page_data["title"]:
                out.append(f"{p.rel}: title {title!r} != content {p.lang_folder}.pages.{p.slug}.title")
            if desc != page_data["description"]:
                out.append(f"{p.rel}: description differs from content JSON")
            if p.lang_folder != "en":
                en = CONTENTS["en"]["pages"][p.slug]
                if title == en["title"] or desc == en["description"]:
                    out.append(f"{p.rel}: title/description identical to English (not localized)")
    return out


@test("T06 exactly one <h1> per page (AC-01, NFR-03)")
def t_h1():
    out = []
    for p in html_pages():
        h1 = p.find("h1")
        if len(h1) != 1:
            out.append(f"{p.rel}: {len(h1)} <h1> elements")
        elif not h1[0].text_content().strip():
            out.append(f"{p.rel}:{h1[0].line} empty <h1>")
    return out


def is_focusable(n):
    if n.get("disabled") is not None and n.tag in ("button", "input", "select", "textarea"):
        return False
    ti = n.get("tabindex")
    if ti is not None:
        try:
            return int(ti) >= 0
        except ValueError:
            pass
    if n.tag == "a" and n.get("href") is not None:
        return True
    if n.tag == "input" and (n.get("type") or "").lower() == "hidden":
        return False
    return n.tag in ("button", "input", "select", "textarea", "summary", "iframe")


def in_noscript(n):
    while n is not None:
        if n.tag == "noscript":
            return True
        n = n.parent
    return False


@test("T07 skip link is the first focusable element and targets an existing id (AC-08)")
def t_skip():
    out = []
    for p in html_pages():
        body = p.first("body")
        focusables = [n for n in body.iter() if is_focusable(n) and not in_noscript(n)] if body else []
        if not focusables:
            out.append(f"{p.rel}: no focusable elements")
            continue
        f = focusables[0]
        if "skip-link" not in (f.get("class") or "").split():
            out.append(f"{p.rel}:{f.line} first focusable is <{f.tag} class={f.get('class')!r}>")
            continue
        href = f.get("href") or ""
        if not href.startswith("#") or href[1:] not in p.ids():
            out.append(f"{p.rel}:{f.line} skip link href {href!r} has no target")
        if not f.text_content().strip():
            out.append(f"{p.rel}:{f.line} skip link has no text")
    return out


@test("T08 hreflang alternates for kk, ru, en, uz + x-default (AC-12; 404 exempt: noindex)")
def t_hreflang():
    out = []
    need = set(LANGS) | {"x-default"}
    for p in html_pages():
        if p.rel == "404.html":
            continue
        alts = [n for n in p.find("link") if (n.get("rel") or "").lower() == "alternate" and n.get("hreflang")]
        got = {n.get("hreflang") for n in alts}
        if got != need:
            out.append(f"{p.rel}: hreflang set {sorted(got)} != {sorted(need)}")
        if p.lang_folder:
            for n in alts:
                h = n.get("hreflang")
                if h in LANGS and not (n.get("href") or "").endswith(f"/{h}/{p.slug}.html"):
                    out.append(f"{p.rel}: hreflang={h} points to {n.get('href')!r} (not same page)")
    return out


def resolve(page, ref):
    """Map an internal URL to (file path, fragment) inside dist, or None for external."""
    parts = urlsplit(ref)
    if parts.scheme or ref.startswith("//"):
        return None
    path = unquote(parts.path)
    if path == "":
        target = page.path
    elif path.startswith("/"):
        target = DIST / path.lstrip("/")
    else:
        target = (page.path.parent / path)
    if target.is_dir():
        target = target / "index.html"
    return target.resolve(), parts.fragment


@test("T09 all internal href/src targets (and #fragments) exist")
def t_links():
    out = []
    cache = {}
    for p in html_pages():
        for n in p.nodes:
            for attr in ("href", "src"):
                ref = n.get(attr)
                if ref is None:
                    continue
                if ref.strip() == "":
                    out.append(f"{p.rel}:{n.line} empty {attr} on <{n.tag}>")
                    continue
                if ref.lower().startswith(("mailto:", "tel:", "data:", "javascript:")):
                    if ref.lower().startswith("javascript:"):
                        out.append(f"{p.rel}:{n.line} javascript: URL")
                    continue
                r = resolve(p, ref)
                if r is None:
                    continue
                target, frag = r
                try:
                    target.relative_to(DIST.resolve())
                except ValueError:
                    out.append(f"{p.rel}:{n.line} {attr}={ref!r} escapes dist/")
                    continue
                if not target.is_file():
                    out.append(f"{p.rel}:{n.line} {attr}={ref!r} -> missing {target}")
                    continue
                if frag and target.suffix == ".html":
                    if target not in cache:
                        cache[target] = Page(target).ids() if target != p.path else p.ids()
                    if frag not in cache[target]:
                        out.append(f"{p.rel}:{n.line} {attr}={ref!r}: no id={frag!r} in target")
    return out


@test("T10 external links use rel=\"noopener noreferrer\" (AC-05)")
def t_external():
    out = []
    for p in html_pages():
        for n in p.find("a"):
            href = n.get("href") or ""
            if href.startswith(("http://", "https://", "//")):
                rel = set((n.get("rel") or "").lower().split())
                if not {"noopener", "noreferrer"} <= rel:
                    out.append(f"{p.rel}:{n.line} {href} rel={n.get('rel')!r}")
                if href.startswith("http://"):
                    out.append(f"{p.rel}:{n.line} insecure http:// link {href}")
    return out


@test("T11 every <img> has an alt attribute (AC-08)")
def t_alt():
    return [f"{p.rel}:{n.line} <img src={n.get('src')!r}> without alt"
            for p in html_pages() for n in p.find("img") if n.get("alt") is None]


@test("T12 CSP-safe markup: no inline <script>/<style>, style=, on*= attributes")
def t_csp():
    out = []
    for p in html_pages():
        for n in p.nodes:
            if n.tag == "script" and (not n.get("src") or n.text_content().strip()):
                out.append(f"{p.rel}:{n.line} inline <script>")
            if n.tag == "style":
                out.append(f"{p.rel}:{n.line} <style> element")
            for k, _ in n.attr_list:
                if k == "style":
                    out.append(f"{p.rel}:{n.line} style= attribute on <{n.tag}>")
                elif k.startswith("on"):
                    out.append(f"{p.rel}:{n.line} {k}= handler on <{n.tag}>")
    return out


@test("T13 no 'TODO' / 'lorem' text in built output")
def t_todo():
    out = []
    files = [p.path for p in html_pages()] + [f for f in (DIST / "assets").rglob("*") if f.is_file()]
    for f in files:
        text = f.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"TODO|lorem", text, re.IGNORECASE):
            line = text.count("\n", 0, m.start()) + 1
            out.append(f"{f.relative_to(DIST)}:{line} {text[max(0, m.start() - 20):m.end() + 30]!r}")
    return out


PHONE_PATTERNS = [
    re.compile(r"(?:\+7|\b8)[\s\-().]*7\d{2}[\s\-().]*\d{3}[\s\-.]*\d{2}[\s\-.]*\d{2}"),  # Kazakhstan mobile
    re.compile(r"\+998[\s\-().]*\d{2}[\s\-().]*\d{3}[\s\-.]*\d{2}[\s\-.]*\d{2}"),  # Uzbekistan
    re.compile(r"\+\d{1,3}[\s\-().]*\d{3}[\s\-().]*\d{3}[\s\-.]*\d{2}[\s\-.]*\d{2}"),  # generic intl
]
STUDENT_ID = re.compile(r"\b\d{2}[A-Z]\d{6}\b")
ADDRESS = re.compile(r"(address|мекенжай|адрес|manzil)", re.IGNORECASE)


def visible_and_attr_text(page):
    chunks = [t for _, t in page.texts]
    for n in page.nodes:
        for k, v in n.attr_list:
            if v and k not in ("class", "id", "rel", "type") and not k.startswith("aria-describedby"):
                chunks.append(v)
    return "\n".join(chunks)


@test("T14 privacy scan: no phone numbers, student-ID pattern or address+digits (AC-09)")
def t_privacy():
    out = []
    # Published prose = HTML text + attribute values, plus SVG files. CSS/JS are code:
    # they are scanned for phone/ID patterns only (the address heuristic would match identifiers).
    sources = [(p.rel, visible_and_attr_text(p), True) for p in html_pages()]
    for f in (DIST / "assets").rglob("*"):
        if f.is_file():
            sources.append((f.relative_to(DIST).as_posix(), f.read_text(encoding="utf-8", errors="replace"),
                            f.suffix == ".svg"))
    for name, text, prose in sources:
        for pat in PHONE_PATTERNS:
            for m in pat.finditer(text):
                hit = f"{name}: phone-like {m.group(0)!r}"
                if hit not in out:
                    out.append(hit)
        for m in STUDENT_ID.finditer(text):
            out.append(f"{name}: student-ID-like {m.group(0)!r}")
        for m in (ADDRESS.finditer(text) if prose else []):
            window = text[max(0, m.start() - 15):m.end() + 15]
            if re.search(r"\d", window):
                out.append(f"{name}: address term next to digits {window!r}")
    return out


def key_paths(obj, prefix=""):
    paths = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else k
            paths.add(p)
            paths |= key_paths(v, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            paths |= key_paths(v, f"{prefix}[{i}]")
    return paths


@test("T15 content key parity across content/*.json (kk = reference)")
def t_parity():
    out = []
    ref = key_paths(CONTENTS[LANGS[0]])
    for l in LANGS[1:]:
        diff = sorted(ref ^ key_paths(CONTENTS[l]))
        if diff:
            out.append(f"{l}.json differs from {LANGS[0]}.json in {len(diff)} key(s), e.g. {diff[:5]}")
    for l in LANGS:
        if CONTENTS[l]["lang"]["code"] != l:
            out.append(f"{l}.json lang.code = {CONTENTS[l]['lang']['code']!r}")
    return out


def find_placeholders(obj, path=""):
    if isinstance(obj, str):
        return [path] if "TODO(owner)" in obj else []
    if isinstance(obj, dict):
        return [x for k, v in obj.items() for x in find_placeholders(v, f"{path}.{k}" if path else k)]
    if isinstance(obj, list):
        return [x for i, v in enumerate(obj) for x in find_placeholders(v, f"{path}[{i}]")]
    return []


@test("T16 release gate: no TODO(owner) left in content/*.json")
def t_release_gate():
    out = []
    for l in LANGS:
        raw = (CONTENT / f"{l}.json").read_text(encoding="utf-8").splitlines()
        lines = [i + 1 for i, s in enumerate(raw) if "TODO(owner)" in s]
        paths = find_placeholders(CONTENTS[l])
        if paths:
            out.append(f"content/{l}.json: {len(paths)} TODO(owner) value(s) on lines {lines[:12]}"
                       f"{'...' if len(lines) > 12 else ''}; e.g. {paths[0]}")
    return out


def page_assets(page):
    refs = set()
    for n in page.nodes:
        if n.tag == "link" and (n.get("rel") or "").lower() in ("stylesheet", "icon"):
            refs.add(n.get("href"))
        if n.tag in ("script", "img") and n.get("src"):
            refs.add(n.get("src"))
    files = set()
    for r in refs:
        res = resolve(page, r)
        if res and res[0].is_file():
            files.add(res[0])
    return files


@test("T17 page weight < 150 KB per page incl. its CSS/JS/SVG (NFR-06)")
def t_weight():
    out = []
    heaviest = (0, "")
    for p in html_pages():
        total = p.path.stat().st_size + sum(f.stat().st_size for f in page_assets(p))
        heaviest = max(heaviest, (total, p.rel))
        if total >= WEIGHT_LIMIT:
            out.append(f"{p.rel}: {total} bytes >= {WEIGHT_LIMIT}")
    NOTES.append(f"heaviest page: {heaviest[1]} = {heaviest[0]} bytes")
    return out


@test("T18 no external requests: href/src of resources are same-origin (NFR-06)")
def t_no_external_resources():
    out = []
    for p in html_pages():
        for n in p.nodes:
            if n.tag in ("script", "img", "iframe", "source", "video", "audio") and n.get("src"):
                if urlsplit(n.get("src")).scheme or n.get("src").startswith("//"):
                    out.append(f"{p.rel}:{n.line} external <{n.tag}> {n.get('src')}")
            if n.tag == "link" and (n.get("rel") or "").lower() in ("stylesheet", "icon", "preload", "manifest"):
                if urlsplit(n.get("href") or "").scheme or (n.get("href") or "").startswith("//"):
                    out.append(f"{p.rel}:{n.line} external <link> {n.get('href')}")
    css = (DIST / "assets/css/style.css").read_text(encoding="utf-8")
    for m in re.finditer(r"url\(\s*['\"]?(https?:)?//", css):
        out.append(f"assets/css/style.css: external url() at offset {m.start()}")
    if "@import" in css:
        out.append("assets/css/style.css: @import found")
    return out


@test("T19 language pages: nav has 7 links, marks current page, nav labels localized (AC-02, FR-09)")
def t_nav():
    out = []
    for p in lang_pages():
        nav = [n for n in p.find("nav") if n.get("id") == "site-nav"]
        if not nav:
            out.append(f"{p.rel}: no #site-nav")
            continue
        links = [n for n in nav[0].iter() if n.tag == "a"]
        labels = [a.text_content().strip() for a in links]
        expected = [CONTENTS[p.lang_folder]["ui"]["nav"][s] for s in PAGES]
        if labels != expected:
            out.append(f"{p.rel}: nav labels {labels} != {expected}")
        cur = [a.get("href") for a in links if a.get("aria-current") == "page"]
        if cur != [f"{p.slug}.html"]:
            out.append(f"{p.rel}: aria-current on {cur}")
        sw = [a for a in p.find("a") if a.get("data-set-lang")]
        targets = sorted(a.get("href") for a in sw)
        want = sorted(f"../{l}/{p.slug}.html" for l in LANGS if l != p.lang_folder)
        if targets != want:
            out.append(f"{p.rel}: language switcher links {targets} != {want}")
    return out


@test("T20 404 page links to the Home page of every language (AC-10)")
def t_404():
    p = next((x for x in html_pages() if x.rel == "404.html"), None)
    if p is None:
        return ["404.html missing"]
    hrefs = {a.get("href") for a in p.find("a")}
    out = [f"404.html: no link to /{l}/index.html" for l in LANGS if f"/{l}/index.html" not in hrefs]
    if not any((m.get("name"), m.get("content")) == ("robots", "noindex") for m in p.find("meta")):
        out.append("404.html: no robots noindex")
    return out


@test("T21 .htaccess: HTTPS redirect, ErrorDocument 404, CSP/nosniff/Referrer/X-Frame headers (NFR-05, AC-11 config part)")
def t_htaccess():
    f = DIST / ".htaccess"
    if not f.is_file():
        return ["dist/.htaccess missing"]
    t = f.read_text(encoding="utf-8")
    need = {
        "HTTPS redirect": r"RewriteRule\s+\S+\s+https://",
        "ErrorDocument 404 /404.html": r"ErrorDocument\s+404\s+/404\.html",
        "Content-Security-Policy": r"Content-Security-Policy",
        "X-Content-Type-Options nosniff": r"X-Content-Type-Options\s+\"?nosniff",
        "Referrer-Policy": r"Referrer-Policy",
        "X-Frame-Options": r"X-Frame-Options",
        "no directory listing": r"Options\s+-Indexes",
    }
    return [f".htaccess: missing {k}" for k, pat in need.items() if not re.search(pat, t)]



@test("T22 dark palette: prefers-color-scheme block equals [data-theme=dark] block (review R-16 mitigation)")
def t_palette_parity():
    import re as _re
    css = (DIST / "assets" / "css" / "style.css").read_text(encoding="utf-8")
    def props(block):
        return dict(_re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", block))
    m1 = _re.search(r":root:not\(\[data-theme=\"light\"\]\)\s*\{([^}]*)\}", css)
    m2 = _re.search(r":root\[data-theme=\"dark\"\]\s*\{([^}]*)\}", css)
    if not m1 or not m2:
        return ["could not find both dark-theme blocks in style.css"]
    a, b = props(m1.group(1)), props(m2.group(1))
    return [f"{k}: {a.get(k)!r} vs {b.get(k)!r}" for k in sorted(set(a) | set(b)) if a.get(k, "").strip() != b.get(k, "").strip()]


@test("T23 photos: no EXIF/XMP/GPS metadata, <= 60 KB each, non-empty alt text (privacy, NFR-04/NFR-06)")
def t_photos():
    import re as _re
    probs = []
    photos = sorted((DIST / "assets" / "img" / "photos").glob("*"))
    for ph in photos:
        data = ph.read_bytes()
        for marker in (b"Exif", b"EXIF", b"XMP ", b"<x:xmpmeta", b"GPS"):
            if marker in data:
                probs.append(f"{ph.name}: contains metadata marker {marker!r}")
        if len(data) > 60 * 1024:
            probs.append(f"{ph.name}: {len(data)} bytes > 60 KB")
    for page in DIST.rglob("*.html"):
        for m in _re.finditer(r'<img[^>]*class="item__img"[^>]*>', page.read_text(encoding="utf-8")):
            if _re.search(r'alt=""', m.group(0)) or "alt=" not in m.group(0):
                probs.append(f"{page.relative_to(DIST)}: photo without alt text")
    if not photos:
        probs.append("no photos found in assets/img/photos")
    return probs

def main():
    if not DIST.is_dir():
        print(f"FAIL  dist/ not found at {DIST} (run python3 build.py first)")
        return 1
    CONTENTS.update(load_contents())
    PAGES_ALL.extend(Page(f) for f in sorted(DIST.rglob("*.html")))
    print(f"Static checks over {DIST} ({len(PAGES_ALL)} HTML files)")
    for t in TESTS:
        t()
    failed = [n for n, ok in RESULTS if not ok]
    print(f"\nSummary: {len(RESULTS) - len(failed)} passed, {len(failed)} failed, {len(RESULTS)} total")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
