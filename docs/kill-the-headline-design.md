# Kill the Headline: design

**Hook.** "SCIENTISTS FIND THE FLY'S ONLY HUNGER SWITCH." Tap the part you don't believe.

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
fewer, and one player was failed on a word they had no check left to test. All six also stumbled on "a possible",
marked wrong for being careful; it is gone.

**Full playtest (2026-12-23, two simulated players).** Reports are in `playtests/`. What changed:

- A true sentence is never marked wrong. Choices that only made sense together ("fails to show") are
  gone, and a timid but true wording is accepted with "you could say more". A test lists every true
  sentence out of the 75 possible ones.
- After a wrong print, each wrong part keeps its reason and its replacement words.
- The ending gives three questions to ask of any headline, and the player can start over.
- Cell-type codes, sign models and filter details appear only on the expert route.
- Numbers now say what they count: 16% is of output onto identified neurons (5.4% of all output).

**Retest (2026-12-23, one simulated player).** The page blamed the player for parts it had opened
itself. Now only a part still in its first wording, unchecked, and printed with no wrong print before
it is labelled; a test plays the page's own script to hold that. "Route" is the one word for a way
from sugar to mouth, and the plain version counts taste cells that have one (16 of 23 sugar, 1 of 17
water; corrected 2026-12-29). The verdict no longer stays pinned over the text.

**What a second go teaches.** Same data, different decisive check:

| Headline | What gives | Check that shows it |
|---|---|---|
| The fly's hunger switch | "the", "hunger", "switch" | routes or other cells; small print |
| Brain map proves sugar presses the eat button | "proves", "presses" | push or brake |
| Fly's taste cells are wired to each other | nothing: it is true | each part holds when checked; push or brake turns out not to matter |

Weakening the true headline is accepted, with a note that the evidence allows more.

**What a professional keeps.** A claim checklist (five questions, any connectome claim) and a claim
card: original, corrected claim, evidence, checks *not* run, data, filter and seed. Stage 4 adds a
Colab notebook that runs the same checks live, and on a claim the reader types in.

**How it is built.** `notebooks/headline_checks.py` computes every number from the teaching subset;
`scripts/build_headline_page.py` writes them into `web/kill-the-headline.html`, giving one
self-contained page. No number is typed into the page.

**What could mislead, and the guard.**

- Headlines read as real news: labelled as invented on the page and on the card; no outlet or person.
- "Sugar cells" are `LB3c` only. Until 2026-12-29 the page also counted `LB3d`, which senses high salt or heavy metals
  (Tastekin et al. 2026). The correction changed 26 of 49 cells to 16 of 23 and the push share from 57% to 21%. No word
  verdict changed, but high-salt cells have a route too (10 of 26), and the page now says so. The names come from
  matching cells between flies and to genetically labelled lines, not from recordings: said in the small print.
- "21% push" (24% with flyconn's other sign model) is not a probability that sugar makes a fly eat. It is the share of 2,000 sampled sign
  maps, with neurons sampled independently. Flies do extend the proboscis to sugar; the page says so.
- A "strong route" depends on a hand-picked filter (every link at least 1 % of the receiver's input,
  3 hops at most). At 1.5% one sugar-to-mouth route is left, at 1% three, at 0.75% eleven: shown
  behind "Show the numbers" and under "How this was made".
- Which words count as fair: rules on the data where possible, my judgement for words like
  "switch". Headlines and options were written after seeing the results. The page says both.
