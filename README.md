<div align="center">

# What the AI Got Wrong

**10 real bugs that AI coding agents (Claude Code, Cursor) shipped into my production repos,<br>how each one was caught, and the review checklist that catches them now.**

[![ci](https://github.com/archieQa/what-the-ai-got-wrong/actions/workflows/ci.yml/badge.svg)](../../actions)
![python](https://img.shields.io/badge/python-3.12-blue) ![deps](https://img.shields.io/badge/deps-stdlib%20only-brightgreen)

</div>

> **The number:** across 6 of my repos, **218 of 256 commits (85%) were co-authored by an AI agent**, and **95 of those 218 (44%) had a file they touched changed by a fix within 7 days.**
> Measured by [`tools/ai_churn.py`](tools/ai_churn.py), not estimated.

![AI fix-follow rate per repo](assets/churn.png)

I build almost everything AI-first. That makes me fast, and it makes **reviewing AI output** the most important skill I have. This repo is that skill, written down: real diffs from real systems (a multi-tenant Go backend, a Next.js CRM with an MCP server, a React PWA), not toy examples.

## Run it on your repo

```bash
pipx install git+https://github.com/archieQa/what-the-ai-got-wrong
cd your-repo && ai-churn          # options: --days 14 · --json · --repo PATH (repeatable)
```

Then print the **[one-page review checklist (PDF)](assets/checklist.pdf)** and run it on the next AI-written diff.

---

## The 10 cases

| # | Bug | Repo · stack | Severity | Class |
|---|---|---|---|---|
| 01 | [A safety check reported "0 left" with 36 left, and said to open multi-tenant access](cases/01-the-check-that-could-not-fail.md) | pulse-engine · Go | 🔴 Critical | Unfailable check |
| 02 | [Four DB writes went nowhere after a migration; the health screen said the DB was empty](cases/02-four-writes-into-the-void.md) | pulse-engine · Go | 🟠 High | Swallowed errors |
| 03 | [A test that passed whether or not the bug existed](cases/03-the-test-that-always-passed.md) | pulse-engine · Go | 🟠 High | Unfailable assertion |
| 04 | [A unique index on a field nobody writes: the 2nd insert fails](cases/04-unique-index-on-null.md) | pulse-engine · MongoDB | 🟠 High | Wrong data model |
| 05 | [CI that would go green with 101 of 353 tests skipped](cases/05-ci-that-would-have-lied.md) | pulse-engine · GitHub Actions | 🟡 Medium | Skipped ≠ passed |
| 06 | [A deadlock that only appears with a small connection pool](cases/06-deadlock-under-a-small-pool.md) | pulse-engine · Go/SQL | 🟠 High | Concurrency |
| 07 | [One innocent import 500'd a production page](cases/07-one-import-500s-production.md) | content-crm · Next.js/Vercel | 🟡 Medium | Bundle side effects |
| 08 | [Signed in, but tools said "still signing in" forever](cases/08-two-copies-of-one-module.md) | content-crm · MCP/TS | 🟡 Medium | Module identity |
| 09 | [One tap stocked two ingredients](cases/09-one-tap-two-items.md) | raes · React PWA | 🟢 Low | Duplicate handlers |
| 10 | ["Running low" listed food you don't have](cases/10-running-low-means-not-there.md) | raes · MongoDB | 🟢 Low | Spec drift |

Each case: what the AI wrote → why it was wrong → how it was caught → the fix (real diff excerpt) → the rule.

## What they have in common

```mermaid
flowchart LR
    A[AI writes code<br/>that compiles + passes tests] --> B{Can the check<br/>actually fail?}
    B -- no --> C[01 · 03 · 05<br/>green but blind]
    B -- yes --> D{Do errors<br/>go anywhere?}
    D -- no --> E[02 · 03<br/>silent failures]
    D -- yes --> F{Does it match<br/>production?}
    F -- no --> G[04 · 06 · 07 · 08<br/>works on my machine]
    F -- yes --> H{Does it match<br/>the spec?}
    H -- no --> I[09 · 10<br/>does the wrong thing well]
    H -- yes --> J[merge]
```

**Pattern:** none of these failed to compile, and most passed their tests. The AI's failure mode isn't syntax. It's **plausible code whose checks can't fail**, errors that go nowhere, and assumptions that only break in production. So the review has to attack the *checks*, not just read the code.

→ **[CHECKLIST.md](CHECKLIST.md)**: the review checklist these 10 bugs produced.

## The tool: `ai_churn.py`

Measures how much AI-written code survives contact with reality, on any git repo.

```bash
ai-churn --repo ~/code/repo-a --repo ~/code/repo-b --days 7 --json data/churn.json
```
```
repo                   commits    AI   AI %  fixed ≤7d   rate
content-crm                104    71    68%         45    63%
pulse-engine               100    97    97%         29    30%
raes                        29    27    93%         16    59%
x-pattern-engine            12    12   100%          5    42%
unihelp                      5     5   100%          0     0%
hover-app-ios                6     6   100%          0     0%
TOTAL                      256   218                95    44%
```
- Detects AI commits from `Co-Authored-By` trailers (Claude, Cursor, Copilot, Codex, Devin, Gemini, Aider).
- A "fix-follow" = a later commit whose subject says fix/bug/revert/crash… touching a file the AI commit touched, within N days.
- **Honest limits:** it over-counts (the fix may target older code in that file) and under-counts (silent fixes). It's a smoke detector, not a verdict. Pulse's lower rate is the effect of strict tests + CI catching bugs *before* commit (cases 01–05).
- Stdlib only, Python 3.10+. Tested against throwaway git repos built in the tests (`pytest`).

## Repo layout
```
cases/        10 write-ups, one per bug
tools/        ai_churn.py: the measurement (installed as `ai-churn`)
              checklist_pdf.py: CHECKLIST.md → assets/checklist.pdf
tests/        builds fake git histories, checks the counts and the CLI
data/         churn.json: the raw numbers behind the chart
assets/       chart + printable checklist
CHECKLIST.md  the review checklist
```

## About
Built by **Luars Qamo**, full-stack engineer (TypeScript, NestJS, Python, Go). I ship with Claude Code and Cursor every day, and audit what they ship.
The source repos are private; the excerpts here are real diffs from their history.
