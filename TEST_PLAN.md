# Toolshop – Test Plan

Basic test and automation infrastructure for [Toolshop](https://practicesoftwaretesting.com), a publicly hosted practice application with a web interface and a REST API ([Swagger](https://api.practicesoftwaretesting.com/api/documentation)).

## 1. Risks (ordered by risk level)

| # | Risk | Impact |
|---|------|--------|
| 1 | Check-out or payment failures | Direct financial loss: no sales means no profit |
| 2 | Cart issues, wrong prices, totals or invoices | Direct financial loss and loss of customer trust |
| 3 | Authorization issues | Data leakage between users |
| 4 | Registration or login failures | Customers cannot reach their account or order history |
| 5 | Search, filtering or pagination issues | Customers may struggle to find products |
| 6 | Secondary features (favorites, admin features, contact form) | Low impact on customer experience |

## 2. Scope and layers

**Principle:** business logic is verified through the API, the customer's experience through the browser, and test state is set up through the API.

| Area | Layer | Rationale |
|------|-------|-----------|
| Purchase flow | UI + API | The most critical path; it must work as a user experiences it |
| Prices, totals and invoices | API | Precise, fast assertions on data |
| Authorization | API | Precise assertions; the UI does not necessarily verify it correctly |
| Registration and login | UI + API | API for data validation, UI for the user flow |
| Cart | UI + API | API to change cart data (add, update, delete), UI to verify what the user sees |
| Catalogue | UI + API | Data combinations are cheaper to cover at the API layer |

## 3. Test sets

| Set | Trigger | UI | API |
|-----|---------|----|-----|
| Sanity | Every push | Full purchase flow (including add to cart), login, search, open product | Health check, authentication, product list, cart creation |
| Progression | Every PR, nightly (starts at midnight, Israel time), on demand | Filtering, sorting, cart and totals, successful registration, registration validation, guest (unregistered) check-out | Edge cases and negative inputs, authorization, cart actions, invoices, pagination, sorting, searching |

## 4. Out of scope

| Item | Reason |
|------|--------|
| Performance and load testing | Not allowed in this task |
| Visual regression | Low value for a high maintenance cost |
| Cross-browser testing | Chromium only, for fast and precise testing |
| Accessibility | Important, but requires a dedicated effort |
| Admin features | Not enough effect on the customer experience |
| Third-party features | Not in the team's control |

## 5. Overall approach

### 5.1 Tools

Python, Pytest, pytest-playwright, pytest-xdist, httpx, Allure, GitHub Actions, GitHub Pages.

### 5.2 Design

- A thin API client per domain.
- Page objects (POM) only for pages under test.
- The browser is shared at session scope (one per parallel worker) to reduce runtime and resources; every test gets a new browser context, so no state carries over between tests.
- `sanity` and `progression` pytest markers, so the sets are easy to read for other engineers.
- Environment URLs come from configuration; the same suite runs against any environment.
- CI runs against a private copy of Toolshop (the published sprint5 Docker images, freshly seeded in each run), because the public site's Cloudflare protection blocks GitHub-hosted runners with 403. The suite does not try to bypass it. Not covered in CI: the public deployment itself (Cloudflare, hosting, possible version differences).
- Tests follow Arrange-Act-Assert (AAA), with no multiple asserts per test and no conditional asserts.

### 5.3 Isolation and test data

- Each test creates its own user and cart with unique data.
- UI checkout tests never place an order: the order request is intercepted in the browser, the test asserts what the application tried to order, and for a logged-in user checks through the API that nothing was saved.
- Random picks come from a per-run seed, so retries and replays use the same data.
- API invoice and authorization tests do create real orders (cash on delivery, fresh test users). This is accepted only because Toolshop is a practice application in an exercise task.
- For a real store (not implemented here): two environments, with order-creating tests run against a staging copy of the store, and a guard so they cannot hit production by accident.
- No hardcoded IDs, prices or product names; data is read at runtime.
- No secrets in the repository; credentials are generated during the run.
- Generated passwords and tokens are masked in console output, Allure results and Playwright traces, because the report is public.

### 5.4 Reliability

- **At most 4 parallel workers across the whole pipeline.** This is a task limitation and must not be overridden.
- No fixed sleeps; rely on Playwright auto-waiting and explicit conditions.
- A health check fails the run early, with a clear message, if the site is unavailable.
- Retries do not hide failures: any retried test is reported as flaky and must be debugged.
- Confirmed application bugs are marked `xfail(strict=True)` with a description.

### 5.5 Reporting

- Allure report with run history, published to GitHub Pages.
- The report is generated and published even when tests fail (CI steps run with `always()`); a test failure must not prevent reporting.
- Publishing is serialized, so concurrent runs do not overwrite history.
- The whole pipeline must complete within 5 minutes.

## 6. What changed

| # | What changed | Why |
|---|--------------|-----|
| 1 | **Browser isolation:** from a shared page and context with state reset, to a shared browser with a new context per test. | Real isolation between tests. |
| 2 | **CI target:** from the public site to a private Docker copy of Toolshop. | GitHub-hosted runners got 403, likely from Cloudflare bot protection. I chose not to bypass it. Trade-off: the public deployment isn't tested in CI. |
| 3 | **UI checkout:** from placing real orders to intercepting the order request. The tests assert what the application tried to order, and the logged-in test also checks that nothing was saved. | UI tests don't buy anything. |
| 4 | **API invoice and authorization tests** still create real orders. | Accepted only because this is a practice application. A real store needs a staging environment and a production guard. |
| 5 | **UI test selection:** added successful registration and removed the standalone add-to-cart test. | The purchase flow already covers adding to the cart, and the limit is 10 UI tests. |
| 6 | **Random data:** made repeatable with a per-run seed. | A retry can't hide a data-dependent bug by picking different data. |
| 7 | **Category filter test:** picks only storefront-visible products and fails on an empty expectation. | It can't pass by comparing two empty lists. |
