# Example: making "Just a Little Spot"

This walks through the first of the seven original ads, "Just a Little Spot" (37.9 seconds with the real voice, a
light ceiling stain), from inputs to ad copy. The `template/` folder is this ad with a placeholder company name and
stand-in pictures. Use it as the pattern for every new homeowner story ad.

Commands run from this skill's folder. The project folder is `ads/little-spot`.

## 1. Inputs

| Input | What was used |
|---|---|
| The hook, in the company's own words | Homeowners say "Oh, it's just a little spot in the ceiling." Once a stain turns dark, people call. While it is light, most people wait. A light stain can be "a countdown". |
| Where the water comes from | In a one-story Texas home the attic holds the water heater, the AC unit and the water lines. Many summer calls are AC drain leaks and failed water lines, often found on weekends. |
| Brand | The logo PNG, two brand colors (a dark navy and a gold), a serif wordmark font, the phone number, and the facts from the company's own website (hours, certification, service area) |
| Approved look | The company's static image ads that showed the same situation (a homeowner looking up, a technician with a moisture meter at the ceiling, drying equipment), used as picture references |

Guardrails for this ad: the stain stays LIGHT in every shot (never dark, never dripping); the "countdown" is a metaphor
only (no insurance or coverage words on screen); no numbers.

## 2. Start the project and write the script

```bash
python -X utf8 scripts/new_ad.py ads/little-spot
```

`ads/little-spot/SCRIPT.md`:

| # | Beat | Line |
|---|------|------|
| 1 | The early sign, in his own words | It's just a little spot. |
| 2 | How long he ignored it | That's what I told my wife. For three weeks. |
| 3 | Why it seemed harmless | It didn't drip. It didn't smell. It was just light brown. |
| 4 | The slow change | And a little bigger every weekend. |
| 5 | Did you know? | Did you know a light stain can mean it's still leaking? |
| 6 | Where the water really is | Up in the attic. The AC drain. A water line. The water heater. |
| 7 | The cost of waiting, as an image | That spot was a countdown. I just couldn't see the clock. |
| 8 | The call | So on a Saturday morning, I called <Company>. |
| 9 | The calm, documented work | They found the leak, dried it out, and documented every step. |
| 10 | Closing pair | Dark stains get a phone call. Light stains get a shrug. |
| 11 | The call to action | Call while it's light. |
| 12 | The name | <Company name>. |

The first version said "Turns out a light stain can mean it's still leaking." at line 5. Later ads said "Did you know
...?" out loud with the gold title card on those words, and in review that was the favorite: "do more of that 'did you
know'". The template uses the "Did you know" version.

## 3. ad.json: lines, voice, pauses

`template/ad.json` has the full file. The voice and pauses:

```json
"voices": {
  "narrator": {"reference_id": "5c8dc6a69c0b4edfb32634db6384bf34", "speed": 1.0, "label": "warm-storyteller-male"}
},
"pauses": {"lead": 0.30, "default": 0.22, "tail": 2.60,
           "after": {"1": 0.35, "2": 0.30, "4": 0.40, "5": 0.35, "7": 0.45, "9": 0.30, "10": 0.40, "11": 0.30}}
```

Preview the timing before any voice is made:

```bash
python -X utf8 scripts/assemble.py ads/little-spot --placeholder
python -X utf8 scripts/events.py ads/little-spot
```

## 4. Voice

```bash
python -X utf8 scripts/voice_takes.py ads/little-spot --dry-run
python -X utf8 scripts/voice_takes.py ads/little-spot
python -X utf8 scripts/rank_takes.py ads/little-spot
python -X utf8 scripts/voice_takes.py ads/little-spot --takes d e --lines 9     # line 9 was flat in a, b and c
python -X utf8 scripts/pick_takes.py ads/little-spot
python -X utf8 scripts/assemble.py ads/little-spot
python -X utf8 scripts/words.py ads/little-spot
```

Listen to the top two takes of lines 1, 7, 10 and 11 yourself. The final track ran 37.9 seconds including a 2.6 second
end-card hold.

## 5. Cast and pictures

Four locked people. Their descriptions are in `template/prompts.json` "cast"; generate the reference portraits first,
pick each at full size, then generate the shots with the portraits as references.

| Person | describe (locked features) |
|---|---|
| homeowner | an ordinary, real-looking white man in his early fifties, not a model: thinning light-brown hair, a short grey beard, average build, a faded blue henley |
| wife | an ordinary woman in her early fifties with ash-blonde shoulder-length hair, a soft cardigan |
| technician | an ordinary Black woman in her mid-thirties, hair in a low bun, navy T-shirt with the small logo mark on the right chest, tan work pants, work boots |
| caller (closing pair) | an ordinary Latina woman in her forties with dark curly hair tied back |

Pass your logo PNG as an extra reference on every shot with the technician, the van or equipment, and say where the
mark goes. Never mirror a technician shot.

| Line | Shots (and what lands on the words) |
|---|---|
| 1 | s01 looking straight up at a white textured ceiling with a LIGHT tan ring stain (first frame); s02 him with his coffee, a shrug ("LITTLE" in gold); s02b his point of view, the stain closer |
| 2 | s03 his wife, arms folded, he waves it off; s03b close on her raised eyebrow; s04 him in the recliner under the stain ("THREE WEEKS") |
| 3 | s05 his hand on the dry floor ("DRIP"); s06 him sniffing, nothing ("SMELL"); s07 macro of the light ring edge ("LIGHT BROWN") |
| 4 | s08 to s10 the same ceiling framing, the ring slightly larger each time, soft fades, the chip steps WEEK 1, 2, 3 |
| 5 | s11 him at the attic hatch with a flashlight, his face low in the frame; "Did you know?" in gold above him |
| 6 | s12 to s15 flashlight view in the attic, a cut on each noun: the AC unit with its white PVC drain line, a copper water line, the water heater in its pan; a label on each |
| 7 | s16 back to the stain: a gold ring draws around it on "countdown" and a clock hand keeps turning; s17 his face on "see the clock" |
| 8 | s18 the house on a sunny Saturday morning; s19 him on the phone, the call card ("Calling...", then "Connected" on the company name) |
| 9 | s20 the technician on a ladder with a moisture meter ("FOUND"); s21 air movers and a dehumidifier with a small logo decal ("DRIED"); s22 the technician photographs the ceiling, the job documentation card checks off three rows ("DOCUMENTED") |
| 10 | s23 a darker, older stain and a worried caller: "Dark stains get a phone call."; s24 him and his shrug: "Light stains get a shrug." |
| 11 | s25 the light stain, soft: "CALL WHILE IT'S LIGHT." with LIGHT in gold |
| 12 | end card over the branded van at dusk: logo, name, phone, facts, the ad's line, Call Now pressed by a cursor |

A shot prompt, as written:

```text
Reference image 1 shows the homeowner. Keep this exact person: the same face, hair, beard, age and build. There is
exactly one of him in the image.
Scene: Saturday morning, he sits on the edge of the bed with his coffee, glancing up at the ceiling with a relaxed
shrug, one open hand. Medium shot. His face in the upper half of the frame; the lower third stays calm (captions go
there).
Style: a photorealistic cinematic film still for a premium home-services advertisement. 50 mm lens, natural window
light, true-to-life skin texture, realistic hands with five fingers. Vertical 9:16. No text, no captions, no
watermark.
```

```bash
python -X utf8 scripts/generate_images.py ads/little-spot/prompts.json --provider openai --dry-run
python -X utf8 scripts/generate_images.py ads/little-spot/prompts.json --provider openai --cast-seeds
python -X utf8 scripts/generate_images.py ads/little-spot/prompts.json --provider openai
python -X utf8 scripts/generate_images.py ads/little-spot/prompts.json --provider openai --only s07 s20   # retakes
python -X utf8 scripts/prep_assets.py ads/little-spot
```

Check every picture at full size: the stain is light in every shot, hands have five fingers, the logo reads correctly,
the same people throughout. This ad used about 45 generations, retakes included.

## 6. Events, page and brand

The template already has every element this ad needs. Set your brand in `page/index.html` (the BRAND comments), move
the countdown ring onto the stain in your s16 picture (`data-cx`, `data-cy`, `data-rx`, `data-ry`), and run:

```bash
python -X utf8 scripts/events.py ads/little-spot
```

The printout should show at least one visual change every 0.7 s in the first 3 seconds.

## 7. Sound

`template/sound.json` already has a cue for every card, label, the ring, the closing pair, the call to action and the
Call Now press. Beds: quiet room air indoors, a low hum in the attic, a breeze outside.

```bash
python -X utf8 scripts/sfx_from_events.py ads/little-spot
```

## 8. Checks and render

```bash
python -X utf8 scripts/sync_gate.py ads/little-spot
python -X utf8 scripts/snap_overlays.py ads/little-spot --grid 0.25
cd ads/little-spot/page && npx --no-install hyperframes@0.8.155 check
cd ../../..
python -X utf8 scripts/render.py ads/little-spot --tag v1 --title "Just a Little Spot - v1"
```

Look at the overlay snapshots: no caption or card on a face, hair clear of the brand bug, nothing in the Reels button
area on the right. Then watch the leveled MP4 on a phone with sound.

## 9. The ad copy that went with it

- Headline: A light spot can still be a leak
- Primary text: "It's just a little spot." A light stain on your ceiling can mean water is still leaking above it: the
  AC drain line, a water line, the water heater in the attic. It may not drip for weeks. <Company> finds the source,
  dries the structure and documents every step. <Area>, answered 24/7. Call while it's light: <phone>.
- Description: Water and fire restoration, answered 24/7
- Button: Call Now, to your phone link

## 10. More ideas in the same shape

- **The Baseboard:** a homeowner thinks a yellowed, swollen baseboard just needs paint; water can sit behind the wall.
- **Paint Bubbles:** small paint bubbles by the tub "are just old paint"; they can be an early sign of water.
- **We Don't Have a Cat:** fine cracks in the cabinet under the kitchen sink look like a cat scratched the wood.
- **The AC Kept Running:** a clogged AC drain line in July, found by the stain under the attic unit.
- **The Smoke Didn't:** "The flame stayed at your neighbor's house. The smoke didn't." A gray film after a nearby fire.
