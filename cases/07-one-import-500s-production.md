# 07 · One innocent import that 500'd a production page

| | |
|---|---|
| **Repo** | content-crm (Next.js 16 on Vercel) · fix `da968ba` |
| **Agent** | Cursor |
| **Severity** | 🟡 Medium: page down in production only |
| **Class** | Bundle side effects · works-locally |

## What the AI wrote
The Scribble page needed a tiny `isUuid()` check and imported it from `sanitize.ts`, which also imports `isomorphic-dompurify` → **jsdom**.

## Why it was wrong
jsdom can't load under Turbopack's CJS `require` in Vercel's serverless runtime. Locally fine; in production **every Scribble request returned 500**.

## The fix
```ts
-export function isUuid(v: string): boolean { return UUID_RE.test(v); }
+export { isUuid, isISODate } from "@/lib/ids";   // pure, dependency-free module
```
Pure helpers moved to `lib/ids.ts`; `sanitize.ts` re-exports them so nothing else breaks.

## Rule
> Small pure helpers live in dependency-free modules. Check what a file *pulls in*, not just what you take from it.
