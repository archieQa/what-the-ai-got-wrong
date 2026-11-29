"""Builds throwaway git repos and checks ai_churn counts them right."""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import ai_churn  # noqa: E402

CLAUDE = "\n\nCo-Authored-By: Claude Opus <noreply@anthropic.com>"


def commit(repo, path, text, msg, date):
    (repo / path).write_text(text)
    subprocess.run(["git", "-C", repo, "add", path], check=True)
    subprocess.run(["git", "-C", repo, "commit", "-qm", msg],
                   check=True, env={"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date,
                                    "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t",
                                    "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t",
                                    "PATH": "/usr/bin:/bin:/opt/homebrew/bin:/usr/local/bin"})


def make(tmp_path):
    r = tmp_path / "repo"; r.mkdir()
    subprocess.run(["git", "init", "-q", r], check=True)
    return r


def test_ai_commit_followed_by_fix_on_same_file(tmp_path):
    r = make(tmp_path)
    commit(r, "a.py", "1", "Add feature" + CLAUDE, "2026-01-01T10:00:00")
    commit(r, "a.py", "2", "Fix crash in feature", "2026-01-02T10:00:00")
    out = ai_churn.analyse(r, days=7)
    assert out["ai_commits"] == 1 and out["ai_followed_by_fix"] == 1
    assert out["examples"][0]["hours_later"] == 24.0


def test_fix_outside_window_or_other_file_does_not_count(tmp_path):
    r = make(tmp_path)
    commit(r, "a.py", "1", "Add feature" + CLAUDE, "2026-01-01T10:00:00")
    commit(r, "b.py", "1", "Fix unrelated thing", "2026-01-02T10:00:00")
    commit(r, "a.py", "2", "Fix late bug", "2026-01-20T10:00:00")
    assert ai_churn.analyse(r, days=7)["ai_followed_by_fix"] == 0


def test_human_commits_are_not_ai(tmp_path):
    r = make(tmp_path)
    commit(r, "a.py", "1", "Hand-written change", "2026-01-01T10:00:00")
    commit(r, "a.py", "2", "Fix it", "2026-01-01T12:00:00")
    out = ai_churn.analyse(r, days=7)
    assert out["ai_commits"] == 0 and out["fix_follow_rate"] == 0


def test_agent_detection():
    c = ai_churn.Commit("x", None, "s", "msg\n\nCo-authored-by: Cursor <cursoragent@cursor.com>")
    assert c.agent == "cursor"
    assert ai_churn.Commit("x", None, "s", "plain").agent is None
