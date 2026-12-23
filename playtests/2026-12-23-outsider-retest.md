# Kill the headline: outsider retest, 2026-12-23

Simulated player (an AI in character: gardener, 58, reads the local paper, 390x844). Not evidence about real people.
Headless browser, scripted taps. Run 1 naive to the end; run 2 wrong fixes on purpose.
Screenshots: `/private/tmp/claude-502/s/094113037471/scratchpad/play/kh-final/`

## Verdict
NOT READY: one bug tells a player who did what was asked that they did not check.

## Bug (seen three times: fly headline 1 twice, fly headline 2 once)
After Print, then "Fix it", the game opens a wrong word itself. Choose its replacement, print, and that part says
"You printed this part without checking it." under "True! Some parts you never checked."
Seen on "sugar-to-mouth" (`13.png`), "has a route to" (`18.png`) and "one". Words the player tapped were not labelled.

## First moment lost
Fly headline 1, first screen: "Some cells on a fly's tongue probably taste sugar. Other cells move its mouth. This headline is about two brain cells in between."
Then "2 other strong routes run from sugar to mouth without these two cells."

## Words that did not land
"strong routes", then "72 strong paths" (two words, two counts); "Is the connection a fluke?";
"Most of it is still there when you ignore tiny connections."; "sugar-to-mouth"; "The map doesn't rule anything like this out."

## Wrong fixes
They now say where to look: "Not true yet. See the red.", a reason under each wrong word, then "Tap “sleep” to fix it."
"Fix it" is below the first screen on the fly headlines.

## True sentence rejected?
"Presses" (sugar presses the eat button): I believe sugar makes a fly eat. It is marked "Too strong", but the page adds
"The headline may well be right. This map just isn't the proof." That felt fair. The true headline 3 was accepted.

## Ending
Usable: three questions to ask of any headline. Feels fair on the content; the bug above spoils the fairness of the marking.

## Earlier bugs
1. "Fix it" removes the marks: gone.
2. "True, but partly a guess" / "A lucky guess": that wording is gone; the replacement misfires (bug above).
3. Deflating ending: gone. The naive run ended "1 was true on your first print" plus the three questions.
4. No way to start over: gone. "Start over" worked mid-game and at the end, back to the café, scroll at top.
5. Tiny text: the "You skipped" replies no longer appear; smallest control text measured 16px. Dot grid not met.

## Would have closed it
At "True! Some parts you never checked." on fly headline 1.

## Layout
No sideways overflow (390), no console errors, nothing cut off. While scrolling, the pinned verdict line covers headline text (`13b.png`).
"This headline might be true as it is." is plain text: Print appears only after tapping some word.

## Not tested
Real phone, real clipboard, dark mode, screen reader, most "Also worth asking" links, expert view beyond entering and leaving it.

## After the fixes
Same persona and setup, simulated. READY on the points rechecked.

1. Blocker: gone. All three words ("sugar-to-mouth", "has a route to", "one") now end "True! You fixed it." with no label.
   The label still appears where deserved: headline 3 with only "to each other" checked marked the other two parts.
2. First-lost sentence now reads "two tiny cells that could carry that message", after a plain line about sugar and the mouth. It made sense to me.
3. "strong paths" did not appear on the screens seen (headline 2 now says "26 of 49 sugar cells have a strong route to the mouth").
   "Is the connection a fluke?" is now "Is it just a few stray connections?".
4. Scrolling: the verdict line no longer covers headline text.
5. Nothing newly broken seen; no console errors.

Not rechecked: the wrong-answer run in full, expert view, "Show the numbers".
