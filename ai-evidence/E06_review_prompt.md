You are a senior reviewer performing an agentic code review. Repository: /home/claude/tsis01/repo. This is READ-ONLY for you: do not modify any file and do not run git; you may run `python3 build.py` into a temporary copy if needed (cp -r the repo to /tmp/review first).

Context (repository map):
- docs/requirements.md — FR-01..FR-12, NFR-01..NFR-09, AC-01..AC-12
- docs/design.md — architecture and decisions D-01..D-05
- build.py — static site generator (stdlib only)
- src/templates.py — HTML layout and section renderers
- src/static/css/style.css, src/static/js/main.js, src/static/img/monogram.svg, src/static/.htaccess (deployed to InfinityFree, Apache)
- content/{kk,ru,en,uz}.json — content

Constraints the code must respect: no external requests, no inline scripts/styles (strict CSP), WCAG 2.1 AA targets, no secrets, no personal identifiers, works without JS, free InfinityFree hosting (no mail(), possible proxy in front of Apache).

Review the code against: (1) the requirements (name any FR/NFR not fully met), (2) security (XSS/escaping, mailto header injection, CSP correctness incl. form-action and whether the CSP blocks anything the site needs, .htaccess redirect loops on InfinityFree, information disclosure), (3) accessibility (landmarks, focus management, aria usage correctness, colour contrast — compute actual ratios for the CSS colour pairs, reduced motion, language attributes on language links), (4) maintainability (duplication, dead code, unused CSS/JS, naming, separation of content and presentation).

Output: a numbered list of findings. For each: ID (R-01…), severity (high/medium/low), category, file:line, evidence (quote the code), why it matters, and a concrete suggested fix. Then a short summary of what is already good. Be precise; do not report speculative issues without evidence.
