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
