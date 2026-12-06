"""HTML templates for the personal website.

Every function here is pure: it takes data (already loaded from the JSON
content files) and returns a string. No human-language text lives in this
module; all visible text comes from the content dictionaries and every value
is HTML-escaped with ``esc``.
"""

from html import escape

PAGES = ["index", "education", "learning", "activities", "projects", "plans", "contact"]

# Contact form limits (numbers only, no text). Kept in sync with main.js via data-* attributes.
# The message limit is low enough that a percent-encoded Cyrillic text still
# gives a usable mailto: URL (main.js also refuses URLs over 2000 characters).
FORM_FIELDS = [
    # (field name, input type, autocomplete, required, min length, max length,
    #  label key, ui.form key of the "too short" message or None)
    ("name", "text", "name", True, 2, 100, "name_label", "name_short"),
    ("email", "email", "email", True, 0, 254, "email_label", None),
    ("subject", "text", "off", False, 0, 150, "subject_label", None),
    ("message", "textarea", "off", True, 10, 1500, "message_label", "message_short"),
]

# Only these schemes may appear in content links (R-12).
ALLOWED_SCHEMES = ("https:", "mailto:")


def esc(value):
    """HTML-escape any value (attributes and text)."""
    return escape("" if value is None else str(value), quote=True)


def is_external(href):
    return href.startswith("https://")


def link_error(link):
    """Return a problem description for a content link, or "" if it is acceptable."""
    if not isinstance(link, dict):
        return f"link is not an object: {link!r}"
    if "page" in link:
        if link["page"] not in PAGES:
            return f"unknown internal page {link['page']!r} (allowed: {', '.join(PAGES)})"
        return ""
    href = link.get("href", "")
    if not href:
        return "link has neither 'page' nor 'href'"
    if not href.lower().startswith(ALLOWED_SCHEMES):
        return f"href {href!r} must start with one of: {', '.join(ALLOWED_SCHEMES)}"
    return ""


# --------------------------------------------------------------------------
# Small building blocks
# --------------------------------------------------------------------------

def render_link(link, ui, css_class=""):
    """Render an internal ({"page": ...}) or external ({"href": ...}) link."""
    problem = link_error(link)
    if problem:  # build.py validates first; this is defence in depth
        raise ValueError(problem)
    cls = f' class="{esc(css_class)}"' if css_class else ""
    label = esc(link.get("label", ""))
    if "page" in link:
        return f'<a{cls} href="{esc(link["page"])}.html">{label}</a>'
    href = link["href"]
    if is_external(href):
        return (
            f'<a{cls} href="{esc(href)}" target="_blank" rel="noopener noreferrer">{label}'
            f'<span class="visually-hidden"> ({esc(ui["external_link_note"])})</span></a>'
        )
    # mailto: same tab, no target
    return f'<a{cls} href="{esc(href)}">{label}</a>'


def render_tags(tags):
    if not tags:
        return ""
    items = "".join(f"<li>{esc(t)}</li>" for t in tags)
    return f'<ul class="tags">{items}</ul>'


def section_open(section, index):
    sid = section.get("id") or f"section-{index + 1}"
    hid = f"{sid}-heading"
    return (
        f'<section class="section section--{esc(section.get("type", "text"))}" id="{esc(sid)}" '
        f'aria-labelledby="{esc(hid)}">\n<h2 id="{esc(hid)}">{esc(section.get("heading", ""))}</h2>\n'
    )


# --------------------------------------------------------------------------
# Section renderers
# --------------------------------------------------------------------------

def render_facts(section, ui, ctx):
    rows = "".join(
        f'<div class="fact"><dt>{esc(i.get("title"))}</dt><dd>{esc(i.get("text"))}</dd></div>'
        for i in section.get("items", [])
    )
    return f'<dl class="facts">{rows}</dl>\n'


def render_item(item, ui, *, cls, article=False):
    """One list item with title, optional meta, text, tags and link (shared by cards/timeline/projects)."""
    parts = []
    img = item.get("image")
    if img:
        # Photos are pre-processed (metadata stripped, WebP, <= 720 px); width/height prevent layout shift.
        parts.append(
            f'<img class="item__img" src="/assets/img/photos/{esc(img["file"])}" alt="{esc(img["alt"])}" '
            f'width="{int(img["width"])}" height="{int(img["height"])}" loading="lazy" decoding="async">'
        )
    parts.append(f'<h3>{esc(item.get("title"))}</h3>')
    if item.get("meta"):
        parts.append(f'<p class="meta">{esc(item["meta"])}</p>')
    if item.get("text"):
        parts.append(f'<p>{esc(item["text"])}</p>')
    parts.append(render_tags(item.get("tags")))
    if item.get("link"):
        parts.append(f'<p class="card__link">{render_link(item["link"], ui)}</p>')
    body = "".join(parts)
    if article:
        body = f"<article>{body}</article>"
    return f'<li class="{esc(cls)}">{body}</li>'


def render_items(section, ui, *, list_tag, list_cls, item_cls, article=False):
    items = "".join(render_item(i, ui, cls=item_cls, article=article) for i in section.get("items", []))
    return f'<{list_tag} class="{esc(list_cls)}">{items}</{list_tag}>\n'


def render_cards(section, ui, ctx):
    return render_items(section, ui, list_tag="ul", list_cls="cards", item_cls="card")


def render_timeline(section, ui, ctx):
    return render_items(section, ui, list_tag="ol", list_cls="timeline", item_cls="timeline__item")


def render_projects(section, ui, ctx):
    return render_items(
        section, ui, list_tag="ul", list_cls="cards cards--projects", item_cls="card card--project", article=True
    )


def render_links(section, ui, ctx):
    out = []
    for item in section.get("items", []):
        link = item.get("link")
        value = render_link(link, ui) if link else esc(item.get("text"))
        out.append(
            f'<li class="contact-link"><span class="contact-link__title">{esc(item.get("title"))}</span> '
            f'<span class="contact-link__value">{value}</span></li>'
        )
    return f'<ul class="contact-links">{"".join(out)}</ul>\n'


def render_text(section, ui, ctx):
    return f'<p class="prose">{esc(section.get("text"))}</p>\n'


def render_form(section, ui, ctx):
    f = ui["form"]
    email = ctx.get("contact_email", "")
    if not email:
        # Without a recipient the form cannot work (and without JS it would GET-submit to
        # this page), so it is not rendered at all; the contact links remain (E04 follow-up).
        return ""
    data = {
        "data-mailto": email,
        "data-msg-required": f["required"],
        "data-msg-email-invalid": f["email_invalid"],
        "data-msg-too-long": f["too_long"],
        "data-msg-summary": f["error_summary"],
        "data-msg-success": f["success"],
        "data-msg-no-address": f["no_address"],
        "data-subject-prefix": f["mail_subject_prefix"],
    }
    attrs = " ".join(f'{k}="{esc(v)}"' for k, v in data.items())
    action = f' action="mailto:{esc(email)}" method="post" enctype="text/plain"' if email else ""
    fields = []
    for name, ftype, autocomplete, required, minlen, maxlen, label_key, short_key in FORM_FIELDS:
        fid = f"cf-{name}"
        req = " required" if required else ""
        minattr = f' minlength="{minlen}"' if minlen > 0 else ""
        short = f' data-msg-short="{esc(f[short_key])}"' if short_key else ""
        common = (
            f'id="{fid}" name="{name}" autocomplete="{autocomplete}"{req} maxlength="{maxlen}"{minattr} '
            f'aria-describedby="{fid}-error" data-min="{minlen}" data-max="{maxlen}"{short}'
        )
        if ftype == "textarea":
            control = f'<textarea {common} rows="6"></textarea>'
        else:
            control = f'<input type="{ftype}" {common}>'
        fields.append(
            f'<div class="field"><label for="{fid}">{esc(f[label_key])}</label>{control}'
            f'<p class="field-error" id="{fid}-error"></p></div>'
        )
    return (
        f'<form id="contact-form" class="contact-form"{action} {attrs}>'
        f'<p class="form-hint">{esc(f["hint"])}</p>'
        f'<p class="form-status" id="form-status" role="status" aria-live="polite"></p>'
        f'{"".join(fields)}'
        f'<button type="submit" class="button">{esc(f["submit"])}</button>'
        f"</form>\n"
    )


SECTION_RENDERERS = {
    "facts": render_facts,
    "cards": render_cards,
    "timeline": render_timeline,
    "projects": render_projects,
    "links": render_links,
    "text": render_text,
    "form": render_form,
}


def render_section(section, index, ui, ctx):
    renderer = SECTION_RENDERERS.get(section.get("type"))
    if renderer is None:
        raise ValueError(f"Unknown section type: {section.get('type')!r}")
    return section_open(section, index) + renderer(section, ui, ctx) + "</section>\n"


# --------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------

def render_head(*, title, description, asset_prefix, alternates, canonical=""):
    alt = "".join(
        f'<link rel="alternate" hreflang="{esc(code)}" href="{esc(href)}">\n' for code, href in alternates
    )
    canon = f'<link rel="canonical" href="{esc(canonical)}">\n' if canonical else ""
    return (
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{esc(title)}</title>\n"
        f'<meta name="description" content="{esc(description)}">\n'
        '<meta name="color-scheme" content="light dark">\n'
        f"{canon}{alt}"
        f'<link rel="icon" href="{esc(asset_prefix)}img/monogram.svg" type="image/svg+xml">\n'
        f'<link rel="stylesheet" href="{esc(asset_prefix)}css/style.css">\n'
        f'<script src="{esc(asset_prefix)}js/main.js"></script>\n'
        "</head>\n"
    )


def render_brand(ui, href, asset_prefix):
    return (
        f'<a class="brand" href="{esc(href)}">'
        f'<img class="brand__logo" src="{esc(asset_prefix)}img/monogram.svg" alt="" width="40" height="40">'
        f'<span class="brand__name">{esc(ui["site_name"])}</span></a>'
    )


def render_nav(ui, current_page):
    items = []
    for page in PAGES:
        cur = ' aria-current="page"' if page == current_page else ""
        items.append(f'<li><a href="{page}.html"{cur}>{esc(ui["nav"][page])}</a></li>')
    return (
        f'<nav class="site-nav" id="site-nav" aria-label="{esc(ui["nav_label"])}">'
        f'<ul>{"".join(items)}</ul></nav>'
    )


def render_lang_switcher(ui, current_code, languages, page):
    """languages: list of (code, name) for every built language."""
    items = []
    for code, name in languages:
        if code == current_code:
            items.append(f'<li><span class="lang-current" lang="{esc(code)}" aria-current="true">{esc(name)}</span></li>')
        else:
            items.append(
                f'<li><a href="../{esc(code)}/{page}.html" hreflang="{esc(code)}" lang="{esc(code)}" '
                f'data-set-lang="{esc(code)}">{esc(name)}</a></li>'
            )
    return (
        f'<div class="lang-switcher" role="group" aria-label="{esc(ui["language_label"])}">'
        f'<ul>{"".join(items)}</ul></div>'
    )


def render_menu_button(ui):
    return (
        f'<button type="button" class="menu-toggle" aria-expanded="false" aria-controls="site-nav">'
        f'<span class="menu-toggle__bars" aria-hidden="true"></span>'
        f'<span class="visually-hidden menu-toggle__label">{esc(ui["menu"])}</span></button>'
    )


def render_theme_button(ui):
    """Action button: its visible text is its name and says what a click does (main.js updates it)."""
    return (
        f'<button type="button" class="theme-toggle" '
        f'data-label-light="{esc(ui["theme_light"])}" data-label-dark="{esc(ui["theme_dark"])}">'
        f'<span class="theme-toggle__icon" aria-hidden="true"></span>'
        f'<span class="theme-toggle__text">{esc(ui["theme_dark"])}</span></button>'
    )


def render_footer(ui, privacy_href):
    privacy = f'<a href="{esc(privacy_href)}">{esc(ui["footer_privacy"])}</a> · ' if privacy_href else ""
    return (
        '<footer class="site-footer"><div class="container">'
        f'<p>{esc(ui["footer_note"])}</p>'
        f'<p>{privacy}<span>{esc(ui["last_updated"])}</span> · '
        f'<a href="#top">{esc(ui["back_to_top"])}</a></p>'
        "</div></footer>\n"
    )


def render_page(content, page, languages, alternates, ctx):
    """Render one language page. ``content`` is the whole JSON dict for a language."""
    lang = content["lang"]
    ui = content["ui"]
    data = content["pages"][page]
    asset_prefix = "../assets/"
    sections = "".join(render_section(s, i, ui, ctx) for i, s in enumerate(data.get("sections", [])))
    lead = f'<p class="lead">{esc(data["lead"])}</p>' if data.get("lead") else ""
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{esc(lang["code"])}" dir="{esc(lang.get("dir", "ltr"))}" data-page="{esc(page)}">\n'
        + render_head(
            title=data["title"],
            description=data["description"],
            asset_prefix=asset_prefix,
            alternates=alternates,
            canonical=ctx.get("canonical", ""),
        )
        + '<body id="top">\n'
        f'<a class="skip-link" href="#main">{esc(ui["skip_link"])}</a>\n'
        '<header class="site-header"><div class="container header-inner">'
        + render_brand(ui, "index.html", asset_prefix)
        + '<div class="header-tools">'
        + render_lang_switcher(ui, lang["code"], languages, page)
        + render_theme_button(ui)
        + render_menu_button(ui)
        + "</div>"
        + render_nav(ui, page)
        + "</div></header>\n"
        '<main id="main" class="container" tabindex="-1">\n'
        f'<div class="page-intro"><h1>{esc(data["heading"])}</h1>{lead}</div>\n'
        f"{sections}"
        "</main>\n"
        + render_footer(ui, "contact.html#privacy")
        + "</body>\n</html>\n"
    )


def render_root(contents, default_code, alternates):
    """Root language chooser (/index.html). ``contents``: list of language dicts in display order."""
    default = next(c for c in contents if c["lang"]["code"] == default_code)
    ui = default["ui"]
    codes = ",".join(c["lang"]["code"] for c in contents)
    links = "".join(
        f'<li><a href="{esc(c["lang"]["code"])}/index.html" hreflang="{esc(c["lang"]["code"])}" '
        f'lang="{esc(c["lang"]["code"])}" data-set-lang="{esc(c["lang"]["code"])}">{esc(c["lang"]["name"])}</a></li>'
        for c in contents
    )
    labels = " / ".join(
        f'<span lang="{esc(c["lang"]["code"])}">{esc(c["ui"]["language_label"])}</span>' for c in contents
    )
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{esc(default_code)}" data-page="root" data-langs="{esc(codes)}" '
        f'data-default-lang="{esc(default_code)}">\n'
        + render_head(
            title=ui["site_name"],
            description=default["pages"]["index"]["description"],
            asset_prefix="assets/",
            alternates=alternates,
        )
        + '<body id="top">\n'
        f'<a class="skip-link" href="#main">{esc(ui["skip_link"])}</a>\n'
        '<header class="site-header"><div class="container header-inner">'
        + render_brand(ui, "./", "assets/")
        + "</div></header>\n"
        '<main id="main" class="container chooser" tabindex="-1">\n'
        f'<h1>{esc(ui["site_name"])}</h1>\n'
        f'<p class="chooser__label">{labels}</p>\n'
        f'<ul class="chooser__list">{links}</ul>\n'
        "</main>\n</body>\n</html>\n"
    )


def render_404(contents, default_code):
    """Multilingual 404 page. Uses root-absolute paths because it is served at any URL."""
    default = next(c for c in contents if c["lang"]["code"] == default_code)
    ui = default["ui"]
    nf_default = ui["not_found"]["title"]
    title = f"404 · {nf_default}"
    blocks = []
    for c in contents:
        code = c["lang"]["code"]
        nf = c["ui"]["not_found"]
        blocks.append(
            f'<section class="nf-block" lang="{esc(code)}" dir="{esc(c["lang"].get("dir", "ltr"))}" '
            f'aria-labelledby="nf-{esc(code)}">'
            f'<h2 id="nf-{esc(code)}">{esc(nf["title"])}</h2><p>{esc(nf["text"])}</p>'
            f'<p><a class="button" href="/{esc(code)}/index.html" hreflang="{esc(code)}" '
            f'data-set-lang="{esc(code)}">{esc(nf["home"])}</a></p></section>'
        )
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{esc(default_code)}" data-page="404">\n'
        + render_head(
            title=title,
            description=ui["not_found"]["text"],
            asset_prefix="/assets/",
            alternates=[],
        ).replace("</head>", '<meta name="robots" content="noindex">\n</head>')
        + '<body id="top">\n'
        f'<a class="skip-link" href="#main">{esc(ui["skip_link"])}</a>\n'
        '<header class="site-header"><div class="container header-inner">'
        + render_brand(ui, "/", "/assets/")
        + "</div></header>\n"
        '<main id="main" class="container not-found" tabindex="-1">\n'
        f'<h1 class="not-found__code">404 · <span lang="{esc(default_code)}">{esc(nf_default)}</span></h1>\n'
        f'<div class="nf-grid">{"".join(blocks)}</div>\n'
        "</main>\n</body>\n</html>\n"
    )
