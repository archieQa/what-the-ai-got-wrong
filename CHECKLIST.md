# Reviewing AI-written code: the checklist these 10 bugs produced

Run it on every AI-generated diff before merging. Each line is a real bug from `cases/`.

## Can the checks fail?
- [ ] Every new test has been **seen failing**: mutate the code it guards and watch it go red. (03)
- [ ] Any "count reaches zero → do X" check asserts a **minimum it must find** first. (01)
- [ ] CI **counts skipped tests** and fails if important ones skip. (05)

## Are errors going anywhere?
- [ ] No ignored return values on writes (`_ = db.Exec`, unchecked `Scan`, empty `catch`). (02, 03)
- [ ] After a migration, the old path is **deleted**, not left "working". (02)

## Does the data model match reality?
- [ ] For every key/unique index: **who writes this value?** (04)
- [ ] Query filters re-read against the feature's one-line promise. (10)

## Does it survive production, not just the laptop?
- [ ] No nested queries inside an open cursor; tested at production pool size. (06)
- [ ] Check what an import **pulls in** (serverless bundles, edge runtimes). (07)
- [ ] Module-level state: can this file be loaded twice (ESM + CJS, workers)? (08)
- [ ] Background work doesn't inherit a request context that's about to be cancelled. (03)

## Does the UI do one thing per input?
- [ ] One handler per input; pointer handlers replace click, keyboard access kept. (09)
- [ ] Mobile-only behaviour (Safari audio unlock, ghost clicks, WebKit editors) tested on a phone. (08, 09)
