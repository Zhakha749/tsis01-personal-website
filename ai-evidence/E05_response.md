# E05 refactor: change log, test output and decisions

All ten findings are applied, and every done-when condition is met. `python3 build.py` exits 0. `tests/check_site.py` passes everything except T16, the owner placeholders, as expected. `tests/e2e_browser.py --base http://127.0.0.1:8803` passes 15 of 15.

I edited only `build.py`, `src/templates.py` and `src/static/js/main.js`, plus two label checks in `tests/e2e_browser.py` (explained below). I did not touch the CSS, `.htaccess`, `content/*.json` or `docs/`, and I did not run git. The failure paths were tested on a copy in `/tmp`, which I deleted afterwards.

## Change log per finding

**1. R-14 (duplicated item markup)**
- `templates.py` now has one `render_item(item, ui, *, cls, article=False)` that renders title, meta, text, tags and link, and a small `render_items` that wraps the list.
- `render_cards`, `render_timeline` and `render_projects` are each one line that passes only the list tag and classes.
- Cards now show `meta` and timeline items now show `link`; before, each renderer dropped one of them.

**2. R-15 (dead code)**
- Removed the unused `lang_code` parameter from `render_head` and its three callers.
- Removed `data-next` from the JS and `aria-required` from the fields.
- The root page now has one always-visible `<ul class="chooser__list">`. The `<noscript>` copy and `chooser__list--js` are gone.

**3. R-18 + R-12 (content checks and form coupling)**

In `build.py`, the build now exits 1 when:
- the key structures differ between languages (the message lists missing and extra keys);
- an internal `{"page": x}` link names a page that is not in `PAGES`;
- an external `href` does not start with `https:` or `mailto:`.

All errors are printed before the build stops. `render_link` runs the same check again as a backstop, and `is_external()` now accepts only `https://`.

The form recipient now comes from `site.contact_email`. If it is missing or invalid, a normal build warns and a `--release` build fails. The contact-link fallback no longer needs `text`.

In `main.js`:
- The fields are the form controls that carry `data-max`; the hard-coded list is gone.
- The "too short" message comes from each field's own `data-msg-short`, rendered from `ui.form.name_short` and `ui.form.message_short`. The form-level `data-msg-name-short` and `data-msg-message-short` attributes are removed.
- The e-mail check uses `type === "email"` instead of the field name.
- A missing recipient address now shows a status message instead of doing nothing.

**4. R-05 (theme button)**
- It is now an action button with no `aria-pressed`.
- `.theme-toggle__text` is no longer `aria-hidden`, and the separate visually-hidden name is removed.
- The visible text is the button's name: `ui.theme_dark` while the light theme is active, `ui.theme_light` while dark is active.

**5. R-09 (menu button)**
- Its name is fixed: visually hidden `ui.menu` next to the icon. The `data-label-open` / `data-label-close` attributes and the JS that swapped them are removed. Only `aria-expanded` changes.

**6. R-07 (live regions)**
- `aria-live` is removed from the field errors. They stay linked through `aria-describedby`.
- Only `#form-status` keeps `role="status" aria-live="polite"`.

**7. R-08 / QA defect 3 (no-JS validation)**
- The static `novalidate` is removed, and `initForm()` sets `form.noValidate = true`.
- Fields render `maxlength`, and `minlength` when it is above 0.
- E15, the no-JS empty-submit test, now passes.

**8. R-13 (mailto length)**
- The message limit is now 1500.
- JS builds the mailto URL first. If it is longer than 2000 characters, the page does not navigate and the status element shows `ui.form.too_long`. I checked this with 1400 Cyrillic characters: the status message appeared and there was no navigation.

**9. R-10 (404 page)**
- `<title>404 · Бет табылмады</title>`
- `<h1 class="not-found__code">404 · <span lang="kk">Бет табылмады</span></h1>`
- The title text comes from the default language.

**10. QA defects 2 and 4 / R-01 / R-04 (release gate)**
- `python3 build.py --release` exits 1, listing the key paths per language, if any `TODO(owner)` remains or `SITE_URL` is empty. It also fails on a missing `contact_email`.
- The gate runs before `dist/` is deleted, so a failed release build leaves the old output in place.
- Normal builds still skip placeholders with a warning. I confirmed the gate passes once the TODOs are removed and `SITE_URL` is set.

## Test changes in `tests/e2e_browser.py`
Both changes are only where the tests asserted the old labels:
- **E03:** the menu label after opening is now expected to be `ui.menu`, not `ui.menu_close`, which no longer exists. Before this change the test crashed with `KeyError`.
- **E09:** the check for `aria-pressed` being "true"/"false" is replaced. It now checks that the button has no `aria-pressed`, that its text is not `aria-hidden`, and that the starting text is the action label (`theme_dark` under a light OS, `theme_light` under a dark one).

## Final test output
```
python3 build.py -> Built 28 pages for kk, ru, en, uz + index.html + 404.html  (exit 0)

check_site.py: T01–T15 PASS, T16 FAIL (15 TODO(owner) values per language), T17–T21 PASS
Summary: 20 passed, 1 failed, 21 total

e2e_browser.py --base http://127.0.0.1:8803: E01–E15 all PASS
Summary: 15 passed, 0 failed, 15 total
```

## Decisions to review
- **JS removes `maxlength` after rendering it.** E05 types 3001 characters and expects the localized "too long" error. With `maxlength="1500"` the browser silently cut the text to 1500, so the error never appeared and the form opened the mail app. A visitor pasting a long text would lose the rest without any notice. So the HTML still has `maxlength`, which works without JS, and `initForm()` removes it, the same way `noValidate` works; with JS on, `data-max` and the localized error take over. The alternative was to change E05, which the task only allowed for label checks. If you'd rather keep `maxlength` with JS on, delete one line in `initForm()` and update E05's too-long step.
- **The missing-address status uses `ui.form.success`.** The task forbids new JSON keys and none fits exactly. Its second sentence ("write directly to the address shown on this page") points to the contact links, which still show the address. The first sentence ("Your e-mail app should open now") is wrong for this case. In practice this branch is only a fallback, because a release build now fails without `contact_email`. A dedicated JSON key would be better, but that is for the JSON owner.
- **Contact items without a `link` still fall back to `text` in `render_links`.** It is harmless now that the `text` keys are gone, and it keeps a link-less item from rendering empty.
- **Not done (outside my files):**
  - `docs/test-evidence.md` and the traceability table (AGENTS.md acceptance item 4).
  - The README release command, which should become `SITE_URL=https://… python3 build.py --release`.
  - Removing `.chooser__list--js` from the CSS. The current `style.css` has no rule for it any more.

These belong to the person editing `docs/`, README and CSS.
