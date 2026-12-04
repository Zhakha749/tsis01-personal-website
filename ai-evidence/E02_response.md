I've built the first version of the site. `python3 build.py` runs without errors and produces the full `dist/` tree. While I was working, `kk.json`, `ru.json` and `uz.json` were added to `content/`, so the last build made 28 pages (4 languages × 7 pages) plus `dist/index.html`, `dist/404.html`, `dist/assets/` and `dist/.htaccess`. I didn't touch `content/` or `docs/`, and I didn't run git.

## Files created
- `/home/claude/tsis01/repo/build.py`: standard library only. It finds every `content/*.json`, puts the languages in the order kk, ru, en, uz, warns if the files' keys differ, renders all pages and copies the static files.
- `/home/claude/tsis01/repo/src/templates.py`: the page layout and the renderers for facts, cards, timeline, projects, links, text and form. All functions just return strings, every value goes through `html.escape`, and there is no human-language text in it.
- `/home/claude/tsis01/repo/src/static/css/style.css`
- `/home/claude/tsis01/repo/src/static/js/main.js`
- `/home/claude/tsis01/repo/src/static/img/monogram.svg`: a hand-drawn "ZS" made of paths, so it needs no font.
- `/home/claude/tsis01/repo/src/static/.htaccess`

## How FR-01..FR-12 are covered
- **FR-01 (Home):** the `h1`, intro and "At a glance" facts come from the JSON. The language switcher sits in the header and stays visible on mobile.
- **FR-02 to FR-06 (Education, Learning, Activities, Projects, Plans):** each section is rendered by its type. Project cards show the role and status line, technology tags and a link if one exists. External links open in a new tab with `rel="noopener noreferrer"` and a hidden "opens in a new tab" note.
- **FR-07 (Contact):** shows the mailto and GitHub links, the form and the `#privacy` statement. The form has labels, `novalidate` and `aria-live` error boxes. `main.js` checks required fields, name ≥ 2 characters, a valid e-mail, message ≥ 10 characters and maximum lengths (100/254/150/3000). Error messages come from `data-*` attributes, and focus moves to the first invalid field. It then builds the mailto link to the contact page's first link. User input is only set with `textContent`. Without JS the form falls back to a plain `mailto:` action, which the CSP allows.
- **FR-08 (languages):** the switcher links to the same page in each other language, with `hreflang`, `lang` and each language's own name. Clicking one saves `localStorage.lang`. The root page redirects to the saved language, then `navigator.languages`, then `kk`, and has a `<noscript>` list of links.
- **FR-09 (navigation):** every page has the same nav, with `aria-current="page"` on the current item. On small screens it collapses behind a menu button with `aria-expanded`/`aria-controls`, and Escape closes it. It only collapses when the `js` class is present, so without JS the menu is always shown.
- **FR-10 (metadata):** every page has its localized title and description, `<html lang>`/`dir`, `charset`, viewport, and `hreflang` alternates for all languages plus `x-default`.
- **FR-11 (theme):** follows the system light/dark setting by default. The toggle saves `localStorage.theme`, and `localStorage` access is wrapped in try/catch.
- **FR-12 (404):** `dist/404.html` shows the not-found text in every language, each with a link to that language's Home page. It uses absolute paths and `noindex`, and `.htaccess` sets `ErrorDocument 404 /404.html`.

## Testing
I ran the site in headless Chromium:
- Pages are 1366 px wide at that viewport, and no page scrolls sideways at 320 px or 1920 px.
- The menu toggle, form validation, focus moves and success message all work.
- The theme toggle saves its choice, and language switching saves it and lands on the same page.
- The root page sent a visitor with a saved choice to `/ru/` and a fresh Uzbek-locale visitor to `/uz/`.
- With JS turned off, the nav and the root page's language links are visible.
- There were no JS errors.

A script also found, on every page: no inline scripts, styles or event handlers, exactly one `h1`, the skip link as the first focusable element, no "TODO" or lorem text, and none of your phone or ID numbers.

## Assumptions and limitations
- **Unfinished content is left out, not published.** Any item containing `TODO(owner)` is skipped with a warning, and a section with nothing left is dropped. So the high school, completed subjects, the extra achievement and Hobbies don't appear yet. They will show up once you fill them in.
- **Links are site-relative.** `hreflang` links look like `/en/page.html`. To get full URLs and a canonical link, build with `SITE_URL=https://your-domain python3 build.py`.
- **Root and 404 language.** These use `kk` when it exists, otherwise the first language found.
- **Unconfirmed `.htaccess` settings.** I haven't checked that InfinityFree has `mod_headers` turned on. The headers are inside `<IfModule>`, so if it is off they silently won't be sent; check them after deploying.
- **Contrast ratios are not measured.** The numbers noted in the CSS comments (all ≥ 4.5:1) are my own estimates.
- **Subject field is unmarked.** There is no "optional" text in `ui.form`, so required fields carry `required`/`aria-required` but have no visible marker.
- **Wide-screen header.** At desktop width the language switcher and theme button wrap onto a second header row. It looks fine but could be tightened later.
