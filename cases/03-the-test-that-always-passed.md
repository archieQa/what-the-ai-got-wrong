# 03 · The test that passed whether or not the bug existed

| | |
|---|---|
| **Repo** | pulse-engine · fix `c16ad1b` |
| **Agent** | Claude Code |
| **Severity** | 🟠 High: a core promise guarded by nothing |
| **Class** | Unfailable assertion · discarded error |

## What the AI wrote
A test for "a rehearsal run writes no posts": `SELECT COUNT(*) FROM posts`, assert 0.

## Why it was wrong
`posts` had moved to MongoDB. The SQLite table no longer existed, the query errored, `Scan`'s error was discarded, and the count **stayed 0 no matter what**. Second time the same pattern turned up in one migration.

## How it was caught (and proven)
The fix was verified by **injecting the exact bug the test exists to catch** (a `pmRecordPost` call in the rehearsal branch), watching the test go red, then reverting.

## Bonus bug prevented in the same commit
Threading `ctx` into readers reached handlers that start background work (`go runScrapeSection(...)`). `net/http` cancels `r.Context()` when the handler returns, so every harvest would have been cancelled **at the moment it started**, while the API replied "started". Fix: `detachedCtx(r)` keeps the tenant but drops the cancellation.

## Rule
> A test is only real once you've seen it fail. Mutate the code it guards and watch it go red.
