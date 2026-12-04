# Code review: personal website (TSIS #01), `/home/claude/tsis01/repo`

I opened every file the prompt lists, plus README.md, AGENTS.md and docs/deployment.md. I ran `python3 -I build.py` on a copy in `/tmp/review`, and its output was byte-for-byte the same as the committed `dist/`. I computed the colour contrast ratios with the WCAG 2.1 relative-luminance formula. I changed no files and ran no git commands.

The repository changed while I was reviewing it. README.md, AGENTS.md, LICENSE, `docs/deployment.md`, `docs/privacy-ethics.md` and `docs/diagrams/class-model.mmd` appeared partway through. The findings describe the state when I finished, when `tests/` existed but was empty.

## Findings

**R-01 · high · Requirements (FR-02, FR-03, FR-04 not met)**
- **Where:** content/en.json:143-146, 197-222, 265-283; the same items are unfinished in kk, ru and uz. build.py:72-79.
- **Evidence:**
  - `"title": "TODO(owner): High school name"`
  - `"title": "TODO(owner): Completed subject 1"` (subjects 2 and 3 are also placeholders)
  - `"title": "TODO(owner): Hobby 1"` and `Hobby 2`
  - `"title": "TODO(owner): Achievement"`
  - Build output: `warning: [en] learning: skipped empty section 'Completed subjects'` and `warning: [en] activities: skipped empty section 'Hobbies'`, repeated for all four languages.
- **Why it matters:**
  - The published Education page has no previous high school (FR-02).
  - The Learning page has no completed subjects, only current ones (FR-03).
  - The Activities page has no hobbies and only one achievement, which is still "in progress" (FR-04).
  - All three are "Must" requirements. The build only warns, so the gap is easy to miss before release.
- **Fix:**
  - The owner fills in the real facts in all four JSON files.
  - Add a release mode, for example `python3 build.py --strict`, that exits non-zero if anything was skipped. The release checklist should call it.

**R-02 · medium · Requirements (FR-05 / AC-05 not met)**
- **Where:** content/en.json:312, 322, 333, and the same cards in kk, ru and uz. Rendered by templates.py:110-111.
- **Evidence:**
  - `"meta": "Role: systems analysis and requirements · Team of 5 · Engineering Lab, 2026"`
  - `"meta": "Role: database, back end, security and JSON API · Team project · Web Programming, 2026"`
  - `"meta": "Role: sole author · Software Engineering TSIS #01, 2026"`
  - Only BilimBase has `Status: …`.
- **Why it matters:** AC-05 says every project card must show role, technologies **and status**. Three of the four cards have no status.
- **Fix:**
  - Add a status to each of these cards, for example `Status: in progress` or `completed`, in all four languages.
  - Better: make `status` a separate JSON key, render it in `render_projects`, and have the build fail when it is missing.

**R-03 · medium · Requirements (NFR-07, and the automated check behind AC-09 / risk R-02)**
- **Where:** `tests/` (empty); README.md:14-15, 29-30; AGENTS.md:63, 79, 82.
- **Evidence:**
  - README says: `python3 tests/check_site.py      # static checks (structure, i18n, links, a11y, privacy, CSP, weight)`.
  - `ls tests` returns nothing.
  - README:30 promises "backlog, … test evidence" and AGENTS:82 refers to `docs/test-evidence.md`. `docs/` contains only `deployment.md`, `design.md`, `privacy-ethics.md`, `requirements.md`, `diagrams/` and `wireframes/`.
- **Why it matters:**
  - NFR-07 requires "automated checks run with one command".
  - AC-09 and risk R-02 rely on an "automated privacy scan in test suite".
  - The documentation describes commands that would fail if run today.
- **Fix:** add `tests/check_site.py` (and `e2e_browser.py`), plus the backlog and test-evidence documents. Until they exist, remove those references from README and AGENTS.

**R-04 · medium · Requirements (FR-10 / AC-12 partly met) and SEO**
- **Where:** build.py:32, 136-137, 173-177; dist/en/index.html (head).
- **Evidence:**
  - `SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")`
  - The committed dist has `<link rel="alternate" hreflang="kk" href="/kk/index.html">` and no `<link rel="canonical">`, because `"canonical": url(...) if SITE_URL else ""`.
- **Why it matters:** search engines expect fully qualified URLs in hreflang annotations. With the default build, the released site has relative hreflang links and no canonical link.
- **Fix:**
  - Make a release build require `SITE_URL`: fail when it is empty and `--release` is set.
  - Or store the production URL in a config constant and document it in deployment.md.

**R-05 · medium · Accessibility (WCAG 2.5.3 Label in Name, 4.1.2 Name/Role/Value)**
- **Where:** templates.py:266-273; main.js:58-65.
- **Evidence:**
  - Markup: `<button … class="theme-toggle" aria-pressed="false" …><span class="theme-toggle__text" aria-hidden="true">{theme_dark}</span><span class="visually-hidden">{theme_toggle}</span></button>`
  - Script: `btn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false"); … text.textContent = btn.getAttribute("data-label-" + next)`
- **Why it matters:**
  - The visible label ("Dark" or "Light") is hidden from assistive technology. The accessible name, "Switch between light and dark theme", does not contain the visible word, so a speech-input user cannot say "click Dark".
  - The visible text names the *next* theme, while `aria-pressed` reports the *current* one. In light mode a sighted user sees "Dark" and a screen-reader user hears "not pressed". Neither tells you which theme is active.
- **Fix:** choose one model.
  - (a) A toggle with a fixed name: visible and accessible name "Dark theme", `aria-pressed` = dark is active, and the visible text never changes.
  - (b) An action button: remove `aria-pressed` and make the accessible name equal to the visible action, for example "Dark theme" / "Switch to dark theme". Drop `aria-hidden` from the visible text.

**R-06 · medium · Accessibility (WCAG 1.4.11 Non-text Contrast)**
- **Where:** style.css:8, 376 (also :182 and :290).
- **Evidence:** `--border: #d5dae1;` and `.field input, .field textarea { … background: var(--bg); border: 2px solid var(--border); }`. Dark theme: `--border: #344050`.
- **Computed ratios:**

| Pair | Ratio | Required |
|---|---|---|
| Light border #d5dae1 on #ffffff | 1.41:1 | 3:1 |
| Light border on #f4f6f9 (surface) | 1.30:1 | 3:1 |
| Dark border #344050 on #0f1419 | 1.76:1 | 3:1 |
| Dark border on #1a2129 (surface) | 1.54:1 | 3:1 |

- **Why it matters:** the input has the same background as the page, so its border is the only thing that shows where the field is. At about 1.4:1 the form fields fail 1.4.11.
- **Fix:**
  - Add a separate `--input-border` colour with at least 3:1 against `--bg`. For example `#767f8c` in light (about 4:1); in dark, something around `#7a8696`. Check the exact values before using them.
  - Keep `--border` for decorative card outlines.

**R-07 · medium · Accessibility (status messages, WCAG 4.1.3)**
- **Where:** style.css:367 and 384; templates.py:167 and 172; main.js:169 and 184.
- **Evidence:**
  - CSS: `.form-status:empty { display: none; }` and `.field-error:empty { display: none; }`
  - Markup: `<p class="form-status" id="form-status" role="status" aria-live="polite"></p>`, and every field has `<p class="field-error" … aria-live="polite">`.
- **Why it matters:**
  - A live region with `display:none` is not in the accessibility tree. Several screen reader and browser combinations do not announce text inserted into a region that was hidden until that moment, so the summary and success messages may never be spoken.
  - On a failed submit, up to three field-error regions and the status region update at the same moment focus moves. That produces competing or cut-off announcements.
- **Fix:**
  - Keep the regions rendered and hide them visually only, or just let them collapse with `margin:0`, instead of `display:none`.
  - Keep `role="status"` only on `#form-status`.
  - Remove `aria-live` from the per-field errors. They are already announced through `aria-describedby` when focus moves to the field.

**R-08 · low · Accessibility / NFR-08 (no-JS form)**
- **Where:** templates.py:170.
- **Evidence:** `f'<form id="contact-form" class="contact-form"{action} novalidate {attrs}>'`
- **Why it matters:** `novalidate` is in the static HTML. Without JavaScript the form posts a `mailto:` with no validation at all, not even the browser's own `required`/`type=email` checks. There is also no `maxlength`, only `data-max`.
- **Fix:**
  - Remove `novalidate` from the template and set `form.noValidate = true` in `initForm()`.
  - Also output `maxlength="{maxlen}"`, and `minlength` where it is greater than 0.

**R-09 · low · Accessibility (menu button)**
- **Where:** main.js:105; templates.py:259-262.
- **Evidence:** `if (label) label.textContent = btn.getAttribute(open ? "data-label-close" : "data-label-open")` combined with `aria-expanded`.
- **Why it matters:** the button changes both its name ("Open menu" → "Close menu") and its `aria-expanded` state. Screen readers announce the state twice, for example "Close menu, expanded". Common practice for disclosure buttons is a fixed name.
- **Fix:** use a fixed name such as "Menu" (one `ui.menu` key) and let `aria-expanded` carry the state. The `menu_close` key can then be removed.

**R-10 · low · Accessibility (404 page language and heading)**
- **Where:** templates.py:368, 382, 396.
- **Evidence:**
  - `title = " · ".join(c["ui"]["not_found"]["title"] for c in contents)` under `<html lang="kk">`, which renders as `<title>Бет табылмады · Страница не найдена · Page not found · Sahifa topilmadi</title>`.
  - `<h1 class="not-found__code">404</h1>`
- **Why it matters:**
  - The title mixes four languages inside a page marked as Kazakh. Screen readers will read the Russian, English and Uzbek parts with Kazakh pronunciation, and `<title>` cannot carry `lang` on parts of its text.
  - The only `h1` is "404", which says nothing in words.
- **Fix:**
  - Use only the default-language title, or just "404", in `<title>`.
  - Make the `h1` "404" followed by a localized phrase in a `<span lang>`, for example `404 · Бет табылмады`. The four language blocks below already carry `lang`.

**R-11 · low · Security (CSP is wider than needed; HSTS missing)**
- **Where:** src/static/.htaccess:22.
- **Evidence:** `Header always set Content-Security-Policy "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; form-action 'self' mailto:; base-uri 'self'; frame-ancestors 'none'"`
- **Why it matters:**
  - Nothing on the site uses `data:` images. I checked the CSS, the HTML and the SVG.
  - No form posts to the site's own origin, so `'self'` in `form-action` is unused.
  - There is no `Strict-Transport-Security` header, so after the first visit a network attacker can still strip HTTPS. The `X-Forwarded-Proto` condition can also be set by any client, so a request can avoid the redirect.
  - The CSP does **not** block anything the site needs. External CSS/JS is same-origin. There are no inline scripts, styles or `on*=` handlers anywhere in `dist/` (checked with grep). The no-JS `mailto:` form submit is allowed by `form-action … mailto:`. The JS path uses `location.href = "mailto:…"`, which is a navigation and is not limited by CSP.
- **Fix:**
  - Change the policy to `default-src 'none'; img-src 'self'; style-src 'self'; script-src 'self'; form-action mailto:; base-uri 'none'; frame-ancestors 'none'`. Test it first: with `default-src 'none'`, the favicon needs `img-src`, which this policy already includes.
  - Once HTTPS is confirmed to work, add `Header always set Strict-Transport-Security "max-age=31536000" env=HTTPS`. On InfinityFree, test that the header is actually sent.

**R-12 · low · Security / robustness (link schemes and internal page links are not checked)**
- **Where:** templates.py:40-49.
- **Evidence:**
  - `if "page" in link: return f'<a{cls} href="{esc(link["page"])}.html">…'`
  - `# mailto: and any other scheme: same tab, no target` followed by `return f'<a{cls} href="{esc(href)}">{label}</a>'`
- **Why it matters:**
  - Escaping prevents breaking out of the attribute, but a `javascript:` or `data:` href in the JSON would still be published. The CSP would stop it from running, but this is defence in depth only.
  - `http://` links are treated as acceptable external links, although the site is meant to be HTTPS-only.
  - A typo in `"page"` produces a broken link without any warning.
- **Fix:**
  - Allow only `https:` and `mailto:` and raise an error for anything else, or at least warn on `http:`.
  - Check `link["page"] in PAGES` at build time.

**R-13 · low · Security / usability (mailto length)**
- **Where:** templates.py:19; main.js:185-187.
- **Evidence:** `("message", "textarea", "off", True, 10, 3000, "message_label")` and `"&body=" + encodeURIComponent(body)`.
- **Why it matters:** a Cyrillic character becomes 6 characters after percent-encoding (`%D0%B0`). A 3000-character Kazakh or Russian message turns into a mailto URL of about 18,000 characters. Some mail handlers, for example on Windows, truncate or reject long mailto URLs, and the user is not told.
- **Fix:** lower the maximum to around 1500, or check `mailtoUrl.length` (for example above 2000) and show the address plus a "copy message" fallback instead.
- **Header injection is not a problem:**
  - Subject and body go through `encodeURIComponent`.
  - `input type=text` and `type=email` strip line breaks from the name, e-mail and subject, so no CR/LF can reach the headers.
  - The address is HTML-escaped at build time (templates.py:152) and URI-encoded at run time.

**R-14 · low · Maintainability (duplicated renderers)**
- **Where:** templates.py:80-118.
- **Evidence:** `render_cards`, `render_timeline` and `render_projects` each repeat `parts = [f'<h3>{esc(item.get("title"))}</h3>']`, the `meta`/`text`/`render_tags`/`link` blocks and the wrapper.
- **Why it matters:** the same item markup is maintained in three places, and they have already drifted: cards ignore `meta`, timeline ignores `link`.
- **Fix:** write one `render_item(item, ui, *, tag="li", cls, wrap_article=False)` function and have the three renderers pass only the list element and classes.

**R-15 · low · Maintainability (dead code and unused attributes)**
- **Where:**
  - templates.py:201, 299, 344, 384 (`lang_code`)
  - main.js:64
  - templates.py:358-359 and style.css:417-418
  - templates.py:156
- **Evidence:**
  - `def render_head(*, lang_code, …)`: `lang_code` is never used in the function body.
  - `btn.setAttribute("data-next", next);`: no CSS or JS reads `data-next`.
  - `<noscript><ul class="chooser__list">{links}</ul></noscript>` followed by `<ul class="chooser__list chooser__list--js">{links}</ul>`: the same list is output twice. With JS the root page redirects at once from `<head>`, so the JS-only list is almost never seen.
  - `' required aria-required="true"'`: `aria-required` adds nothing when `required` is present.
- **Fix:**
  - Remove `lang_code`, `data-next`, `aria-required` and the second chooser list.
  - Output one plain `<ul class="chooser__list">` that is always visible, and delete `.chooser__list--js` from the CSS.

**R-16 · low · Maintainability (duplicated dark palette)**
- **Where:** style.css:24-39 and 41-54.
- **Evidence:** the eleven dark-theme custom properties are written out in full twice, once in `@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {…} }` and once in `:root[data-theme="dark"] {…}`.
- **Why it matters:** a change to one block can be forgotten in the other, which risks a contrast regression.
- **Fix:** define the colours once and use `light-dark()` together with `color-scheme` switching. Or accept the duplication and add a check in `tests/` that both blocks are identical.

**R-17 · low · Maintainability (comments and naming)**
- **Where:** style.css:9-11, 29-31, 235, 262.
- **Evidence:**
  - Contrast comments: `/* 16.5:1 on --bg */`, `/* 6.9:1 on --bg, 6.3:1 on --surface */`, `/* 15.6:1 */`, `/* 9.0:1 */`, `/* 8.9:1 */`.
  - Defect comments: `(defect D-04)` and `(defect D-03)`.
- **Why it matters:**
  - The comment values are wrong. The computed values are 16.88, 7.06/6.52, 15.49, 9.26 and 8.99. All of them pass anyway.
  - "D-03" and "D-04" are already the IDs of design decisions in docs/design.md (mailto form, no authentication), so the defect comments point to the wrong thing.
- **Fix:** correct the numbers, or say they come from the test script. Rename the defect IDs to something like `DEF-03`/`DEF-04` or `BUG-…`.

**R-18 · low · Maintainability (content and behaviour coupling)**
- **Where:** build.py:122-133; main.js:125, 138, 175; build.py:116; templates.py:121-125 together with content/*.json.
- **Evidence:**
  - `contact_email` uses "the contact page's first link (expected to be a mailto: link)".
  - main.js:125 hard-codes `var fields = ["name", "email", "subject", "message"];`, which duplicates `FORM_FIELDS`.
  - main.js:138 chooses the error message by field name: `el.name === "name" ? msg("name-short") : msg("message-short")`.
  - main.js:175 does `if (!address) return;`, which does nothing visible, although design D-03 says "fallback shows the address".
  - build.py:116 only `warn(...)`s when the JSON keys differ between languages.
  - Each contact item stores the same value in `"text"` and `"link.label"`. `text` is ignored whenever `link` is present.
- **Why it matters:**
  - Moving the GitHub link above the e-mail link silently removes the form's address.
  - Adding a form field requires changes in two languages of code.
  - Different key structures across languages break NFR-09 without failing the build.
- **Fix:**
  - Add an explicit key such as `ui.form.to` or `contact_email`.
  - Have JS loop over `form.elements` that carry `data-min`/`data-max`, and add a `data-msg-short` attribute on each field.
  - When `address` is empty, show a status message.
  - Make different keys a build error, not a warning.
  - Remove the redundant `text` value.

## What is already good

- **Escaping:** every content value goes through `esc()`, which calls `html.escape(quote=True)`. User input is only ever written with `textContent`; there is no `innerHTML` anywhere.
- **Strict CSP is achievable:** `dist/` has no inline scripts, styles or event handlers, and every asset is same-origin. The CSP blocks nothing the site needs.
- **HTTPS redirect is loop-safe:** `RewriteCond %{HTTPS} !=on` AND `RewriteCond %{HTTP:X-Forwarded-Proto} !https`. Behind a TLS-terminating proxy, `X-Forwarded-Proto: https` stops the redirect, and with direct TLS `%{HTTPS}=on` stops it. deployment.md:11 already warns that the redirect makes the site unreachable until the SSL certificate is installed.
- **Other headers and settings:** `Options -Indexes`, `nosniff`, `Referrer-Policy`, `X-Frame-Options DENY` together with `frame-ancestors 'none'`, and a custom 404 that uses root-absolute asset paths.
- **Privacy:** no phone number, student ID or patronymic appears anywhere outside `ai-evidence/` (checked with grep). There are no cookies, analytics or external requests.
- **Weight:** the largest page plus CSS, JS and SVG is about 28 KB, well under the 150 KB limit.
- **Text contrast passes AA everywhere:**

| Pair | Light | Dark |
|---|---|---|
| text on bg | 16.88 | 15.49 |
| text on surface | 15.59 | 13.59 |
| muted on bg | 7.86 | 9.26 |
| muted on surface | 7.26 | 8.12 |
| accent on bg | 7.06 | 8.99 |
| accent on surface | 6.52 | 7.89 |
| button / skip link / current language (accent-contrast on accent) | 7.06 | 8.99 |
| same, hovered with brightness(1.1) | 6.13 | 10.58 |
| error on bg | 6.54 | 8.11 |
| error on surface | 6.04 | 7.11 |
| tag text on tag background | 9.68 | 10.25 |
| focus ring on bg | 5.02 | 11.09 |
| focus ring on surface | 4.64 | 9.73 |
| monogram (white on #0a58a8) | 7.06 | – |

- **Accessibility structure:** a skip link comes first; `main` has `tabindex="-1"`; there is one `h1` per page; sections are linked to their headings with `aria-labelledby`; the current page has `aria-current="page"`; the decorative logo has `alt=""`; the menu has `aria-expanded`/`aria-controls` and closes with Escape, returning focus to the button.
- **Reduced motion:** smooth scrolling and the fade-in animation are applied only under `prefers-reduced-motion: no-preference`.
- **Language links:** every language link, current-language marker and chooser label has both `lang` and `hreflang` and uses the language's own name. `<html lang>`/`dir` are set per page.
- **Works without JavaScript:** the theme and menu buttons and the menu collapsing appear only when the `js` class is present. Reading pages and switching language work without JavaScript. The language choice is saved in localStorage inside try/catch.
- **Separation and consistency:** all four JSON files have identical key structures (243 key paths each). No human-language text is hard-coded in templates.py or main.js. The build uses only the standard library and is deterministic.
