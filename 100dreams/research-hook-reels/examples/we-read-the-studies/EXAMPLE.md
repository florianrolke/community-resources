# Example: "We Read the Studies"

The question-led shape: an open question, two studies one level deeper, then the facts of what the reel is about, and a
closing pair that joins the two studies. The script, every source and the facts are in `SCRIPT.md`.

## Why there is no video here

The finished reel shows the real pages of the published report and the journal article: the pages riffle past like a
flipbook, the camera lands on the exact table row or sentence, and a gold marker sweeps it as the voice says the number.
That is strong proof on screen, but the pages are the publishers' material, so the video and its contact sheet are not
part of this public folder. The script is.

If you want proof on screen without the pages, put the exact sentence and the source line on your own card, as in the
other example.

## What it shows

1. **An open question the viewer has asked themselves.** "Why don't people go after the dream?" No platform label,
   because it is the narrator's question, not a quote.
2. **"We read the studies."** Four words that promise evidence and buy the next 15 seconds.
3. **Two findings that pull against each other.** Study one is the fear that stops people now (42 percent in the U.S.,
   55 in the Emirates, among adults who already see a good opportunity). Study two is what stays later (72 of 101 adults
   regret who they could have been more than who they should have been).
4. **The question that matters,** and the confirmed facts of 100 Dreams, each from the official page.
5. **A closing pair that joins the two studies.** "Fear says wait. "Could have been" is what waiting costs."

## Why it works

- The base of every number is said out loud ("among adults who see a good business opportunity"), so the claim is
  exactly as big as the study.
- The second number answers the first: the fear is the cost now, the regret is the cost later.
- The closing pair quotes the study's own words ("could have been"), which is why it could not close another reel.
- The facts are few, exact and checked on the day.

## How it was made

Built on 2026-12-08 with an internal pipeline: the real report and article pages as a paper flick, a few generated
stills (a desk at night, a woman at a window, a hand holding out a microphone, a founder at work), the author's own
phone footage of the Dubai skyline (no people), one narrator voice from the Fish
Audio library on the free model (3 or more takes per line, the liveliest that read back word for word), a swoosh on
every cut, a dry paper riffle under each page and a soft marker stroke under each highlight, leveled to -14 LUFS.

## Build it with the punchline kit

This reel has no human scene, so it uses the punchline kit (`../punchline-reels/`) without a `payoff`:

| Line | `reel.json` part |
|---|---|
| 1 | `skit`: one or two quiet stills (a place or an object), caption for line 1, then the wipe |
| 2 | `statement` card: "WE READ THE STUDIES." |
| 3, 4 | `statement` card: "42%" big, then "55%" with its own row, source line in `small` at 30 px |
| 5, 6 | `statement` card: the two choices as rows, "72%" landing on "seventy-two", source line in `small` |
| 7, 8 | `statement` card: "SO ONE QUESTION MATTERS." then "WHAT'S YOUR DREAM?" |
| 9 to 11 | `list` card: the facts as items, each with its condition in `sub` |
| 12, 13 | `statement` card: the closing pair, "COULD HAVE BEEN" in gold |
| 14 | `end` card: the name as the title, the facts as `lines` |

The `grid` visual cannot show "72 of 101" (it lights every tile), so the number is a big row. See `SKILL.md`, section
7, for the rest of what the kit can and cannot do.
