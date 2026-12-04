Debugging request (follow-up to your refactor, same repository /home/claude/tsis01/repo, same file ownership: build.py, src/templates.py, src/static/js/main.js and tests/ only; no git).

Bug report from manual verification after your change:
1. Steps: build the site with `site.contact_email` removed from all four content files (or set to ""), open /en/contact.html, fill the form with valid data, press "Send message".
   Expected: a message telling the visitor that the e-mail could not be prepared and that they should write to the address shown on the page.
   Actual: the status line shows "Your e-mail app should open now. If it does not, …" — i.e. ui.form.success, which is false in this situation (main.js around line 189).
   I have now added a dedicated key `ui.form.no_address` to all four JSON files. Please (a) find every place where the wrong message is used, (b) render the new key as a data attribute and use it in that branch, (c) add a regression test to tests/e2e_browser.py that builds/serves a copy of the site without contact_email (use a temp directory, do not modify content/), submits valid input and asserts the new message is shown and no navigation to mailto: happens.
2. While you are there, explain the root cause of why this slipped through the existing E05/E06 tests, in two or three sentences.

Reply with the root cause, the diff summary, and the full output of `python3 tests/check_site.py` and `python3 tests/e2e_browser.py --base http://127.0.0.1:8803` (the server on 8803 is already running from dist/; rebuild with `python3 build.py` first).
