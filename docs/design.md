# Software Design — Personal Website

## Architecture

Static multilingual site produced by a build step ("static site generation"):

```
content/{kk,ru,en,uz}.json  ──┐
src/templates.py (HTML)      ├──► build.py ──► dist/  ──(File Manager/FTP)──► InfinityFree htdocs/
src/static/ (CSS, JS, SVG)  ──┘
```

* **Content layer** – one JSON file per language with identical keys (`lang`, `ui`, `pages`). No text is hard-coded in templates.
* **Presentation layer** – Python string templates (standard library only) render a shared layout (header, nav, language switcher, footer) and generic section blocks (`facts`, `cards`, `timeline`, `projects`, `links`, `form`, `text`).
* **Behaviour layer** – one small vanilla JavaScript file (`main.js`): mobile menu, theme toggle, remembering the language choice, contact-form validation and mailto composition. The site is fully readable without JavaScript.
* **Hosting layer** – plain files on InfinityFree (Apache). `.htaccess` forces HTTPS, sets security headers and the custom 404 page.

## Page structure (sitemap)

```
/ (root: language chooser, auto-redirects to saved or browser language)
├── /kk/  /ru/  /en/  /uz/
│   ├── index.html       Home
│   ├── education.html   Education
│   ├── learning.html    Learning portfolio
│   ├── activities.html  Activities & achievements
│   ├── projects.html    Projects
│   ├── plans.html       Future plans
│   └── contact.html     Contact + privacy statement (#privacy)
├── /404.html            Multilingual not-found page
└── /assets/  css/style.css · js/main.js · img/*.svg
```

## Language switching

Each page exists once per language at `/<lang>/<page>.html`. The switcher in the header links to the **same page** in the other languages (`/kk/projects.html` ↔ `/ru/projects.html`), so a visitor never loses their place. Clicking a language stores `lang` in `localStorage`; the root `index.html` reads it (falling back to `navigator.languages`, then Kazakh) and redirects. Each page declares `<html lang>`, `<meta charset="utf-8">` and `<link rel="alternate" hreflang>` for all languages.

## Storage approach

No database and no server-side storage. Content is versioned in Git as JSON. The only client-side storage is two `localStorage` keys (`lang`, `theme`), wrapped in try/catch so the site still works if storage is blocked. The contact form does not store anything: it composes a `mailto:` link.

## Key design decisions

| # | Decision | Alternatives | Trade-off |
|---|---|---|---|
| D-01 | Pre-built static pages per language (build script) | Single page with client-side JS translation | + correct `lang`/metadata per URL, works without JS, SEO-friendly, nothing to break at runtime. − A build step is needed after each content change; 28 HTML files instead of 7. |
| D-02 | No CSS framework, hand-written CSS with custom properties | Bootstrap / Tailwind via CDN | + zero external requests (privacy, speed), small size, no licence to track, full control of contrast. − More CSS to write and maintain by hand. |
| D-03 | `mailto:` contact form with client-side validation | PHP `mail()` form; third-party form service | + no server input handling (smaller attack surface), no data stored, works on InfinityFree where `mail()` is disabled. − Requires a mail app on the visitor's device; fallback shows the address. |
| D-04 | No authentication | Password-protected private area | + no fake login (no credit for cosmetic logins), no credentials to protect. − No private photo area; private content simply is not published. |
| D-05 | Self-made SVG monogram and icons; no icon library | Icon library | + no third-party licence. − Simple look. |
| D-05b | (6 Dec, after owner consent) 4 event photos inside cards, WebP ≤ 720 px, metadata stripped, `loading="lazy"`, explicit width/height | No photos; photo gallery page | + more personal and credible achievements; pages stay < 90 KB. − Depends on consent of people shown; must be removed if withdrawn. |
