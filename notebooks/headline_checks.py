"""Kill the Headline: five checks on three invented headlines, computed from the teaching data.

Every number about the fly comes from here; the practice round is made up. ``build_game`` returns
plain dicts, which ``scripts/build_headline_page.py`` embeds in the web page as JSON.

Hand-picked: the headlines, the word choices, the reasons given for each choice, and the 1 % link
filter (the course's notebook 3 uses it). Whether a word is fair is decided by a rule on the
computed numbers wherever the data can decide it.
"""

from __future__ import annotations

import numpy as np
from flyconn.graph import ConnectivityMatrix, find_paths
from flyconn.uncertainty import sample_signs

THRESHOLDS = (1, 5, 10, 20)
LINK_FRACTION = 0.01  # a link counts if it is >= 1 % of the receiving neuron's input
DRAWS, SEED = 2000, 0
# the reusable name of each check, for the claim card
CHECKS = {
    "threshold": "Drop the weak links",
    "sign": "Push or brake",
    "routes": "Trace the routes",
    "neighbours": "Try other cells",
    "label": "Read the small print",
}


class Evidence:
    """Loads the teaching subset once and answers the questions the checks ask."""

    def __init__(self, store) -> None:
        self.n = store.neurons()
        self.e = store.edges()
        self.ct = self.n["cell_type"].fillna("")
        self.type_of = dict(zip(self.n["neuron_id"], self.ct, strict=True))
        self.m = ConnectivityMatrix.from_store(store, min_weight=1)
        self.draws = np.stack(list(sample_signs(self.m.meta, DRAWS, seed=SEED)))
        self.sugar = self.ids("LB3c", "LB3d")
        self.water = self.ids("LB3a", "LB3b")
        self.taste = self.n.loc[self.ct.str.startswith("LB3"), "neuron_id"].tolist()
        self.mn9 = self.ids("MN9")

    def ids(self, *types: str) -> list[int]:
        return self.n.loc[self.ct.isin(types), "neuron_id"].tolist()

    def paths(self, sources, min_weight=1, fraction=LINK_FRACTION):
        p = find_paths(
            self.m,
            sources,
            self.mn9,
            max_hops=3,
            min_weight=min_weight,
            min_edge_fraction=fraction,
            label="cell_type",
        )
        p["relays"] = [tuple(str(x) for x in labels[1:-1]) for labels in p["labels"]]
        return p

    def push_share(self, paths, start: int = 0) -> float:
        """Share of sign draws in which the strength-weighted sum of path signs is positive.

        ``start=1`` leaves out the first sender (the taste neuron).
        """
        net = np.zeros(DRAWS)
        for path, strength in zip(paths["path"], paths["strength"], strict=True):
            idx = self.m.index_of(np.asarray(path[start:-1]))
            net += self.draws[:, idx].prod(axis=1) * strength
        return float((net > 0).mean())

    def known(self, ids) -> int:
        return int(self.n.loc[self.n["neuron_id"].isin(ids), "nt_known"].notna().sum())


def bars(rows, unit=""):
    return {
        "kind": "bars",
        "unit": unit,
        "rows": [
            {"label": str(a), "value": float(v), "text": t, "hot": bool(h)} for a, v, t, h in rows
        ],
    }


def dots(share):
    return {"kind": "dots", "push": round(100 * share)}


def facts(*rows):
    return {"kind": "facts", "rows": [{"ok": bool(ok), "text": t} for ok, t in rows]}


def word(text, verdict, why):
    assert verdict in {"fair", "too strong", "too weak", "wrong"}
    return {"text": text, "verdict": verdict, "why": why}


def of_all(k, n):
    return f"All {n}" if k == n else f"{k} of the {n}"


def judge(ok, bad="too strong"):
    return "fair" if ok else bad


def route_picture(ev, paths):
    total = paths["strength"].sum()
    out = []
    for relays, g in paths.groupby("relays"):
        out.append(
            {
                "relays": list(relays),
                "paths": len(g),
                "share": float(g["strength"].sum() / total),
                "push": round(100 * ev.push_share(g, start=1)),
            }
        )
    return {"kind": "routes", "routes": sorted(out, key=lambda r: -r["share"])}


def check(ask, tests, line, holds, plain, finding="", chart=None):
    """One check. ``line`` is the headline line it tests, or None if it tests none of them.

    ``holds``: does the original wording of that line survive this check? None = tests nothing.
    """
    return {
        "ask": ask,
        "tests": tests,
        "line": line,
        "holds": None if line is None else bool(holds),
        "plain": plain,
        "finding": finding,
        "chart": chart,
    }


def practice() -> dict:
    """The warm-up. Its story and its evidence are made up, and the page says so."""
    return {
        "id": "practice",
        "practice": True,
        "story": "Headlines often say more than the facts do. Here is one about a café.",
        "coda": "Brain news gets stretched the same way, and a fly's brain is small enough that "
        "scientists have mapped its wiring, so you can check the next headline yourself.",
        "slots": [
            [
                word("Everyone in town", "too strong", "Only nine customers were asked."),
                word("Every customer we asked", "fair", "Nine were asked, and all nine love it."),
                word("Nobody in town", "wrong", "Nine people said they love it."),
            ],
            [word("loves the new café", "fair", "")],
        ],
        "checks": {
            "who": check(
                "Who was asked?",
                "everyone in town",
                0,
                False,
                "Nine customers, all sitting in the café. That is not everyone in town.",
            ),
            "new": check(
                "Is the café really new?",
                "new",
                1,
                True,
                "Yes, it opened last week. “New” is fine.",
            ),
        },
    }


def hunger_switch(ev: Evidence) -> dict:
    cell = "GNG232"
    p = ev.paths(ev.sugar)
    has = p["relays"].map(lambda r: cell in r)
    pic = route_picture(ev, p)
    others = len(pic["routes"]) - 1
    brakes = sum(r["push"] < 50 for r in pic["routes"] if cell not in r["relays"])
    kept = []
    for k in THRESHOLDS:
        q = ev.paths(ev.sugar, k)
        kept.append((k, int(q["relays"].map(lambda r: cell in r).sum())))
    tail = ev.push_share(p[has], start=1)
    out = ev.e[ev.e["pre"].isin(ev.sugar)]
    out = out.assign(post_type=out["post"].map(ev.type_of))
    out = out[(out["post_type"] != "") & ~out["post_type"].str.startswith("LB3")]
    partners = out.groupby("post_type")["weight"].sum().sort_values(ascending=False)
    rank = list(partners.index).index(cell) + 1
    top = [t for t in partners.index[:4] if t != cell] + [cell]
    state_cols = [c for c in ev.n.columns if any(w in c for w in ("hung", "fed", "starv", "state"))]
    return {
        "id": "hunger-switch",
        "story": "It's about one pair of cells in a fly's brain, on the wiring between its taste "
        "of sugar and its mouth.",
        "expert": f"{cell} ({len(ev.ids(cell))} neurons) between sugar-type taste neurons (LB3c "
        f"and LB3d, n = {len(ev.sugar)}) and the proboscis motor neuron MN9 (n = {len(ev.mn9)}).",
        "paths": True,
        "slots": [
            [word("Scientists find", "fair", "")],
            [
                word(
                    "the fly's only",
                    judge(others == 0),
                    f"There are {others} other strong routes from sugar to mouth.",
                ),
                word(
                    "one",
                    judge(others > 0, "too weak"),
                    f"It is one of {others + 1} strong routes from sugar to mouth.",
                ),
                word("every fly's", "too strong", "Only one fly was mapped."),
            ],
            [
                word(
                    "hunger",
                    judge(bool(state_cols)),
                    "The map can't tell a hungry fly from a full one.",
                ),
                word("sugar-to-mouth", "fair", "That is where the wiring starts and ends."),
                word("sleep", "wrong", "Nobody looked at sleep."),
            ],
            [
                word(
                    "switch",
                    "too strong",
                    "A switch turns things on and off. The map only shows a connection.",
                ),
                word("link", "fair", "It connects one end to the other. That much is there."),
                word("mystery", "too weak", "You know exactly where it sits."),
            ],
        ],
        "checks": {
            "routes": check(
                "Is there another way round?",
                "only",
                1,
                others == 0,
                f"Yes. {others} other strong routes run from sugar to mouth without these cells.",
                f"The cells in the story are called {cell}; the mouth cell is MN9. A route is a "
                f"chain of cell kinds. It holds many paths, cell to cell: {int((~has).sum())} "
                f"of the {len(p)} paths avoid {cell}. Of the {others} other "
                f"routes, {brakes} probably hold the mouth back.",
                pic | {"focus": cell},
            ),
            "label": check(
                "Does the map know about hunger?",
                "hunger",
                2,
                bool(state_cols),
                "No. It is a map of one fly's wiring. Nothing in it says hungry or full.",
                f"What the map records about each cell ({len(ev.n.columns) - 1} entries), and "
                "what it doesn't:",
                facts(
                    (True, "Connections, counted in images of a real brain"),
                    (True, "Cell type and position"),
                    (bool(state_cols), "whether the fly was hungry"),
                    (False, "the brain at work (it was not alive when imaged)"),
                    (False, "more than one fly"),
                ),
            ),
            "sign": check(
                "Does it turn the mouth on?",
                "switch",
                3,
                False,
                "It probably pushes the mouth to move. But a push is not an on/off switch, and "
                "nobody watched it work.",
                "A cell can push the next one or brake it, depending on its chemical. A computer "
                "guessed the chemicals, with odds. Roll those odds "
                f"{DRAWS:,} times: from the story's cells ({cell}) onward, it is a push in "
                f"{tail:.0%}. The sugar cells' own chemical is left out here.",
                dots(tail),
            ),
            "threshold": check(
                "Is the connection a fluke?",
                "find",
                0,
                kept[2][1] > kept[0][1] / 2,
                "No. Most of it is still there when you ignore tiny connections. “Find” is fine.",
                f"Paths from sugar cells to the mouth cell through {cell}, counting only "
                "connections with at least this many contact points (synapses):",
                bars([(f"{k} or more", v, str(v), False) for k, v in kept], "paths"),
            ),
            "neighbours": check(
                "Do sugar cells talk mostly to these?",
                "only",
                1,
                rank == 1,
                f"No. Sugar cells have stronger connections to {rank - 1} other kinds of cell.",
                f"Contact points (synapses) from the sugar cells onto each kind. {cell} is the "
                "one in the story.",
                bars([(t, partners[t], f"{partners[t]:,}", t == cell) for t in top], "synapses"),
            ),
        },
    }


def eat_button(ev: Evidence) -> dict:
    p = ev.paths(ev.sugar)
    kept = [(k, len(ev.paths(ev.sugar, k))) for k in THRESHOLDS]
    push = ev.push_share(p)
    pic = route_picture(ev, p)
    ups = sum(r["push"] >= 50 for r in pic["routes"])
    downs = len(pic["routes"]) - ups
    water = ev.paths(ev.water)
    on_path = sorted({nid for path in p["path"] for nid in path})
    known = ev.known(on_path)
    return {
        "id": "eat-button",
        "story": "The “eat button” is our name for a nerve cell that moves the fly's mouth. Sugar "
        "is tasted by cells on its tongue.",
        "expert": f"Paths from sugar-type taste neurons (LB3c and LB3d, n = {len(ev.sugar)}) to "
        f"the proboscis motor neuron MN9 (n = {len(ev.mn9)}), with predicted transmitter signs.",
        "paths": True,
        "slots": [
            [
                word(
                    "Brain map proves",
                    "too strong",
                    "One map, one fly, and part of it is guesswork. Not proof.",
                ),
                word("Brain map shows", "fair", "The connections were counted. It shows them."),
                word(
                    "Brain map fails to show",
                    judge(len(p) == 0, "wrong"),
                    "It does show a way through.",
                ),
            ],
            [
                word(
                    "sugar",
                    judge(len(p) > 5 * len(water)),
                    f"Sugar cells have {len(p)} strong paths to the mouth. Water cells have "
                    f"{len(water)}.",
                ),
                word(
                    "any taste",
                    judge(len(water) > len(p) / 2),
                    f"Water cells barely connect: {len(water)} strong paths, against {len(p)}.",
                ),
                word("the smell of sugar", "wrong", "These cells taste. They don't smell."),
            ],
            [
                word(
                    "presses",
                    judge(push > 0.9),
                    "The map can't tell whether sugar pushes the button or holds it back.",
                ),
                word(
                    "can reach",
                    judge(len(p) > 0, "wrong"),
                    "There is a way through. What the signal does there is unknown.",
                ),
                word(
                    "jams",
                    judge(push < 0.1, "wrong"),
                    "The map can't tell whether sugar pushes the button or holds it back.",
                ),
            ],
            [word("the fly's “eat” button", "fair", "")],
        ],
        "checks": {
            "sign": check(
                "Does sugar push, or hold back?",
                "presses",
                2,
                push > 0.9,
                f"Can't tell. The best guesses say push {push:.0%} of the time. "
                "That is close to a coin flip.",
                "A cell can push the next one or brake it, depending on its chemical. A computer "
                f"guessed the chemicals, with odds. Roll those odds {DRAWS:,} times:",
                dots(push),
            ),
            "neighbours": check(
                "Would water do the same?",
                "sugar",
                1,
                len(p) > 5 * len(water),
                f"Hardly. {len(ev.water)} water cells have {len(water)} strong paths to the mouth. "
                f"{len(ev.sugar)} sugar cells have {len(p)}. “Sugar” is fine.",
                "Strong paths to the mouth cell (MN9). One caution: the cells were named sugar or "
                "water from their wiring, not by tasting tests, so this partly confirms itself.",
                bars(
                    [
                        (f"Sugar, {len(ev.sugar)} cells", len(p), str(len(p)), True),
                        (f"Water, {len(ev.water)} cells", len(water), str(len(water)), False),
                    ],
                    "paths",
                ),
            ),
            "label": check(
                "How much was measured?",
                "proves",
                0,
                False,
                "The connections were. What they do was only guessed, and it is one fly.",
                f"{len(on_path)} cells sit on these paths. The chemical they release was "
                f"measured in {known or 'none'} of them.",
                facts(
                    (True, "Connections, counted in images of a real brain"),
                    (known == len(on_path), "the cells' chemicals (a computer guessed them)"),
                    (False, "the brain at work (it was not alive when imaged)"),
                    (False, "more than one fly"),
                ),
            ),
            "routes": check(
                "Do all the routes agree?",
                "presses",
                2,
                downs == 0,
                f"No. {ups} of the {ups + downs} strong routes probably passes sugar's signal "
                f"on. The other {downs} probably flip it.",
                "The strong routes from the sugar cells to the mouth cell (MN9). The boxes are "
                "the cells in between.",
                pic,
            ),
            "threshold": check(
                "Does the wiring really get there?",
                "the “eat” button",
                3,
                kept[2][1] > kept[0][1] / 2,
                "Yes. Most paths are still there when you ignore tiny connections. "
                "That part is fine.",
                "Paths from sugar cells to the mouth cell, counting only connections with at "
                "least this many contact points (synapses):",
                bars([(f"{k} or more", v, str(v), False) for k, v in kept], "paths"),
            ),
        },
        "coda": "Flies do stick out their mouths for sugar; other experiments show that. "
        "The headline may well be right. This map just isn't the proof.",
    }


def taste_talk(ev: Evidence) -> dict:
    taste = set(ev.taste)
    n = len(taste)
    out = ev.e[ev.e["pre"].isin(taste) & (ev.e["pre"] != ev.e["post"])]
    inside = out[out["post"].isin(taste)]
    share = inside["weight"].sum() / out["weight"].sum()
    kept = []
    for k in THRESHOLDS:
        q = inside[inside["weight"] >= k]
        kept.append((k, len(set(q["pre"]) | set(q["post"]))))
    names = {"LB3a": "Water a", "LB3b": "Water b", "LB3c": "Sugar c", "LB3d": "Sugar d"}
    groups = []
    for t, name in names.items():
        o = out[out["pre"].isin(ev.ids(t))]
        s = o.loc[o["post"].isin(taste), "weight"].sum() / o["weight"].sum()
        groups.append((f"{name} ({t})", 100 * s, f"{s:.0%}", False))
    rows = ev.n[ev.n["neuron_id"].isin(taste)]
    top = rows[[c for c in ev.n.columns if c.startswith("nt_p_")]].max(axis=1).mean()
    return {
        "id": "taste-talk",
        "story": f"It's about {n} cells on a fly's tongue. Each one sends its own wire to the "
        "brain.",
        "expert": f"Direct connections among the labellar taste neurons LB3 and LB3a to LB3d "
        f"(n = {n}).",
        "slots": [
            [
                word(
                    "Fly's taste cells",
                    judge(kept[0][1] > 0.9 * n),
                    f"{of_all(kept[0][1], n)} cells are connected to another one.",
                ),
                word(
                    "A few of the fly's taste cells",
                    judge(kept[0][1] < n / 4, "too weak"),
                    f"It is {kept[0][1]} of {n} cells. Not a few.",
                ),
                word("All animals' taste cells", "too strong", "One fly was mapped."),
            ],
            [
                word(
                    "are wired",
                    judge(kept[2][1] > n / 2),
                    f"The wiring was counted: {kept[0][1]} cells connect, {kept[2][1]} of them "
                    "strongly.",
                ),
                word(
                    "might be wired",
                    judge(kept[2][1] < n / 2, "too weak"),
                    "The wiring was counted, not guessed. No “might” needed.",
                ),
                word(
                    "send flavours",
                    "too strong",
                    "The map shows a wire between cells, not what is said on it.",
                ),
            ],
            [
                word(
                    "to each other",
                    judge(len(inside) > 0, "wrong"),
                    f"{len(inside):,} direct connections run between them.",
                ),
                word(
                    "only to each other",
                    judge(share > 0.95),
                    f"Only {share:.0%} of their output goes to each other.",
                ),
            ],
        ],
        "checks": {
            "threshold": check(
                "Is the wiring a fluke?",
                "are wired",
                1,
                kept[2][1] > n / 2,
                f"No. {of_all(kept[0][1], n)} cells connect to another one, {kept[2][1]} of them "
                "strongly. “Are wired” is fine.",
                "Taste cells connected to another taste cell, counting only connections with at "
                "least this many contact points (synapses):",
                bars([(f"{k} or more", v, str(v), False) for k, v in kept], f"cells, of {n}"),
            ),
            "neighbours": check(
                "Is it just one odd group?",
                "fly's taste cells",
                0,
                min(g[1] for g in groups) > 5,
                "No. All four groups of these taste cells do it. That part is fine.",
                "Share of each group's output that goes to other taste cells:",
                bars(groups, "of output"),
            ),
            "sign": check(
                "Do they push or hold back?",
                "push or brake",
                None,
                None,
                "The headline never says push or brake. This check tested nothing you need.",
                "And the map is shaky on it: the best guess for each cell's chemical gets "
                f"{top:.0%} of the vote on average.",
                bars(
                    [
                        ("Best guess", 100 * top, f"{top:.0%}", True),
                        ("Other guesses", 100 * (1 - top), f"{1 - top:.0%}", False),
                    ],
                    "of the vote",
                ),
            ),
            "routes": check(
                "Do they connect directly?",
                "to each other",
                2,
                len(inside) > 0,
                f"Yes, {len(inside):,} times, with nothing in between. “To each other” is fine.",
                "Where the taste cells' output goes:",
                bars(
                    [
                        ("To each other", 100 * share, f"{share:.0%}", True),
                        ("Elsewhere", 100 * (1 - share), f"{1 - share:.0%}", False),
                    ],
                    "of output synapses",
                ),
            ),
            "label": check(
                "Was the wiring measured?",
                "are wired",
                1,
                True,
                "Yes. Connections are the one thing this map really counts. “Are wired” is fine.",
                "What the map has, and what it doesn't:",
                facts(
                    (True, "Connections, counted in images of a real brain"),
                    (False, "what the cells tell each other"),
                    (False, "more than one fly"),
                ),
            ),
        },
    }


def verify(headline: dict) -> None:
    """A check may only fail a line whose original wording is judged unfair, and vice versa."""
    for key, c in headline["checks"].items():
        if c["line"] is not None:
            fair = headline["slots"][c["line"]][0]["verdict"] == "fair"
            if c["holds"] != fair:
                raise ValueError(f"{headline['id']}/{key}: check and word verdict disagree")


def build_game(store) -> dict:
    ev = Evidence(store)
    headlines = [practice(), hunger_switch(ev), eat_button(ev), taste_talk(ev)]
    for h in headlines:
        verify(h)
    return {
        "checks": CHECKS,
        "headlines": headlines,
        "method": {"link_percent": 100 * LINK_FRACTION, "draws": DRAWS, "seed": SEED},
    }
