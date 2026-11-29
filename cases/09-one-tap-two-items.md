# 09 · One tap stocked two ingredients

| | |
|---|---|
| **Repo** | raes (React PWA) · fix `a03d279` |
| **Agent** | Cursor |
| **Severity** | 🟢 Low: wrong data from a normal tap |
| **Class** | Duplicate event handlers · layout shift |

## What the AI wrote
Each pantry chip had **both** `onPointerDown` and `onClick` calling `select(i)`.

## Why it was wrong
`pointerdown` selects the chip, the optimistic UI re-lays out the grid, and the trailing **ghost click** lands on the chip that moved under the finger. Two items stocked per tap, on phones only.

## The fix (excerpt)
```tsx
   onPointerDown={(e) => { if (e.button !== 0) return; e.preventDefault();
+    e.stopPropagation();
     select(i); }}
-  onClick={() => select(i)}
+  onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); select(i); } }}
```
One pointer handler, plus a keyboard handler so accessibility isn't lost.

## Rule
> One input, one handler. If you add a pointer handler, replace click, don't stack on it, and keep keyboard access.
