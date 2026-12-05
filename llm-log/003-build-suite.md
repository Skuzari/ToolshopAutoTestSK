# Session 003 – Build the test suite

- Date: 2026-12-05 (Asia/Jerusalem)
- Tool: Claude (Claude Sonnet 5.5), continuation of sessions 001–002
- Led to: the commits whose messages reference this log (framework, API tests, UI tests, CI)

## Prompt 1 (unedited)

````text
now we'll start to build the suite. there are a few constraints we must follow:
At most 10 browser (UI) tests in total, across both sets. Each case counts, including each
variation of a data-driven UI test. Choose them carefully.
• API tests are not limited in number, but your complete pipeline (both sets) must finish within 5
minutes on a standard GitHub-hosted runner.
• Tests must run in parallel (up to 4 workers).
• No credentials, tokens or other secrets may be committed to the repository.


start building the suite according to the test plan md file we created. make sure to include:

* python scripts for setup and test files for both the API (backend) and the UI (frontend). make sure that you follow the AAA and POM aproaches! I want the BE and FE tests in different files- not all tests in the same script.
* conftest for test configuration and setups.
* pytest.ini 
* requirements txt file with all the python repos required
* CI YML file that matches the requirements in the tetplan file.
````

## What the assistant did

- Read the live Swagger document, sent read-only requests to the live API and inspected the live UI in a browser.
- Read the public Toolshop source (`testsmith-io/practice-software-testing`, `sprint5`) for validation rules, status codes and selectors.
- Tried to build Toolshop locally to run the suite against it; the assistant's sandbox denied that action, and it was not retried.

## Verification status at the time of these commits

- Done: test collection (81 tests: 11 sanity, 70 progression; 10 UI), fixture resolution (`--setup-plan` against a local stub), static checks (one assertion per test, no `if` inside tests, pyflakes, workflow YAML parses), 5-worker run is refused.
- **Not done: no test has been executed against a running Toolshop.** The assistant's shells cannot reach the site. Expect fixes after the first real run.
- The desktop bridge refused to write `.github/workflows/tests.yml` (protected location). The workflow was saved as `ci/tests.yml` for the repository owner to move.
