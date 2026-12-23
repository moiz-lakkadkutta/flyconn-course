"""Kill the Headline: every wording gets the verdict a person gave the whole sentence."""

from __future__ import annotations

import itertools
import json
import re
import shutil
import subprocess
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


# Runs the page's own script against a stand-in document and presses its buttons.
PLAYER = """
const el = {textContent: '', innerHTML: '', focus() {}, classList: {toggle() {}}};
let press, clock = 0;
globalThis.document = {querySelector: () => el, addEventListener: (_, f) => (press = f)};
globalThis.performance = {now: () => (clock += 1000)};
globalThis.scrollTo = globalThis.addEventListener = () => {};
globalThis.sessionStorage = {getItem: () => null, setItem() {}};
%s
const tap = dataset => press({target: {closest: () => ({dataset})}, preventDefault() {}});
const blamed = () =>
  [...H().slots.keys()].filter(i => row(H().slots[i], i).includes('without checking'));
const seen_ = {falsely: [], fair: null};
for (let h = 1; h < G.headlines.length; h++)
for (let one = 0; one < G.headlines[h].slots.length; one++) {
  start(h);
  if (!on(one).length) continue;
  tap({line: one});
  const best = i => H().slots[i].findIndex(w => w.verdict == 'fair');
  if (unsettled(one)) tap({opt: best(one)});
  tap({do: 'print'});
  if (!outcome().bad.length) { seen_.fair = blamed(); continue; }
  tap({do: 'fix'});
  while (!ready()) {
    if (open < 0) tap({line: H().slots.findIndex((s, i) => unsettled(i))});
    tap({opt: best(open)});
  }
  tap({do: 'print'});
  if (outcome().bad.length || blamed().length || /never checked/.test(outcome().title))
    seen_.falsely.push([H().id, one, outcome().title]);
}
console.log(JSON.stringify(seen_));
"""


@pytest.mark.skipif(shutil.which("node") is None, reason="needs node to run the page's script")
def test_no_blame_for_parts_the_game_opened_or_the_player_changed():
    script = page.OUT.read_text().split("<script>")[1].split("</script>")[0]
    run = subprocess.run(
        ["node", "-"], input=PLAYER.replace("%s", script), capture_output=True, text=True
    )
    assert run.returncode == 0, run.stderr[-2000:]
    result = json.loads(run.stdout)
    assert result["falsely"] == []
    # printing the true headline after one check still says which parts were not looked at
    assert len(result["fair"]) == 2
