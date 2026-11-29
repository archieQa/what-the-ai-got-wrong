# 04 · A unique index on a field nobody writes

| | |
|---|---|
| **Repo** | pulse-engine · fix `d8e1915` |
| **Agent** | Claude Code |
| **Severity** | 🟠 High: the 2nd insert into 10 collections fails on a fresh install |
| **Class** | Wrong mental model across databases |

## What the AI wrote
Ten SQLite tables had `id INTEGER PRIMARY KEY AUTOINCREMENT`. Porting to MongoDB, the agent read that as a primary key and declared `unique: true` on `id` in all ten collections.

## Why it was wrong
It's a surrogate **the database** generated. Nothing in the code writes `id`, so in Mongo every document has `id: null`. The first insert works, the second fails:
```
E11000 duplicate key error … voc_pk dup key: { id: null }
```
Every test against an empty DB passed (one row each). Production would fail on day one, on the second write.

## How it was caught
A slice-5 integration test that inserted twice.

## The fix
Ten `unique: true` flags removed (Mongo's `_id` is the surrogate). A named regression test added. The 3 collections whose ids are referenced elsewhere flagged in code for a real `nextID()`.

## Rule
> When porting schemas, ask "who writes this value?" for every key. If the answer is "the old database", the new one needs a plan.
