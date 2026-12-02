#!/usr/bin/env python3
"""Render CHECKLIST.md as a one-page printable PDF (assets/checklist.pdf) with headless Chrome.

    python tools/checklist_pdf.py [--chrome PATH]

Stdlib only. The markdown subset is the one CHECKLIST.md uses: one `#` title, `##` sections,
`- [ ]` items, **bold**, `code` and a trailing (case numbers) reference.
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHROME = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome", "chromium", "chromium-browser",
]
CSS = """
@page { size: A4; margin: 14mm 16mm; }
body { font: 12.5pt/1.5 -apple-system, "Segoe UI", Helvetica, Arial, sans-serif; color: #1f2328; }
h1 { font-size: 21pt; margin: 0 0 2pt; letter-spacing: -.2pt; }
.lead { color: #59636e; margin: 0 0 12pt; }
h2 { font-size: 13.5pt; margin: 18pt 0 6pt; padding-bottom: 3pt; border-bottom: 1.5px solid #d1d9e0; }
ul { list-style: none; padding: 0; margin: 0; }
li { display: flex; gap: 8pt; margin: 7pt 0; }
li::before { content: ""; flex: 0 0 11pt; height: 11pt; margin-top: 4pt; border: 1.3px solid #1f2328; border-radius: 2px; }
.ref { color: #59636e; white-space: nowrap; }
code { font: 11pt ui-monospace, Menlo, monospace; background: #f0f3f6; padding: 0 3px; border-radius: 3px; }
footer { margin-top: 16pt; color: #59636e; font-size: 9.5pt; }
"""


def inline(text: str) -> str:
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out)
    out = re.sub(r"`(.+?)`", r"<code>\1</code>", out)
    return re.sub(r"\s(\((?:\d\d(?:, )?)+\))$", r' <span class="ref">\1</span>', out)


def to_html(md: str) -> str:
    body, in_list = [], False
    for line in md.splitlines():
        if line.startswith("- [ ] "):
            if not in_list:
                body.append("<ul>")
                in_list = True
            body.append(f"<li><span>{inline(line[6:])}</span></li>")
            continue
        if in_list:
            body.append("</ul>")
            in_list = False
        if line.startswith("# "):
            body.append(f"<h1>{inline(line[2:])}</h1>")
        elif line.startswith("## "):
            body.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.strip():
            body.append(f'<p class="lead">{inline(line)}</p>')
    if in_list:
        body.append("</ul>")
    body.append("<footer>Numbers in brackets point to the real bug in "
                "github.com/archieQa/what-the-ai-got-wrong/tree/main/cases</footer>")
    return f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{''.join(body)}"


def find_chrome(given: str | None) -> str:
    for c in [given, *CHROME]:
        if c and (Path(c).exists() or shutil.which(c)):
            return c
    sys.exit("Chrome/Chromium not found: pass --chrome PATH")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--chrome")
    ap.add_argument("--out", type=Path, default=ROOT / "assets" / "checklist.pdf")
    a = ap.parse_args(argv)
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "checklist.html"
        page.write_text(to_html((ROOT / "CHECKLIST.md").read_text(encoding="utf-8")), encoding="utf-8")
        subprocess.run([find_chrome(a.chrome), "--headless", "--disable-gpu", "--no-pdf-header-footer",
                        f"--user-data-dir={tmp}/profile", f"--print-to-pdf={a.out}", page.as_uri()],
                       check=True, capture_output=True)
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
