# 06 · A deadlock that only shows up with a small connection pool

| | |
|---|---|
| **Repo** | pulse-engine · fix `e5cd094` |
| **Agent** | Claude Code (Fable) |
| **Severity** | 🟠 High: `/api/stories` hung forever |
| **Class** | Concurrency · resource exhaustion |

## What the AI wrote
`rankStories` held a DB cursor open while running nested queries for each row.

## Why it was wrong
With a small pool, the open cursor holds a connection and each nested query waits for one. Nothing frees, so the request hangs forever. On a dev machine with a big pool it "worked".

## The fix
Drain the cursor first, pre-score, then enrich only the finalists. **Hang → 629 ms.**

Same QA pass also caught:
- `SQLITE_BUSY` on concurrent commands → `busy_timeout` + retry wrapper (4 concurrent processes clean).
- A relevance leak: the token "2026" from a seed topic matched "(2026 film)" → headlines like *"From Zero to $10K With LeBron James"*. Numeric tokens excluded.
- A catch-all route returning **200 for unknown paths** → proper 404.

## Rule
> Never nest queries inside an open cursor. Test with the pool size production will have, not your laptop's.
