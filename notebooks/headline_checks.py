"""Kill the Headline: five checks on three invented headlines, computed from the teaching data.

Every number in the game comes from here. ``build_game`` returns plain dicts: the web page embeds
them as JSON (``scripts/build_headline_page.py``). The headlines are fiction.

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
LOOSE_FRACTION = 0.005
DRAWS, SEED = 2000, 0
CHECKS = {
    "threshold": ("Drop the weak links", "Does it survive if tiny connections don't count?"),
    "sign": ("Push or brake?", "Do these cells excite or quiet the next one?"),
    "routes": ("Trace the routes", "Which ways through the wiring are there?"),
    "neighbours": ("Try other cells", "Would different cells pass the same test?"),
    "label": ("Read the small print", "What was measured, and what was guessed?"),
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


def hunger_switch(ev: Evidence) -> dict:
    cell = "GNG232"
    p = ev.paths(ev.sugar)
    has = p["relays"].map(lambda r: cell in r)
    pic = route_picture(ev, p)
    n_routes = len(pic["routes"])
    kept = []
    for k in THRESHOLDS:
        q = ev.paths(ev.sugar, k)
        kept.append((k, int(q["relays"].map(lambda r: cell in r).sum())))
    own = p[has]
    tail = ev.push_share(own, start=1)
    out = ev.e[ev.e["pre"].isin(ev.sugar)]
    out = out.assign(post_type=out["post"].map(ev.type_of))
    out = out[(out["post_type"] != "") & ~out["post_type"].str.startswith("LB3")]
    partners = out.groupby("post_type")["weight"].sum().sort_values(ascending=False)
    rank = list(partners.index).index(cell) + 1
    top = [t for t in partners.index[:4] if t != cell] + [cell]
    loose = ev.paths(ev.sugar, fraction=LOOSE_FRACTION)
    n_loose = len({r for relays in loose["relays"] for r in relays})
    state_cols = [c for c in ev.n.columns if any(w in c for w in ("hung", "fed", "starv", "state"))]
    return {
        "id": "hunger-switch",
        "story": f"The story is about {cell}, a pair of brain cells between the sugar sensors on "
        "the fly's tongue and MN9, a neuron that moves its mouth.",
        "slots": [
            [
                word(
                    "Scientists find the fly's",
                    judge(n_routes == 1),
                    f"There are {n_routes} strong short routes from sugar to mouth. {cell} is on "
                    "one of them.",
                ),
                word(
                    "Scientists find a",
                    judge(n_routes > 1, "too weak"),
                    f"{cell} is on one of {n_routes} strong short routes.",
                ),
                word(
                    "Scientists hint at a",
                    judge(kept[2][1] == 0, "too weak"),
                    f"The links were counted, and {kept[2][1]} of {kept[0][1]} paths survive at "
                    "10 synapses. You can say “find”.",
                ),
            ],
            [
                word(
                    "hunger",
                    judge(bool(state_cols)),
                    "This map is one fly, frozen. Nothing in it says hungry or fed.",
                ),
                word("sugar-to-mouth", "fair", "That is where the traced routes start and end."),
                word("sleep", "wrong", "Nobody looked at sleep."),
            ],
            [
                word(
                    "switch",
                    "too strong",
                    "A switch turns something on and off. Wiring shows a connection, "
                    "not what happens when you flip it.",
                ),
                word("relay", "fair", "It receives from one end and connects on to the other."),
                word("mystery", "too weak", "You traced exactly where it sits."),
            ],
        ],
        "backs": [["routes", "neighbours", "threshold"], ["label"], ["label", "sign"]],
        "checks": {
            "threshold": {
                "finding": f"{cell} carries {kept[0][1]} strong paths from sugar cells to mouth. "
                f"Counting only links of 10 synapses or more, {kept[2][1]} are left.",
                "chart": bars([(f"{k}+ synapses", v, str(v), False) for k, v in kept], "paths"),
            },
            "sign": {
                "finding": f"From {cell} onward, the wiring pushes the mouth neuron in "
                f"{tail:.0%} of possible sign maps. These signs look steady.",
                "chart": dots(tail),
            },
            "routes": {
                "finding": f"{n_routes} strong routes run from sugar to mouth. {cell} is on one. "
                f"Take it away and {int((~has).sum())} of {len(p)} paths remain.",
                "chart": pic | {"focus": cell},
            },
            "neighbours": {
                "finding": f"{cell} is only number {rank} among the cell types sugar cells talk "
                f"to. Allow slightly weaker links and {n_loose} cell types sit on a route.",
                "chart": bars(
                    [(t, partners[t], f"{partners[t]:,}", t == cell) for t in top], "synapses"
                ),
            },
            "label": {
                "finding": f"The map has {len(ev.n.columns) - 1} facts per neuron. "
                f"{'None' if not state_cols else len(state_cols)} of them is about hunger.",
                "chart": facts(
                    (True, "Synapses counted in images of a real brain"),
                    (True, "Cell type and position"),
                    (bool(state_cols), "Whether the fly was hungry"),
                    (False, "Activity: the brain was not alive when imaged"),
                    (False, "More than one fly"),
                ),
            },
        },
    }


def eat_button(ev: Evidence) -> dict:
    p = ev.paths(ev.sugar)
    kept = [(k, len(ev.paths(ev.sugar, k))) for k in THRESHOLDS]
    push = ev.push_share(p)
    pic = route_picture(ev, p)
    water = ev.paths(ev.water)
    on_path = sorted({nid for path in p["path"] for nid in path})
    known = ev.known(on_path)
    return {
        "id": "eat-button",
        "story": "The story follows the wiring from the sugar sensors on the fly's tongue to MN9, "
        "a neuron that moves its mouth.",
        "slots": [
            [
                word(
                    "Brain map proves",
                    "too strong",
                    "One map of one fly. It can show a connection, but “proves” is a big word.",
                ),
                word("Brain map shows", "fair", "The links were counted, so the map shows them."),
                word(
                    "Brain map fails to show",
                    judge(len(p) == 0, "wrong"),
                    f"It does show them: {len(p)} strong paths.",
                ),
            ],
            [
                word(
                    "sugar",
                    judge(len(p) > 5 * len(water)),
                    f"{len(p)} strong paths start at sugar-type cells, {len(water)} at "
                    "water-type cells.",
                ),
                word(
                    "any taste",
                    judge(len(water) > len(p) / 2),
                    f"Only {len(water)} strong paths start at water-type cells, against "
                    f"{len(p)} for sugar-type.",
                ),
                word("the smell of sugar", "wrong", "These are taste cells, not smell cells."),
            ],
            [
                word(
                    "presses",
                    judge(push > 0.9),
                    f"The push wins in only {push:.0%} of possible sign maps. "
                    "This map can't tell a push from a brake.",
                ),
                word(
                    "can reach",
                    judge(len(p) > 0, "wrong"),
                    "A path is a way through. It doesn't say what the signal does there.",
                ),
                word(
                    "jams",
                    judge(push < 0.1, "wrong"),
                    f"The brake wins in only {1 - push:.0%} of possible sign maps.",
                ),
            ],
            [word("the fly's “eat” button", "fair", "")],
        ],
        "backs": [
            ["threshold", "routes", "label"],
            ["neighbours"],
            ["sign", "label", "routes"],
            [],
        ],
        "checks": {
            "threshold": {
                "finding": f"{kept[0][1]} strong paths link sugar cells to the mouth neuron. "
                f"Counting only links of 10 synapses or more, {kept[2][1]} are left.",
                "chart": bars([(f"{k}+ synapses", v, str(v), False) for k, v in kept], "paths"),
            },
            "sign": {
                "finding": f"Each cell's chemical is a guess with odds. Roll those odds "
                f"{DRAWS:,} times: the push beats the brake in {push:.0%}.",
                "chart": dots(push),
            },
            "routes": {
                "finding": f"{len(pic['routes'])} strong routes, and they disagree: "
                f"{sum(r['push'] >= 50 for r in pic['routes'])} probably passes the signal on, "
                f"{sum(r['push'] < 50 for r in pic['routes'])} probably flip it.",
                "chart": pic,
            },
            "neighbours": {
                "finding": f"Same test, different cells: water-type taste cells have "
                f"{len(water)} strong paths. Sugar-type cells have {len(p)}.",
                "chart": bars(
                    [
                        (f"Sugar-type, {len(ev.sugar)} cells", len(p), str(len(p)), True),
                        (f"Water-type, {len(ev.water)} cells", len(water), str(len(water)), False),
                    ],
                    "paths",
                ),
            },
            "label": {
                "finding": f"{len(on_path)} neurons sit on these paths. The chemical they release "
                f"was measured in {known or 'none'} of them.",
                "chart": facts(
                    (True, "Synapses counted in images of a real brain"),
                    (known == len(on_path), "Chemical measured (a computer guessed it)"),
                    (False, "“Sugar” cells tested with sugar (named from their wiring)"),
                    (False, "Activity: the brain was not alive when imaged"),
                ),
            },
        },
        "coda": "Flies do stick out their mouths for sugar; other experiments show that. "
        "The headline may well be right. This map just isn't the proof.",
    }


def taste_talk(ev: Evidence) -> dict:
    taste = set(ev.taste)
    out = ev.e[ev.e["pre"].isin(taste) & (ev.e["pre"] != ev.e["post"])]
    inside = out[out["post"].isin(taste)]
    share = inside["weight"].sum() / out["weight"].sum()
    kept = []
    for k in THRESHOLDS:
        q = inside[inside["weight"] >= k]
        kept.append((k, len(set(q["pre"]) | set(q["post"]))))
    names = {
        "LB3a": "Water-type a",
        "LB3b": "Water-type b",
        "LB3c": "Sugar-type c",
        "LB3d": "Sugar-type d",
    }
    groups = []
    for t, name in names.items():
        o = out[out["pre"].isin(ev.ids(t))]
        s = o.loc[o["post"].isin(taste), "weight"].sum() / o["weight"].sum()
        groups.append((name, 100 * s, f"{s:.0%}", False))
    own_glu = ev.n.loc[ev.n["neuron_id"].isin(taste)]
    top = own_glu[[c for c in ev.n.columns if c.startswith("nt_p_")]].max(axis=1).mean()
    n = len(taste)
    return {
        "id": "taste-talk",
        "story": f"The story is about {n} taste cells on the fly's tongue, each sending its own "
        "wire into the brain.",
        "slots": [
            [
                word(
                    "Fly's taste cells",
                    judge(kept[0][1] > 0.9 * n),
                    f"{kept[0][1]} of the {n} cells have a link to another one.",
                ),
                word(
                    "A few of the fly's taste cells",
                    judge(kept[0][1] < n / 4, "too weak"),
                    f"It is {kept[0][1]} of {n} cells, not a few.",
                ),
                word("All animals' taste cells", "too strong", "One fly was mapped."),
            ],
            [
                word(
                    "are wired",
                    judge(kept[2][1] > n / 2),
                    f"{kept[2][1]} cells keep a link even at 10 synapses or more.",
                ),
                word(
                    "might be wired",
                    judge(kept[2][1] < n / 2, "too weak"),
                    f"The links were counted, and {kept[2][1]} cells keep one at 10 synapses or "
                    "more. No “might” needed.",
                ),
                word(
                    "send flavours",
                    "too strong",
                    "Wiring shows a line between cells, not what is said on it.",
                ),
            ],
            [
                word(
                    "to each other",
                    judge(len(inside) > 0, "wrong"),
                    f"{len(inside):,} direct links run between them.",
                ),
                word(
                    "only to each other",
                    judge(share > 0.95),
                    f"Just {share:.0%} of their output goes to each other.",
                ),
            ],
        ],
        "backs": [
            ["threshold", "neighbours", "label"],
            ["threshold", "label"],
            ["routes", "neighbours"],
        ],
        "checks": {
            "threshold": {
                "finding": f"{kept[0][1]} of {n} cells link to another taste cell. Counting only "
                f"links of 10 synapses or more, {kept[2][1]} still do.",
                "chart": bars(
                    [(f"{k}+ synapses", v, f"{v}", False) for k, v in kept], f"cells, of {n}"
                ),
            },
            "sign": {
                "finding": "The best guess for each cell's chemical gets "
                f"{top:.0%} of the vote on average. Shaky. But does this headline say push "
                "or brake?",
                "chart": bars(
                    [
                        ("Best guess", 100 * top, f"{top:.0%}", True),
                        ("Other guesses", 100 * (1 - top), f"{1 - top:.0%}", False),
                    ],
                    "of the vote",
                ),
            },
            "routes": {
                "finding": f"No detour needed: {len(inside):,} direct links join taste cells. "
                f"They carry {share:.0%} of the cells' output; the rest goes elsewhere.",
                "chart": bars(
                    [
                        ("To each other", 100 * share, f"{share:.0%}", True),
                        ("To everyone else", 100 * (1 - share), f"{1 - share:.0%}", False),
                    ],
                    "of output synapses",
                ),
            },
            "neighbours": {
                "finding": "Every group does it. Each sends "
                f"{min(g[1] for g in groups):.0f} to {max(g[1] for g in groups):.0f} % of its "
                "output to other taste cells.",
                "chart": bars(groups, "of output to taste cells"),
            },
            "label": {
                "finding": "The claim is about connections, and connections are what was counted.",
                "chart": facts(
                    (True, "Synapses counted in images of a real brain"),
                    (True, "Which cell connects to which"),
                    (False, "What the cells tell each other"),
                    (False, "More than one fly"),
                ),
            },
        },
    }


def build_game(store) -> dict:
    ev = Evidence(store)
    return {
        "checks": {k: {"name": a, "ask": b} for k, (a, b) in CHECKS.items()},
        "headlines": [hunger_switch(ev), eat_button(ev), taste_talk(ev)],
        "method": {"link_percent": 100 * LINK_FRACTION, "draws": DRAWS, "seed": SEED},
    }
