#!/usr/bin/env python3
"""Build the static multilingual site.

Usage:  python3 build.py            -> writes dist/ (unfinished TODO(owner) items are
                                       skipped with a warning)
        SITE_URL=https://example.com python3 build.py
                                    -> same, with absolute hreflang/canonical URLs
        SITE_URL=https://example.com python3 build.py --release
                                    -> release gate: exits 1 if any TODO(owner) is
                                       left in content/*.json or SITE_URL is empty

The build always exits 1 if the content files of different languages have
different key structures, if an internal link names an unknown page, or if an
external link uses a scheme other than https: or mailto:.

Standard library only. Reads every content/<code>.json, renders
dist/<code>/<page>.html, dist/index.html (language chooser), dist/404.html,
copies src/static/{css,js,img} to dist/assets/ and src/static/.htaccess to dist/.
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import templates  # noqa: E402

CONTENT_DIR = ROOT / "content"
STATIC_DIR = ROOT / "src" / "static"
DIST_DIR = ROOT / "dist"

# Display order of languages; any other language file found is appended alphabetically.
LANGUAGE_ORDER = ["kk", "ru", "en", "uz"]
DEFAULT_LANG = "kk"
PLACEHOLDER_MARK = "TODO(owner)"
SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")


def warn(msg):
    print(f"warning: {msg}", file=sys.stderr)


def key_paths(obj, prefix=""):
    """Set of structural key paths, used to check that all languages have identical keys."""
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


def placeholder_paths(obj, prefix=""):
    """Key paths of every string value that still contains the placeholder mark."""
    if isinstance(obj, str):
        return [prefix] if PLACEHOLDER_MARK in obj else []
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out += placeholder_paths(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += placeholder_paths(v, f"{prefix}[{i}]")
    return out


def link_errors(obj, prefix=""):
    """Check every "link" object in a content tree (R-12): known pages, https:/mailto: only."""
    errors = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else k
            if k == "link":
                problem = templates.link_error(v)
                if problem:
                    errors.append(f"{p}: {problem}")
            else:
                errors += link_errors(v, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            errors += link_errors(v, f"{prefix}[{i}]")
    return errors


def contains_placeholder(obj):
    if isinstance(obj, str):
        return PLACEHOLDER_MARK in obj
    if isinstance(obj, dict):
        return any(contains_placeholder(v) for v in obj.values())
    if isinstance(obj, list):
        return any(contains_placeholder(v) for v in obj)
    return False


def strip_placeholders(content):
    """Drop items/sections the owner has not filled in yet, so no TODO text is published."""
    code = content["lang"]["code"]
    for slug, page in content["pages"].items():
        kept_sections = []
        for section in page.get("sections", []):
            if "items" in section:
                items = []
                for item in section["items"]:
                    if contains_placeholder(item):
                        warn(f"[{code}] {slug}: skipped unfinished item {item.get('title', '')!r}")
                    else:
                        items.append(item)
                section["items"] = items
                if not items:
                    warn(f"[{code}] {slug}: skipped empty section {section.get('heading', '')!r}")
                    continue
            if contains_placeholder({k: v for k, v in section.items() if k != "items"}):
                warn(f"[{code}] {slug}: skipped unfinished section {section.get('heading', '')!r}")
                continue
            kept_sections.append(section)
        page["sections"] = kept_sections
        for field in ("title", "description", "heading", "lead"):
            if contains_placeholder(page.get(field, "")):
                raise SystemExit(f"error: [{code}] {slug}.{field} still contains {PLACEHOLDER_MARK}")
    if contains_placeholder(content["ui"]) or contains_placeholder(content["lang"]):
        raise SystemExit(f"error: [{code}] ui/lang still contains {PLACEHOLDER_MARK}")
    return content


def load_contents(release=False):
    files = sorted(CONTENT_DIR.glob("*.json"))
    if not files:
        raise SystemExit("error: no content/*.json files found")
    contents = {}
    for path in files:
        with path.open(encoding="utf-8") as fh:
            data = json.load(fh)
        code = data["lang"]["code"]
        if code != path.stem:
            warn(f"{path.name}: lang.code is {code!r}, file name suggests {path.stem!r}")
        missing = [p for p in templates.PAGES if p not in data.get("pages", {})]
        if missing:
            raise SystemExit(f"error: {path.name} is missing pages: {', '.join(missing)}")
        contents[code] = data

    errors = []
    # All languages must share the same keys (compare against the first file).
    codes = list(contents)
    ref = key_paths(contents[codes[0]])
    for code in codes[1:]:
        other = key_paths(contents[code])
        if other != ref:
            only_ref = sorted(ref - other)[:5]
            only_other = sorted(other - ref)[:5]
            errors.append(
                f"{code}.json keys differ from {codes[0]}.json; "
                f"missing: {', '.join(only_ref) or '-'}; extra: {', '.join(only_other) or '-'}"
            )

    # Links: internal pages must exist, external hrefs must be https: or mailto:.
    for code in codes:
        errors += [f"{code}.json: {e}" for e in link_errors(contents[code])]

    if release:
        for code in codes:
            paths = placeholder_paths(contents[code])
            if paths:
                more = f" (+{len(paths) - 3} more)" if len(paths) > 3 else ""
                errors.append(
                    f"{code}.json: {len(paths)} {PLACEHOLDER_MARK} value(s) left, e.g. {', '.join(paths[:3])}{more}"
                )
        for code in codes:
            if not contact_email(contents[code], quiet=True):
                errors.append(f"{code}.json: site.contact_email is missing or invalid")
        if not SITE_URL:
            errors.append("SITE_URL is empty; a release build needs it for canonical/hreflang URLs")

    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        raise SystemExit(f"build failed: {len(errors)} error(s)")

    order = [c for c in LANGUAGE_ORDER if c in contents] + sorted(c for c in contents if c not in LANGUAGE_ORDER)
    return [strip_placeholders(contents[c]) for c in order]


def contact_email(content, quiet=False):
    """Contact-form recipient from the explicit site.contact_email key (R-18)."""
    email = str((content.get("site") or {}).get("contact_email", "")).strip()
    if not email or "@" not in email or any(c in email for c in " ?&<>\"\r\n"):
        if not quiet:
            warn(f"[{content['lang']['code']}] site.contact_email is missing or invalid ({email!r}); "
                 "the contact form will only show the ui.form.no_address message")
        return ""
    return email


def url(path):
    return f"{SITE_URL}{path}"


def copy_static():
    assets = DIST_DIR / "assets"
    for sub in ("css", "js", "img"):
        src = STATIC_DIR / sub
        if src.is_dir():
            shutil.copytree(src, assets / sub)
    htaccess = STATIC_DIR / ".htaccess"
    if htaccess.is_file():
        shutil.copy2(htaccess, DIST_DIR / ".htaccess")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def build(release=False):
    contents = load_contents(release)
    codes = [c["lang"]["code"] for c in contents]
    languages = [(c["lang"]["code"], c["lang"]["name"]) for c in contents]
    default_code = DEFAULT_LANG if DEFAULT_LANG in codes else codes[0]
    if default_code != DEFAULT_LANG:
        warn(f"default language {DEFAULT_LANG!r} not found; using {default_code!r} for root and 404")

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir()

    count = 0
    for content in contents:
        code = content["lang"]["code"]
        email = contact_email(content)
        for page in templates.PAGES:
            alternates = [(c, url(f"/{c}/{page}.html")) for c in codes]
            alternates.append(("x-default", url("/")))
            ctx = {
                "contact_email": email,
                "canonical": url(f"/{code}/{page}.html") if SITE_URL else "",
            }
            html = templates.render_page(content, page, languages, alternates, ctx)
            write(DIST_DIR / code / f"{page}.html", html)
            count += 1

    root_alternates = [(c, url(f"/{c}/index.html")) for c in codes] + [("x-default", url("/"))]
    write(DIST_DIR / "index.html", templates.render_root(contents, default_code, root_alternates))
    write(DIST_DIR / "404.html", templates.render_404(contents, default_code))
    copy_static()
    print(f"Built {count} pages for {', '.join(codes)} + index.html + 404.html -> {DIST_DIR}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the static site into dist/.")
    parser.add_argument(
        "--release",
        action="store_true",
        help=f"fail (exit 1) if any {PLACEHOLDER_MARK} remains in content/*.json or SITE_URL is empty",
    )
    args = parser.parse_args(argv)
    build(release=args.release)


if __name__ == "__main__":
    main()
