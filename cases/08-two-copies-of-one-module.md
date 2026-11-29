# 08 · Signed in, but the tools said "still signing in" forever

| | |
|---|---|
| **Repo** | content-crm · MCP server · fix `a5a2ea3` |
| **Agent** | Claude Code |
| **Severity** | 🟡 Medium: the MCP integration was unusable |
| **Class** | Module identity · ESM/CJS dual loading |

## What the AI wrote
Auth state as module-level `let` variables in `mcp/db.ts`.

## Why it was wrong
Under `tsx`, the stdio entry (`.mts`, ESM) and `register.ts` (CJS) loaded `db.ts` as **two separate module instances**. Sign-in set the variables in one copy; the tools read the other. Forever "still signing in".

## The fix (excerpt)
```ts
-let realDb: SupabaseClient | null = null;
-let authError: string | null = null;
+const g = globalThis as typeof globalThis & { __crmMcpAuth?: McpAuthState };
+const state = (g.__crmMcpAuth ??= { realDb: null, authError: null, initPromise: null });
```
Same commit: a Safari-only crash (`Applying a mismatched transaction`) fixed by focusing the editor on the next frame and skipping it if the editor was replaced, reproduced in WebKit first.

## Rule
> Module-level singletons aren't singletons when a runtime loads the file twice. Shared process state belongs on `globalThis` (or one entry point).
