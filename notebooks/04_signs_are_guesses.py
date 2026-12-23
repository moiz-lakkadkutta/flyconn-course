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
# [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/moiz-lakkadkutta/flyconn-course/blob/main/notebooks/04_signs_are_guesses.ipynb)
#
# # 4. Signs are guesses
#
# Notebook 3 found the routes from taste neurons to `MN9`. But a route can **excite** MN9 (make
# it more likely to fire) or **inhibit** it. Which one depends on the neurotransmitters along
# the way. About half of the neurons in this dataset have a transmitter known from experiments
# (`nt_known`, notebook 1), but **none of the neurons on these routes do**: all their labels are
# a classifier's **prediction**. This notebook turns predictions into signs and measures how much
# the answer depends on the guess.
#
# **Learning goals.** By the end of this notebook you can
#
# 1. explain how a predicted transmitter becomes a sign (+1 or −1), and name the assumption;
# 2. compute a path's sign, and see why one fixed rule gives a confident-looking answer;
# 3. **sample** signs from the classifier's probabilities and measure each path's sign
#    stability;
# 4. find where the uncertainty comes from, and which measurement would reduce it most.
#
# **Time:** about 50 minutes. **You need:** notebooks 1 and 3.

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
import numpy as np
import pandas as pd
from flyconn.graph import ConnectivityMatrix, find_paths, sign_table
from flyconn.uncertainty import path_stability, sample_signs

import course_utils as cu

pd.set_option("display.max_rows", 20)
pd.set_option("display.max_colwidth", 60)

# %% [markdown]
# Rebuild notebook 3's core result: every taste → MN9 path of up to 3 hops whose links are each
# at least 1 % of the receiving neuron's input.

# %%
store = cu.open_store()
neurons = store.neurons()
cell_type = neurons["cell_type"].fillna("")
lb3 = neurons.loc[cell_type.str.startswith("LB3"), "neuron_id"].tolist()
mn9 = neurons.loc[cell_type == "MN9", "neuron_id"].tolist()

m = ConnectivityMatrix.from_store(store, min_weight=1)
core = find_paths(m, lb3, mn9, max_hops=3, min_edge_fraction=0.01, label="cell_type")
print(f"{len(core)} paths")

# %% [markdown]
# Before trusting any sign, check which transmitters on these paths were measured.

# %%
census = cu.load_census()
on_path = neurons[neurons["neuron_id"].isin({nid for path in core["path"] for nid in path})]
print(f"whole dataset: {census['nt_known'].notna().sum():,} of {len(census):,} neurons measured")
print(f"on these paths: {on_path['nt_known'].notna().sum()} of {len(on_path)} neurons measured")
assert 0.4 < census["nt_known"].notna().mean() < 0.6  # "about half" in the text above
assert on_path["nt_known"].isna().all()  # "none of the neurons on these routes"

# %% [markdown]
# ## 1. From transmitter to sign
#
# flyconn turns each transmitter into a sign with a fixed table:

# %%
sign_table()

# %% [markdown]
# Acetylcholine is treated as excitatory (+1); GABA, glutamate and histamine as inhibitory
# (−1). This is a common modelling rule (Shiu et al. 2024), and it is an **assumption**: in
# flies, glutamate inhibits through some receptors and excites through others, and a neuron's
# effect also depends on the receptors of the cell it talks to.
#
# A path's sign is the product of the signs of its senders: two inhibitory steps make an
# excitatory path ("inhibiting an inhibitor").

# %% [markdown]
# ## 2. One rule, one answer
#
# With each neuron's consensus label (`nt_pred`) and the table above, every path gets one sign.

# %%
signs = core["path_sign"].value_counts()
assert signs.to_dict() == {1: 44, -1: 30}  # numbers in the text below
signs

# %% [markdown]
# 44 paths excite MN9 and 30 inhibit it. Which relays make a path inhibitory?

# %%
relay_ids = sorted({nid for path in core["path"] for nid in path[1:-1]})
nt_cols = [f"nt_p_{nt}" for nt in ("acetylcholine", "glutamate", "gaba")]
by_id = neurons.set_index("neuron_id")
by_id.loc[relay_ids, ["cell_type", "side", "nt_pred", "nt_conf", *nt_cols]].sort_values(
    "cell_type"
).round(2)

# %% [markdown]
# The relays look clear-cut: `DNge051` and `GNG130` are confidently GABAergic, the rest
# confidently cholinergic. So far the answer looks solid.
#
# Now look at the **taste neurons themselves**, the first sender on every path. Their consensus
# label is acetylcholine. As in notebook 1, compare it with each neuron's own classifier vote.

# %%
taste = neurons[cell_type.str.startswith("LB3")]
own_vote = taste[[c for c in taste.columns if c.startswith("nt_p_")]].idxmax(axis=1)
own_table = pd.crosstab(taste["cell_type"], own_vote.str.removeprefix("nt_p_").rename("own vote"))
assert own_table.loc["LB3d", "glutamate"] > 10  # claim in the text below
own_table

# %% [markdown]
# More than 10 of the 26 `LB3d` neurons have glutamate as their own top vote. The consensus
# label hides this because it pools votes per cell type. Under the sign table, glutamate means
# inhibitory.

# %% [markdown]
# ## 3. Sampling: let the classifier's doubt through
#
# Instead of one label per neuron, draw a transmitter from the neuron's probabilities (`nt_p_*`)
# many times. A neuron with 70 % acetylcholine and 30 % glutamate is excitatory in about 70 % of
# draws. `path_stability` does this and reports, per path:
#
# - `modal_sign`: the sign seen most often across draws;
# - `sign_stability`: the fraction of draws that gave it (1.0 = never changes; 0.5 = coin flip).
#
# The draws use a **seed**, so the result is reproducible.

# %%
stab = path_stability(
    m, lb3, mn9, max_hops=3, n_samples=500, seed=0, min_edge_fraction=0.01, label="cell_type"
).paths
unstable = stab[stab["sign_stability"] < 0.8]
print(f"median sign stability {stab['sign_stability'].median():.2f}")
print(f"{len(unstable)} of {len(stab)} paths below 0.8")
assert len(unstable) == 15  # number in the text below

# %%
ax = stab["sign_stability"].plot.hist(bins=20, range=(0.5, 1), figsize=(6, 3))
ax.set_xlabel("sign stability (fraction of 500 draws with the modal sign)")
ax.set_ylabel("paths")
plt.tight_layout()

# %%
compare = stab.merge(core[["path", "path_sign"]], on="path")
flipped = compare[compare["modal_sign"] != compare["path_sign"]]
print(f"{len(flipped)} paths: modal sampled sign differs from the one-rule sign")
assert len(flipped) == 15  # number in the text below
flipped[["labels", "path_sign", "modal_sign", "sign_stability"]].head()

# %% [markdown]
# 15 paths are below 0.8, and for 15 paths the most common sampled sign is the *opposite* of the
# one-rule sign. The relays on these paths are confident (section 2), so most of the doubt must
# come from the first neuron: the taste neuron. Section 5 tests this.

# %% [markdown]
# ## 4. So, does taste excite MN9?
#
# A crude summary: add up the paths' strengths, each multiplied by its sign. Positive means
# the excitatory routes outweigh the inhibitory ones.
#
# > **This is bookkeeping, not a simulation.** It ignores timing, thresholds, longer paths and
# > everything outside these 74 routes. Notebooks 5–7 use a spiking model. Here it only shows how
# > much a conclusion moves when the signs move.

# %%
senders = [m.index_of(np.asarray(path[:-1])) for path in core["path"]]
strength = core["strength"].to_numpy()


def net_drive(sign_vectors):
    """Sum over paths of strength x path sign, for each row (one sign vector per neuron)."""
    s = np.atleast_2d(sign_vectors)
    path_signs = np.stack([s[:, idx].prod(axis=1) for idx in senders], axis=1)
    return path_signs @ strength


one_rule = net_drive(m.signs)[0]
draws = np.stack(list(sample_signs(m.meta, 2000, seed=0)))
sampled = net_drive(draws)
p_positive = (sampled > 0).mean()
print(f"one rule: {'positive' if one_rule > 0 else 'negative'}")
print(f"sampled: positive in {p_positive:.0%} of 2,000 draws")
assert one_rule > 0 and 0.4 < p_positive < 0.6  # claim in the text below

# %%
ax = pd.Series(sampled).plot.hist(bins=60, figsize=(6, 3))
ax.axvline(0, color="k", lw=1)
ax.axvline(one_rule, color="tab:red", lw=2, label="one rule")
ax.set_xlabel("net signed strength (excitatory − inhibitory)")
ax.legend()
plt.tight_layout()

# %% [markdown]
# With one rule, the answer is "taste excites MN9". With the classifier's doubt included, it is
# a **coin flip**. Same wiring, same paths; only the honesty about transmitters changed.
#
# > **Honesty label.** Every sign on these paths is predicted from EM images, not measured.
# > "Excites" or "inhibits" here is a model statement.

# %% [markdown]
# ## 5. Where does the doubt come from?
#
# Suppose an experiment showed that all `LB3*` taste neurons release acetylcholine. Fix their
# sign to +1 in every draw, and keep sampling everything else.

# %%
taste_idx = m.index_of(np.asarray(lb3))
fixed = draws.copy()
fixed[:, taste_idx] = 1
p_fixed = (net_drive(fixed) > 0).mean()
print(f"taste neurons fixed to +1: positive in {p_fixed:.0%} of draws")
assert p_fixed > 0.85  # claim in the text below

# %% [markdown]
# One assumption about one group of neurons moves the answer from a coin flip to about 9 in 10.
# That tells you which measurement is worth the most here: the transmitter of the taste
# neurons. (In the draws above, every neuron is sampled **independently**. Real neurons of one
# type usually share a transmitter, so independent draws can exaggerate or hide uncertainty.
# That is another assumption to report.)

# %% [markdown]
# ## Exercises
#
# **Exercise 1.** Sampling has its own noise. Re-run `path_stability` with `seed=1` (same
# settings otherwise) and find the largest change in any path's `sign_stability`. Is the second
# decimal place of a stability trustworthy with 500 draws?

# %%
# your code here

# %%
# @title Solution 1 { display-mode: "form" }
stab1 = path_stability(m, lb3, mn9, max_hops=3, n_samples=500, seed=1, min_edge_fraction=0.01).paths
both = stab.merge(stab1, on="path", suffixes=("_seed0", "_seed1"))
change = (both["sign_stability_seed0"] - both["sign_stability_seed1"]).abs().max()
print(f"largest change: {change:.3f}")
assert change < 0.1
print(
    "Changes of a few hundredths: with 500 draws the standard error of a fraction near 0.8 "
    "is about 0.018, so the second decimal is noise. Report 0.8, not 0.82."
)

# %% [markdown]
# **Exercise 2.** The sign table accepts **overrides**. Sample again with glutamate treated as
# excitatory: `sample_signs(m.meta, 2000, seed=0, overrides={"glutamate": 1})`. What fraction of
# draws now give a positive net drive, and why does this one change matter so much here?

# %%
# your code here

# %%
# @title Solution 2 { display-mode: "form" }
glu_excitatory = np.stack(list(sample_signs(m.meta, 2000, seed=0, overrides={"glutamate": 1})))
p_glu = (net_drive(glu_excitatory) > 0).mean()
print(f"glutamate excitatory: positive in {p_glu:.0%} of draws")
assert p_positive < p_glu < p_fixed
print(
    "Much of the taste neurons' doubt is a glutamate vote. If glutamate counts as excitatory, "
    "those draws stop flipping whole paths. The sign rule is as important as the prediction."
)

# %% [markdown]
# **Exercise 3.** flyconn has a second uncertainty model, `nt_model="confidence"`: it uses only
# the consensus label and its confidence (`nt_conf`), spreading the rest of the probability
# evenly over the other transmitters. Run `path_stability` with it. Is the mean sign stability
# higher or lower than with the per-neuron probabilities, and why?

# %%
# your code here

# %%
# @title Solution 3 { display-mode: "form" }
stab_conf = path_stability(
    m, lb3, mn9, max_hops=3, n_samples=500, seed=0, min_edge_fraction=0.01, nt_model="confidence"
).paths
means = {
    "probabilities": stab["sign_stability"].mean(),
    "confidence": stab_conf["sign_stability"].mean(),
}
print({k: round(float(v), 2) for k, v in means.items()})
assert means["confidence"] > means["probabilities"]
print(
    "Higher with the confidence model: it starts from the consensus label (acetylcholine for "
    "every taste neuron) and spreads the doubt over seven transmitters, so the specific "
    "glutamate votes of single LB3d neurons disappear. Two honest models, two answers."
)

# %% [markdown]
# ## Summary
#
# - Here, a sign comes from a predicted transmitter **and** a rule mapping transmitters to
#   signs; both are assumptions. Check `nt_known` first: a measured transmitter removes the first.
# - One fixed rule gives every path one sign and hides the classifier's doubt.
# - Sampling signs shows which paths and conclusions are stable. Here, whether taste excites MN9
#   on these routes is a coin flip, until you fix the taste neurons' transmitter.
# - Report sign conclusions with the uncertainty model, the number of draws and the seed.
#
# **Go further (grad level).** Write a sampler that draws one transmitter per **cell type**
# (from the type's mean probabilities) instead of per neuron, and repeat section 4. Which
# assumption is closer to biology, and how would you test it?
#
# **Next:** notebook 5 runs a spiking model of the circuit: a **model prediction** of activity,
# with the controls that make it worth reading.
#
# *Data: MaleCNS v1.0, Berg et al. 2026, Cell, doi:10.1016/j.cell.2026.08.015 (CC BY 4.0), via
# [flyconn](https://github.com/moiz-lakkadkutta/flyconn). Course text CC BY 4.0, code
# Apache-2.0.*
