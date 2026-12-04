You are a senior front-end engineer. Generate the FIRST VERSION of my personal website from the requirements and design below. Work only inside the repository at /home/claude/tsis01/repo.

## Context (read these files first)
- docs/requirements.md — FR-01..FR-12, NFR-01..NFR-09, US-01..US-10, AC-01..AC-12 (stable IDs).
- docs/design.md — architecture, sitemap, language-switching mechanism, storage approach, decisions D-01..D-05.
- content/en.json — ALL English text. Kazakh (kk), Russian (ru) and Uzbek (uz) files with exactly the same keys will be added later by me.

## Repository map you must create
```
build.py                 # python3 build.py -> dist/   (standard library only)
src/templates.py         # layout + section renderers (pure functions returning strings)
src/static/css/style.css
src/static/js/main.js
src/static/img/monogram.svg   # simple "ZS" monogram, self-made, no external assets
src/static/.htaccess     # force HTTPS, security headers, ErrorDocument 404
```

## Hard constraints
1. Python 3 standard library only; no npm, no CDN, no web fonts, no CSS framework, zero external requests at runtime.
2. Output: dist/<lang>/<page>.html for every language file found in content/ (pages: index, education, learning, activities, projects, plans, contact), dist/index.html (root language chooser that redirects to localStorage 'lang' or navigator.languages, default 'kk', with a <noscript> list of links), dist/404.html (text from every language), dist/assets/... and dist/.htaccess.
3. All text comes from the JSON; templates contain no human-language strings. HTML-escape every value.
4. Semantic HTML5: header, nav (aria-label from ui.nav_label), main#main, footer; one h1 per page; skip link as first focusable element; aria-current="page" on the active nav item; <html lang> from lang.code; <meta charset="utf-8">; viewport meta; localized <title> and meta description; <link rel="alternate" hreflang> for all languages + x-default.
5. Language switcher in the header on every page linking to the SAME page in the other languages, each link with hreflang and lang attributes, showing the language's own name (lang.name).
6. Section types to render: facts, cards, timeline, projects, links, text, form. Internal links use {"page": "<slug>"}; external links use {"href": ...} and must get target="_blank" rel="noopener noreferrer" plus a visually hidden ui.external_link_note. mailto links must not open a new tab.
7. Contact form (type "form"): fields name, email, subject (optional), message with <label>s, `novalidate`, error containers with aria-live; main.js validates (required, name ≥2, valid e-mail, message ≥10, max lengths), shows localized messages taken from data-* attributes rendered from ui.form, focuses the first invalid field, then builds a mailto: link to the address from the contact page's first link and sets window.location. Never use innerHTML with user input.
8. CSS: custom properties, light + dark theme (prefers-color-scheme default, toggle button stored in localStorage 'theme'), mobile-first, responsive 320–1920 px, collapsible mobile menu (button with aria-expanded/aria-controls), visible :focus-visible outlines, contrast ≥4.5:1, subtle fade-in animations disabled under prefers-reduced-motion.
9. JS must be optional: without JS every page is readable and the language links work; the menu is visible (progressive enhancement via a 'js' class on <html>). Wrap localStorage in try/catch.
10. .htaccess: redirect http->https (check both %{HTTPS} and X-Forwarded-Proto), Content-Security-Policy "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; form-action 'self' mailto:; base-uri 'self'; frame-ancestors 'none'", X-Content-Type-Options nosniff, Referrer-Policy strict-origin-when-cross-origin, X-Frame-Options DENY, ErrorDocument 404 /404.html, Options -Indexes. Because of the CSP, NO inline scripts or inline styles anywhere (the root redirect must live in main.js or a separate file).
11. Do not invent any facts about me; do not add placeholder lorem ipsum. Do not modify content/ or docs/. Do not run git.

## Done when
`python3 build.py` runs without errors and produces the full dist/ tree for en.json. Reply with: the file list, how each requirement FR-01..FR-12 is addressed, and any assumptions or limitations.
