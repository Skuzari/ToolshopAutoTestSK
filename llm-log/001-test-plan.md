# Session 001 – Test plan

- Date: 2026-12-04 (Asia/Jerusalem)
- Tool: Claude (Claude Sonnet 5.5), agent session with access to the local repository
- Led to: the commit that adds this file together with `TEST_PLAN.md` (its message references this log)

## Prompt 1 (unedited)

````text
hi I'm Interviewing for a QA Automation engineer role and got a home task to create a basic automation and testing infrastructure for a web app called toolshop. this is the app info:
Toolshop is a free, publicly hosted practice application with a web interface and a REST API. 
Resource Link
Web application https://practicesoftwaretesting.com
API documentation (Swagger) https://api.practicesoftwaretesting.com/api/documentation

I created a public Git repository : https://github.com/Skuzari/ToolshopAutoTestSK
there is a basic principle i must follow while using you: Keep a prompt log. Store your prompts in a folder called llm-log/ in your repository. Please keep
them unedited, including the ones that did not work or led you in the wrong direction; those are often the most interesting. For each prompt or session, note which commit it led to (a commit hash, or a
reference to the log file in your commit message, either works). If you used an agent or an IDE
assistant, an export or a copy of the session is fine.
Keep your full commit history. Commit as you go, in reasonably small steps, and please do not
squash or rewrite history before submitting. We would rather see the real path you took than a tidy
one. 

We are going to build this testing infrastructure together. for the first Phase we are goig to build a TEST_PLAN.md file and commit it to the repo. the file should cover the following sections:  risks, scope and layers, out of scope and the overall approach. I'll explain the sections:

for the TEST_PLAN.MD:

1. Risks (ordered by risk level):
   1. Fails in check-out or payments- a problem in this area means no profit to the company- direct financial loss.
   2. Cart issues, wrong prices, total or invoices- direct financial loss and costumer trust.
   3. Authorization issue - risk for data leakage between users.
   4. Registration\login fails - costumers unable to reach their account or order history.
   5. Searching\filtering\pagination issues- costumer may find it hard to reach products.
   6. "Secondary features" - favorites, admin features, contact form - low impact on costumer experience.

2. Scope and layers: 

principle: Bussiness logic is verified through API, costumer's experience through browser and test setup state through API.

1. Purchase flow - UI and API - most critical path! must work as a user experience it.
2. Prices, totals and invoices - API - precise fast assertions on data.
3. Authorization - API - precise assertions, the UI not necessarily verify it correctly.
4. Registration and login - API and UI - API for data validation, UI for user flow experience validation.
5. Cart - API and UI - API to change cart datat (add\update\delete), UI to verify what user see.
6. Catalogue - API and UI - data combinations are cheapers at the API layer.


3. Test sets:
   1. Sanity - on every push. UI- full purchase flow, login, search, open product, add to cart. API - health check, authentication, product list, cart creation.
   2. Progression - every PR, nightly (starts at midnight), on demand. UI - filtering, sorting, cart and totals, registration validation, check out as a guest (unregistered user). API - edge cases and negative inputs, authorization, cart actions, invoices, pagination, sorting, searching.
4. Out of scope:
   1. Performance and load testing - not allowed in this task.
   2. Visual regression - low value for high maintenance cost.
   3. cross browsers testing - currently only for chromium for fast and precse testing.
   4. accessibility - important but require dedicated effort.
   5.  Admin features - not enough effect for customer's experience.
   6. third party features - not in control of our team.
5. Overall approach:
   1. Tools I want to use : Python, Pytest, pytest-playwright, pytest-xdist, httpx, Allure, GitHub Actions, GitHub Pages.
   2. Design: 
      1. A thin API client per domain, page objects only for pages under tests (shared pages and context for session fixture scope to reduce runtime and resources)
      2. pytest markers for sanity and progression - easy to read for other engineers.
      3. Environment URLs come from configuration, same suite runs against any environments.
      4. tests written in AAA and POM approaches no multiple asserts per test and no conditional asserts.
   3. Isolation and test data:
      1. Each test creates its own user and cart with unique data.
      2. No hardcoded IDs, prices or product names; data is read at runtime.
      3. No secrets in the repository; credentials are generated during the run.
   4. Reliability:
      1. At most 4 parallel workers across the whole pipeline (task limitation. do NOT override it!).
      2. No fixed sleeps; rely on Playwright auto-waiting and explicit conditions.
      3. A health check fails the run early with a clear message if the site is unavailable- do not waste time on testing while site is down.
      4. Retries do not hide failures; any retried test is reported as flaky and needs to be debugged.
      5. Confirmed application bugs are marked `xfail(strict=True)` with a description
   5. Reporting:
      1. Allure report with run history, published to GitHub Pages, including on failed runs (make sure to add to CI run: always and not crash test for a fail).
      2. Publishing is serialized so concurrent runs do not overwrite history.
      3. The whole pipeline must complete within 5 minutes.




I want you now to build a test plan md file as requested and following all these notes. I want to commit it to the repo and link the chat log to this commit.
````

## Outcome

- Created `TEST_PLAN.md` from the notes above: spelling and wording cleaned up, content arranged into tables and lists.
- Additions made by the assistant, not in the prompt:
  - "Israel time" for the nightly midnight run.
  - "Browser state is reset between tests", to reconcile the session-scoped shared context with per-test isolation.
- The prompt above was copied into this file by the assistant from the chat.
