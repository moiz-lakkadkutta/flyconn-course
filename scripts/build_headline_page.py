"""Compute the Kill the Headline checks from the teaching data and write the playable page.

Run from the repo root:  uv run python scripts/build_headline_page.py
Output: docs/kill-the-headline.html (one self-contained file; open it in a browser).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "notebooks"))

import headline_checks as hc  # noqa: E402

import course_utils as cu  # noqa: E402

TEMPLATE = REPO / "web" / "kill-the-headline.html"
OUT = REPO / "docs" / "kill-the-headline.html"


def render() -> str:
    data = json.dumps(hc.build_game(cu.open_store()), ensure_ascii=False)
    return TEMPLATE.read_text().replace("__GAME__", data.replace("</", "<\\/"))


if __name__ == "__main__":
    OUT.write_text(render())
    print(f"wrote {OUT.relative_to(REPO)}")
