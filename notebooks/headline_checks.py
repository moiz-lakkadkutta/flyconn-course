"""Kill the Headline: five checks on three invented headlines, computed from the teaching data.

Every number about the fly comes from here; the practice round is made up. ``build_game`` returns
plain dicts, which ``scripts/build_headline_page.py`` embeds in the web page as JSON.

Hand-picked: the headlines, the word choices, the reasons given for each choice, and the 1 % link
filter (the course's notebook 3 uses it). Whether a word is fair is decided by a rule on the
computed numbers wherever the data can decide it.

The words of a headline are judged one line at a time, so the choices are picked such that a
headline is true exactly when each of its lines is. The true ones are
listed in ``tests/test_headline_checks.py``. A true but needlessly timid wording ("too weak")
counts as true.
"""

from __future__ import annotations

import numpy as np
from flyconn.graph import ConnectivityMatrix, find_paths
from flyconn.uncertainty import sample_signs

THRESHOLDS = (1, 5, 10, 20)
LINK_FRACTION = 0.01  # a link counts if it is >= 1 % of the receiving neuron's input
STRICT, LOOSE = 0.015, 0.0075  # two other cuts, to show how much the choice matters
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
        # two ways to turn the transmitter predictions into odds; notebook 4 compares them
        self.draws, self.draws_other = (
            np.stack(list(sample_signs(self.m.meta, DRAWS, seed=SEED, model=model)))
            for model in ("probabilities", "confidence")
        )
        # taste of each type: flywire_annotations v3.2.0 (Tastekin et al. 2026)
        self.water = self.ids("LB3a")
        self.low_salt = self.ids("LB3b")  # sugar and low salt
        self.sugar = self.ids("LB3c")
        self.salt = self.ids("LB3d")  # high salt or heavy metals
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

    def starts(self, paths) -> int:
        """How many taste cells have at least one of these paths, i.e. "a route" in plain words."""
        return len({path[0] for path in paths["path"]})

    def routes_at(self, fraction) -> int:
        """How many sugar-to-mouth routes survive this cut on connection strength."""
        return self.paths(self.sugar, fraction=fraction)["relays"].nunique()

    def push_share(self, paths, start: int = 0, draws=None) -> float:
        """Share of sign draws in which the strength-weighted sum of path signs is positive.

        ``start=1`` leaves out the first sender (the taste neuron).
        """
        draws = self.draws if draws is None else draws
        net = np.zeros(DRAWS)
        for path, strength in zip(paths["path"], paths["strength"], strict=True):
            idx = self.m.index_of(np.asarray(path[start:-1]))
            net += draws[:, idx].prod(axis=1) * strength
        return float((net > 0).mean())

    def known(self, ids) -> int:
        return int(self.n.loc[self.n["neuron_id"].isin(ids), "nt_known"].notna().sum())


def bars(rows, unit=""):
    return {
        "kind": "bars",
        "unit": unit,
        "rows": [
            {"label": str(a), "value": float(v), "text": t, "hot": bool(h), "code": "".join(code)}
            for a, v, t, h, *code in rows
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


def check(ask, tests, line, holds, plain, finding="", chart=None, expert="", codes=False):
    """One check. ``line`` is the headline line it tests, or None if it tests none of them.

    ``finding`` sits behind "Show the numbers". ``expert`` is added on the expert route, which also
    shows the charts labelled with cell-type codes (``codes``).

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
        "expert": expert,
        "codes": codes,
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
    strict, loose = ev.routes_at(STRICT), ev.routes_at(LOOSE)
    pair = set(ev.ids(cell))
    direct = ev.e["pre"].isin(pair) & ev.e["post"].isin(ev.mn9)
    assert len(pair) == 2 and not direct.any()  # the story says "two cells", "no direct synapse"
    kept = []
    for k in THRESHOLDS:
        q = ev.paths(ev.sugar, k)
        kept.append((k, ev.starts(q[q["relays"].map(lambda r: cell in r)])))
    tail = ev.push_share(p[has], start=1)
    tail_other = ev.push_share(p[has], start=1, draws=ev.draws_other)
    out = ev.e[ev.e["pre"].isin(ev.sugar)]
    out = out.assign(post_type=out["post"].map(ev.type_of))
    out = out[out["post_type"] != ""]
    partners = out.groupby("post_type")["weight"].sum().sort_values(ascending=False)
    rank = list(partners.index).index(cell) + 1
    top = list(partners.index[:rank])
    among = " Sugar cells themselves are among them." if "LB3c" in top[:-1] else ""
    state_cols = [c for c in ev.n.columns if any(w in c for w in ("hung", "fed", "starv", "state"))]
    return {
        "id": "hunger-switch",
        "story": "When a fly tastes sugar, its brain may pass the message on to its mouth. This "
        "headline is about two tiny cells that could carry that message.",
        "expert": f"{cell} ({len(ev.ids(cell))} neurons) between sugar taste neurons (LB3c, "
        f"n = {len(ev.sugar)}) and the proboscis motor neuron MN9 (n = {len(ev.mn9)}). "
        "The taste names come from matching these cells to cells in another fly (Tastekin et al. "
        "2026), not from tasting tests.",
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
                word("every fly's", "too strong", "This map is of one fly."),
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
                    "A switch turns things on and off. The map only shows a route.",
                ),
                word("route", "fair", "Follow the wiring cell by cell and you get there."),
                word("wire", "wrong", "It is a chain of several cells, not one wire."),
            ],
        ],
        "checks": {
            "routes": check(
                "Is there another way round?",
                "only",
                1,
                others == 0,
                f"Yes. {others} other strong routes lead from sugar to mouth without those "
                "two cells.",
                "What counts as strong is our choice: every connection must supply at least "
                f"{LINK_FRACTION:.0%} of what the next cell receives. A stricter rule "
                f"({STRICT:.1%}) leaves {strict} route. A looser one ({LOOSE:.2%}) gives {loose}. "
                "The other routes are weaker, not absent.",
                pic | {"focus": cell},
                expert=f"The two cells are {cell}. They have no direct synapse onto MN9; the route "
                f"continues through DNge080. {int((~has).sum())} of the {len(p)} cell-to-cell "
                f"paths avoid {cell}. If the predicted transmitters are right, "
                f"{brakes} of the other {others} routes would probably inhibit MN9.",
                codes=True,
            ),
            "label": check(
                "Does the map know about hunger?",
                "hunger",
                2,
                bool(state_cols),
                "No. It is a map of one fly's wiring. Nothing in it says hungry or full.",
                "What the map records, and what it doesn't:",
                facts(
                    (True, "Connections, counted in images of a real brain"),
                    (True, "What kind of cell each one is"),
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
                "It may push the mouth's nerve cell, if a computer's guesses are right. But a push "
                "is not an on/off switch, and nobody watched it work.",
                "A nerve cell can push the next one or hold it back. Here a computer guessed "
                f"which. We tried its guesses in {DRAWS:,} random versions, starting from the two "
                f"cells in the story. It came out as a push in {tail:.0%} of them.",
                dots(tail),
                expert=f"From {cell} onward, the taste neurons' own sign left out. That is the "
                f"“probabilities” sign model; the “confidence” model gives {tail_other:.0%}.",
            ),
            "threshold": check(
                "Is it just a few stray connections?",
                "find",
                0,
                kept[2][1] > kept[0][1] / 2,
                "No. Leave out the smallest connections and the route is still there. “Find” is "
                "fine.",
                "Sugar cells with a strong route to the mouth through the two cells in the story, "
                "counting only connections with at least this many contact points:",
                bars([(f"{k} or more", v, str(v), False) for k, v in kept], "sugar cells"),
                expert="This varies the synapse count only, not the 1% cut, which matters more.",
            ),
            "neighbours": check(
                "Do sugar cells talk mostly to these?",
                "only",
                1,
                rank == 1,
                f"No. {rank - 1} other kinds get stronger connections.{among}",
                "Counted in contact points, the spots where one cell signals to the next. The two "
                f"cells in the story get {partners[cell]:,} from the sugar cells. The top "
                f"kind gets {partners.iloc[0]:,}.",
                bars([(t, partners[t], f"{partners[t]:,}", t == cell) for t in top], "synapses"),
                expert="Identified cell types only. LB3c are the sugar cells themselves.",
                codes=True,
            ),
        },
    }


def eat_button(ev: Evidence) -> dict:
    p = ev.paths(ev.sugar)
    kept = [(k, ev.starts(ev.paths(ev.sugar, k))) for k in THRESHOLDS]
    push = ev.push_share(p)
    push_other = ev.push_share(p, draws=ev.draws_other)
    pic = route_picture(ev, p)
    ups = sum(r["push"] >= 50 for r in pic["routes"])
    downs = len(pic["routes"]) - ups
    n_sugar = ev.starts(p)
    others = [
        ("Water", ev.water),
        ("Sugar/low salt", ev.low_salt),
        ("Salt or metals", ev.salt),
    ]
    others = [(name, ids, ev.paths(ids)) for name, ids in others]
    n_water, _, n_salt = (ev.starts(q) for _, _, q in others)
    # the headline does not say "only sugar", so other tastes with a route do not make it wrong
    sugar_fair = n_sugar > len(ev.sugar) / 2
    assert n_salt > 0  # the text says that sugar is not the only taste with a route
    lean = (
        "lean towards holding it back, but not firmly"
        if max(push, push_other) < 0.5
        else "lean towards a push, but not firmly"
        if min(push, push_other) > 0.5
        else "disagree"
    )
    on_path = sorted({nid for path in p["path"] for nid in path})
    known = ev.known(on_path)
    return {
        "id": "eat-button",
        "story": "The “eat button” is our name for a nerve cell that moves the fly's mouth. Sugar "
        "is tasted by cells on its tongue.",
        "expert": f"Paths from sugar taste neurons (LB3c, n = {len(ev.sugar)}) to "
        f"the proboscis motor neuron MN9 (n = {len(ev.mn9)}), with predicted transmitter signs. "
        "The taste names come from matching these cells to cells in another fly (Tastekin et al. "
        "2026), not from tasting tests.",
        "paths": True,
        "slots": [
            [
                word(
                    "Brain map proves",
                    "too strong",
                    "One fly, and one way of counting. That shows it. It doesn't prove it.",
                ),
                word("Brain map shows", "fair", "The connections were counted. It shows them."),
                word(
                    "Brain map denies",
                    "wrong",
                    "The map doesn't say no to any of this.",
                ),
            ],
            [
                word(
                    "sugar",
                    judge(sugar_fair),
                    f"{n_sugar} of {len(ev.sugar)} sugar cells have a strong route to the mouth.",
                ),
                word(
                    "any taste",
                    "too strong",
                    f"Of the {len(ev.water)} water cells we checked, {n_water} has a strong route.",
                ),
                word("the smell of sugar", "wrong", "These cells taste. They don't smell."),
            ],
            [
                word(
                    "presses",
                    judge(min(push, push_other) > 0.9),
                    "The map can't tell whether sugar pushes the button or holds it back.",
                ),
                word(
                    "has a route to",
                    judge(len(p) > 0, "wrong"),
                    "The wiring gets there. What the signal does there is unknown.",
                ),
                word(
                    "blocks",
                    judge(max(push, push_other) < 0.1),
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
                min(push, push_other) > 0.9,
                f"Can't tell. A computer had to guess, and its guesses {lean}.",
                "A nerve cell can push the next one or hold it back. Here a computer guessed "
                f"which. We tried its guesses in {DRAWS:,} random versions: sugar pushed the "
                f"button in {push:.0%} of them. A second way of using the guesses gives "
                f"{push_other:.0%}.",
                dots(push),
                expert=f"Share of draws with a net positive path sum: {push:.0%} with the "
                f"“probabilities” sign model, {push_other:.0%} with “confidence”.",
            ),
            "neighbours": check(
                "Do other tastes get there too?",
                "sugar",
                1,
                sugar_fair,
                f"Yes, some. {n_sugar} of {len(ev.sugar)} sugar cells have a strong route to the "
                f"mouth, but so do {n_salt} of {len(ev.salt)} cells for high salt or metals. The "
                "headline doesn't say “only sugar”, so “sugar” is fine.",
                f"Water barely gets there: {n_water} of {len(ev.water)} cells. A route is not an "
                "effect: flies avoid very salty food. The taste names come from matching these "
                "cells to cells in another fly, not from tasting tests.",
                bars(
                    [(f"Sugar, of {len(ev.sugar)}", n_sugar, str(n_sugar), True)]
                    + [
                        (f"{name}, of {len(ids)}", ev.starts(q), str(ev.starts(q)), False)
                        for name, ids, q in others
                    ],
                    "cells with a strong route",
                ),
                expert=f"In cell-to-cell paths: {len(p)} from sugar (LB3c), "
                + ", ".join(
                    f"{len(q)} from {t}"
                    for t, (_, _, q) in zip(("LB3a", "LB3b", "LB3d"), others, strict=True)
                )
                + ".",
            ),
            "label": check(
                "How much was measured?",
                "proves",
                0,
                False,
                "The connections were. What they do was only guessed, and this map is of one fly.",
                f"{len(on_path)} cells sit on the strong routes. The chemical they release was "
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
                f"Probably not. If a computer's guesses are right, {ups} of the {ups + downs} "
                f"strong routes passes sugar's signal on and {downs} flip it.",
                f"With a stricter rule for “strong” ({STRICT:.1%} instead of "
                f"{LINK_FRACTION:.0%}) there is {ev.routes_at(STRICT)} route. With a looser one "
                f"({LOOSE:.2%}) there are {ev.routes_at(LOOSE)}.",
                pic,
                expert="Boxes are the cell types between LB3c and MN9. Signs leave out the "
                "taste neuron's own.",
                codes=True,
            ),
            "threshold": check(
                "Does the wiring really get there?",
                "the “eat” button",
                3,
                kept[2][1] > kept[0][1] / 2,
                "Yes. Leave out the smallest connections and it still does. That part is fine.",
                "Sugar cells with a strong route to the mouth, counting only connections with at "
                "least this many contact points:",
                bars([(f"{k} or more", v, str(v), False) for k, v in kept], "sugar cells"),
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
    every = ev.n.loc[ev.n["neuron_id"].isin(taste), "output_synapses_total"].sum()
    share_all = inside["weight"].sum() / every  # output onto unidentified fragments included
    kept = []
    for k in THRESHOLDS:
        q = inside[inside["weight"] >= k]
        kept.append((k, len(set(q["pre"]) | set(q["post"]))))
    names = {
        "LB3a": "Water",
        "LB3b": "Sugar/low salt",
        "LB3c": "Sugar",
        "LB3d": "Salt or metals",
    }
    groups = []
    for t, name in names.items():
        o = out[out["pre"].isin(ev.ids(t))]
        s = o.loc[o["post"].isin(taste), "weight"].sum() / o["weight"].sum()
        groups.append((name, 100 * s, f"{s:.0%}", False, t))
    rows = ev.n[ev.n["neuron_id"].isin(taste)]
    top = rows[[c for c in ev.n.columns if c.startswith("nt_p_")]].max(axis=1).mean()
    return {
        "id": "taste-talk",
        "story": f"This one is about {n} taste cells on a fly's tongue. Each one sends its own "
        "wire to the brain.",
        "expert": f"Direct connections among the labellar taste neurons LB3 and LB3a to LB3d "
        f"(n = {n}); a connection is 1 synapse or more. The page checks no other taste neurons.",
        "slots": [
            [
                word(
                    "Fly's taste cells",
                    judge(kept[0][1] > 0.9 * n),
                    f"{of_all(kept[0][1], n)} cells we checked connect to another one.",
                ),
                word(
                    "A few of the fly's taste cells",
                    judge(kept[0][1] < n / 4, "too weak"),
                    f"It is {kept[0][1]} of the {n} cells we checked.",
                ),
                word("All animals' taste cells", "too strong", "This map is of one fly."),
            ],
            [
                word(
                    "are wired",
                    judge(kept[2][1] > n / 2),
                    "The connections were counted in images of a real brain.",
                ),
                word(
                    "seem wired",
                    judge(kept[2][1] < n / 2, "too weak"),
                    "The connections were counted, so you can say “are”.",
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
                    "Most of the output we can trace goes to other cells.",
                ),
            ],
        ],
        "checks": {
            "threshold": check(
                "Is it just a few stray connections?",
                "are wired",
                1,
                kept[2][1] > n / 2,
                f"No. {of_all(kept[0][1], n)} cells connect to another one, {kept[2][1]} of them "
                f"through {kept[2][0]} or more contact points. “Are wired” is fine.",
                "Taste cells connected to another taste cell, counting only connections with at "
                "least this many contact points:",
                bars([(f"{k} or more", v, str(v), False) for k, v in kept], f"cells, of {n}"),
            ),
            "neighbours": check(
                "Is it just one odd group?",
                "fly's taste cells",
                0,
                min(g[1] for g in groups) > 5,
                "No. All four groups of these taste cells do it. That part is fine.",
                "Share of each group's traced output that goes to other taste cells. The groups "
                "are named by matching them to cells in another fly, not from tasting tests.",
                bars(groups, "of output"),
                expert="Traced output means synapses onto identified neurons.",
            ),
            "sign": check(
                "Do they push or hold back?",
                "push or brake",
                None,
                None,
                "The headline never says push or brake. This check tested nothing you need.",
                "And the map is shaky on it. A computer guessed each cell's chemical, and its "
                f"top guess gets {top:.0%} of the odds on average.",
                bars(
                    [
                        ("Best guess", 100 * top, f"{top:.0%}", True),
                        ("Other guesses", 100 * (1 - top), f"{1 - top:.0%}", False),
                    ],
                    "of the odds",
                ),
            ),
            "routes": check(
                "Do they connect directly?",
                "to each other",
                2,
                len(inside) > 0,
                f"Yes, {len(inside):,} times, with nothing in between. “To each other” is fine.",
                "Where the taste cells' output goes, if the map can name the receiving cell:",
                bars(
                    [
                        ("To each other", 100 * share, f"{share:.0%}", True),
                        ("Elsewhere", 100 * (1 - share), f"{1 - share:.0%}", False),
                    ],
                    "of traced output",
                ),
                expert=f"The share is of output onto identified neurons. Of all their output "
                f"synapses, fragments included, it is {share_all:.1%}.",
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
        "method": {
            "link_percent": 100 * LINK_FRACTION,
            "draws": DRAWS,
            "seed": SEED,
            "cuts": [[100 * f, ev.routes_at(f)] for f in (STRICT, LINK_FRACTION, LOOSE)],
        },
    }
