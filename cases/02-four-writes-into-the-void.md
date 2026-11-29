# 02 · Four database writes going nowhere, silently

| | |
|---|---|
| **Repo** | pulse-engine · fix `b9d0e3e` |
| **Agent** | Claude Code |
| **Severity** | 🟠 High: the health screen lied to the operator |
| **Class** | Swallowed errors · half-finished migration |

## What the AI wrote
During a SQLite → MongoDB migration, the collections moved but four call sites kept pointing at SQLite tables that no longer existed. Each was a `db.Exec(...)` whose error went nowhere.

## Symptoms
- `recordPurge` and `recordRetention` never recorded a single delete. The audit trail an operator opens to check deletions was empty while deletions happened.
- `dbSizeMB` read `page_count` from an empty file → **0 MB** on a deployment holding gigabytes. The vacuum gate divided by it.
- `dbStats` told the MCP layer the database held **nothing**, so Claude itself was being fed a false "empty database".

## How it was caught
Deleting the dead SQLite layer outright and letting the compiler + 368 tests list every caller still depending on it.

## The fix
One writer (`writeFinding`) for the findings collection instead of two copies, every remaining SQL path deleted, errors returned instead of dropped.

## Rule
> In a migration, don't leave the old path "working". Delete it and let the build fail loudly. An ignored error return is a bug with no symptoms.
