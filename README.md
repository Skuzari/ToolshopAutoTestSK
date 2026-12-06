# ToolshopAutoTestSK

Automated API and UI tests for [Toolshop](https://practicesoftwaretesting.com). See [TEST_PLAN.md](TEST_PLAN.md) for risks, scope and approach, and `llm-log/` for the prompt log.

## Setup (Windows)

Requires Python 3.10 or newer.

```powershell
python scripts/setup_env.py
.venv\Scripts\activate
```

## Run

```powershell
pytest                      # everything, 4 workers
pytest -m sanity
pytest -m progression
pytest tests/api            # API only
pytest tests/ui --headed    # UI only, visible browser
pytest -n 0 -k invoice      # no parallelism, for debugging
```

To target another environment, set `TOOLSHOP_WEB_URL` and `TOOLSHOP_API_URL` (locally as environment variables, in CI as repository variables).

Locally the default is the public site. To run against a private copy instead (needs Docker Desktop):

```powershell
python scripts/start_toolshop.py
$env:TOOLSHOP_WEB_URL = "http://localhost:4200"
$env:TOOLSHOP_API_URL = "http://localhost:8091"
pytest
docker compose -f ci/toolshop/docker-compose.yml down --volumes
```

## Checkout does not buy

The UI checkout tests run the whole flow up to the confirmation screen, but `utils/order_interceptor.py` answers the order request inside the browser. The server's handling of that final request is therefore not covered by the UI tests.

## Reproducing random data

Products and addresses are picked at random from a per-run seed, shown at the top and bottom of the output and attached in Allure. A retry makes the same picks. To replay a run:

```powershell
pytest --seed=123456        # or set TOOLSHOP_SEED
```

A replay gives the same picks as long as the catalogue contents are unchanged.

## Layout

| Path | Content |
|------|---------|
| `config/` | Environment settings |
| `api/` | One thin client per API domain |
| `pages/` | Page objects |
| `utils/` | Test data, product selection, expected price calculation |
| `tests/api/`, `tests/ui/` | Tests, one file per area |
| `tests/conftest.py` | Health check, run guards, flaky reporting, shared fixtures |
| `ci/toolshop/` | Docker setup of the private Toolshop copy used by CI |

## Rules enforced by the suite

- At most 4 parallel workers.
- At most 10 UI tests across both sets.
- Every test is marked `sanity` or `progression`.
- A failed test is retried once and listed as **FLAKY**.
- Confirmed application bugs are marked `xfail` (strict) with a description.

## Credentials in reports

Test passwords and tokens are generated during the run, and the report is public, so they are masked:

- they are wrapped in `Secret`, whose printed form is `***`;
- tracebacks and captured output are masked before they are printed;
- Allure result files and Playwright traces are masked at the end of the run, and again by CI before any upload.

Screenshots are not edited; the browser already shows password fields as dots. Masking matches the formats this suite generates (its passwords, JSON Web Tokens, bearer headers). A new kind of secret needs a new pattern in `utils/masking.py`.

## CI and report

When a UI test fails, also on an attempt that passes on retry, its Playwright trace is kept in `test-results/` and uploaded by CI as the `playwright-traces` artifact. To open one: `playwright show-trace trace.zip`.

CI does **not** test the public site. It is served through Cloudflare, which answers GitHub-hosted runners with 403, and the suite does not try to get past that check. Instead, each run starts Toolshop's published Docker images (sprint5, tag 2.5) inside the job with a freshly seeded database. Results can differ from the public site if it runs another version, and Cloudflare and hosting problems are not covered.

| Event | Test set |
|-------|----------|
| Push | sanity |
| Pull request, nightly (00:00 Israel time) | progression |
| Manual run | progression, sanity or all |

The Allure report with history is pushed to the `gh-pages` branch, also when tests fail. One-time setup after the first run: **Settings → Pages → Deploy from a branch → `gh-pages` / root**.
