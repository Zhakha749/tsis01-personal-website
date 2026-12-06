# Product Backlog and Agile Plan

The priority method is MoSCoW. Estimates use story points (SP): 1 means about 1 hour.

| Rank | Backlog item | Stories / requirements | Priority | SP | Iteration | Status |
|---|---|---|---|---|---|---|
| 1 | Requirements baseline, scope, risks, privacy classification | all | Must | 3 | 1 | Done |
| 2 | Content inventory and English content | FR-01–FR-07 | Must | 3 | 1 | Done (owner facts added 6 Dec) |
| 3 | Sitemap, wireframes, UML, architecture, design decisions | NFR-07 | Must | 3 | 1 | Done |
| 4 | Static site generator, layout, navigation, section renderers | US-01, US-03, FR-09 | Must | 5 | 2 | Done |
| 5 | Kazakh, Russian and Uzbek content and language switcher | US-02, FR-08, FR-10 | Must | 5 | 2 | Done |
| 6 | Contact form with validation and mailto; privacy statement | US-05, FR-07 | Must | 3 | 2 | Done |
| 7 | Accessibility pass (skip link, focus, contrast, reduced motion) | US-06, NFR-03 | Must | 2 | 2 | Done |
| 8 | Automated static and browser tests, traceability table | AC-01–AC-12 | Must | 3 | 2 | Done |
| 9 | Agentic code review and corrections | NFR-03/05/07 | Must | 2 | 2 | Done |
| 10 | `.htaccess`: HTTPS, CSP, security headers, 404 | US-08, US-09, NFR-05 | Must | 1 | 2 | Done |
| 11 | Deployment to InfinityFree, deployed-site tests, launch evidence | US-09, AC-11 | Must | 2 | 3 | Done (6 Dec, https://zhakhongir.site.je) |
| 12 | Manual user test with another person | NFR-02 | Must | 1 | 3 | Owner action |
| 13 | Light/dark theme | FR-11 | Should | 1 | 2 | Done |
| 14 | Uzbek as the native-language option | brief: native language | Could | 2 | 2 | Done |
| 15 | Fade-in animations | brief: enhancements | Could | 1 | 2 | Done |
| 16 | Authentication or private photo area | — | Won't (this release) | – | – | Excluded (no cosmetic login) |
| 17 | Blog, CMS, analytics | — | Won't | – | – | Excluded |

## Iterations

| Iteration | Dates (2026) | Goal | Output | Checkpoint |
|---|---|---|---|---|
| 1. Plan and design | 4 Dec, morning | Fixed scope, approved requirements and design | `requirements.md`, `privacy-ethics.md`, `design.md`, diagrams, wireframes, `en.json` | CP-01 Requirements approval, CP-02 Design approval |
| 2. Build and verify | 4 Dec | Working 4-language site that passes all automated tests | v0.1 (AI-generated) → v0.2 (layout fixes) → v0.3 (test, review and translation fixes) | CP-03 Prototype review, CP-04 Quality review |
| 3. Launch | 5–6 Dec | Public HTTPS site with evidence | Deployed release, screenshots, `04_Demo.txt`, tag `v1.0.0` | CP-05 Launch review |

## What changed after each checkpoint

The "Teacher comments" column must contain only what the teacher actually said at the meeting. The "Changes made" column records the changes we made after the review against that checkpoint's criteria.

| Checkpoint | Changes made | Teacher comments |
|---|---|---|
| CP-01 Requirements | The baseline at version 1.0 had no Uzbek, so Uzbek was added as the native-language option. "Languages I speak" was removed from the Home facts because it was not verified. A false "seat selection" claim was removed from the cinema project. The copyright item was reworded from "submitted" to "preparing an application". | |
| CP-02 Design | Decided on static pages for each language instead of client-side translation (D-01), which fixes `lang` and metadata on every URL. Chose a `mailto:` form because InfinityFree has no `mail()` (D-03). Dropped the personal photo (D-05). | |
| CP-03 Prototype | v0.1 defects found during visual review: the `h1` touched the header (D-03, CSS specificity), and the header wrapped into three uneven rows on mobile and desktop (D-04). Both fixed in v0.2. The build now skips `TODO(owner)` items, and the release gate fails if any remain. | |
| CP-04 Quality | Accepted, corrected and rejected review findings are listed in `docs/review.md`. Translation corrections came from E07. Test defects are listed in `docs/test-evidence.md`. | |
| CP-05 Launch | 6 Dec: owner content added (DEF-01 closed). Photos first kept off the site (no recorded consent); after the owner confirmed consent, 4 photos added with metadata stripped (D-05b, T23). (Record hosting issues, for example SSL issuance time or missing headers, and any fixes.) | |
