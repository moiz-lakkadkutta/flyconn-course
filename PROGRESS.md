# Progress log

Running log so a later session can resume. Newest entry first.

## 2026-10-25: repo public, CI green, real Colab run (branch m0-ci-colab, PR #1)

- The owner created github.com/moiz-lakkadkutta/flyconn-course (public); `main` = m0-basic.
  Colab badges and data URLs now resolve (checked with curl, and by running both notebooks from
  a bare directory that downloaded `course_utils.py` and the data from raw.githubusercontent).
- **CI:** the initial push and PR #1 did not trigger the `ci` workflow (no runs at all; the
  workflow is active and valid per actionlint, Actions is enabled, and other repos run fine).
  Added `workflow_dispatch` and started a manual run on the PR branch: run 40177255913,
  green (notebooks 3.11 and 3.12, site). Whether push/pull_request events start firing once
  the workflow is on `main` is untested; check after merging PR #1.
- **Real Colab** (free tier): Python 3.13.16, 12.7 GB. `pip install flyconn==0.4.0` took 2.7 s
  and installed only the flyconn wheel. Notebook 1: 19/19 code cells, peak kernel RSS 342 MB;
  notebook 2: 17/17 code cells, done 16 s after kernel start, 354 MB. README has the table.
- CI matrix moved from 3.11/3.12 to 3.11/3.13 to match Colab.
- Open: owner questions in PLAN.md (audience, partners, translations); pin COURSE_REF to a tag
  at the first course release.

## 2026-10-24: M0 plus notebooks 1–2 (branch m0-basic, local only)

Asked for by the google-fly session on the owner's behalf: a basic working implementation to
build on. Audience defaulted to **intro college** (PLAN.md open question, not yet answered by
the owner).

- **Built:**
  - repo scaffold: uv project pinned to `flyconn==0.4.0`; MkDocs Material + mkdocs-jupyter
    site (`scripts/build_site.sh`); CC BY 4.0 (content) and Apache-2.0 (code) licences;
  - CI workflow `.github/workflows/ci.yml` (ruff, jupytext pair check, pytest, nbmake, site
    build); written but not pushed;
  - teaching subset (`data/teaching/`, 5.4 MB) built by `scripts/build_teaching_subset.py`
    from the cached `malecns@1.0` store in `~/google-fly/.cache/flyconn/store/malecns/1.0`,
    with provenance; helper `notebooks/course_utils.py` (local data in a checkout, otherwise
    download plus SHA-256 check; `FLYLAB_DATA` and `FLYLAB_RAW` overrides);
  - notebooks `01_meet_the_connectome` and `02_who_talks_to_whom`, each with learning goals,
    exercises with Colab-collapsed solutions, honesty labels and `assert`s guarding numbers
    quoted in the prose; Colab badges at the placeholder `moiz-lakkadkutta/flyconn-course`;
  - `tests/test_teaching_data.py` (8 tests: checksums, size, citation, focus completeness,
    LB3* -> MN9 paths inside focus, census, local and download paths of the helper);
  - `docs/upstream-notes.md` (flyconn friction) and `docs/flyconn-adr-draft.md`.
- **Measured** (README table): fresh-venv pip install 95 s wall / 8 s CPU, 497 MB; notebook
  peak RSS 309–326 MB; nbmake 2 passed in about 4 s; notebooks also run on pandas 2.2.2 /
  duckdb 1.1.3.
- **Findings worth carrying forward:**
  - MaleCNS `nt_pred` is a consensus label (measured > type > body); `nt_known` covers 51 % of
    neurons. Per-neuron classifier votes (`nt_p_*`) call 1,022 of 1,023 Kenyon cells
    dopaminergic. Notebook 1 now teaches this.
  - No direct LB3* -> MN9 edge at any threshold, which sets up notebook 3.
  - The two MN9s differ tenfold in input (6,358 vs 633 synapses); threshold 20 keeps 88 % vs
    34 % of their input.
  - MN9's own `nt_p_*` are spread out (ACh 0.30, GABA 0.20); material for notebook 4.
- **Not done / open:**
  - nothing pushed and no GitHub repo created (needs the owner's yes); the badges and data
    URLs 404 until then;
  - not run on real Colab; the venv measurement is a stand-in;
  - `uv.lock` resolves on macOS; CI on ubuntu not yet run;
  - the site renders solution outputs (fine for instructors; consider hiding them for students);
  - owner questions in PLAN.md (first audience, partnering, translations) still open.
- **Next:** M1 notebooks 3–4 (pathways LB3 -> MN9 with `find_paths` / `path_stability`; signs
  as guesses with `SignPolicy.SAMPLED`). Use `LB3c` where sugar
  specificity matters (`LB3c+LB3d` and the Shiu sugar IDs are mixed; see flyconn caveats); the subset already contains every
  LB3* -> MN9 path up to 3 hops.

## 2026-10-26: owner answers the open questions

First audience is self-learners online (intro-college level, notebooks stand alone). Build
first, offer to FlyWire Academy / CUNEL after M1–M2. English only for now, written so it can
be translated later. Recorded in `PLAN.md` under "Owner decisions".

## 2026-12-22: M1, notebooks 3–4 (branch `m1-pathways-signs`)

- **Done:**
  - Deleted the merged branches `m0-basic` and `m0-ci-colab`, locally and on GitHub.
  - Pinned flyconn 0.5.1 (BANC metadata re-pin; robustness defaults changed in 0.5.0). The
    MaleCNS teaching subset is unaffected: notebooks 1–2 give identical outputs.
  - `scripts/check.sh`: the CI steps as one local gate, since GitHub Actions still only starts on
    `workflow_dispatch`.
  - Notebook 3, *Pathways*. No direct LB3* -> MN9 edge; about 204,000 paths of at most 3 hops
    at threshold 1, and 1,436 at threshold 10. Strength is checked by hand. At
    `min_edge_fraction=0.01`, 74 paths run through 6 relay types, the same six flyconn's caveats
    doc reports. 72 of the 74 start at LB3c/LB3d. Only 34 survive all thresholds 1/5/10/20.
  - Notebook 4, *Signs are guesses*. With one fixed rule (ARGMAX), 44 paths are excitatory and
    30 inhibitory, and the net signed strength is positive. Sampling 500 draws gives 15 paths
    below 0.8 stability. The net sign is positive in 52 % of 2,000 draws (a coin flip), 92 %
    with the taste neurons fixed to +1, and 74 % with glutamate counted as excitatory.
  - `course_utils.plot_type_paths` draws routes between cell types.
  - Upstream notes 10–11: sampling ignores `nt_known`, and `path_stability` takes no overrides.
- **Open:**
  - Not yet run on real Colab; notebooks 3–4 take about 10 s each locally.
  - PR awaits owner review.
- **Next:** M2 notebooks 5–7 (simulation and controls), sized for free Colab.

## 2026-12-23: Kill the Headline, rough version (branch `feat/kill-the-headline`)

- **Done:**
  - Notebook 4 no longer says every transmitter in the dataset is a prediction. 85,484 of 166,700
    neurons have `nt_known`; none of the 41 neurons on notebook 4's paths do, and a cell now shows
    and asserts it. Same fix in notebook 1's goals and `course_utils.PREDICTED_NT`.
  - `docs/kill-the-headline.html`: three invented headlines (one true), five checks, three to spend.
    Numbers come from `notebooks/headline_checks.py`; rebuild with
    `uv run python scripts/build_headline_page.py`. Design: `docs/kill-the-headline-design.md`.
- **Gate A, first try:** the owner's reaction was "I dont get it". Second version: one goal always
  visible, a practice round, each check names the word it tests, jargon behind "Show the data".
- **Red pen version** (the owner's pick of three designs): tap a doubted part, evidence lands on it.
  A/B test with six simulated players: no real difference between three checks and no limit, so the
  limit went. Fixed from their reports: print before checking, an unfair choice, lost progress on
  reload, keyboard focus, double clicks, and wording two "researcher" players objected to.
- **Full playtest** (two simulated players, `playtests/`): fixed misdescribed numbers, true sentences
  marked wrong, reasons vanishing after a wrong print, and a flat ending. New
  `tests/test_headline_checks.py` holds the verdict for all 75 possible headlines.
- **Open:** Gate A again (the owner replays it); then the Colab notebook, claim checklist, and an
  independent review. Notebooks 3–4 still not run on real Colab.
