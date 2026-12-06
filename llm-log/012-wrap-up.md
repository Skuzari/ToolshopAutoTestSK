# Session 012 – Wrap-up: test plan changes and README

- Date: 2026-12-06 (Asia/Jerusalem)
- Tool: Claude (Claude Sonnet 5.5), continuation of session 011
- Led to: the commit that adds this file

An earlier, interrupted attempt at this prompt is recorded in session 010.

## Prompt 1 (unedited)

````text
done it already. 
Now for the wrap up part (last part).
In TEST_PLAN.md, new section "What changed" (each item: what changed and why):

1. Browser isolation: from a shared page and context with state reset, to a shared browser with a new context per test, for real isolation.
2. CI target: from the public site to a private Docker copy of Toolshop, because GitHub-hosted runners got 403 (likely Cloudflare bot protection). I chose not to bypass it. Trade-off: the public deployment isn't tested in CI.
3. UI checkout: from placing real orders to intercepting the order request, so UI tests don't buy anything. They assert what the app tried to order, and the logged-in test also checks that nothing was saved.
4. API invoice and authorization tests still create real orders, accepted only because this is a practice app. For a real store: staging environment plus a production guard.
5. UI test selection: added successful registration and removed the standalone add-to-cart test, which the purchase flow covers, to stay within 10 UI tests.
6. Random data: made repeatable with a per-run seed, so a retry can't hide a data-dependent bug by picking different data.
7. Category filter test: picks only storefront-visible products and fails on an empty expectation, so it can't pass by comparing two empty lists.


Create a README.md which must include:

1. Local setup on Windows, and commands for all tests, sanity only, progression only, API only and UI only; against the public site and against the private copy.
2. Dashboard: https://skuzari.github.io/ToolshopAutoTestSK/
3. Key design decisions, briefly, with the reason for each:
   1. API for business logic and test setup, UI for user flows - API checks are fast and precise, while the browser verifies what the customer actually experiences.
   2. AAA and POM aproaches - Arrange-Act-Assert makes each test easy to read and diagnose. page objects keep selectors in one place, so a UI change is fixed once.
   3. distinguish between BE and FE testing - frontend and backend tests can run on their own, and a failure points quickly to the affected layer.
   4. thin API clients and page objects - they only wrap requests and UI actions, so the expected behavior stays visible in the tests
   5. test isolationeach test gets a new browser context and creates the users and carts it needs, so tests can run in parallel without sharing state. browser sharing are faster and less heavy for the tests.
   6. order interception - UI checkout runs the full flow without placing an order. the trade-off is that the server's handling of that final request isn't covered by the UI tests.
   7. seeded random data - random picks widen coverage, and the seed lets a retry or replay use the same picks, as long as the catalogue is unchanged.
   8. independent price calculation - expected totals are calculated by the test code, so the server's math isn't used to verify itself.
   9. at most 4 workers and 10 UI tests enforced in code - these are task limits, so breaking them stops the run instead of relying on memory.
   10. one retry with flaky reporting - a retry absorbs temporary failures but keeps them visible. currently a test that fails twice is also labeled flaky.
   11. private Toolshop copy in CI - the public site returns 403 to GitHub runners, and we chose not to bypass it. the public deployment therefore isn't tested in CI.
   12. Allure history on GitHub Pages - it's free, opens without login, and shows the latest failures along with trends across runs.
   13. playwright traces uploaded as artifacts by CI - for more efficient debug UI failures, saves time and space (only on failures).
4. "Directions I didn't finish":
   1. test_postcode_not_matching_the_country_is_rejected failed in CI (201 instead of 422) but passed in my local run. Next: reproduce against both, then fix or mark xfail(strict=True) for the confirmed environment, with a description.
   2. UI tests don't cover the server handling the final order from the browser.
   3. API tests still create orders; no staging or production guard yet.
   4. CI doesn't cover the public deployment, Cloudflare or version differences.
   5. Sanity and progression share one report history, so trends mix two test counts. Next: separate reports
   6. UI registration covers only the empty form and one successful case. field validation is mainly in the API tests.
   7. creating a staging environment of the site to check UI orders without risking buying a product or changing the site.
5. Time spent, about 4.5 hours: 1 hour on the test plan, 3 hours on the suite, GitHub workflow and dashboard, 0.5 hour on wrap up and README.
````

## Outcome

- `TEST_PLAN.md`: new section 6, "What changed".
- `README.md`: rewritten with the requested contents; typos in the dictated text corrected.
- Removed `ci/tests.yml`, a leftover copy identical to `.github/workflows/tests.yml`.
