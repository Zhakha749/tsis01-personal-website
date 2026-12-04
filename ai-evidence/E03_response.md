I wrote both test files and ran them against a fresh build. The static suite has 20 PASS and 1 FAIL, the browser suite has 14 PASS and 1 FAIL, and both exit with code 1. I found 4 defects. The two FAILs are product problems, not bugs in the tests. I only wrote files under `tests/`, did not change product code, and did not run git.

## Files created
- `/home/claude/tsis01/repo/tests/check_site.py`: static checks over `dist/`, standard library only. 21 tests (T01–T21). Option: `--dist PATH`.
- `/home/claude/tsis01/repo/tests/e2e_browser.py`: browser checks with Playwright and Chrome. 15 tests (E01–E15). Options: `--base URL` (default `http://127.0.0.1:8801`) and `--chrome PATH`.

Both print one PASS/FAIL line per test, indented details under each failure, and a summary line. They exit with 1 if anything fails.

**Checking that the tests can fail:** I copied `dist/` to `/tmp/mut/dist`, planted defects in the copy (a 2000 px element, "TODO", the made-up phone number `+7 775 123 45 67`, the ID `24B000000`, a missing `alt`, `rel="noopener"` without `noreferrer`, and JS changes that stop saving `lang` and stop moving focus), and served it on port 8802. The tests that should catch them did: T10, T11, T12, T13, T14 on the static side and E01, E02, E04, E05, E10 in the browser. Separately, the contrast check reported a lead paragraph I set to #bbbbbb as 1.92:1.

## Commands
```
cd /home/claude/tsis01/repo
python3 build.py
python3 -m http.server 8801 -d dist &
python3 tests/check_site.py;  echo "exit=$?"
python3 tests/e2e_browser.py --base http://127.0.0.1:8801;  echo "exit=$?"
```

## Full output (fresh build)
`python3 build.py` printed 36 lines saying it skipped unfinished items, then: `Built 28 pages for kk, ru, en, uz + index.html + 404.html -> /home/claude/tsis01/repo/dist`

```
Static checks over /home/claude/tsis01/repo/dist (30 HTML files)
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
        - content/kk.json: 15 TODO(owner) value(s) on lines [99, 100, 101, 132, 133, 134, 158, 165, 166]; e.g. pages.education.sections[0].items[1].title
        - content/ru.json: 15 TODO(owner) value(s) on lines [99, 100, 101, 132, 133, 134, 158, 165, 166]; e.g. pages.education.sections[0].items[1].title
        - content/en.json: 15 TODO(owner) value(s) on lines [143, 144, 145, 201, 202, 208, 209, 215, 216, 265, 266, 275]...; e.g. pages.education.sections[0].items[1].title
        - content/uz.json: 15 TODO(owner) value(s) on lines [99, 100, 101, 132, 133, 134, 158, 165, 166]; e.g. pages.education.sections[0].items[1].title
PASS  T17 page weight < 150 KB per page incl. its CSS/JS/SVG (NFR-06)
        (heaviest page: ru/contact.html = 29127 bytes)
PASS  T18 no external requests: href/src of resources are same-origin (NFR-06)
PASS  T19 language pages: nav has 7 links, marks current page, nav labels localized (AC-02, FR-09)
PASS  T20 404 page links to the Home page of every language (AC-10)
PASS  T21 .htaccess: HTTPS redirect, ErrorDocument 404, CSP/nosniff/Referrer/X-Frame headers (NFR-05, AC-11 config part)

Summary: 20 passed, 1 failed, 21 total
exit=1
```
```
Browser checks against http://127.0.0.1:8801 (Chrome: /usr/bin/google-chrome)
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
FAIL  E15 without JS the contact form does not send empty required fields (FR-07, NFR-08)  (1 problem(s))
        - empty form submitted without JS -> mailto:z_shakarbekov@kbtu.kz?body=name%3D%0D%0Aemail%3D%0D%0Asubject%3D%0D%0Amessage%3D%0D%0A%0D%0A (form has static novalidate=True, so native required validation is disabled)

Summary: 14 passed, 1 failed, 15 total
exit=1
```

## Defects
1. **Placeholder content still in the content files, so the release gate fails** (high severity; blocks release; T16).
   - **Files and lines:** `content/en.json` lines 143–145, 201–216 and 265–280; `content/kk.json`, `content/ru.json` and `content/uz.json` lines 99–101, 132–134, 158 and 165–166. Each file has 15 `TODO(owner)` values.
   - **Effect:** the build quietly drops these items, which breaks three requirements in all 4 languages:
     - FR-02: the Education page has no previous high school.
     - FR-03: the "Completed subjects" section is gone from the Learning page.
     - FR-04: the Activities page lost the "Hobbies" section and one achievement.
   - **Also:** the placeholder text in kk, ru and uz is in English.
   - **Fix:** the owner writes the real text in all 4 JSON files, translated, and reruns T16.
2. **The build does not stop on unfinished content** (medium severity; process).
   - **Where:** `build.py` lines 63–90, `strip_placeholders`. Unfinished items and sections only produce warnings (lines 73, 78, 81) and the build exits with 0. It stops with an error (lines 87 and 89) only when a page title, description, heading, lead, or the ui/lang strings contain a placeholder.
   - **Evidence:** the 36 "warning: … skipped unfinished item" lines above, then "Built 28 pages".
   - **Fix:** add a `--release` flag, or an environment variable, that makes the build exit with a non-zero code when any `TODO(owner)` remains. Use it in the release steps in README.md, which already says check_site must show 0 failures before release.
3. **Without JavaScript, the contact form sends an empty e-mail** (medium severity; FR-07, NFR-08; E15).
   - **Where:** `src/templates.py` line 170 writes `novalidate` into the HTML permanently. With JS off, the browser's built-in check for required fields is therefore disabled.
   - **Evidence:** pressing Send on an empty form opened `mailto:z_shakarbekov@kbtu.kz?body=name%3D%0D%0A…`.
   - **Fix:** remove `novalidate` from the template and set it from JS instead, with `form.noValidate = true;` at the start of `initForm()` in `src/static/js/main.js` line 121. The built-in validation then still works when JS is off.
4. **Language-alternate (hreflang) links are not full URLs, and pages have no canonical link** (low severity; AC-12 / SEO).
   - **Where:** `build.py` line 32 (`SITE_URL` defaults to `""`), line 137 (`url()`), lines 173 and 183 (alternate links), and line 177 (canonical left empty).
   - **Evidence:** `dist/en/contact.html` contains `<link rel="alternate" hreflang="kk" href="/kk/contact.html">` and `hreflang="x-default" href="/"`. Google expects full `https://…` addresses here.
   - **Fix:** require `SITE_URL` for release builds, or have the build fail or warn loudly when it is empty, and document the release command as `SITE_URL=https://<subdomain> python3 build.py`.

## What the tests do not cover, and one other note
- **AC-11 (http:// redirects to https:// and the certificate is valid)** can only be checked on the live InfinityFree site. T21 only checks that `.htaccess` sets this up. The local `http.server` ignores `.htaccess`, so security headers and the CSP were not enforced during the browser run. T12 checks the CSP rules statically instead.
- **Two parts of AC-05 and NFR-09 need a person:** whether external links point to public resources, and whether the Kazakh, Russian and Uzbek translations are good.
- **The 404 page** is exempt from the hreflang test because it is marked noindex. Its `<title>` joins all 4 languages under `lang="kk"`. I left that out of the defect list because the page is meant to be multilingual.
