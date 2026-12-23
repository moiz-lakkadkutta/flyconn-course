# Kill the Headline: design

**Hook.** "SCIENTISTS FIND THE FLY'S HUNGER SWITCH. You have three checks."

**What the player does.** One line says what this is and why it matters; one instruction sits under
it. A small "I know this field" link skips the café and opens the first
fly claim with its evidence, cell types, counts and methods showing. Flies are not mentioned until
the café is done; one sentence then says why a fly headline comes next. The headline is an editor's proof. Tap a dotted part you don't believe: the question, the
answer and, if it fails, a red strike and the replacement words land on that part. Print appears
once every struck part has new words. A practice round with a made-up café headline comes first. Numbers, cell
names and charts sit behind "Show the numbers".

**How it got here.** Version 1 (a list of five checks, three to spend): the owner wrote "I dont get
it". Version 2 named the word each check tests. The owner then picked "Red pen" from three designs
and asked for it to be less confusing, and for an A/B test with simulated players.

**A/B test (2026-12-23, six simulated players, three per version).** A = three checks per headline,
B = no limit. Clear: A 6, 8, 8; B 7, 8, 8. Fun: 6 from all six. That is no real difference, and
simulated players cannot show whether people enjoy it. The limit was dropped because it is one rule
fewer, and one player was failed on a word they had no check left to test. A headline now counts as
right first time only if every changeable part was checked. All six also stumbled on "a possible",
marked wrong for being careful; it is gone.

**What a second go teaches.** Same data, different decisive check:

| Headline | What gives | Check that shows it |
|---|---|---|
| The fly's hunger switch | "the", "hunger", "switch" | routes or other cells; small print |
| Brain map proves sugar presses the eat button | "proves", "presses" | push or brake |
| Fly's taste cells are wired to each other | nothing: it is true | each part holds when checked; push or brake turns out not to matter |

Weakening the true headline loses points, just as overclaiming does.

**What a professional keeps.** A claim checklist (five questions, any connectome claim) and a claim
card: original, corrected claim, evidence, checks *not* run, data, filter and seed. Stage 4 adds a
Colab notebook that runs the same checks live, and on a claim the reader types in.

**How it is built.** `notebooks/headline_checks.py` computes every number from the teaching subset;
`scripts/build_headline_page.py` writes them into `web/kill-the-headline.html`, giving one
self-contained page. No number is typed into the page.

**What could mislead, and the guard.**

- Headlines read as real news: labelled as invented on the page and on the card; no outlet or person.
- "Sugar cells" (`LB3c`, `LB3d`) are named from wiring, not recordings: said in the small print.
- "57 % push" is not a probability that sugar makes a fly eat. It is the share of 2,000 sampled sign
  maps, with neurons sampled independently. Flies do extend the proboscis to sugar; the page says so.
- A "strong path" depends on a hand-picked filter (every link at least 1 % of the receiver's input,
  3 hops at most): shown under "How this was made".
- Which words count as fair: rules on the data where possible, my judgement for words like
  "switch". Headlines and options were written after seeing the results. The page says both.
