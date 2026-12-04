You are refactoring a static site generator after a code review. Repository: /home/claude/tsis01/repo. Read AGENTS.md first and follow its conventions.

Relevant files: build.py, src/templates.py, src/static/js/main.js (you own these three files in this task). Do NOT edit src/static/css/style.css, src/static/.htaccess, content/*.json or docs/ — another person is changing them at the same time. Do not run git.

Content JSON changes already made (all 4 languages, keys identical):
- new top-level key `site.contact_email` — use it as the contact-form recipient instead of "the first link of the contact page";
- `ui.menu_open` / `ui.menu_close` removed, replaced by a single `ui.menu`;
- `ui.theme_toggle` removed; `ui.theme_light` / `ui.theme_dark` now hold full action labels ("Light theme" / "Dark theme");
- contact link items no longer have a `text` key (only `title` and `link`).

Apply these review findings (IDs from ai-evidence/E06_response.md and E03_response.md — read them for the evidence):
1. R-14: replace the duplicated item markup in render_cards / render_timeline / render_projects with one `render_item()` helper; all three must support title, meta, text, tags and link.
2. R-15: remove dead code: unused `lang_code` parameter of render_head, `data-next`, redundant `aria-required`, and the duplicated chooser list on the root page (keep one always-visible list; the CSS class `chooser__list--js` will be deleted by the CSS owner).
3. R-18 + R-12: `build.py` must FAIL (exit 1) when content key structures differ between languages; internal links `{"page": x}` must be validated against PAGES at build time; external hrefs must be `https:` or `mailto:` only (build error otherwise). main.js must iterate over the form's fields using data-* attributes instead of a hard-coded field list, use a per-field `data-msg-short` message (render it from ui.form), and if the recipient address is missing show the status message instead of silently returning.
4. R-05: theme button becomes an action button: no `aria-pressed`; its visible text (not aria-hidden) is the action label — ui.theme_dark when the light theme is active, ui.theme_light when dark is active; no separate visually-hidden name.
5. R-09: menu button has a fixed accessible name `ui.menu` (visually hidden text next to the icon); only aria-expanded changes.
6. R-07: keep `role="status" aria-live="polite"` only on the form status element; remove aria-live from per-field error elements (they stay linked via aria-describedby).
7. R-08 / QA defect 3: remove the static `novalidate`; set `form.noValidate = true` in JS; render `maxlength` and (when > 0) `minlength` on inputs.
8. R-13: lower the message maximum length to 1500 and, if the final mailto URL is longer than 2000 characters, do not navigate — show the status message telling the visitor to write to the address directly (reuse ui.form.success? no: add nothing new to JSON; use ui.form.too_long in the status element).
9. R-10: 404 page `<title>` = "404 · " + default-language not_found.title; `<h1>` = "404" plus the default-language title in a `<span lang="…">`.
10. QA defects 2 and 4 / R-01 / R-04: add `python3 build.py --release`: exits 1 if any TODO(owner) remains or if SITE_URL is empty; normal builds keep skipping placeholders with a warning.

Done when: `python3 build.py` succeeds, `python3 tests/check_site.py` passes everything except T16 (owner placeholders), and `python3 tests/e2e_browser.py --base http://127.0.0.1:8803` passes (serve dist on port 8803; the tests may need small updates ONLY where they assert the old menu/theme labels — explain any test change). Reply with a concise change log per finding ID, the final test output, and anything you decided not to do and why.
