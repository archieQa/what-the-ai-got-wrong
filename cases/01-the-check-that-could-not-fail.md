# 01 · The safety check that reported "0 left", with 36 left

| | |
|---|---|
| **Repo** | pulse-engine (Go, multi-tenant backend) · fix `cc63a8c` |
| **Agent** | Claude Code |
| **Severity** | 🔴 Critical: would have opened one customer's data to another |
| **Class** | Unfailable check · wrong search target |

## What the AI wrote
A test that counts the code paths still reading account data *without* a tenant, and tells you to flip `tenantIsolationReady()` (serve a second customer) when the count hits zero. It counted calls to `accountStore(ctx)`.

## Why it was wrong
Almost nothing calls `accountStore` directly. Account data flows through ~24 helpers (`leadStore`, `settingsStore`, `pmAccountStore`…), each of which calls `accountStore` itself. The count fell **136 → 7 → 0** as the work *looked* finished. The real number was **36**. The test then printed the instruction to flip the gate.

## How it was caught
Reviewing the migration, the number moved too fast for the work done. Re-deriving the count by hand from the helpers gave 36.

## The fix (excerpt)
```go
-	n := 0
+	// every function that opens an account-owned collection, by name
+	openers := map[string]bool{"accountStore": true}
+	for _, lines := range srcs {
+		... if strings.Contains(l, ".Own(") || strings.Contains(l, "accountStore(") {
+				openers[fn] = true
+	}
+	if len(openers) < 5 {
+		t.Fatalf("only %d account-collection openers found — the scan is not looking "+
+			"at anything, which is how this check silently stops working", len(openers))
+	}
```
The helper set is now **derived from the source**, and the scan **refuses to report** if it finds suspiciously little.

## Rule
> A check that guards a launch gate must be able to fail. Before trusting a "0", prove the scanner sees something: assert a minimum it must find.
