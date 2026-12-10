# Example: Dubai Future Week, 18 seconds (cut 05)

The reel this kit is built from. It was made on November 28, 2026, in one afternoon (drafts r01 to r06 of the cut), from
iPhone clips of a trip to Dubai, with the same two scripts this kit ships (`render_reel.py`, `mix_audio.py`). Its
maker, Florian Rolke, called it "literally really well done" and asked for more reels like it.

The footage, the music and the licensed overlays are not in this kit: the reel shows hosts, teams and guests who have
not agreed to be in a public kit. What is here is the cut itself, `cut05.annotated.cut.json`, with a note on every shot
and title. Its shots, titles and timing are the original's. With the original cut and media, this kit's renderer and
mixer produce the original file byte for byte (SHA-256 checked on December 9, 2026).

## The story sentence

> On 18 November 2026 at Dubai Future Week, teams race a 43 minute clock on a live stage; it ends on the same clock
> at 42:33.

One "and"-free sentence, one day, one place. Format: HOOK (18.0 s, 30 shots, 9 titles).

## The footage

- iPhone clips, 1920 x 1080 with a rotation tag, so ffmpeg turns them upright to 1080 x 1920. One photo.
- 24 of the 30 shots were filmed on November 18, the live challenge day. The three skyline shots come from the car
  on November 8 (same trip); the robot photo from November 19. All 8 hook flashes come from the trip.
- **The anchor clip** is a walk around the Museum of the Future. It appears five times at different in-points:
  a hook flash, the museum hold, the color wall, and two hits.
- **The loop clip** is the stage with the countdown clock. It opens the body at 1.0 s (the clock reads 43:01) and
  closes the reel at 16.5 s (42:33), so the last frame leads into the first.
- **Others first.** The maker is alone on screen for 1.0 s of 18 (the robot photo, played for a joke). Rooms, crowds,
  a clock, a museum, a robot and a skyline carry the reel.

## Beat by beat

| Time (s) | Shot | Title | Why it works |
|---|---|---|---|
| 0.0 to 1.0 | 8 flashes (museum walk, crowd and camera, stage, tables, skyline, presenters), RGB split and punch zoom | kicker NOVEMBER 2026, slam DUBAI | Eight moments of one day in one second, under a word everyone knows. Readable on frame 1 |
| 1.0 | the stage clock at 43:01, zoom-through, white flash | kicker DUBAI FUTURE WEEK, 43 MINUTES / ON THE CLOCK | The real clock proves the title. A number on screen is the strongest hook |
| 2.0 | the printed brief on the big screen (zoom 2.2 into it), whip | kicker THE BRIEF, ONE DAY / IN 2071 | The screen literally says "in 2071". The title is lower (`cy` 1125) so the screen stays visible |
| 3.0 to 5.5 | crowd, teams at the tables, the brief, presenters, the dome, the tables from above | THE CHALLENGE / LIVE ON STAGE (from 3.5) | Six 0.5 s hits show the happening: people at work, a room watching |
| 6.0 | split screen: audience, tables, stage | none | The peak of the first half. Three views at once, the swell lands here |
| 7.0 | walk through the white tunnel, speed 2.2, whip | none | A walk takes you from the stage into the next place |
| 8.5 | the Museum of the Future, zoom-through, speed 1.5 | MUSEUM OF / THE FUTURE | The place hold. The building is on screen for the whole title |
| 10.0 | the exhibit wall, push up | WHAT'S THE COLOR / OF THE FUTURE? | The wall asks exactly this question. The title quotes the picture |
| 10.5 to 11.5 | the walk, the crowd at the color wall, the walk | (title still up) | Hits in the same place |
| 12.0 | photo: the maker next to a humanoid robot, flash | ROBOTS / INCLUDED | The only shot of the maker alone, and it is a joke the picture sets up |
| 13.0 to 15.0 | skyline from the car, whip and push left, towers, street | THE SKYLINE (13.0 to 15.0) | The city around the event, moving |
| 15.5 | stage and audience | none | A breath before the end |
| 16.5 | the stage clock again, now 42:33, zoom-through | kicker NOVEMBER 2026, DUBAI (end card, held) | The loop: the clock from 1.0 s, 28 seconds later in real life. The reel restarts on the same stage |

## The titles and their proof

| On screen | What the picture shows at that moment | Proof shot |
|---|---|---|
| NOVEMBER 2026 / DUBAI | the venue, 8 flashes from the day | 0 |
| DUBAI FUTURE WEEK / 43 MINUTES / ON THE CLOCK | the real stage clock reading 43:01 | 8 |
| THE BRIEF / ONE DAY / IN 2071 | the brief on the screen, with the words "in 2071" | 9 |
| THE CHALLENGE / LIVE ON STAGE | teams at the tables, the presenters | 11 |
| MUSEUM OF / THE FUTURE | the museum, while the title is up | 18 |
| WHAT'S THE COLOR / OF THE FUTURE? | the exhibit wall that asks exactly that | 19 |
| ROBOTS / INCLUDED | the maker next to a humanoid robot | 23 |
| THE SKYLINE | the skyline | 24 |
| NOVEMBER 2026 / DUBAI (end card) | the stage clock again, now 42:33 | 29 |

Two lines and six words at most, kickers as labels, numbers only from the screen (43:01, 2071), no feelings.

## The look

- Barlow SemiBold, white capitals, 4 px black outline, soft shadow. Body titles 118 px (MUSEUM OF THE FUTURE at
  132 px), kicker 46 px in yellow (255, 210, 63) with letter spacing, a 150 px yellow bar that wipes in under each
  title. Opening slam 330 px, end card 170 px.
- Every frame: contrast S-curve 1.10, saturation 1.10, vignette 0.30. A punch zoom at every cut (0.09; 0.2 in the
  hook), then a slow 3.5 percent drift. Whips: 4 frames in with motion blur, 3 frames out. Zoom-through: 4 frames of
  radial blur. Pushes: 6 frames. RGB split 22, 12, 5 px over 3 frames. White flash 0.4 to 0.5, fading over 5 frames.
- Light leaks, screen-blended at 85 percent, 0.1 s before each big cut: 0.9 s (orange), 8.4 s (orange), 11.9 s
  (teal), 16.4 s (orange). Four in the original; the kit's templates use three.

## The sound plan

As made (licensed library files, not included):

- Music: an uplifting library instrumental (Go the Distance), from 152.01 s, gain 0 dB, so the reel ends at 170.01 s
  of the track.
- A riser with a hit from 0.994 s into the file at t 0 (-4 dB): it rises through the hook and hits at 1.0 s.
- Three swipe sounds in rotation (+1 to +4 dB), 0.2 s before every whip and push and before the 3.0, 6.0 and 12.0 s
  cuts.
- A second riser as a 6.5 s swell at -9 dB (1.5 s fade in, 1.2 s fade out) peaking at the split screen.
- The first riser again at -3 dB from 14.506 s, so its hit lands on the last cut at 16.5 s.
- Mix: no normalizing in the sum, 10 ms fade in, 0.35 s fade out, a limiter, then two-pass loudness to -14 LUFS and
  -1.5 dBTP. Measured: -13.9 LUFS, peak -2.8 dBFS.

In this kit's copy (`cut05.annotated.cut.json`) the sound points to the kit's synthesized sounds and to
`music/your-music.wav`, and follows the rule the maker set later for all his reels: a soft swoosh on **every** cut,
loudest on the cut (plus a flick on each hook flash cut), a riser into 1.0 s, a swell into the split screen, a riser
into the last cut and a soft low hit under the opening slam. Never a metallic tick or a bell.

## What the maker said

- On cut 05 (December 8, 2026): "literally really well done", and he asked for more Dubai Future Week reels like it.
- On a first version, before this method: it looked like a phone photo collage, it was "all about me, me, me", and it
  was "a bunch of selfies that all look the same". Cut 05 is the answer to that feedback: others first, real motion,
  designed titles, one day.

## What went wrong in later drafts with the same grid

Other reels copied this grid exactly and needed many versions. The engine, the grading, the font and the sound were
never the problem; the story choices were: seven years squeezed into a one-day grid, titles over the wrong half
second, one clip under two different dates, feelings as titles, the maker in every other shot, an ending that no longer
loops. SKILL.md section 11 lists them with the fixes, and `scripts/story_check.py` catches most of them before a
render.

## Use it

- Read the cut next to this page: `cut05.annotated.cut.json` (every shot has `when`, `where`, `who` and `shows`; every
  title has its `proof`).
- `python -X utf8 scripts/story_check.py examples/dubai-future-week/cut05.annotated.cut.json` passes with 0 errors.
- `scripts/reel.py check` lists its footage as placeholders (not included) and `render` refuses to run it. Render the
  same grid with the demo media instead (README, "Render the demo first"), or start your own from
  `template/hook-18s.cut.json`.
