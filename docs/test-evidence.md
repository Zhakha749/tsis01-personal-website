# Test Evidence and Requirements Traceability

**Test environment (local):**
* Linux, Python 3, Google Chrome (headless) driven by Playwright.
* Pages are served by `tests/serve_with_headers.py`, which applies the real CSP and security headers from `.htaccess`.
* Date: 4 December 2026.

**Test suites:**
* `tests/check_site.py`: 23 static checks (T01–T23).
* `tests/e2e_browser.py`: 16 browser checks (E01–E16).
* Manual and deployed-site tests: M01–M03 and D01–D04.

Raw outputs are in `docs/test-runs/`.

## 1. Traceability: acceptance criteria → tests → result

| AC | Criterion (short) | Requirement | Tests | Result (run 5, local) |
|---|---|---|---|---|
| AC-01 | Name, KBTU and programme in the first screen; one `h1` | FR-01 | E13, T06 | ✅ Pass |
| AC-02 | Language switch keeps the page; `lang="kk"`; Kazakh navigation | FR-08, FR-10 | E01, T03, T19 | ✅ Pass |
| AC-03 | Root remembers the chosen language | FR-08 | E02 | ✅ Pass |
| AC-04 | 375 px menu reaches 7 pages; no horizontal scroll | FR-09, NFR-01 | E03, E04 | ✅ Pass |
| AC-05 | Project cards show role, technologies and status; safe external links | FR-05 | T10, manual check of the Projects page | ✅ Pass |
| AC-06 | Localized errors and focus on the first invalid field | FR-07 | E05 | ✅ Pass |
| AC-07 | Valid input opens the mail app; nothing is stored | FR-07, NFR-05 | E06, E15, E16 | ✅ Pass |
| AC-08 | Skip link first, visible focus, alt text | NFR-03 | E07, E08, T07, T11, E14 | ✅ Pass |
| AC-09 | No phone number, ID or address published | NFR-04 | T14 | ✅ Pass |
| AC-10 | Custom 404 page with links in all languages | FR-12 | E10, T20, D03 | ✅ Pass (local and live) |
| AC-11 | `http://` redirects to `https://`; certificate valid | NFR-05 | T21 (configuration), D01 | ✅ Pass (live, 6 Dec) |
| AC-12 | Localized title and description, UTF-8, hreflang | FR-10, NFR-09 | T04, T05, T08, D02 | ✅ Pass (local and live) |

Other requirements covered by tests:
* FR-02, FR-03 and FR-04: owner content supplied on 6 December 2026 (high school, 13 completed subjects, hobbies, achievements). T16 and the `--release` gate now pass.
* FR-11: E09.
* NFR-02: E03, M01.
* NFR-06: T17, T18, E11.
* NFR-07: T15, T16 and the `--release` gate.
* NFR-08: E12, E15, and the cross-browser check M02.

## 2. Executed tests (minimum 12 required; 39 automated tests plus manual tests)

| ID | Area | Test | How | Result |
|---|---|---|---|---|
| E01 | Language switching | Switch on every page keeps the same page and saves `lang` | Playwright | ✅ |
| E02 | Language switching | Root redirect: saved language → browser language → kk | Playwright | ✅ |
| E03 | Navigation / mobile | Menu at 375 px: 7 links, Escape closes it | Playwright | ✅ |
| E04 | Responsive | No overflow at 320, 375, 768, 1366 and 1920 px on all 28 pages | Playwright | ✅ |
| E05 | Forms | Empty or invalid input: localized errors, `aria-invalid`, focus | Playwright, 4 languages | ✅ |
| E06 | Forms | Valid input builds a mailto: link with encoded subject and body; no POST | Playwright | ✅ |
| E07 / E08 | Accessibility | Skip link and visible focus on every tab stop | Playwright | ✅ |
| E09 | Theme | Toggle switches the theme and persists | Playwright | ✅ |
| E10 / T20 | Error handling | 404 page in 4 languages | Playwright and static | ✅ |
| E11 | Error handling / CSP | No console errors and no blocked or external requests **with the real CSP** | Playwright and `serve_with_headers.py` | ✅ |
| E12 / E15 | Graceful failure | Without JS: pages readable; form will not send empty fields | Playwright, JS disabled | ✅ |
| E14 | Accessibility | Computed text contrast is at least 4.5:1 in light and dark themes | Playwright | ✅ |
| E16 | Error handling | No recipient configured: form hidden, links remain (regression for DEF-07) | Playwright | ✅ |
| T01–T13 | Structure, links, accessibility, CSP markup | Files, doctype, lang, meta, `h1`, skip link, hreflang, internal links, rel, alt, no inline code, no TODO text | Static | ✅ |
| T14 | Privacy | Scan for phone numbers, ID pattern and address words | Static | ✅ |
| T15 / T16 | i18n / release | Key parity; no `TODO(owner)` left (release gate) | Static | ✅ (T16 passes since 6 Dec) |
| T17 / T18 | Performance | Heaviest page about 30 KB (limit 150 KB); no external requests | Static | ✅ |
| T21 | Security configuration | `.htaccess`: HTTPS redirect, 404, security headers | Static | ✅ |
| T22 | Maintainability | Dark palette blocks are identical | Static (mutation-tested) | ✅ |
| T23 | Privacy / performance | Photos contain no EXIF/XMP/GPS metadata, ≤ 60 KB each, non-empty alt text | Static | ✅ |
| M01 | **Manual user test** | Another person completes 4 tasks on a phone (see §4) | Observation | ⏳ Owner to run |
| M02 | Browser compatibility | Firefox and Edge/Safari on a phone: navigation, switcher, form | Manual | ⏳ Owner to run |
| M03 | Translation review | Owner reads all Kazakh, Russian and Uzbek pages | Manual | ⏳ Owner (AI review E07 done) |
| D01 | Deployed site | `http://zhakhongir.site.je/` → `https://zhakhongir.site.je/` with a valid certificate (no browser warning), then root → saved/browser language | Chrome on the live URL, 6 Dec 2026 | ✅ |
| D02 | Deployed site | kk/activities, en/learning, uz/contact, ru/index checked: correct `lang` and title, 7 nav links, language links to the same page, photos load (720 px), Kazakh letters render | Chrome + DOM check on the live URL | ✅ |
| D03 | Deployed site | `/does-not-exist` shows the custom 404 page with all 4 languages | Live URL | ✅ |
| D04 | Deployed site | CSP enforced: a test `fetch()` raised a `securitypolicyviolation` event (directive `connect-src`, disposition `enforce`) whose policy text is exactly the `.htaccess` CSP, so `mod_headers` is active. The other headers are set in the same block | Live URL, page context | ✅ (CSP proven; other headers not readable from page context) |

**Test effectiveness check:** the QA agent planted defects in a copy of `dist/` (overflow, TODO text, a fake phone number and ID, a missing alt, a weak `rel`, broken JS). The matching tests failed as expected (E03_response). T22 was mutation-tested by changing one dark colour, and it failed as expected.

## 3. Defect log

| ID | Found by | Defect | Fix | Status |
|---|---|---|---|---|
| DEF-01 | T16 (QA agent), review R-01 | Owner facts missing (high school, completed subjects, hobbies, one achievement) | Owner supplied the facts on 6 Dec; written in all 4 languages; `--release` gate passes | Fixed |
| DEF-02 | QA agent | The build did not stop on unfinished content | `build.py --release` | Fixed |
| DEF-03 | My visual check of v0.1 | `h1` touched the header: `.container` padding overrode `main` padding (CSS specificity) | `main.container { padding-top }` | Fixed in v0.2 |
| DEF-04 | My visual check of v0.1 | Header wrapped into uneven rows on mobile and desktop | Two-row header layout; `display: contents` on mobile | Fixed in v0.2 |
| DEF-05 | E15 (QA agent), review R-08 | Without JS, an empty form opened a mailto: link | `noValidate` set by JS only | Fixed |
| DEF-06 | QA agent, review R-04 | Relative hreflang links, no canonical link | `SITE_URL` required for `--release` | Fixed |
| DEF-07 | My manual verification | With no recipient, the status said "Your e-mail app should open now" | `ui.form.no_address`; form hidden; E16 regression test | Fixed (exchange E04) |
| DEF-08 | Review R-06 | Input borders at 1.41:1 contrast | `--input-border` at 4.7:1 | Fixed |
| DEF-09 | My visual check | 404 `h1` too large after R-10 | Smaller `clamp()` size | Fixed |
| DEF-10 | Run 5a (`run5a_browser_with_csp_flaky.txt`) | E15 timed out once (`Page.click` 30 s) right after the local server was restarted; two immediate reruns passed 16/16. Test-environment flake, not a product defect | Wait for the server before running the suite (documented in README); keep watching E15 | Monitored |

## 4. Manual user test protocol (M01), to be done by the owner with one other person

* **Participant:** one person who is not the author, for example a classmate or family member. Ask their permission and record only their first name or initials.
* **Device:** their own phone.
* **Tasks:**
  1. Find which university and programme I study.
  2. Switch the site to Kazakh (or Russian) and open the Projects page.
  3. Find my role in the Cinema Ticketing project.
  4. Send me a test message through the form.
* **Record for each task:** success (yes/no), time, where they hesitated, and their comments.
* **After the test:** list the problems found, the fix made and the commit hash in the table below.

| Task | Success | Time | Observations | Fix / commit |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |

## 5. Security and dependability review

| Aspect | Status | Evidence |
|---|---|---|
| HTTPS | `.htaccess` redirect that is safe from loops (direct TLS or `X-Forwarded-Proto`); HSTS only on HTTPS responses; free SSL certificate on InfinityFree | T21; D01 after deployment |
| Input validation | Client-side validation of required fields, minimum and maximum length, e-mail format; native validation without JS; output encoded with `encodeURIComponent`; user input is written only with `textContent` and never with `innerHTML`; no server-side input handling at all | E05, E06, E15; review R-13 |
| Content Security Policy | `default-src 'none'`, same-origin scripts and styles only, `form-action mailto:`, `frame-ancestors 'none'`; verified in Chrome with zero violations | E11 run with `serve_with_headers.py` |
| Secret handling | No secrets exist (static site, no API keys); hosting and FTP passwords are never committed or submitted; `.gitignore` | Repository scan; T14 |
| Authentication | Not implemented on purpose (no cosmetic login page), so there are no credentials to protect | design D-04 |
| Graceful failure | Works without JS; custom 404; storage access wrapped in try/catch; form hidden when misconfigured; long-message fallback | E12, E15, E16, E10 |
| Backup of source files | Git history on GitHub; a release ZIP of `dist/` and a repository archive kept offline; the site can be rebuilt from source with one command | `release/` ZIPs |
| Dependencies | Zero runtime dependencies; build uses the Python standard library only | T18; README licence section |
