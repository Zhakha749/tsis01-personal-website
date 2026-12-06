# Requirements Baseline — Personal Website (TSIS #01)

Owner: Zhakhongir Shakarbekov · KBTU · Information Systems · Version 1.1 (after Checkpoint #01)

## 1. Context

| Item | Definition |
|---|---|
| Purpose | A truthful, multilingual personal website that presents the owner's education, learning, activities, projects and plans, built through a documented vibe-coding workflow. |
| Target audience | (1) Course teacher and teaching assistants (assessment); (2) classmates and KBTU staff; (3) future internship employers, exchange-programme coordinators and clients of the owner's projects; (4) Kazakh-, Russian-, English- and Uzbek-speaking visitors on phones and laptops. |
| User goals | Find out quickly who the owner is; read about education and skills in their own language; see real projects and the owner's role; contact the owner without a phone number being exposed. |
| In scope | 7 public pages × 4 languages (Kazakh, Russian, English + Uzbek as native-language option), responsive layout, language switcher on every page, light/dark theme, client-side validated contact form, custom 404, HTTPS on InfinityFree. |
| Constraints | Free InfinityFree hosting and free subdomain only (no purchases); free AI tokens only; individual work; deadline 06 Dec 2026 23:59; static hosting (no paid email/SMTP); no personal identifiers published. |
| Exclusions | Authentication and private areas (not implemented, so no cosmetic login page); blog/CMS; analytics, cookies and trackers; server-side storage of messages; photographs of people without consent; grades and documents. |

## 2. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | AI generates fabricated or exaggerated claims about the owner | High | High | Content written by owner in JSON; agent forbidden to invent facts; manual review of every line |
| R-02 | Oversharing personal data (phone, ID, address) | Medium | High | Privacy classification table; automated privacy scan in test suite |
| R-03 | Poor or machine-like Kazakh/Russian/Uzbek translations | Medium | High | Owner review + separate AI translation review; consistent glossary |
| R-04 | InfinityFree limitations (SSL issuance delay, no mail(), file-count limits) | Medium | Medium | Static site, mailto-based form, documented manual SSL step |
| R-05 | Deadline pressure | Medium | Medium | Two short iterations with prioritized backlog |
| R-06 | Unused/insecure generated code or dependencies | Medium | Medium | Zero runtime dependencies; agentic review; automated checks |

## 3. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-01 | The Home page shows the owner's name, university, programme, a short introduction and a clearly visible language selector. | Must |
| FR-02 | The Education page presents KBTU, the school/faculty, the major (Information Systems), study years and the previous high school. | Must |
| FR-03 | The Learning page lists completed and current subjects, each with an accurate one-sentence description. | Must |
| FR-04 | The Activities page presents hobbies, achievements and extracurricular activities. | Must |
| FR-05 | The Projects page presents projects with the owner's role, technologies and status; external links appear only when safe to publish. | Must |
| FR-06 | The Plans page presents future study and career plans. | Must |
| FR-07 | The Contact page provides a professional contact method, a contact form with client-side validation that composes an e-mail in the visitor's mail app (nothing stored on a server), and a short privacy statement. | Must |
| FR-08 | Every page offers switching between Kazakh, Russian, English and Uzbek; switching keeps the visitor on the same page and the choice is remembered for the next visit. | Must |
| FR-09 | Every page has the same primary navigation that marks the current page; on small screens it collapses into an accessible menu button. | Must |
| FR-10 | Every page has a localized title, meta description, correct `lang` attribute and `hreflang` alternates. | Must |
| FR-11 | Visitors can toggle a light or dark theme; the default follows the operating-system preference. | Should |
| FR-12 | Unknown URLs show a custom multilingual 404 page with links back to the Home page. | Should |

## 4. Non-functional requirements

| ID | Category | Requirement (measurable) |
|---|---|---|
| NFR-01 | Responsiveness | Layout works from 320 px to 1920 px width with no horizontal scrolling; tested at 375 px and 1366 px. |
| NFR-02 | Usability | Any main page is reachable in one click/tap from the navigation (two on mobile: menu + link); language switching takes at most two interactions. |
| NFR-03 | Accessibility | Targets WCAG 2.1 AA: semantic landmarks, one `h1` per page, skip link, alternative text for every image, text contrast ≥ 4.5:1, full keyboard operation with visible focus, `prefers-reduced-motion` respected. |
| NFR-04 | Privacy | No phone number, home address, ID numbers, grades or documents are published; no cookies, analytics or third-party requests. |
| NFR-05 | Security | HTTPS enforced by redirect; no secrets in the repository; form input validated and never inserted as HTML; security headers (CSP, X-Content-Type-Options, Referrer-Policy, X-Frame-Options) set in `.htaccess`. |
| NFR-06 | Performance | Each page transfers < 150 KB in total and makes zero external requests; no build-time or runtime dependencies to download. |
| NFR-07 | Maintainability | Content lives in one JSON file per language, separate from templates and CSS; one build command; automated checks run with one command; conventions documented in README.md and AGENTS.md. |
| NFR-08 | Compatibility | Works in current Chrome, Edge, Firefox and Safari; reading and language switching work with JavaScript disabled. |
| NFR-09 | Internationalization | UTF-8 everywhere; Kazakh letters (ә ғ қ ң ө ұ ү һ і) and Cyrillic render correctly on the deployed site; identical page structure and terminology across languages. |

## 5. User stories and acceptance criteria

| Story | Acceptance criteria (Given / When / Then) | Traces to |
|---|---|---|
| **US-01** As a teacher, I want to see who the student is from the Home page, so that I can identify the work quickly. | **AC-01** Given the Home page in any language, when it loads, then the owner's name, KBTU and the programme are visible in the first screen and the page has exactly one `h1`. | FR-01 |
| **US-02** As a Kazakh-speaking visitor, I want to change the language on any page and stay where I am, so that I do not get lost. | **AC-02** Given any page in English, when I choose "Қазақша", then the same page opens in Kazakh with `lang="kk"` and fully Kazakh navigation. **AC-03** Given I chose a language before, when I open the site root again, then I am taken to that language. | FR-08, FR-10 |
| **US-03** As a mobile visitor, I want comfortable navigation on my phone, so that I can read every section. | **AC-04** Given a 375 px wide screen, when I open the menu, then all 7 pages are reachable and the page does not scroll horizontally. | FR-09, NFR-01 |
| **US-04** As an employer, I want to see real projects and the owner's role, so that I can judge practical skills. | **AC-05** Given the Projects page, when I read a project card, then it shows role, technologies and status, and every external link points to a public resource and opens with `rel="noopener noreferrer"`. | FR-05 |
| **US-05** As a visitor, I want to send a message without needing the owner's phone number, so that I can get in touch safely. | **AC-06** Given empty or invalid fields, when I press Send, then a localized error appears next to each invalid field and focus moves to the first one. **AC-07** Given valid input, when I press Send, then my e-mail app opens with a prefilled subject and body and nothing is stored on the server. | FR-07, NFR-05 |
| **US-06** As a keyboard or screen-reader user, I want to operate the whole site, so that I am not excluded. | **AC-08** Given any page, when I press Tab, then the first focusable element is the skip link, every control is reachable with a visible focus ring and every image has alternative text. | NFR-03 |
| **US-07** As the owner, I want no private identifiers to be published, so that my privacy is protected. | **AC-09** Given the built site, when it is scanned for phone numbers, the student ID and address terms, then nothing is found. | NFR-04 |
| **US-08** As a visitor with a broken link, I want a helpful error page, so that I can continue browsing. | **AC-10** Given a URL that does not exist, when it is requested, then the custom 404 page appears with links to the Home page in all languages. | FR-12 |
| **US-09** As any visitor, I want a secure connection, so that the site cannot be tampered with in transit. | **AC-11** Given the `http://` address, when it is opened, then the browser is redirected to `https://` and the certificate is valid. | NFR-05 |
| **US-10** As a search engine or link preview, I want correct metadata, so that the page is described in the right language. | **AC-12** Given any page, when its `<head>` is read, then the title and description are in the page language, `charset` is UTF-8 and `hreflang` links exist for all four languages. | FR-10, NFR-09 |
