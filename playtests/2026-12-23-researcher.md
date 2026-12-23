# Playtest: sceptical connectomics researcher, 2026-12-23

Page: `docs/kill-the-headline.html`, headless browser, 1280x800, expert route. Kept outside `docs/`
because `mkdocs build` publishes everything in `docs/`. Nothing was fixed.

Recomputed with separate pandas/numpy code from `data/teaching/malecns-1.0-gustatory` (own path
search, own sign sampler, 20,000 draws, another seed). The page's embedded data also equals a fresh
`build_game()` run.

## Wrong numbers or wrong descriptions of numbers

1. **Taste headline, "16% of their output" (and 10/18/19/13% by group).** The denominator is only
   output onto identified neurons: 4,615 / 29,484. The neurons' full output total
   (`output_synapses_total`, fragments included) is 84,895, so the share is 5.4%. The path filter
   does use full totals (inputs), so the page mixes two denominators.
   Say: "16% of their output onto identified neurons".
2. **Hunger headline, "stronger connections to 3 other kinds of cell".** By the page's own measure it
   is 5: LB3c (2,107 synapses) and LB3d (1,046) also beat GNG232 (1,004). LB3 targets are dropped
   in code and the page does not say so. Say: "3 other kinds, not counting taste cells".
3. **"The best guesses say push 57% of the time."** 57% is the share of random draws. Taking each
   cell's single best-guess transmitter gives a net push, not a split. Say: "In 57% of random
   draws from the guesses, the sum is a push".
4. **"What the map records about each cell (22 entries)".** 22 is the column count of the course's
   subset, including the course's own `focus` flag. The list ticks "position", but the subset
   has only `side`, blank for all 78 taste cells. Drop the count and "position".

## Unfair or inconsistent verdicts

1. **"Brain map fails to show sugar presses the fly's 'eat' button" is rejected, but it is true**
   by the page's own evidence ("The map can't tell"). Reproduced in two rounds. Words are judged one
   by one, so the reason given ("It does show a way through") answers another sentence. "Fails to
   show sugar jams..." has the same problem. Judge the whole sentence, or change the option.
2. **"jams" is "wrong", "presses" is "too strong", with the identical reason** (can't tell).
   Both should be "too strong".
3. **"link" is accepted because "it connects one end to the other".** GNG232 has no direct synapse
   onto MN9 in this data; the route needs DNge080. The page also uses "link" for a single
   connection. Offer "route", or say "part of a chain that connects".
4. **"any taste can reach" is rejected because water has 2 strong paths.** Two paths is still
   reaching. The better reason: bitter and other tastes were not tested.
5. **"proves" with "can reach"** is rejected as "part of it is guesswork", but reaching uses only
   counted connections. "One fly, one filter" is the reason that holds.

The other combinations' verdicts look defensible. 72 combinations exist; I judged all from the
data and played a handful.

## Overclaims

1. **"Only one fly was mapped" / "One fly was mapped".** False for the field: FAFB/FlyWire is
   another mapped fly, and the subset has a column of FAFB type matches (LB3, CB0616 for GNG232).
   Say: "This map is of one fly".
2. **"It probably pushes the mouth to move."** Behaviour from predicted transmitters. Say: "If the
   predicted transmitters are right, this route would probably excite the mouth's motor neuron".
   Same for "probably hold the mouth back".
3. **"close to a coin flip" depends on the sign model.** flyconn's other model
   (`confidence`, notebook 4) gives 73% push. Name the model and give both.
4. **"3 strong routes" depends on the 1% cut.** Sugar routes by cut: 1.5% = 1 (only GNG232),
   1% = 3, 0.75% = 13, 0.5% = 26. At 1.5% "only" would pass. The "fluke" check varies synapse
   count, never this cut. Say so beside the count.
5. **"Sugar" and "water" are wiring-based names.** The caveat sits under one check's numbers only.
   Put it in the header.
6. **"Strongly" in the taste headline is undefined** (at least one partner at 10+ synapses), and differs
   from "strong path". The header there gives no threshold (it is 1 synapse).

## Bugs

1. **"Change it anyway" is drawn at headline size**, so it reads as an extra line of the headline.
   Seen on two parts of headline 3 after a check that passes (measured: 80px, same as the headline).

No console errors, no sideways scroll. (One batch of my browser commands timed out
on buttons that were not on screen; my script's mistake.)

## Checked out

- "I know this field" skips the café and lands on a fly claim with evidence open, GNG232, LB3c/LB3d,
  MN9, counts, dataset, hop limit and 1% filter.
- 49 sugar, 28 water, 78 taste cells; 72 and 2 paths; 28 avoiding GNG232; 3 routes;
  72/72/60/33 and 44/44/32/13 by threshold; partner synapse counts; 40 cells, none with a measured
  transmitter; 1,034 connections; 78/67/53/26; 65% top vote.
- Signs: mine 56% overall and 96/7/15% by route, against 57 and 97/7/15.
- "Fly's taste cells are wired to each other" also holds beyond LB3: in the full MaleCNS store every
  gustatory neuron has at least one connection with another. The page's evidence covers LB3 only.
- Transmitters are called guesses; the page says nobody recorded this brain.

## Not tested

Café round, plain version, phone, keyboard, screen reader, clipboard copy, reload. The paper itself
was not opened; its citation matches the provenance file.
