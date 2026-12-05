# Session 010 – Playwright traces in CI

- Date: 2026-12-06 (Asia/Jerusalem)
- Tool: Claude (Claude Sonnet 5.5), continuation of session 009
- Led to: the commit that adds this file, and the owner's following commit that updates `.github/workflows/tests.yml`

## Prompt 1 (unedited, interrupted by the owner before any change was made)

````text
now for the wrap up part (last part).
In TEST_PLAN.md, new section "What changed" (each item: what changed and why):
1. Browser isolation: from a shared page and context with state reset, to a shared browser with a new context per test, for real isolation.
2. CI target: from the public site to a private Docker copy of Toolshop, because GitHub-hosted runners got 403 (likely Cloudflare bot protection). I chose not to bypass it. Trade-off: the public deployment isn't tested in CI.
3. UI checkout: from placing real orders to intercepting the order request, so UI tests don't buy anything. They assert what the app tried to order, and the logged-in test also checks that nothing was saved.
4. API invoice and authorization tests still create real orders, accepted only because this is a practice app. For a real store: staging environment plus a production guard.
5. UI test selection: added successful registration and removed the standalone add-to-cart test, which the purchase flow covers, to stay within 10 UI tests.
6. Random data: made repeatable with a per-run seed, so a retry can't hide a data-dependent bug by picking different data.
7. Category filter test: picks only storefront-visible products and fails on an empty expectation, so it can't pass by comparing two empty lists.
````

## Prompt 2 (unedited)

````text
In the CI YAML file, I don't see a playwright traces artifacts uploaded when a UI test fails. add it
````

## Outcome

- `pytest.ini` already recorded traces (`--tracing=retain-on-failure`, output in `test-results/`); only the upload was missing.
- `ci/tests.yml`: the current workflow plus an "Upload Playwright traces" step, and the pending change of the test job timeout from 4 to 3 minutes. The owner moves it into `.github/workflows/`.
- Checked with a throwaway test project: traces are kept for failed tests and for a failed first attempt that passes on retry; the retry writes to a separate folder.
- README: where the traces are and how to open them.
