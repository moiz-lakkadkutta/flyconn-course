"""Compute the Kill the Headline checks from the teaching data and write the playable page.

Run from the repo root:  uv run python scripts/build_headline_page.py
Output: docs/kill-the-headline.html (one self-contained file; open it in a browser).
"""

from __future__ import annotations

import base64
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "notebooks"))

import headline_checks as hc  # noqa: E402

import course_utils as cu  # noqa: E402

TEMPLATE = REPO / "web" / "kill-the-headline.html"
OUT = REPO / "docs" / "kill-the-headline.html"


FONTS = (
    ("Caslon", 400, "LibreCaslonText-Regular"),
    ("Caslon", 700, "LibreCaslonText-Bold"),
    ("Pen", 400, "NanumPenScript-Latin"),
)


def font_css() -> str:
    """The typefaces as inline data, so the page makes no network requests."""
    out = []
    for family, weight, name in FONTS:
        data = base64.b64encode((REPO / "web" / "fonts" / f"{name}.woff2").read_bytes()).decode()
        out.append(
            f"@font-face{{font-family:{family};font-weight:{weight};font-display:swap;"
            f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
        )
    return "".join(out)


def render() -> str:
    data = json.dumps(hc.build_game(cu.open_store()), ensure_ascii=False)
    return (
        TEMPLATE.read_text()
        .replace("/*FONTS*/", font_css())
        .replace("__GAME__", data.replace("</", "<\\/"))
    )


if __name__ == "__main__":
    OUT.write_text(render())
    print(f"wrote {OUT.relative_to(REPO)}")
