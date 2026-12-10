---
name: research-hook-reels
description: Make a 32 to 42 second vertical (1080 x 1920) reel that opens on a verified research finding or your own data, then a real question people ask (quoted word for word, with platform, count and the date it was checked), a short human scene in photoreal stills (someone close says something innocent, the polite mask, the private confession), an honest answer with one concrete step, and a closing line that reframes the problem. Two variants, study-led and question-led with a study one level deeper. Every number is copied from the primary source with its page or table and shown with a small source line; no usernames, screenshots or logos. Built with the sibling kit ../punchline-reels (its reel.json, cards, voice takes, synthesized swoosh sound and -14 LUFS render), using the mapping in section 7. Use for "make a research hook reel", "a data-based hook", "open on a study", "answer this question people keep asking", "a reel like The Real Reason It Feels Too Late or We Read the Studies", "turn this statistic into a reel", or to check the facts of such a reel before posting.
---

# Research Hook Reels

A Research Hook Reel opens on something true that the viewer did not expect, ties it to a question they have asked
themselves, shows one person living that question, and ends on a sentence that changes how the question looks. It is
32 to 42 seconds long, 10 to 13 spoken lines, about 95 to 115 words.

The two worked examples are in `examples/`. Read their `SCRIPT.md` files next to this one.

## 1. The shape

Both variants use the same spine: something verified, one level deeper, a human scene (or the facts), an honest
answer, a closing line that reframes.

### A. Study-led: open on the finding

| Beat | What it does |
|---|---|
| The finding | One verified number, said simply. The viewer looks twice. |
| The question | The real question it answers, quoted word for word, with platform and count. |
| The fear under it | One line that names what the question is really about. |
| The scene | One person lives the question: someone close says something innocent, the mask, the confession. |
| The answer | Honest, plain, with one concrete step. Never a promised result. |
| The closing line | A few words that reframe the problem and belong only to this reel. |

**Example: "The Real Reason It Feels Too Late"** (41.9 s, 12 lines, 110 words):

| # | Beat | Spoken |
|---|---|---|
| 1 | Finding | "The fastest-growing startups, the top one in a thousand." |
| 2 | Finding | "Their founders started at forty-five, on average." |
| 3 | Question | "Still, people ask: "Is it too late to learn AI at my age?"" |
| 4 | Question | "Or: "Am I too late to start programming at thirty-eight with AI changing everything?"" |
| 5 | Fear under it | "It's not really about age. It's the fear the window already closed." |
| 6 | Scene | "At forty-one, she opens the same tutorial every night." |
| 7 | Scene: the innocent line | "Her son asks, "Mom, is that homework?"" |
| 8 | Scene: the mask | "She laughs, and closes the laptop." |
| 9 | Scene: the confession | "That night, it felt like proof she was late." |
| 10 | Answer | "A birthday isn't proof. Your attempts are." |
| 11 | The step | "One real task. Twenty minutes a day, five days in a row." |
| 12 | Closing line | "The window didn't close. Only the laptop did." |

### B. Question-led: open on the question, go one level deeper with a study

| Beat | What it does |
|---|---|
| The question | A question the viewer has asked themselves, or a real one with its source. |
| One level deeper | One or two verified findings that answer what is under it. Two that pull against each other are strongest. |
| The scene or the facts | A human scene as in variant A, or, for a reel about an offer or event, its confirmed facts. |
| The closing line | Joins the findings into one sentence. |
| The name | Optional: the name of what the reel is about. |

**Example: "We Read the Studies"** (about 41.5 s, 14 lines, about 104 words):

| # | Beat | Spoken |
|---|---|---|
| 1 | Question | "Why don't people go after the dream?" |
| 2 | Turn | "We read the studies." |
| 3 | Finding 1 | "Among adults who see a good business opportunity, forty-two percent in the U.S. would not start, for fear it might fail." |
| 4 | Finding 1 | "In the Emirates, fifty-five." |
| 5 | Finding 2 | "Another study asked a hundred and one adults what they regret more: who they should have been, or who they could have been." |
| 6 | Finding 2 | "Seventy-two percent said: who they could have been." |
| 7 | Bridge | "So one question matters." |
| 8 | The question | "What's your dream?" |
| 9 | Facts | "A hundred people are getting backed, to answer it." |
| 10 | Facts | "One million dollars. One hundred dreams." |
| 11 | Facts | "In Dubai, January eighth to tenth, at the 1 Billion Followers Summit." |
| 12 | Closing pair | "Fear says wait." |
| 13 | Closing pair | ""Could have been" is what waiting costs." |
| 14 | Name | "100 Dreams." |

The first finding is the fear; the second is what the fear costs. The closing pair joins them. That is the whole idea.

### Length

| Part | Lines | Words |
|---|---|---|
| Finding or question | 1 to 2 | up to 20 per line |
| Question card | 1 to 2 | the quote, word for word |
| Fear under it | 1 | about 12 |
| Scene | 3 to 4 | 5 to 10 each |
| Answer and step | 1 to 2 | 6 to 12 each |
| Closing line | 1 | 6 to 10 |

Read the script aloud with a timer before anything is made. Over 42 s, cut a scene line first, then shorten the
answer, then the second question. Never shorten a quote without a visible "...".

## 2. The research step

The full method, with three worked verifications, is in `research/HOW-TO-VERIFY.md`. In short:

1. **Name the fear under the question** in one plain sentence. "Is it too late to learn AI at my age?" becomes "my
   experience stops counting; the window closed".
2. **Find one or two numbers that speak to that fear.** Scholarly search (OpenAlex, Google Scholar), the owners of big
   surveys (Gallup, Pew, GEM, NORC), university and publisher newsrooms, company survey reports with a stated method.
   Two numbers that pull against each other make the strongest hook.
3. **Open the primary source**: the study, the report PDF, the survey owner's own page. A news article, a blog or a
   post that quotes it does not count.
4. **Copy the exact sentence** with its page, table or figure, who measured it, how many people, where and when.
5. **Never claim more than the sentence says.** Watch the base ("adults who see a good opportunity", not "Americans"),
   the size ("29 percent", not "most"), the verb ("say", not "proved"), the year, and the qualifiers ("in at least one
   way").
6. **Round only as the source allows.** 42.4 can be 42 percent; 49.6 is "just under half", not "half"; "about 17
   percent" stays "about".
7. **Write the source next to the line** in `SCRIPT.md`, and put a **small source line on screen** under every
   number: at least 30 px tall, at least 3 seconds, for example "Azoulay et al., AER: Insights, 2020".

Verified findings you can use today: `research/DREAM-AND-FOUNDER-STATS.md` (dreams, fear of failure, regret, founder
age) and `research/AI-AND-WORK-HOOKS.md` (AI and work, 15 hooks). Open the link again before you post; keep your own
date.

**Your own data counts too.** "We read 180 questions people asked about AI this week" is a research hook if you
really did and can show how you counted. Say what you counted, where, and when.

## 3. The question step

1. **Real wording only.** Quote the question word for word, spelling included. Shorten only with a visible "..." and
   only when the meaning stays the same. Never merge two questions. Never put a summary in quotation marks.
2. **Platform and count, with the date.** "Asked on Reddit", "83 upvotes, checked Dec 6, 2026". Counts change, so the
   date stays on screen. A Reddit score is upvotes, not people. A Google "People also ask" phrase was searched, not
   asked in a comment.
3. **No usernames, no avatars, no screenshots, no logos, no interface.** The question card is your own design with the
   words and a plain platform label.
4. **Check it yourself.** Open the post before you voice it. Our own research file held a question that turned out to
   be a summary, not the asker's words (`research/AUDIENCE-QUESTIONS.md` marks every question's status).
5. **The person on screen is your character, not the asker.** Never caption a generated person as the one who asked.

Real questions with platform, likes and status, grouped in five themes, plus 15 ranked questions with answer arcs:
`research/AUDIENCE-QUESTIONS.md`.

## 4. The human scene

A scene, not a summary. Four beats, one line each:

1. **Someone close says something innocent.** A child, a partner, a friend, a coworker. Not mean, not wrong. ("Mom, is
   that homework?")
2. **The polite mask.** The lead answers lightly, or does one small thing. ("She laughs, and closes the laptop.")
3. **The private confession.** What it felt like, alone. ("That night, it felt like proof she was late.")
4. **The small turn** (optional). The same place, different light, the same object used differently. (Morning, the
   window open, she opens the laptop.)

Pictures, the way that worked:

- **Photoreal stills**, about 13 to 22 per reel, 9:16. One lead and at most one or two others.
- **One locked face per person.** Make a reference portrait of each person first (waist up, plain wall, soft daylight,
  one fixed description of age, hair, skin, build and clothes). Lock it at full size, then send it as the reference
  image with every scene that shows that person, repeating the same description word for word. Check every picture
  at full size: the same face, five fingers per hand, each person exactly once, nobody extra at the edges.
- **Upscale but real places.** A warm kitchen after dinner, a home study, a glass office, a terrace, a downtown street
  in the morning. Accomplished, believable people in lives that look lived in. No profession labels, no cartoon looks.
- **Nothing readable on screens.** Laptop and phone screens face away or show only glow. Image models write fake text
  and fake logos; a readable screen also invites the question "what app is that?".
- **Clothing colors in harmony with the room**: tone on tone, or one clear contrast. Name the colors in the prompt.
- **The lower third stays calm**: captions go there. Faces sit in the upper half.
- **Never a generated likeness of a real person**, no brand logos, no real people's photos without their permission.

The prompt structure (identity lock, scene, fixed style paragraph) and the style paragraphs are in
`../punchline-reels/SKILL.md`, section 3, and `../punchline-reels/template/prompts/`.

## 5. The answer and the closing line

**The answer** is honest and plain. It comes from something you have published, lived or can stand behind; it is never
invented for the reel. It answers the fear, not the wording. If it has a step, the step is concrete and small ("One
real task. Twenty minutes a day, five days in a row.") and it promises nothing: no job, no income, no result. No
medical, legal, financial or therapy advice.

**The closing line** is what people remember. It passes only if it is all six:

1. **revealing**: it shows something about the problem the viewer had not put into words;
2. **insightful**: it changes how the problem looks;
3. **deep**: it reaches the fear, not the surface;
4. **unique**: it is not a familiar saying;
5. **genuine**: it is something you believe, said plainly, never an ad;
6. **special to this reel**: it answers this reel's own words or images and could not close another reel.

Lines that passed:

- "Stop saving time. Start keeping it." (a reel on hours saved with AI and expectations that rose)
- "The window didn't close. Only the laptop did." (it answers line 5's fear with line 8's small act, so the closing was
  hers, and small, and can be undone)
- "Fear says wait. "Could have been" is what waiting costs." (it joins the two studies of the reel)

Lines that failed, and why: "You're not late. You're just still standing at the door." (a fine reframe, but a familiar
image that could close any reel). Never: a generic call to action, "one thing to try at home", a promise of results, a
price or a date.

Run every script through this check before any voice is made. Most weak reels fail because their lines are "not that
revealing, not that insightful, not that deep, not that unique, not that genuine, nothing special".

## 6. Voice, sound and the finished file

- **Voice.** One narrator for the whole reel works (the example reads the son's line as reported speech). A clear,
  warm voice; slightly faster than talking speed (1.0 to 1.08). Write numbers as words in what is spoken.
- **Three takes per line.** Keep the liveliest take that reads back word for word. A take that drops or changes a word
  is out, however good it sounds. Listen to the top two of every scene line yourself.
- **Free voices.** Fish Audio's free model (`s2.1-pro-free`) cost $0 on the plan we used; check your own plan. Never
  use a voice that clones a real person. Your own recorded voice works too.
- **Sound: a swoosh on every cut.** Every cut and scene change gets a soft swoosh whose loudest point lands on the cut
  (it starts about 0.24 s early). Never a metallic tick, bell, chime or bright hit on a cut. Small sounds that belong
  to something on screen may stay, kept low. Room tone in scenes, a quiet bed under the cards, the voice in front.
- **Level about -14 LUFS**, peak under -1 dBFS.
- **32 to 42 seconds.**
- **Reels safe zones.** Keep every word between about 220 px from the top and 420 px from the bottom of the
  1080 x 1920 frame, at least 40 px from the side edges, and nothing in the lower right 200 x 500 px, where the
  app's buttons sit. Nothing ever covers a face.
- **Every on-screen sentence is spoken**, except the small source lines and the platform labels.

## 7. Building it with `../punchline-reels`

This kit has no code. The build engine is the sibling kit `../punchline-reels/`: its `reel.json`, pictures, voice
takes, sound and render. Install it and render its own example first (its README, "Render the example first").

That kit draws three worlds in a fixed order, joined by gold wipes: **the phone video** (`skit`, always first), **the
card world** (`cards`: statement, objection, steps and list cards on cream paper), **the phone video again** (`payoff`,
optional), then **the end card** (`end`). A research hook reel maps onto it like this:

| Research hook beat | `reel.json` part | What to set |
|---|---|---|
| The hook line (the finding said simply, or the question) | `skit`, the first 2 to 4 s | One or two `shots` of the lead's world, a `captions` entry for line 1 with the key words gold (`*`), no `freeze`, `"wipe": "end:1+0.20"` |
| The study card | first scene in `cards.scenes`, `"type": "statement"` | A short row that lands on the spoken words, the number as one big row (`"size": 300`, gold), `small` lines: a `pill` for the label ("ON AVERAGE") and two source lines at 30 px, landing with the number. Optional `visual` `photo` of the lead |
| A second finding | another `statement` | Same pattern |
| The real question | a `statement` | The quote split into 3 to 5 `rows` (about 12 to 18 characters per row at 92 to 124 px), gold on the key words, `small`: a `pill` "ASKED ON REDDIT" and a line "83 upvotes, checked Dec 6, 2026" |
| The fear under it | an `objection` | `question`: the fear in two or three words ("TOO OLD?"), struck on the word that dismisses it; `rows`: what it really is |
| The human scene | `payoff` | One `shot` per beat, cut 0.06 s before its line (0.12 s for a new speaker), `captions` per line, a `clock` text that fits every shot ("THAT WEEK"), a `timecode_start` |
| The answer and its step | the last `payoff` lines | Captions for the answer; the step as `tags` (cream chips with a check mark) landing on its words |
| The closing line | `end` | `title`: the first half in one row (78 px fits "THE WINDOW DIDN'T CLOSE."), `lines`: the second half as a `pill`, then your name small; `band` with the final picture; optional `polaroid` of an earlier shot |

The whole example, mapped this way: `examples/the-real-reason-it-feels-too-late/reel-v2.json`. We built it with the
kit's stand-in pictures and voice and rendered it ($0, 44.5 s with stand-in voices): every card, caption, tag and the
end card landed. Steps:

```text
cd punchline-reels
python -X utf8 scripts/new_reel.py reels/too-late
(replace reels/too-late/reel.json with a copy of research-hook-reels/examples/the-real-reason-it-feels-too-late/reel-v2.json)
python -X utf8 scripts/make_placeholders.py reels/too-late --stills --voice
python -X utf8 scripts/assemble.py reels/too-late
python -X utf8 scripts/events.py reels/too-late
python -X utf8 scripts/sound.py reels/too-late
python -X utf8 scripts/build_page.py reels/too-late
python -X utf8 scripts/render.py reels/too-late
```

Then write your prompts (one per still id in `reel.json`; the shot list is in the example's `SCRIPT.md`), make the
pictures, record the voice takes, and run the chain again, exactly as in `../punchline-reels/README.md`, "Make your
own".

**For variant B** (question-led): the `skit` carries the opening question over one or two quiet stills (a place, an
object, or the lead from behind, so nobody on screen looks like the asker); the first card is "WE READ THE STUDIES." or
the real question; then one `statement` per finding; then either a `payoff` scene, or no `payoff` at all and a `list`
card for the facts. The closing pair can be the last `statement` card, and the `end` card carries the name.

What the kit cannot do, and what to do instead:

- **It cannot open on a card.** The reel always starts in the phone video. Put the hook line there (as above) and land
  the study card right after the first wipe; in the example the wipe comes at 3.3 s.
- **The phone video always shows REC, a running timecode and the clock box.** An empty `clock` leaves a small empty box
  on screen; use a short text that fits all shots instead. If you want a cinematic scene without the home-video look,
  that is a change to `template/page/` in that kit, which this kit does not provide.
- **It has no full-frame photo with a card on top**, the look of both example videos, which were made with a different
  pipeline. In the kit, photos fill the frame in the phone video and sit in framed panels on the paper cards. Same
  beats, different look.
- **The order is fixed**: phone video, cards, phone video, end card. No card can come after the scene. So the answer's
  step goes into the scene as `tags`, or as a `steps` card before the scene.
- **No quote typeface and no line wrapping.** Rows are Anton capitals (or `"font": "inter"`), one line each; break the
  question into rows yourself. `small` lines never wrap either: keep a 30 px line under about 50 characters.
- **An objection card always strikes its question.** Use it for the fear, never for a real person's question: real
  questions go on `statement` cards.
- **The `grid` visual lights every tile** (n x n, n up to 20). It can show "100 winners", not "one in a thousand" or
  "72 of 101". Use a big number row instead.
- **The end card title is one row** on a plate 860 px wide: keep it short or lower its `size`.
- **`assemble.py` prints "OVER the 36 s target"** above 36 s. It is a note, not an error: research hook reels run 32
  to 42 s.
- **The kit's sound adds more than swooshes**: soft thuds and slams as card rows land, a zip under gold highlights, a
  marker squeak on a strike, a quiet music bed under the cards. All synthesized, no ticks or bells, and the swoosh on
  every cut is already there.
- **It cannot show real report pages or real comments**, and you should not anyway: pages of a journal or report are
  the publisher's material, and a screenshot of a comment shows a person. Quote the sentence and name the source.

## 8. The fact gate, before you post

Tick every line. A line that fails is rewritten or cut before posting, never "fixed in the caption".

- [ ] Every number spoken or on screen has its exact source sentence, page or table, and link in `SCRIPT.md`.
- [ ] Every source is primary (the study, the report, the survey owner's page), opened by you, with the date.
- [ ] No line claims more than its sentence: base, size, verb, year and qualifiers match.
- [ ] Rounding follows the source (42.4 can be 42; 49.6 is "just under half").
- [ ] Every number on screen has a small source line, at least 30 px, at least 3 s.
- [ ] Every real question is word for word, with platform, count and the date you checked it; shortened only with "...".
- [ ] No usernames, avatars, screenshots, logos or links to single comments anywhere in the reel.
- [ ] Nobody on screen is presented as the person who asked.
- [ ] The answer comes from something you have published, lived or can stand behind; the step promises no result.
- [ ] No medical, legal, financial or therapy advice.
- [ ] The closing line passes all six words of the test in section 5.
- [ ] Facts about an offer, event or competition come from its official page, checked on the day, with the conditions
      it states.
- [ ] Pictures checked at full size: same face per person, hands, nobody extra, no readable screens, no logos.
- [ ] Every voice line reads back word for word.
- [ ] Watched on a phone with sound: swoosh on every cut, voice in front, about -14 LUFS, 32 to 42 s, nothing in the
      safe zones, nothing covering a face.

## 9. Files

| File | Job |
|---|---|
| `README.md` | what a research hook reel is, the examples, cost, how to start |
| `SKILL.md` | this method |
| `research/HOW-TO-VERIFY.md` | the research method, the search approach, three worked verifications |
| `research/DREAM-AND-FOUNDER-STATS.md` | verified statistics on dreams, fear of failure, regret and founder age |
| `research/AI-AND-WORK-HOOKS.md` | 15 verified hooks on AI and work, with scene ideas |
| `research/AUDIENCE-QUESTIONS.md` | real questions in five themes, and 15 ranked questions with answer arcs |
| `template/SCRIPT-TEMPLATE.md` | the script table (line, on screen, source) and the checklist |
| `examples/the-real-reason-it-feels-too-late/` | study-led example: script, `reel-v2.json` for the punchline kit, contact sheet, preview video |
| `examples/we-read-the-studies/` | question-led example: script and notes |
