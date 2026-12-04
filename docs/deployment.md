# Deployment Guide: InfinityFree (free plan)

No purchases are needed. Use a free InfinityFree subdomain only.

1. **Build the release.** Run `python3 build.py && python3 tests/check_site.py`. There must be 0 failures and no `TODO(owner)` left in `content/`.
   For absolute canonical URLs, run `SITE_URL=https://<subdomain> python3 build.py` instead.
2. **Create the account.** Go to https://dash.infinityfree.com → *Hosting Accounts* → *Create Account*. Choose a free subdomain, for example `zhakhongir.free.nf` or `<name>.freedev.app`.
3. **Upload the files.** Go to *Manage* → *File Manager* → open `htdocs/`. Delete the default `index2.html`. Then upload the **contents** of `dist/`: `index.html`, `404.html`, `.htaccess`, and the folders `assets/`, `kk/`, `ru/`, `en/` and `uz/`. *Upload & Unzip* also works with `release/site-dist.zip`. FTP (FileZilla) works too: host, user and password are under *FTP Details*.
   ⚠ `.htaccess` starts with a dot, so in FileZilla enable *Server → Force showing hidden files*.
4. **Turn on HTTPS.** Go to the account → *SSL Certificates* → *Get SSL* (free, Let's Encrypt or GoGetSSL) → add the CNAME records it shows → wait until it shows *Issued* → *Install*. This can take from a few minutes to a few hours.
   Until the certificate is installed, the HTTPS redirect in `.htaccess` makes the site unreachable. If you need the site before then, comment out the three `Rewrite*` lines and restore them after installing.
5. **Verify the public URL.** Run the deployed-site tests T-14 to T-16 in `docs/test-evidence.md`:
   * open `http://<subdomain>/` and check that it redirects to `https://`, with a valid padlock;
   * open every language and every page from the navigation, and check that the Kazakh letters ә ғ қ ң ө ұ ү һ і display correctly;
   * open `https://<subdomain>/does-not-exist` to see the custom 404 page;
   * open the site on a phone and try the menu, language switcher and form;
   * check the security headers with DevTools → Network → document → Response headers. On InfinityFree, CSP or X-Frame-Options may be missing if `mod_headers` is disabled. Record what you see.
6. **Record the launch.** Take screenshots of the desktop and mobile views from the hosted site. Write the URL, launch date and final commit hash in `04_Demo.txt`. Then run `git tag -a v1.0.0 -m "TSIS01 release"` and `git push --tags`.

## Known InfinityFree limitations
* PHP `mail()` is not available on the free plan. This is why the form uses `mailto:` (decision D-03).
* A security system can show a short "checking your browser" page on the first visit. This is normal for free hosting.
* Free accounts have daily hit limits and inode (file-count) limits, and the site is far below them (about 35 files).
* Hosting is not guaranteed to be up at all times. The Git repository and the release ZIP serve as backups.
