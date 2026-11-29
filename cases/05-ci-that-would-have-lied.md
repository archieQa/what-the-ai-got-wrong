# 05 · CI that would have gone green while running a third of the tests

| | |
|---|---|
| **Repo** | pulse-engine · fix `3354dbb` |
| **Agent** | Claude Code |
| **Severity** | 🟡 Medium: false confidence |
| **Class** | Skipped ≠ passed |

## The trap
49,343 lines of Go with no CI. The obvious workflow (`go test ./...`) would pass, but **101 of 353 tests skip without a MongoDB**, and those are the important ones: account isolation, password storage, session binding, reset tokens.

## What was done instead
- A MongoDB **service container** in GitHub Actions.
- The last step **asserts the skip count is 0**, so coverage can't quietly rot back.
- Two tests that were red on a clean checkout fixed (a missing `liveStore(t)` gate that had to run **before** `testDB(t)`).

Result: **346 pass, 0 skip, 0 fail** against `mongo:7`.

## Rule
> "All green" means nothing until you count the skips. Make CI fail on skips that matter.
