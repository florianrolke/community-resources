---
name: local-service-video-ads
description: Make a 30 to 40 second vertical (1080 x 1920) video ad for a local service business (restoration, plumbing, roofing, HVAC, pest control, cleaning) from photorealistic still pictures that move in code. A homeowner tells how they almost ignored an early sign, a gold "Did you know?" title teaches one fact, they call the company, the team finds it, fixes it and documents every step, and an end card with the logo, the phone number and a Call Now button closes it. Built as a HyperFrames page where every frame is computed from time, voiced with Fish Audio (3 takes per line, the liveliest kept), pictured with one identity-locked cast from any image model, the logo on screen in every frame, and synthesized sound placed from the picture's own event times. Use for "make a video ad for my service business", "a homeowner story ad like Just a Little Spot", "turn this Did you know fact into an ad", or to rebuild, re-time or re-sound an ad made with this method.
---

# Local service video ads

A vertical ad of 30 to 40 seconds built from still, photorealistic scenes that move: slow camera moves inside each
picture, cuts on the spoken words, word-by-word captions, small real-looking cards (a phone call screen, a job
documentation tablet, a counter chip, labels), a gold "Did you know?" title, a ring drawn around the problem, the
brand logo on screen in every frame, and an end card with the phone number and a Call Now button. No AI video model is
involved, so every frame is one you approved.

It is all code. One `ad.json` holds the script, the voice, the pauses, the shots and the events. The voice sets the
times: takes are voiced line by line, the best take of each line is kept, one track is assembled from the best takes,
word times come from the voice itself, and `events.py` turns the anchors into one `events.json` that the page (picture)
and `sfx_from_events.py` (sound) both read. Change one line of the voice and every cut, card and sound follows it.

The format was built for a water and fire damage restoration company and made seven ads. The owner's words on the
first call after delivery: "The videos are absolutely insane." The demo in `template/` is the first of them, "Just a
Little Spot", with a placeholder company name and stand-in pictures, so you can preview a complete ad before you make
anything.

## The story shape (the homeowner formula)

| # | Beat | Example ("Just a Little Spot") |
|---|------|--------------------------------|
| 1 | The early sign, in the homeowner's own dismissive words | "It's just a little spot." |
| 2 | How long they ignored it | "That's what I told my wife. For three weeks." |
| 3 to 4 | Why it seemed harmless, and the slow change | "It didn't drip. It didn't smell. It was just light brown." / "And a little bigger every weekend." |
| 5 | Did you know? (the gold title lands on the spoken words) | "Did you know a light stain can mean it's still leaking?" |
| 6 | Where the problem really is | "Up in the attic. The AC drain. A water line. The water heater." |
| 7 | The cost of waiting, as an image | "That spot was a countdown. I just couldn't see the clock." |
| 8 | The call | "So on a Saturday morning, I called Your Company." |
| 9 | The calm, documented work | "They found the leak, dried it out, and documented every step." |
| 10 | Short, punchy closing pair | "Dark stains get a phone call. Light stains get a shrug." |
| 11 | The call to action | "Call while it's light." |
| 12 | The name | "Your Company." |

Ten to twelve lines fit 34 to 41 seconds with a real voice. `template/SCRIPT-TEMPLATE.md` is this shape as a fill-in
table; `template/HOOKS-CHECKLIST.md` checks the hook and the "Did you know?" line. The same shape carried every ad in
the set: a ceiling ring under an upstairs shower, cracks under a kitchen sink, a clogged AC drain line in July, soot
from a fire across the street, a gray film after a neighbor's fire.

## Hard rules (check every one before you call an ad done)

These come from real reviews of the seven ads.

1. **Pain in the first second.** The first frame shows the problem (the stain, the cracks, the night fire across the
   street), and the picture changes at least every 0.7 s in the first 3 seconds.
2. **Every fact is true.** A "Did you know?" line is something the company would say to a homeowner on a call and can
   stand behind. No invented numbers: no gallons, dollar amounts, statistics, response times, review counts or years in
   business.
3. **No insurance or outcome promises.** Never promise coverage, approval or a result. Use "may" and "can".
   "Documented every step" describes the work, not a claim result.
4. **Early, light damage only.** A light tan ceiling stain, small paint bubbles, fine cracks, a faint gray film. Never
   dark or black mold, water dripping or pouring, flooding, storms or freeze scenes. That early moment is when people
   wait, and when a call helps most.
5. **Ordinary, believable people, never models.** "An ordinary, real-looking man in his early fifties, not a model,
   natural skin texture, average build" plus one or two everyday details. Real local homes (in the original set: brick
   ranch houses, Texas light, attics with the water heater, the AC unit and the water lines). Vary age, ethnicity, hair
   and build from ad to ad.
6. **One locked identity per character across all shots.** Generate one reference portrait per person, pick it at
   full size, then pass it into every shot of that person. Check hands (five fingers), faces and stray text at full size.
7. **The logo, every second.** The brand bug sits in the top left from the first frame to the last. Technicians wear a
   uniform T-shirt with the logo in one fixed spot (pick the chest or the sleeve and keep it); small logo decals go on
   equipment and the van. Homeowners are never branded. Never mirror a shot with a technician in it (the logo would
   read backward).
8. **A real person's name label only on that real person's real photo.** Never put a name or a role label on a
   generated person.
9. **A sound on every cut, and it is a soft swoosh.** Swishes start 0.24 s before the cut so the peak lands on it;
   whips get a swish half a whip early. Never a tick, bell or metallic hit on a cut: in review a bright little bing
   sounded cheap. `sync_gate.py` checks that 80 percent or more of the cuts have a sound.
10. **No card, caption or label touches any face or head, at any moment.** Snapshot every overlay at the start, the
    middle and the end of its time on screen (`snap_overlays.py`) and look. Cards stay at least 24 px from the
    captions. Keep text out of the top 220 px, the bottom 380 px, and the right 140 px between y 900 and 1700 (the
    Reels buttons sit there).
11. **Voices match the audience's accent.** Voice 3 takes of every line and keep the liveliest take that reads back
    word for word.
12. **No em dashes in anything shown on screen.** Plain words, short sentences.
13. **30 to 40 seconds.** Too long: cut words (not beats), raise the voice speed a little (1.05 to 1.1), trim pauses.
14. **Only website facts on the end card.** Services, area, phone, hours, licenses. No price.

## Files

```text
SKILL.md, README.md                     this method; setup and quick start
.env.example                            key names only (FISH_AUDIO_API_KEY and one image provider key)
scripts/new_ad.py                       start a project from the template
scripts/voice_takes.py                  Fish Audio takes, one request at a time, receipts, stops after 3 failures
scripts/rank_takes.py                   read-back (faster-whisper), pace, pitch range per take, a suggested pick
scripts/expressiveness.py               pitch range of any WAV files (compare takes or voices)
scripts/pick_takes.py                   copy the chosen takes into voice/
scripts/assemble.py                     one voice track with hand-set pauses, timing.json and page/timing.js
scripts/words.py                        word times of the finished voice (faster-whisper)
scripts/events.py                       the events and shot-list writer: events.json and page/events.js
scripts/generate_images.py              OpenAI, Gemini, Replicate or your own files; cast lock; never overwrites
scripts/prep_assets.py                  chosen pictures into page/assets as JPEGs
scripts/make_placeholders.py            free stand-in pictures and a stand-in logo, so the page works before anything is made
scripts/sfx_from_events.py              the effect track from events.json and sound.json (synthesized, no samples)
scripts/make_sfx.py, sfx_extras.py      the sound engine: 15 kit sounds, extras, beds, a calm music bed
scripts/sync_gate.py                    the sound-on-every-cut gate (before or after rendering)
scripts/snap_overlays.py                snapshots of every overlay at start, middle and end
scripts/render.py                       render, level to -14 LUFS, 20-frame contact sheet
scripts/common.py, loudness.py          shared helpers; integrated loudness (BS.1770)
template/                               the demo ad: page, data, stand-in pictures (passes hyperframes check as shipped)
examples/EXAMPLE.md                     how "Just a Little Spot" is made with this toolkit, step by step
```

## The method, step by step

Run everything from this folder with `python -X utf8` (UTF-8 on Windows). `ads/my-ad` stands for your project folder.

### 1. Find the hook

Start from words you or your team actually hear from homeowners ("it's just a little spot", "it almost looks like a
cat scratched the wood"), plus one "Did you know?" fact you can stand behind. Call recordings, reviews and a short chat
with whoever answers the phone are the best sources. Follow `template/HOOKS-CHECKLIST.md`.

### 2. Script with a source per line

```bash
python -X utf8 scripts/new_ad.py ads/my-ad
```

Fill `ads/my-ad/SCRIPT.md` (the shape above, a source next to every factual line). Read it aloud with a timer. Then copy
the locked lines into `ads/my-ad/ad.json` "lines" word for word, set "voices" (Fish Audio voice ids and speeds), and set
the "pauses": about 0.2 s between plain lines, 0.3 to 0.5 s after the hook and the "Did you know?" line, about 0.45 s
after the cost-of-waiting image, 2 to 2.6 s tail for the end card.

You can see the whole ad before voicing anything:

```bash
python -X utf8 scripts/assemble.py ads/my-ad --placeholder      # silent lines timed from syllables
python -X utf8 scripts/events.py ads/my-ad
cd ads/my-ad/page && npx --no-install hyperframes@0.8.155 preview
```

### 3. Voice: 3 takes per line, keep the liveliest that reads back word for word

```bash
python -X utf8 scripts/voice_takes.py ads/my-ad --dry-run        # shows every request, sends nothing
python -X utf8 scripts/voice_takes.py ads/my-ad                  # takes a, b, c of every line
python -X utf8 scripts/rank_takes.py ads/my-ad                   # read-back, pace, pitch range, suggested pick
python -X utf8 scripts/expressiveness.py ads/my-ad/takes/a/04.wav ads/my-ad/takes/b/04.wav ads/my-ad/takes/c/04.wav
python -X utf8 scripts/pick_takes.py ads/my-ad                   # or --pick 4=b 9=d after listening
```

The ranker drops any take whose read-back differs from the line ("call" for "called" is a miss), prefers 4.0 to 5.9
syllables per second, then the most pitch movement. Listen to the top two of the key lines (hook, "Did you know?",
closing pair). A line where every take is flat or misread gets more takes (`--takes d e --lines 9`). If one word keeps
getting misread, reword the line slightly: "So I called <Company>" kept coming back as "call" in one voice, and "So we
called in <Company>" fixed it. Fill the "Final cut" table in SCRIPT.md with the chosen take and its range.

### 4. Assemble and time the words

```bash
python -X utf8 scripts/assemble.py ads/my-ad                     # page/assets/voice.wav, timing.json, timing.js
python -X utf8 scripts/words.py ads/my-ad                        # words_whisper.json
```

`assemble.py` trims every line, shortens pauses inside a line, levels it and places it with your pause plan. It writes a
new file when one exists (voice-v2.wav ...) and points index.html at it with the new length. Outside 32 to 40 s it says
so: shorten and re-voice now, before any picture work.

### 5. Events and shot list

Edit `ads/my-ad/ad.json` "shots", "events", "captions", "overlays" and "checks", then:

```bash
python -X utf8 scripts/events.py ads/my-ad
```

Every time is an anchor on the voice, never a typed number: `"line:5-0.05"` (a cut just before line 5),
`"word:9:8-0.14"` (word 8 of line 9, 0-based), `"words:5:0:3"` (the first three words of line 5, for text that lands
word by word), `"shot:s12-0.20"` (gone before shot s12), `"ev:CALL"` (another event), `{"min": [...]}`, or a list
`["shot:s08+0.10", "shot:s09+0.04"]` (one time per step). Offsets carry a decimal point.

What `events.py` does: pins each line's first word to the exact line start, fits the other words to the onsets of the
voice (whisper alone can be 0.4 s off), resolves every shot and event, builds the captions, runs your checks, and prints
the shot list and the first 3 seconds (aim for a visual change at least every 0.7 s).

Shot fields: `id`, `at`, `kind` (cut, whip, fade), `size` ("V" or "L"), `grade` (night, day, eve, end), `place` (shots
with the same place share one sound bed), `beat` (a held emotional beat), `sound` (override the cut sound), `cam` (`a`
and `b` = [x, y, zoom] of a slow camera move inside the shot), `note` (what the picture shows).

The template's events, each optional (leave one out of ad.json and that element never shows):

| Event | Element | In the demo |
|---|---|---|
| `CHIP` (one time per label), `CHIPOUT` | counter chip, top right; labels in `data-steps` | WEEK 1, WEEK 2, WEEK 3 while the stain grows |
| `DYK` (one time per word), `DYKOUT` | the gold "Did you know?" title and its rule | on the spoken "Did you know" |
| `TAG` (one time per label), `TAGOUT` | label with a gold stripe; labels in `data-steps` | AC DRAIN, WATER LINE, WATER HEATER, each on its noun |
| `RING`, `RINGOUT` | gold ring around the problem plus a slow clock hand; place it with `data-cx`, `data-cy`, `data-rx`, `data-ry` | on "countdown" |
| `CALL`, `CALLOK`, `CALLOUT` | phone call card: Calling..., then Connected with a running timer | on "called", connected on the name |
| `DOC`, `DOCROW` (one time per row), `DOCOUT` | job documentation card, rows check off | on "documented every step" |
| `TW1`, `TW2`, `TW1OUT`, `TW2OUT` | the closing pair in big type | line 10 |
| `BIG`, `BIGOUT` | the call to action in big type | "Call while it's light." |
| `ENDIN`, `PW`, `PHONE`, `FACTS`, `BTN`, `CUR`, `PRESS` | end card: logo, name, phone, facts, button, cursor, press | line 12 |

Aim for at least three visual events per spoken line (a cut, a card, a gold word), each landing on a spoken word.

### 6. Images with one locked cast

Write `ads/my-ad/prompts.json` (the template has a full example): a "cast" with a "describe" and a "seed_prompt" per
person, and one "shots" item per shot id.

```bash
python -X utf8 scripts/generate_images.py ads/my-ad/prompts.json --provider openai --dry-run
python -X utf8 scripts/generate_images.py ads/my-ad/prompts.json --provider openai --cast-seeds
#   look at gen/<person>-seed.png at full size; generate again until right; put the chosen path in the cast's "ref"
python -X utf8 scripts/generate_images.py ads/my-ad/prompts.json --provider openai
python -X utf8 scripts/generate_images.py ads/my-ad/prompts.json --provider openai --only s05 s09   # retakes
python -X utf8 scripts/prep_assets.py ads/my-ad
python -X utf8 scripts/events.py ads/my-ad                       # picks up the real picture sizes
```

No API key? Make the pictures in ChatGPT, Codex's built-in image tool or any MCP image tool, save each one as
`gen/<shot id>.png`, and run `prep_assets.py`.

Prompt patterns that work (all in the template's prompts.json):
- The identity lock goes first: "The reference image shows <who>. Keep this exact person: the same face, hair, age,
  build ... There is exactly one of him in the image." For two people: "Reference image 1 shows ..., Reference image
  2 shows ...". Replicate's kontext model takes one reference; use OpenAI or Gemini for two-person shots.
- For the technician, the van or equipment, also pass your logo PNG as a reference (`"refs"`) and say exactly where
  the mark goes ("the small logo mark on the right chest of her navy T-shirt", "a small decal on the gray
  dehumidifier"). Check that the mark reads as your real logo; retake it if it is garbled.
- If you already run static image ads, reuse the winners: pass one as the reference with "Recompose this exact scene as
  a vertical 9:16 photographic film still: the same room, people, equipment, light and logo placement; remove ALL text
  and headline typography; extend the scene naturally above and below." The video then looks like the ads people
  already respond to.
- Then the scene, with where the face sits ("his face in the upper half of the frame") and where your card or text will
  go ("the lower left stays calm and dark").
- Then the shared style line: photorealistic cinematic film still, 50 mm, natural light, true-to-life skin, realistic
  hands with five fingers, vertical 9:16, no text, no watermark.
- Look at every picture at full size: hands, faces, stray text, the same person in every shot, the logo, the damage
  still light. Retake anything off. The original ads used 25 to 35 accepted shots each, about 45 to 55 generations with
  retakes.

### 7. The page: make it yours

`page/index.html` marks every brand spot with BRAND:
- the five colors in `:root` (`--brand`, `--brand2`, `--brandd` dark tones; `--accent`, `--accentl` the highlight);
- `assets/logo.png` (square, about 256 px; the stand-in is a house and a drop);
- the two words of the brand bug, the call card (time label, name, phone), the documentation card header and rows;
- the end card: the second wordmark line, the services and area line, the phone, the facts line, this ad's line.

The fonts are Anton (captions and titles), Playfair Display (wordmark) and Source Sans 3 (body), loaded from Google
Fonts. Card text comes from the spoken lines where it should (`data-line`, `data-words`, `data-gold` in index.html), so
the screen always says what the voice says.

Placement rules: no text in the top 220 px or the bottom 380 px of the frame; captions sit 430 px from the bottom; cards
in the middle third above the captions or beside a face, never across it; at least 24 px between any card and the
captions. Calm motion only: arrivals 0.36 s or less, moves 0.46 s, exits 0.3 s, no shake, no flash, no pulse.

### 8. Sound from the events

```bash
python -X utf8 scripts/sfx_from_events.py ads/my-ad              # page/assets/sfx.wav (sfx-v2.wav if it exists)
```

Every cut already gets a soft swoosh by rule. Edit `ads/my-ad/sound.json` to add a cue for every card, chip, label and
end-card landing: pops and thuds when the motion ends, whooshes while it moves, panned to where the graphic sits. Beds
follow places (hum, air, wind, fireside, evening, breeze, none). The calm music bed (pad and sparse felt piano) is
optional. Levels are set against the voice: beds 27 to 32 LU under it, music 19, cues 14, the whole effect track 11 LU
under the voice. Everything is synthesized with numpy: no samples, no paid audio.

### 9. Checks (all of them, every time)

```bash
python -X utf8 scripts/sync_gate.py ads/my-ad                    # 80 percent or more of cuts on sound
python -X utf8 scripts/snap_overlays.py ads/my-ad                # look at every frame in snaps/overlays/
cd ads/my-ad/page && npx --no-install hyperframes@0.8.155 check  # 0 errors
```

In the snapshots: nothing touches a face or head (look at hair against the brand bug too); cards 24 px or more from
captions; no text cut by the frame edge; every card is gone before the next cut. Fix, re-run `events.py` and
`sfx_from_events.py`, snapshot again. `snap_overlays.py --grid 0.25` adds a frame every 0.25 s inside each overlay
window.

### 10. Render

```bash
python -X utf8 scripts/render.py ads/my-ad --tag v1 --title "My Ad - v1"
python -X utf8 scripts/sync_gate.py ads/my-ad --video ads/my-ad/render/my-ad-v1.mp4
```

Writes the raw render, a copy leveled to -14 LUFS with a limiter (video stream copied, title tag set) and a 20-frame
contact sheet. Rendering runs at below-normal priority with 2 workers; `--wait-load` waits for a quiet machine.
Nothing is ever overwritten: a new version gets a new tag.

### 11. Review

Read the contact sheet, then watch the leveled MP4 with sound, start to end, on a phone. Check: the first 3 seconds make
you want the next line; every cut has its sound; the voice sounds alive on the key lines; no overlay touches a face; the
logo is on screen the whole time; the end card is readable. A file check never proves a mix: say so until a person has
listened.

### 12. Run it

Write the ad copy to match each video: a headline that restates the hook, primary text that repeats the "Did you know?"
fact in plain words, what the team does, the area and the phone, and the button set to Call Now with the phone link.
Upload the full 1080 x 1920 render, not a compressed copy. Judge the ads by qualified calls and booked jobs, not views.
Test a message cheaply first with static image ads, then turn the winning message into the video hook.

## Voices

Fish Audio public library voices used in the original seven ads, all checked for an American accent (listen yourself
before you use one; any voice id from the Fish library works):

| Role | Voice | reference_id | Speed |
|---|---|---|---|
| Warm male homeowner (the demo) | warm-storyteller-male | `5c8dc6a69c0b4edfb32634db6384bf34` | 1.0 |
| Female narrator | Laura | `e3cd384158934cc9a01029cd7d278634` | 1.05 to 1.1 |
| Engaging older male | david-mature-engaging-american | `ca4ec67b92ae4d90829eb40dcd672312` | 1.0 |
| Deeper, centered male | deep-american-classic-narrator | `5b36b8232b054f958e00a2b707b30e32` | 0.95 to 1.1 |
| Calm female narrator | measured-storyteller-female | `8906b5268cae414fb9b8d3da6e84413d` | 1.0 |
| Female homeowner | american-accent-female | `6af350b749ab4ebfa92df8cf370b2fe0` | 1.0 |
| Younger woman in dialogue | Sarah | `933563129e564b19a115bedd57b7406a` | 1.0 to 1.05 |

The same voice varies a lot from take to take (one voice measured 8.2 semitones on one set of takes and 4.8 on
another), which is why every line gets 3 takes. `expressiveness.py` compares voices too: voice one test line with each
candidate and keep the ones that are not flat.

## Troubleshooting

- `npx --no-install` fails: fetch HyperFrames once with `npx hyperframes@0.8.155 --version` (the scripts never install
  anything on their own; set HYPERFRAMES_CMD to use another command).
- A line's words are "estimated" in the events printout: whisper did not hear that line word for word. Check the take
  (rank_takes read-back) or accept the estimate for that line.
- "CHECK FAILED" from events.py: an overlay would still be on screen after its cut (or similar). Move the anchor.
- The gate reports "off" cuts: a cue sits 0.12 to 0.6 s away from a cut. Give that shot its own "sound" with the right
  lead, or move the cut onto the word.
- The countdown ring sits in the wrong place: set `data-cx`, `data-cy`, `data-rx`, `data-ry` on `<svg id="ring">` to the
  problem's position in frame pixels (look at a snapshot of that shot).
- The snapshot contact sheet says ENAMETOOLONG on Windows: the folder path is too long; the PNG frames are still saved.
  Keep project folders short (for example `C:\ads\my-ad`).
- An image request times out: ask for one picture per request, and check your provider's history before you generate
  again, so you never pay twice for the same picture.
- Fonts and GSAP load from Google Fonts and jsDelivr at render time; for offline renders, download them into
  `page/assets/` and point index.html at the local files.

## Costs

Voicing with Fish Audio's `s2.1-pro-free` model cost $0 for all seven original ads (check your own plan's models and
prices). Pictures: about 45 to 55 image generations per ad, retakes included; price them with your provider before you
start (`generate_images.py --dry-run` prints the count first). Synthesized sound, timing, checks and the local render
cost nothing.
