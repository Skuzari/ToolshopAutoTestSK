# ToolshopAutoTestSK

Automated API and UI tests for [Toolshop](https://practicesoftwaretesting.com), written in Python with Pytest and Playwright.

- **Dashboard:** https://skuzari.github.io/ToolshopAutoTestSK/
- **Test plan:** [TEST_PLAN.md](TEST_PLAN.md) (risks, scope, approach and what changed)
- **Prompt log:** [llm-log/](llm-log/)

## 1. Local setup and run (Windows)

Requires Python 3.10 or newer. In PowerShell, from the repository root:

```powershell
python scripts/setup_env.py
.venv\Scripts\activate
```

### Against the public site (default)

```powershell
pytest                      # all tests, 4 workers
pytest -m sanity            # sanity only
pytest -m progression       # progression only
pytest tests/api            # API only
pytest tests/ui             # UI only (add --headed to see the browser)
```

Note that these runs create test users, and some API tests create orders, on the public site.

### Against a private copy (requires Docker Desktop)

Start the copy and point the tests at it:

```powershell
python scripts/start_toolshop.py
$env:TOOLSHOP_WEB_URL = "http://localhost:4200"
$env:TOOLSHOP_API_URL = "http://localhost:8091"
```

```powershell
pytest                      # all tests
pytest -m sanity            # sanity only
pytest -m progression       # progression only
pytest tests/api            # API only
pytest tests/ui             # UI only
```

Stop the copy and return to the public site:

```powershell
docker compose -f ci/toolshop/docker-compose.yml down --volumes
Remove-Item Env:TOOLSHOP_WEB_URL, Env:TOOLSHOP_API_URL
```

### Replaying random data

The seed is printed at the top and bottom of each run:

```powershell
pytest --seed=123456        # or set TOOLSHOP_SEED
```

## 2. Dashboard

The Allure report with run history is at **https://skuzari.github.io/ToolshopAutoTestSK/**. It is published after CI runs, also when tests fail.

## 3. Key design decisions

| # | Decision | Reason |
|---|----------|--------|
| 1 | API for business logic and test setup, UI for user flows | API checks are fast and precise, while the browser verifies what the customer actually experiences. |
| 2 | AAA and POM approaches | Arrange-Act-Assert makes each test easy to read and diagnose. Page objects keep selectors in one place, so a UI change is fixed once. |
| 3 | Backend and frontend tests are separate | They can run on their own, and a failure points quickly to the affected layer. |
| 4 | Thin API clients and page objects | They only wrap requests and UI actions, so the expected behavior stays visible in the tests. |
| 5 | Test isolation | Each test gets a new browser context and creates the users and carts it needs, so tests can run in parallel without sharing state. Sharing the browser itself is faster and lighter. |
| 6 | Order interception | UI checkout runs the full flow without placing an order. Trade-off: the server's handling of that final request isn't covered by the UI tests. |
| 7 | Seeded random data | Random picks widen coverage, and the seed lets a retry or replay use the same picks, as long as the catalogue is unchanged. |
| 8 | Independent price calculation | Expected totals are calculated by the test code, so the server's math isn't used to verify itself. |
| 9 | At most 4 workers and 10 UI tests, enforced in code | These are task limits, so breaking them stops the run instead of relying on memory. |
| 10 | One retry with flaky reporting | A retry absorbs temporary failures but keeps them visible. Currently a test that fails twice is also labeled flaky. |
| 11 | Private Toolshop copy in CI | The public site returns 403 to GitHub runners, and we chose not to bypass it. The public deployment therefore isn't tested in CI. |
| 12 | Allure history on GitHub Pages | It's free, opens without login, and shows the latest failures along with trends across runs. |
| 13 | Playwright traces uploaded as CI artifacts | UI failures are quicker to debug, and traces are kept only for failed attempts, which saves time and space. |

## CI

| Event | Test set |
|-------|----------|
| Push | sanity |
| Pull request, nightly (00:00 Israel time) | progression |
| Manual run | progression, sanity or all |

Each run starts Toolshop's published Docker images (sprint5, tag 2.5) with a freshly seeded database. To open a trace from the `playwright-traces` artifact: `playwright show-trace trace.zip`.

The report is public, so generated passwords and tokens are masked in console output, Allure results and traces (`utils/masking.py`). Screenshots are not edited; password fields show as dots.

## Layout

| Path | Content |
|------|---------|
| `config/` | Environment settings |
| `api/` | One thin client per API domain |
| `pages/` | Page objects |
| `utils/` | Test data, product selection, price calculation, order interception, masking |
| `tests/api/`, `tests/ui/` | Tests, one file per area |
| `tests/conftest.py` | Health check, run guards, flaky reporting, shared fixtures |
| `scripts/` | Local setup, private Toolshop startup, result masking |
| `ci/toolshop/` | Docker setup of the private Toolshop copy |

## 4. Directions I didn't finish

1. `test_postcode_not_matching_the_country_is_rejected` failed in CI (201 instead of 422) but passed in my local run. Next: reproduce against both, then fix it, or mark it `xfail(strict=True)` for the confirmed environment, with a description.
2. UI tests don't cover the server handling the final order from the browser.
3. API tests still create orders; there is no staging environment or production guard yet.
4. CI doesn't cover the public deployment, Cloudflare or version differences.
5. Sanity and progression share one report history, so trends mix two test counts. Next: separate reports.
6. UI registration covers only the empty form and one successful case. Field validation is mainly in the API tests.
7. A staging environment of the site, to check UI orders without the risk of buying a product or changing the site.

## 5. Time spent

About 4.5 hours:

| Work | Time |
|------|------|
| Test plan | 1 hour |
| Test suite, GitHub workflow and dashboard | 3 hours |
| Wrap-up and README | 0.5 hour |
