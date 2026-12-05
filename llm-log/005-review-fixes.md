# Session 005 – Review feedback on the suite

- Date: 2026-12-06 (Asia/Jerusalem)
- Tool: Claude (Claude Sonnet 5.5), continuation of sessions 003–004
- Led to: the commits whose messages reference this log

## Prompt 1 (unedited)

````text
ok few things:

1. I can see that the UI purchase tst actually buys a product (by cash) and also that the assertion only checks that the screen shows an invoice number, not that the order was saved. the tests should NOT actually buy a product. change the test to not by them but still check the full flow of a purchase I suggest you'll create a testing product that costs 0 at the setup of the test and check on him, or change it in a way that uses the current products but doesn't buy them. as for the assertion, since each run creates a fresh user, you can assert the test through the API.
2. I see the tests uses randomness on products which is good but, also there are reruns that can pick a different product, so a real data-dependent bug may show up as "flaky". I want you to Keep the randomness, but make it repeatable.
3. As for the category filter test - it picks from all products, but the expected list excludes rentals and prices outside 1–100. It could end up comparing two empty lists and pass without proving much. I want you to pick only from products the storefront can show and also harden the storefront names, wrap the call in the expect_status function with a 200 response and raise SetupError if the list is empty, so it can't pass on two empty lists.
4. I see there is no successfull registration in the UI test which I think is very important. Because we're already at 10 UI tests, I want you to remove the test_adding_a_product_updates_the_cart, because we already check something similar it in the purchase flow test. This test will be in the Progression tests so the Sanity will change to 10 tests.
````

## Questions the assistant asked, and the answers (unedited)

**Purchase:** "Items 2-4 are committed. For item 1, "don't buy" and "verify the saved order via API" conflict unless some order is saved. Toolshop's source shows anyone can create a product, but only an admin can delete it, so a 0-price product would stay visible to all users of the public site until it resets. How should the two UI checkout tests (logged-in and guest) work?"

> Intercept the order (Recommended)

**API orders:** "The API invoice and authorization tests also create real orders (cash on delivery) for fresh test users, because they check saved totals and access rules. What should happen to them?"

> keep them but change them the same way you change the full purchase flow.

## Outcome

- Seeded, repeatable random picks (`--seed` / `TOOLSHOP_SEED`). Checked with a temporary probe test: retries and runs with 0, 2 and 4 workers made identical picks for the same seed.
- Category filter test picks only storefront-visible products; `storefront_names` requires status 200 and a non-empty list.
- UI: added successful registration (progression), removed the add-to-cart test. 10 sanity tests, 10 UI tests.
- UI checkout tests intercept the order request. The interceptor was checked in a real browser against a local stub: no order POST reached the server.
- API tests that create orders are **unchanged**: browser interception does not apply to them, and a faked response would only test the fake. Waiting for the owner's decision.
- Still not run against a running Toolshop by the assistant.
