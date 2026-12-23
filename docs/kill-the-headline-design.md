# Kill the Headline: design

**Hook.** "SCIENTISTS FIND THE FLY'S HUNGER SWITCH. You have three checks."

**What the player does.** One goal stays on screen: *make this headline true, then print it*, with
the next step beside it. A practice round with an everyday, made-up headline (one check, one word
to change) shows the whole game. Then three fly headlines, each with five plain questions and time
for three. Every question names the word it tests; the answer marks that word on the headline as
backed up or not. Charts, cell names and terms sit behind "Show the data". After printing, each
word is judged and skipped checks can be opened.

**First version failed.** The owner played it and wrote "I dont get it": no visible goal, results
that never named a word, unexplained cell names. This is the second version. If it still needs
explaining, the fallback is one tap per card: a headline, one piece of evidence, "true / too
strong", nine cards.

**What a second go teaches.** Same data, different decisive check:

| Headline | What gives | Check that shows it |
|---|---|---|
| The fly's hunger switch | "the", "hunger", "switch" | routes or other cells; small print |
| Brain map proves sugar presses the eat button | "proves", "presses" | push or brake |
| Fly's taste cells are wired to each other | nothing: it is true | links or other cells; the sign check is wasted |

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
