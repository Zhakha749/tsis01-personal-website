# AGENTS.md: instructions for AI coding agents

Read this file before you change anything in this repository.

## Scope
This is a static personal website for one student (Zhakhongir Shakarbekov, KBTU, Information Systems), in Kazakh, Russian, English and Uzbek. It is hosted on InfinityFree, so it is plain Apache with HTML, CSS and JS files only.
Out of scope: authentication, databases, server-side scripts, analytics, cookies, external CDNs and web fonts.

## Commands
| Task | Command |
|---|---|
| Build | `python3 build.py` (writes to `dist/`) |
| Static checks | `python3 tests/check_site.py` (must exit 0) |
| Browser checks | `python3 tests/e2e_browser.py` |
| Preview | `python3 -m http.server 8000 -d dist` |

## Conventions
* **Never invent facts about the owner.** All text comes from `content/*.json`, and only the owner changes facts. Mark anything unknown as `TODO(owner): ...`, because the build skips such items.
* Do not put human-language strings in `src/templates.py` or `main.js`. Add a key to **all four** JSON files instead.
* Escape every value with `esc()` in the templates. Never use `innerHTML` with user input.
* Strict CSP: no inline `<script>`, `<style>`, `style=""` or `on*=""` attributes, and no external URLs for assets.
* Accessibility: one `h1` per page, a skip link first, labels on all inputs, a visible `:focus-visible`, contrast of at least 4.5:1, and `prefers-reduced-motion` respected.
* Privacy: never add a phone number, home address, student ID, grades, documents or photos of other people.
* Use Python standard library only, with no npm or pip dependencies for the site itself.
* Commits follow Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`) and are kept small.

## Acceptance criteria
A change is done only when:
1. `python3 build.py` and `python3 tests/check_site.py` pass with 0 failures.
2. The affected acceptance criteria in `docs/requirements.md` (AC-01 to AC-12) still pass.
3. All four languages are updated consistently.
4. `docs/test-evidence.md` and the traceability table are updated if behaviour changed.
