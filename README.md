# Personal Website: Zhakhongir Shakarbekov

This is a multilingual personal website (Kazakh · Russian · English · Uzbek). It is the individual project for **Software Engineering, TSIS #01** at KBTU.
It was built with a documented vibe-coding workflow. An AI assistant generated the first version, and the author then reviewed, tested and corrected it.

* **Live site:** https://zhakhongir.site.je (InfinityFree, HTTPS)
* **AI platform used:** Claude (Anthropic), model Claude Opus 5.5, in claude.ai with agentic sub-agents
* **Requirements and design:** [`docs/requirements.md`](docs/requirements.md), [`docs/design.md`](docs/design.md)

## Quick start

```bash
python3 build.py                 # content/*.json -> dist/ (Python 3.9+, standard library only)
python3 tests/check_site.py      # static checks (structure, i18n, links, a11y, privacy, CSP, weight)
python3 tests/e2e_browser.py     # browser checks (needs the `playwright` package and Chrome/Chromium)
python3 -m http.server 8000 -d dist   # preview at http://localhost:8000
```

Release build (fails if any `TODO(owner)` remains or `SITE_URL` is missing; outputs absolute canonical/hreflang URLs):

```bash
SITE_URL=https://<your-subdomain> python3 build.py --release
python3 tests/serve_with_headers.py 8804 &    # preview WITH the CSP/security headers from .htaccess
sleep 2                                       # let the server start (avoids the DEF-10 flake)
python3 tests/e2e_browser.py --base http://127.0.0.1:8804
```

## Repository map

| Path | Purpose |
|---|---|
| `content/{kk,ru,en,uz}.json` | All human-readable text, one file per language, identical keys |
| `src/templates.py` | HTML layout and section renderers (no text, everything escaped) |
| `src/static/` | `css/style.css`, `js/main.js`, `img/monogram.svg`, `.htaccess` |
| `build.py` | Static site generator: writes `dist/` |
| `tests/` | `check_site.py` (static) and `e2e_browser.py` (Playwright) |
| `docs/` | Requirements, design, backlog, privacy inventory, deployment guide, test evidence |
| `docs/diagrams/*.mmd` | Editable Mermaid sources: sitemap, use-case, sequence, component, class |
| `docs/wireframes/` | Low-fidelity desktop and mobile wireframes |
| `ai-evidence/` | Exact prompts and responses of the AI exchanges |
| `AGENTS.md` | Instructions for AI coding agents working in this repository |

## Editing content

1. Change the text in **all four** `content/*.json` files. Keep the keys identical.
2. Run `python3 build.py`. It warns about missing keys and skips any item that still contains `TODO(owner)`.
3. Run `python3 tests/check_site.py`. It must report 0 failures before release.

## Deployment (InfinityFree)

See [`docs/deployment.md`](docs/deployment.md). In short, upload the **contents** of `dist/` (including `.htaccess`) into `htdocs/` with the File Manager or FTP. Then install the free SSL certificate and open the `https://` address.

## Licence

* Source code (`build.py`, `src/`, `tests/`) is under the MIT License (see [`LICENSE`](LICENSE)).
* Personal content (`content/`, the text of the site, and the monogram) is © 2026 Zhakhongir Shakarbekov, all rights reserved.
* Third-party components: **none** are shipped to visitors. There are no frameworks, web fonts, icon sets or CDNs. Development-only tools are Python 3 (PSF licence), Playwright (Apache-2.0) and Mermaid CLI (MIT). They are used to run tests and render diagrams and are not part of the website.
