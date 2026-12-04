# Agentic Code Review: Decisions and Evidence

* **Review agent:** Claude Opus 5.5 sub-agent, read-only, given the context-engineered prompt `ai-evidence/E06_review_prompt.md`.
* **Full findings:** `ai-evidence/E06_response.md` (R-01 to R-18).
* **Scope:** requirements, security, accessibility and maintainability.
* **Verification:** every important finding was checked by the author before it was acted on. The checks used three methods: reading the quoted code, recomputing the contrast ratios with the WCAG formula, and re-running the automated tests after each change.
* **Translations:** reviewed separately in `ai-evidence/E07_response.md`.

## Summary

| Decision | Count | Findings |
|---|---|---|
| Accepted | 15 | R-01 (process part), R-02, R-03, R-04, R-05, R-06, R-07, R-08, R-09, R-10, R-12, R-13, R-14, R-15, R-17, plus R-18 (partly) |
| Corrected (the idea was right but the suggested fix was wrong, so it was changed before applying) | 1 | R-11 |
| Rejected | 1 | R-16 |

## Accepted suggestions (selection with evidence)

| ID | Finding | How I verified it | Change made | Evidence after the change |
|---|---|---|---|---|
| R-06 | Form field borders `#d5dae1` reach only 1.41:1 against white, below the 3:1 non-text contrast required by WCAG 1.4.11 | Recomputed with my own script: #d5dae1 on #fff gives 1.41. Confirmed. | New token `--input-border`: `#6b7480` in light (4.74:1 on bg, 4.37:1 on surface) and `#7d8999` in dark (5.21:1 / 4.57:1) | `style.css`: all inputs use `var(--input-border)`; E14 passes |
| R-05 | The theme button showed "Dark", but its accessible name was "Switch between light and dark theme" (Label in Name, WCAG 2.5.3), and `aria-pressed` contradicted the visible text | Inspected the rendered HTML in `dist/en/index.html`. The visible text had `aria-hidden="true"`. Confirmed. | It is now an action button. The visible text ("Dark theme" or "Light theme" in each language) is also its name, and `aria-pressed` was removed. On phones the text is visually hidden but still read by screen readers | E09 updated and passing; `ui.theme_toggle` key removed |
| R-07 | Live regions were hidden with `display:none`, so screen readers may not announce them; four regions updated at once | Read the CSS (`.form-status:empty{display:none}`) and the templates. Confirmed. | Empty regions collapse with `margin:0` instead of being removed. Only `#form-status` keeps `role="status"`, and field errors are reached through `aria-describedby` | E05 passes |
| R-02 | 3 of 4 project cards had no status, although AC-05 requires one | Read `content/en.json`. Confirmed. | A status was added to every project in 4 languages, with honest values: "in progress" and "released" | `projects.html` in all languages |
| R-08 | Static `novalidate` meant the form sent an empty e-mail with JavaScript off. The QA agent found the same defect independently (E15) | E15 failed in test run 1. Confirmed. | `novalidate` is now set from JS only; `maxlength` and `minlength` are rendered | E15 passes |
| R-13 | A long Cyrillic message produces a mailto URL longer than 18,000 characters, which some mail clients truncate | Calculated the encoded length (6 bytes per Cyrillic character). Confirmed. | Maximum is now 1500 characters; if the URL is longer than 2000, a localized message is shown instead of opening the mail app | Agent tested with 1400 Cyrillic characters (E05_response) |
| R-10 | The 404 page title mixed 4 languages under `lang="kk"`, and its only `h1` was "404" | Viewed `dist/404.html`. Confirmed. | `404 · <span lang="kk">Бет табылмады</span>` and a title in one language. Font size also reduced (found during my visual check) | Screenshot in the report |
| R-12 | `javascript:` or `http:` links in the JSON would be published, and a mistyped `page` slug fails silently | Code reading: there was no scheme check. Confirmed. | The build fails on any scheme other than https or mailto, and on unknown page slugs | Tested on a temporary copy by the refactor agent |
| R-04 / R-01 | Release builds had relative hreflang links and no canonical link; placeholders were skipped silently | Confirmed by the build warnings and the head of `dist/en/index.html` | `python3 build.py --release` fails if `SITE_URL` is empty or any `TODO(owner)` remains | Gate output documented in E05_response |

The refactoring for R-14, R-15 and R-18 (one `render_item`, dead code removed, explicit `site.contact_email`, data-driven form validation) was delegated in exchange E05. The resulting code was reviewed and re-tested: 20/21 static checks (only T16, the owner placeholders, fails) and 15/15 browser checks.

## Corrected suggestion

**R-11: CSP wider than needed, and HSTS missing.**
* **What the reviewer suggested:** a tighter CSP (accepted as proposed) and `Header always set Strict-Transport-Security "max-age=31536000" env=HTTPS`.
* **Why the HSTS part was wrong:**
  * `env=HTTPS` checks an Apache *environment variable*. mod_ssl sets that variable only when TLS ends at the same Apache process. On free shared hosting, TLS usually ends at a front proxy, so the variable is never set and the header would never be sent. The same review already noted that the site relies on `X-Forwarded-Proto` for this reason.
  * A one-year HSTS max-age on a new free subdomain, whose certificate is issued manually and can lapse, risks locking visitors out if HTTPS breaks.
* **Correction applied:** `Header always set Strict-Transport-Security "max-age=86400" "expr=%{HTTPS} == 'on' || %{HTTP:X-Forwarded-Proto} == 'https'"`. This is an Apache 2.4 expression that covers both direct TLS and the proxy case. The max-age starts at one day and will be raised after the certificate has proved stable.
* **Second part corrected:** the reviewer warned that a client can spoof `X-Forwarded-Proto` to skip the redirect. That is true, but a client can only skip its *own* redirect, so there is no security impact and no change was made.
* **Evidence:** `src/static/.htaccess` (comments R-11). The headers will be checked on the deployed site in test T-16.

## Rejected suggestion

**R-16: duplicated dark palette; use CSS `light-dark()` instead.**
* **Reason for rejecting:** `light-dark()` is only supported in Safari 17.5+ (May 2024) and Chrome/Edge 123+. In an older browser the whole declaration is invalid, so *every* colour token falls back to its initial value. The site would lose its colours, contrast and focus ring. That would be a serious failure of NFR-03 and NFR-08 for visitors on older phones, which are common among our audience.
* **Trade-off:** keeping 11 duplicated lines is cheaper than risking an unreadable site.
* **Mitigation:** a static test now checks that the `prefers-color-scheme` block and the `[data-theme="dark"]` block define identical values, so the two cannot drift apart (test T22).

## Translation review (E07): decisions

| Language | Rating | Findings | Accepted | Not applied (reason) |
|---|---|---|---|---|
| Kazakh | 3.5/5 | 21 | 20 | #1 `ui.theme_toggle` (the key was removed by R-05). The theme labels became "Ашық тақырып" and "Қараңғы тақырып" |
| Russian | 4.5/5 | 14 | 13 | #1 (key removed by R-05). For #3 the agent gave two options; I chose "Предметы, которые я изучал, и что они мне дали." |
| Uzbek | 4/5 | 20 | 19 | #1 (key removed by R-05) |

Important accepted corrections:
* "5 адамдық команда" → "5 адамнан тұратын команда" ("адамдық" means humaneness).
* The Russian BilimBase sentence said that teachers and managers were being *taught*.
* "Expected" graduation year was added in all languages.
* Kazakh now consistently uses "ЖИ" instead of "AI".
* Course names are translated in the project details.

The English source was kept as the reference.
