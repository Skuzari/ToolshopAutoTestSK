# Session 006 – Decision on API tests that create orders

- Date: 2026-12-06 (Asia/Jerusalem)
- Tool: Claude (Claude Sonnet 5.5), continuation of session 005
- Led to: the commit that adds this file together with the `TEST_PLAN.md` change (its message references this log)

## Prompt 1 (unedited)

````text
keep the real orders for now, but only becasue this is an exercise task. in a real product store, I'll create two environments and a guard so order-creating tests can't hit production by accident (a staging environments that copies the store and tests on it)
````

## Outcome

- API tests unchanged; they keep creating real orders.
- Recorded the decision, and the safeguard intended for a real store, in section 5.3 of `TEST_PLAN.md`. No guard was implemented.
