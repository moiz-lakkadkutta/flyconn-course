"""Kill the Headline: every wording gets the verdict a person gave the whole sentence."""

from __future__ import annotations

import itertools
import re
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "notebooks"), str(REPO / "scripts")]

import build_headline_page as page  # noqa: E402
import headline_checks as hc  # noqa: E402

import course_utils as cu  # noqa: E402

# Judged by reading all 75 possible sentences against the data, not word by word.
TRUE = {
    "practice": {"Every customer we asked loves the new café"},
    "hunger-switch": {"Scientists find one sugar-to-mouth route"},
    "eat-button": {"Brain map shows sugar has a route to the fly's “eat” button"},
    "taste-talk": {
        "Fly's taste cells are wired to each other",
        "Fly's taste cells seem wired to each other",
        "A few of the fly's taste cells are wired to each other",
        "A few of the fly's taste cells seem wired to each other",
    },
}


@pytest.fixture(scope="module")
def game() -> dict:
    return hc.build_game(cu.open_store())


def test_a_headline_is_accepted_exactly_when_the_sentence_is_true(game):
    n = 0
    for h in game["headlines"]:
        combos = list(itertools.product(*h["slots"]))
        n += len(combos)
        accepted = {
            " ".join(w["text"] for w in c)
            for c in combos
            if all(w["verdict"] in {"fair", "too weak"} for w in c)
        }
        assert accepted == TRUE[h["id"]]
    assert n == 75


def test_plain_text_has_no_codes(game):
    for h in game["headlines"]:
        text = [h["story"], h.get("coda", "")]
        text += [w["text"] + w["why"] for slot in h["slots"] for w in slot]
        text += [c["ask"] + c["plain"] + c["finding"] for c in h["checks"].values()]
        assert not re.search(r"GNG|MN9|LB3|DNge", " ".join(text)), h["id"]


def test_committed_page_matches_the_data():
    assert page.OUT.read_text() == page.render()
