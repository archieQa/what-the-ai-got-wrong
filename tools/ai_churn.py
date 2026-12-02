#!/usr/bin/env python3
"""ai_churn: how often does AI-written code need fixing?

Walks a repo's git history, marks every commit an AI agent co-authored
(Co-Authored-By trailers for Claude, Cursor, Copilot, Codex, Devin...),
then asks one question per AI commit:

    Was a file it touched changed again, by a commit that calls itself a fix,
    within N days?

That's the "fix-follow rate": a rough, honest proxy for how much AI output
survives contact with reality. It over-counts (a fix may be for older code
in the same file) and under-counts (silent fixes with no "fix" in the
message). Both are stated in the report.

Usage:
    ai-churn                          # the current repo, 7-day window
    ai-churn --repo ~/code/a --repo ~/code/b --days 14
    ai-churn --json                   # machine-readable, to stdout
    ai-churn ~/code/a --json out.json # or to a file
Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path

AI_TRAILER = re.compile(
    r"^co-authored-by:\s*(?P<who>[^<\n]*?(claude|cursor|copilot|codex|devin|gemini|aider)[^<\n]*)<",
    re.I | re.M,
)
FIX_WORDS = re.compile(r"\b(fix(es|ed)?|bug|revert|regression|broke|crash|hotfix|correct(s|ed)?)\b", re.I)
SEP = "\x1e"


@dataclass
class Commit:
    sha: str
    when: datetime
    subject: str
    body: str
    files: list[str] = field(default_factory=list)

    @property
    def agent(self) -> str | None:
        m = AI_TRAILER.search(self.body)
        if not m:
            return None
        who = m.group("who").lower()
        for name in ("claude", "cursor", "copilot", "codex", "devin", "gemini", "aider"):
            if name in who:
                return name
        return "other"

    @property
    def is_fix(self) -> bool:
        return bool(FIX_WORDS.search(self.subject))


def load(repo: Path) -> list[Commit]:
    fmt = f"{SEP}%H%x1f%aI%x1f%s%x1f%B%x1f"
    out = subprocess.run(
        ["git", "-C", str(repo), "log", "--no-merges", "--name-only", f"--format={fmt}"],
        capture_output=True, text=True, check=True,
    ).stdout
    commits = []
    for chunk in out.split(SEP)[1:]:
        sha, when, subject, body, files = chunk.split("\x1f", 4)
        commits.append(Commit(
            sha=sha[:7],
            when=datetime.fromisoformat(when.replace("Z", "+00:00")),  # 3.10 has no "Z"
            subject=subject.strip(),
            body=body,
            files=[f for f in files.strip().splitlines() if f],
        ))
    return sorted(commits, key=lambda c: c.when)


def analyse(repo: Path, days: int) -> dict:
    commits = load(repo)
    window = timedelta(days=days)
    ai = [c for c in commits if c.agent]
    followed = []
    for c in ai:
        touched = set(c.files)
        fix = next(
            (f for f in commits
             if c.when < f.when <= c.when + window and f.is_fix and touched & set(f.files)),
            None,
        )
        if fix:
            followed.append({"ai": c.sha, "ai_subject": c.subject, "fix": fix.sha,
                             "fix_subject": fix.subject,
                             "hours_later": round((fix.when - c.when).total_seconds() / 3600, 1)})
    return {
        "repo": repo.name,
        "commits": len(commits),
        "ai_commits": len(ai),
        "ai_share": round(len(ai) / len(commits), 3) if commits else 0,
        "agents": dict(Counter(c.agent for c in ai)),
        "fix_commits": sum(c.is_fix for c in commits),
        "ai_followed_by_fix": len(followed),
        "fix_follow_rate": round(len(followed) / len(ai), 3) if ai else 0,
        "median_hours_to_fix": (sorted(f["hours_later"] for f in followed)[len(followed) // 2]
                                if followed else None),
        "examples": followed[:10],
    }


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repos", nargs="*", type=Path, help="git repositories (default: .)")
    ap.add_argument("--repo", action="append", type=Path, default=[], help="same, repeatable")
    ap.add_argument("--days", type=int, default=7, help="fix-follow window (default 7)")
    ap.add_argument("--json", nargs="?", const="-", metavar="FILE",
                    help="write JSON to FILE, or to stdout when no FILE is given")
    a = ap.parse_args(argv)
    repos = [*a.repos, *a.repo] or [Path(".")]
    for r in repos:
        if subprocess.run(["git", "-C", str(r), "rev-parse", "--git-dir"],
                          capture_output=True).returncode:
            ap.error(f"not a git repository: {r}")

    rows = [analyse(r.resolve(), a.days) for r in repos]
    tot_ai = sum(r["ai_commits"] for r in rows)
    tot_f = sum(r["ai_followed_by_fix"] for r in rows)
    report = {"days": a.days, "repos": rows, "total_ai": tot_ai, "total_followed": tot_f}
    if a.json == "-":
        print(json.dumps(report, indent=2))
        return 0
    print(f"{'repo':22}{'commits':>8}{'AI':>6}{'AI %':>7}{'fixed ≤' + str(a.days) + 'd':>11}{'rate':>7}")
    for r in rows:
        print(f"{r['repo']:22}{r['commits']:>8}{r['ai_commits']:>6}{r['ai_share']:>7.0%}"
              f"{r['ai_followed_by_fix']:>11}{r['fix_follow_rate']:>7.0%}")
    if tot_ai:
        print(f"{'TOTAL':22}{sum(r['commits'] for r in rows):>8}{tot_ai:>6}{'':>7}{tot_f:>11}{tot_f / tot_ai:>7.0%}")
    if a.json:
        Path(a.json).write_text(json.dumps(report, indent=2))
    return 0


def cli() -> None:
    sys.exit(main(sys.argv[1:]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
