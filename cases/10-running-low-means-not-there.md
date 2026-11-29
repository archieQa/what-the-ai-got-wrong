# 10 · "Running low" listed food you don't have

| | |
|---|---|
| **Repo** | raes · fix `74f4d83` |
| **Agent** | Cursor |
| **Severity** | 🟢 Low: wrong list, wrong product promise |
| **Class** | Spec drift in a query filter |

## What the AI wrote
```ts
-    status: { $in: ["low", "out"] },
+    status: "low",
```
"Running low" pulled both `low` **and** `out` rows.

## Why it was wrong
"Out" means *not in the pantry*. The feature promise is "stocked items marked low". Everything you'd deleted showed up as running low, so the list grew forever.

## Rule
> Read the feature's one-line promise back against the query. A filter that's "more inclusive" is usually just wrong.
