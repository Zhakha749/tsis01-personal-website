# E04 debug: wrong status message when `site.contact_email` is missing

The bug is fixed. With no `site.contact_email`, the form now shows the new `ui.form.no_address` message and does not open the mail app. A new test, E16, guards this. I tried it against the old code first: E16 fails there in all four languages, and passes with the fix.

## Root cause
In the R-18 refactor I filled the empty-address branch of `main.js` (line 189) with `ui.form.success`. The JSON had no fitting key then, and the instructions said not to add one. No test ever built the site without an address. E05 only uses invalid input, so it stops before the address check. E06 runs on the real build, which always has `z_shakarbekov@kbtu.kz`, so it only covers the true success path. The new branch ran in a manual check on a temporary copy, where I saw the success text and accepted it as a known limitation instead of a bug.

## (a) Where the wrong message was used
There was one place: `src/static/js/main.js:189`, the branch where the address is missing. The other `msg("success")`, at line 206, is the real success path and is correct. The build warning in `build.py` also described the case vaguely ("will only show a status message").

## (b) Fix
- **`src/templates.py`:** `render_form` adds `data-msg-no-address` from `ui.form.no_address`.
- **`src/static/js/main.js`:** the missing-address branch now calls `setStatus(msg("no-address"))`, and its comment is corrected.
- **`build.py`:** the warning text now says "the contact form will only show the ui.form.no_address message".

## (c) Regression test
**`tests/e2e_browser.py`** has a new test, `t_form_no_address`, registered as **E16**:
- It copies `build.py`, `src/` and `content/` to a temp directory and removes `site.contact_email` from all four files there. The real `content/` is not changed.
- It builds the copy and checks that the build exits 0 and warns about `contact_email`.
- It serves the copy on a free local port. For each language it fills in valid data and submits.
- It asserts that `data-mailto` is empty, the status equals `no_address` and not `success`, there is no mailto: navigation, and the page does not change.
- It shuts the server down and deletes the temp directory; none are left behind.

I also changed the imports and added a small subclass so the temp server prints no request logs. No existing test changed.

## Test output
`python3 build.py` exits 0: "Built 28 pages for kk, ru, en, uz + index.html + 404.html".

```
python3 tests/check_site.py
PASS  T01 expected files exist (28 pages + index.html + 404.html + assets + .htaccess)
PASS  T02 every page starts with <!DOCTYPE html>
PASS  T03 <html lang> matches folder (root/404 = default 'kk')
PASS  T04 <meta charset="utf-8"> and viewport meta present in <head>
PASS  T05 non-empty localized <title> and meta description (AC-12)
PASS  T06 exactly one <h1> per page (AC-01, NFR-03)
PASS  T07 skip link is the first focusable element and targets an existing id (AC-08)
PASS  T08 hreflang alternates for kk, ru, en, uz + x-default (AC-12; 404 exempt: noindex)
PASS  T09 all internal href/src targets (and #fragments) exist
PASS  T10 external links use rel="noopener noreferrer" (AC-05)
PASS  T11 every <img> has an alt attribute (AC-08)
PASS  T12 CSP-safe markup: no inline <script>/<style>, style=, on*= attributes
PASS  T13 no 'TODO' / 'lorem' text in built output
PASS  T14 privacy scan: no phone numbers, student-ID pattern or address+digits (AC-09)
PASS  T15 content key parity across content/*.json (kk = reference)
FAIL  T16 release gate: no TODO(owner) left in content/*.json  (4 problem(s))
        - content/kk.json: 15 TODO(owner) value(s) on lines [145, 146, 147, 203, 204, 210, 211, 217, 218, 267, 268, 277]...; e.g. pages.education.sections[0].items[1].title
        - content/ru.json: 15 TODO(owner) value(s) on lines [145, 146, 147, 203, 204, 210, 211, 217, 218, 267, 268, 277]...; e.g. pages.education.sections[0].items[1].title
        - content/en.json: 15 TODO(owner) value(s) on lines [145, 146, 147, 203, 204, 210, 211, 217, 218, 267, 268, 277]...; e.g. pages.education.sections[0].items[1].title
        - content/uz.json: 15 TODO(owner) value(s) on lines [145, 146, 147, 203, 204, 210, 211, 217, 218, 267, 268, 277]...; e.g. pages.education.sections[0].items[1].title
PASS  T17 page weight < 150 KB per page incl. its CSS/JS/SVG (NFR-06)
        (heaviest page: ru/contact.html = 30265 bytes)
PASS  T18 no external requests: href/src of resources are same-origin (NFR-06)
PASS  T19 language pages: nav has 7 links, marks current page, nav labels localized (AC-02, FR-09)
PASS  T20 404 page links to the Home page of every language (AC-10)
PASS  T21 .htaccess: HTTPS redirect, ErrorDocument 404, CSP/nosniff/Referrer/X-Frame headers (NFR-05, AC-11 config part)

Summary: 20 passed, 1 failed, 21 total
```
T16 is the owner-placeholder gate. It fails as expected until the owner fills in the real content.

```
python3 tests/e2e_browser.py --base http://127.0.0.1:8803
PASS  E01 language switch keeps page, Kazakh nav, stores localStorage 'lang' (AC-02)
PASS  E02 root redirects to saved language, then navigator language, else kk (AC-03)
PASS  E03 375 px: menu button opens nav with 7 links, Escape closes (AC-04, NFR-02)
PASS  E04 no horizontal overflow at 320/375/768/1366/1920 px on all pages (AC-04, NFR-01)
PASS  E05 contact form: localized errors, aria-invalid, focus first invalid (AC-06)
PASS  E06 contact form: valid input -> mailto: with encoded subject/body, no POST (AC-07)
PASS  E07 first Tab focuses the skip link, Enter moves focus to <main> (AC-08)
PASS  E08 every Tab stop has a visible focus indicator (AC-08)
PASS  E09 theme toggle switches data-theme and persists (FR-11)
PASS  E10 404 page renders Home links for all languages (AC-10)
PASS  E11 no console errors / failed or external requests on any page (NFR-06)
PASS  E12 readable with JavaScript disabled: nav + language links visible (NFR-08)
PASS  E13 Home: name, KBTU and programme visible in the first screen (AC-01)
PASS  E14 text contrast >= 4.5:1 (3:1 large) in light and dark theme (NFR-03)
PASS  E15 without JS the contact form does not send empty required fields (FR-07, NFR-08)
PASS  E16 no site.contact_email: form shows ui.form.no_address, no mailto: (regression)

Summary: 16 passed, 0 failed, 16 total
```

## Related issues I left unchanged
- **The too-long mailto branch shows a similar wrong-sounding message.** When the finished mailto URL is over 2000 characters, the status shows `ui.form.too_long` ("This text is too long."), as the E05 prompt specified. The new `no_address` text ("could not be prepared automatically… write directly…") arguably fits that case better. I didn't switch it, because this request covered only the no-address branch.
- **Without JavaScript and without an address, the form has no `action`.** Pressing Send would then reload the contact page with the form data in the URL query (a GET request) instead of opening the mail app. A release build already refuses a missing `contact_email`, so this only affects normal builds. A possible fix is to not render the form at all when the address is empty.
