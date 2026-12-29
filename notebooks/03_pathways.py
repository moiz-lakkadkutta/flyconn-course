# ---
# jupyter:
#   jupytext:
#     formats: ipynb,py:percent
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.6
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/moiz-lakkadkutta/flyconn-course/blob/main/notebooks/03_pathways.ipynb)
#
# # 3. Pathways: from taste to the tongue
#
# When a fly's mouthparts touch sugar, it extends its proboscis (its tongue) to feed. Notebook 1
# met the taste neurons (`LB3*`) and a proboscis motor neuron (`MN9`); notebook 2 found that no
# taste neuron connects to `MN9` directly. So how could the signal get there? Through
# **pathways**: chains of neurons, each connected to the next.
#
# **Learning goals.** By the end of this notebook you can
#
# 1. say what a path and a hop are, and find all short paths between two groups of neurons with
#    `find_paths`;
# 2. explain why the number of paths explodes with hops and shrinks with thresholds;
# 3. rank paths by **strength** (the product of input fractions) and compute one by hand;
# 4. summarise thousands of neuron-level paths as a handful of routes between cell types;
# 5. say what a path does *not* tell you.
#
# **Time:** about 50 minutes. **You need:** notebooks 1 and 2.

# %%
# @title Setup: run this cell first { display-mode: "form" }
import sys
import urllib.request
from pathlib import Path

if "google.colab" in sys.modules:
    # %pip install -q flyconn==0.5.1 matplotlib
    pass
if not Path("course_utils.py").exists():
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/moiz-lakkadkutta/flyconn-course/main/notebooks/course_utils.py",
        "course_utils.py",
    )

import matplotlib.pyplot as plt
import pandas as pd
from flyconn.graph import ConnectivityMatrix, find_paths
from flyconn.uncertainty import path_stability

import course_utils as cu

pd.set_option("display.max_rows", 20)
pd.set_option("display.max_colwidth", 60)

# %% [markdown]
# ## 1. Sources and targets
#
# A path search needs a start set (**sources**) and an end set (**targets**).
#
# - Sources: all labellar taste neurons, `LB3` and `LB3a`–`LB3d`. Each subtype has a
#   taste: `LB3a` water, `LB3b` sugar and low salt, `LB3c` **sugar**, `LB3d` high salt or heavy
#   metals (Tastekin et al. 2026). The names come from matching cells between flies and to
#   genetically labelled lines, not from recordings of these cells.
# - Targets: the two `MN9` motor neurons.

# %%
store = cu.open_store()
neurons = store.neurons()
cell_type = neurons["cell_type"].fillna("")

lb3 = neurons.loc[cell_type.str.startswith("LB3"), "neuron_id"].tolist()
mn9 = neurons.loc[cell_type == "MN9", "neuron_id"].tolist()
print(f"{len(lb3)} taste neurons, {len(mn9)} MN9 neurons")
neurons.loc[cell_type.str.startswith("LB3"), "cell_type"].value_counts()

# %% [markdown]
# ## 2. The connectivity matrix
#
# `find_paths` works on a `ConnectivityMatrix`: a table with one row and one column per neuron,
# holding the number of synapses from the row neuron onto the column neuron. Almost every entry
# is zero, so flyconn stores only the non-zero ones.
#
# > **Teaching-data limit.** The teaching subset holds every connection of the taste neurons'
# > targets and of MN9's inputs. That is enough for every path of **up to 3 hops**, and no more.
# > Longer paths need the full dataset.

# %%
m = ConnectivityMatrix.from_store(store, min_weight=1)
print(f"{m.n:,} neurons, {m.weights.nnz:,} non-zero entries")

# %% [markdown]
# ## 3. A first search
#
# A **hop** is one connection. A 1-hop path is a direct connection (taste neuron → MN9); a
# 2-hop path has one neuron in the middle (a **relay**); a 3-hop path has two.

# %%
paths = find_paths(m, lb3, mn9, max_hops=3, label="cell_type")
by_hops = paths.groupby("hops").size()
assert 1 not in by_hops.index  # claims in the text below
assert 100 < by_hops[2] < 1_000 and 150_000 < by_hops[3] < 250_000
by_hops

# %% [markdown]
# No direct connections, a few hundred 2-hop paths, and about two hundred thousand 3-hop paths.
# Each extra hop multiplies the count by the number of partners per neuron, so path counts grow
# explosively.
#
# One row is one path. For now, ignore `signs` and `path_sign`: they are the subject of
# notebook 4.

# %%
paths.head(3)

# %% [markdown]
# ## 4. Thresholds shrink the answer
#
# Notebook 2 showed that most connections are one or two synapses. Requiring every hop to have
# at least `min_weight` synapses removes the weak links, and with them most paths.

# %%
counts = pd.Series(
    {k: len(find_paths(m, lb3, mn9, max_hops=3, min_weight=k)) for k in (1, 3, 5, 10)},
    name="paths",
).rename_axis("min_weight")
assert counts[1] > 100 * counts[10]  # claim in the text below
counts

# %%
ax = counts.plot.bar(logy=True, figsize=(6, 3), rot=0)
ax.set_ylabel("paths (log scale)")
ax.set_title("LB3* → MN9 paths of up to 3 hops")
plt.tight_layout()

# %% [markdown]
# From threshold 1 to threshold 10, the number of paths falls more than a hundredfold. "How many
# routes connect taste to MN9?" has no answer without a threshold.

# %% [markdown]
# ## 5. Strength: which paths matter most?
#
# Counting paths treats a 1-synapse link like a 300-synapse one. A better ranking uses notebook
# 2's **input fraction**: the synapses on a link divided by everything the receiving neuron
# gets. A path's **strength** is the product of its links' input fractions. It is small when
# any link is a small share of its target's input.

# %%
strong = find_paths(m, lb3, mn9, max_hops=3, min_weight=5, label="cell_type")
strong[["labels", "weights", "strength"]].head(10)

# %% [markdown]
# Check the top path by hand. Its links carry 87, 46 and 348 synapses; divide each by the total
# input of the neuron that receives it.

# %%
top = strong.iloc[0]
total_input = neurons.set_index("neuron_id")["input_synapses_total"]
fractions = [w / total_input[post] for w, post in zip(top["weights"], top["path"][1:], strict=True)]
by_hand = fractions[0] * fractions[1] * fractions[2]
print([round(f, 4) for f in fractions], f"product = {by_hand:.2e}")
assert abs(by_hand - top["strength"]) < 1e-12

# %% [markdown]
# Even the strongest path has a strength of about 0.00002: the middle relay (`GNG108`) gets
# fewer than 1 % of its input from the first relay. Each neuron listens to thousands of others,
# so any single route is a small share. Strength is useful for **ranking**, not as a
# probability.

# %% [markdown]
# ## 6. From thousands of paths to a few routes
#
# A stricter filter keeps only links that are at least 1 % of the receiving neuron's input
# (`min_edge_fraction=0.01`). Then summarise by cell type.

# %%
core = find_paths(m, lb3, mn9, max_hops=3, min_edge_fraction=0.01, label="cell_type")
relay_types = sorted({str(lab) for labels in core["labels"] for lab in labels[1:-1]})
assert len(relay_types) == 6  # claim in the text below
print(f"{len(core)} paths through {len(relay_types)} relay types:", ", ".join(relay_types))

# %%
cu.plot_type_paths(core, title="LB3* → MN9, links ≥ 1 % of input (line width ~ strength)")
plt.tight_layout()

# %% [markdown]
# Six relay types carry every path at this filter. flyconn's own documentation reports the same
# six for MaleCNS, which is a useful cross-check of the teaching subset.
#
# Which taste neurons start these routes?

# %%
starts = core["labels"].map(lambda labels: labels[0]).value_counts()
assert starts["LB3c"] > len(core) / 2 and starts["LB3d"] > len(core) / 4  # claims in the text
starts

# %% [markdown]
# Most start at `LB3c` (sugar), which fits behaviour: sugar makes a fly extend its proboscis. But
# more than a quarter start at `LB3d`, which senses high salt or heavy metals, and flies avoid
# those. So a strong route to the mouth is not special to sugar, and a route alone does not say
# what the signal does when it arrives.

# %% [markdown]
# ## 7. Does the answer survive a different threshold?
#
# `path_stability` repeats the search at several synapse thresholds and reports, for each path,
# the fraction of thresholds at which it exists (`threshold_presence`).

# %%
stability = path_stability(
    m, lb3, mn9, thresholds=(1, 5, 10, 20), min_edge_fraction=0.01, n_samples=10, label="cell_type"
)
presence = stability.paths["threshold_presence"].value_counts().sort_index()
print(presence.to_dict())
assert presence[1.0] < len(core) / 2  # claim in the text below

# %% [markdown]
# Fewer than half of the paths exist at all four thresholds. A path that appears only at low
# thresholds rests on one weak link; report it with its threshold, or not at all.
#
# > **What a path is not.** A path is **wiring**: a signal *could* travel this way. It does not
# > say whether it does, how fast, or whether it excites or inhibits MN9 (notebook 4). Answering
# > those needs a model of activity (notebooks 5–7), and a model's output is a **prediction**.

# %% [markdown]
# ## Exercises
#
# **Exercise 1.** At `min_weight=5`, find the 2-hop paths (`max_hops=2`). Which relay types
# connect a taste neuron to MN9 through a single neuron, and which carries the most strength?

# %%
# your code here

# %%
# @title Solution 1 { display-mode: "form" }
two_hop = find_paths(m, lb3, mn9, max_hops=2, min_weight=5, label="cell_type")
relay = two_hop["labels"].map(lambda labels: labels[1])
summary = (
    two_hop.groupby(relay)
    .agg(paths=("path", "size"), strength=("strength", "sum"))
    .sort_values("strength", ascending=False)
)
assert summary.index[0] == "GNG089"
summary

# %% [markdown]
# **Exercise 2.** With `min_edge_fraction=0.001`, count the paths ending at each MN9. Which one
# has more? Use notebook 1 (the two MN9s receive very different numbers of synapses) to explain
# why a *fraction* filter favours that one.

# %%
# your code here

# %%
# @title Solution 2 { display-mode: "form" }
loose = find_paths(m, lb3, mn9, max_hops=3, min_edge_fraction=0.001)
per_target = loose.groupby("target").size()
print(per_target.to_dict())
print(total_input[mn9].to_dict())
assert per_target.idxmax() == total_input[mn9].idxmin()
print(
    "The MN9 with fewer input synapses has more paths: the same number of synapses is a "
    "larger fraction of a smaller total, so more of its links pass a fraction filter."
)

# %% [markdown]
# **Exercise 3.** Search from `LB3a` (water) and `LB3b` (sugar and low salt) only, with
# `min_edge_fraction=0.01`. How many paths and relay types are left? Does this show that these
# neurons cannot drive MN9?

# %%
# your code here

# %%
# @title Solution 3 { display-mode: "form" }
quiet = neurons.loc[cell_type.isin(["LB3a", "LB3b"]), "neuron_id"].tolist()
quiet_paths = find_paths(m, quiet, mn9, max_hops=3, min_edge_fraction=0.01, label="cell_type")
print(
    len(quiet_paths), "paths;", sorted({str(x) for ls in quiet_paths["labels"] for x in ls[1:-1]})
)
assert len(quiet_paths) < len(core) / 10
print(
    "Far fewer strong routes, but not none, and weaker or longer routes are filtered out "
    "here. Wiring alone cannot rule out an effect; it only ranks candidate routes."
)

# %% [markdown]
# ## Summary
#
# - A path is a chain of connections; `find_paths` lists every path up to `max_hops`.
# - Path counts explode with hops and collapse with thresholds, so always report the filter.
# - Strength (the product of input fractions) ranks paths; summarising by cell type turns
#   thousands of paths into a few routes, here six relay types.
# - Paths are wiring, not activity.
#
# **Go further (grad level).** `flyconn.graph.effective_by_hops` sums the input-fraction matrix
# over *all* paths at once (a matrix power) instead of listing them. Compare its 3-hop total
# with the summed `strength` of the paths found here. Why do they differ?
#
# **Next:** notebook 4, *Signs are guesses*: does each route excite or inhibit MN9, and how sure
# can you be?
#
# *Data: MaleCNS v1.0, Berg et al. 2026, Cell, doi:10.1016/j.cell.2026.08.015 (CC BY 4.0), via
# [flyconn](https://github.com/moiz-lakkadkutta/flyconn). Course text CC BY 4.0, code
# Apache-2.0.*
