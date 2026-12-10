# Research Hook Reels

Short vertical reels (1080 x 1920, 32 to 42 seconds) that open on something true: a verified research finding or
your own data. Then a real question people ask, quoted word for word with where it was asked; a short human scene in
still pictures; an honest answer; and a closing line that changes how the question looks.

> "The fastest-growing startups, the top one in a thousand. Their founders started at forty-five, on average.
> Still, people ask: "Is it too late to learn AI at my age?""

Every number comes from the primary source, copied word for word with its page or table, and appears with a small
source line on screen. That is what makes a research hook work: the viewer can check it, and it holds.

Examples, made with this method:
[examples/the-real-reason-it-feels-too-late/the-real-reason-it-feels-too-late-preview.mp4](examples/the-real-reason-it-feels-too-late/the-real-reason-it-feels-too-late-preview.mp4)
(41.9 s, about 3 MB, study-led: a founder-age study, two real questions, a mother at the kitchen table) and
[examples/we-read-the-studies/](examples/we-read-the-studies/) (question-led: two studies on fear of failure and regret,
then the facts of 100 Dreams; script only, see "Limits").

## Who it is for

People who want a short video that teaches something true and stays with the viewer, about a topic they care about:
their own work, an offer, a cause, a competition entry. You do not need a camera or actors. You need an hour for the
research, and an afternoon for your first build. The kit sits in a folder of free resources for people entering 100
Dreams, and both examples speak to dreams and starting late, but the method works for any topic with real questions
and real numbers.

## What you get

| Path | What it is |
|---|---|
| `SKILL.md` | the method: the two shapes, the research step, the question step, the human scene, the answer and the closing-line test, voice and sound, how to build it with `../punchline-reels`, the fact gate |
| `research/HOW-TO-VERIFY.md` | how to find a number and check it at the primary source, with three worked verifications |
| `research/DREAM-AND-FOUNDER-STATS.md` | verified statistics on dreams, fear of failure, regret and founder age, each with its exact source sentence |
| `research/AI-AND-WORK-HOOKS.md` | 15 verified hooks on AI and work, each with its source sentence and a scene idea |
| `research/AUDIENCE-QUESTIONS.md` | real questions people ask about AI, work, meaning and starting over, in five themes, plus 15 ranked questions with answer arcs |
| `template/SCRIPT-TEMPLATE.md` | the script table (line, on screen, source) and the checklist |
| `examples/the-real-reason-it-feels-too-late/` | the study-led example: the script with sources, a `reel-v2.json` for the punchline kit, the contact sheet, a preview video |
| `examples/we-read-the-studies/` | the question-led example: the script with sources and how it was built |

This folder has no code. The pictures, voices, sound and render come from the sibling kit
[`../punchline-reels/`](../punchline-reels/), and `SKILL.md`, section 7, shows exactly how a research hook reel maps
onto its `reel.json`.

## What you need

- For the research: a browser. Scholarly search (OpenAlex or Google Scholar) and the survey owners' own pages are free.
- For the build: everything `../punchline-reels/README.md` lists under "What to install" (Node.js, Python, ffmpeg),
  plus, if you use them, a Fish Audio key for the voices and a key for an image service. Your own recorded voice and
  pictures from any image tool work too.

## How to start

1. Pick a question your viewers ask. `research/AUDIENCE-QUESTIONS.md` has real ones; open the post and check the wording
   yourself before you use it.
2. Name the fear under it and find one or two numbers that speak to it (`research/HOW-TO-VERIFY.md`, or reuse a verified
   entry from `research/`).
3. Write `SCRIPT.md` from `template/SCRIPT-TEMPLATE.md`: every line, what is on screen, and the source sentence next to
   every number. Run the closing-line test and the fact gate in `SKILL.md` before any picture or voice is made.
4. Build it with `../punchline-reels`. To see the shape move at $0 first, render the example with stand-ins
   (`SKILL.md`, section 7).

Or open this folder and the punchline kit in Claude Code or Codex and ask:

```text
Read research-hook-reels/SKILL.md and research-hook-reels/examples/the-real-reason-it-feels-too-late/SCRIPT.md.
Make a new Research Hook Reel that answers "<the real question, word for word>" (asked on <platform>, <count>,
checked <date>). Find one or two numbers at the primary source, show me the script with every source sentence and
the fact gate first, before any picture or voice is made. Then build it with punchline-reels as in SKILL.md, section 7.
```

## Costs

| Step | What the example used |
|---|---|
| Research | $0: the journal's own page for the study and two public questions, read and checked by hand. |
| Pictures | 16 generations (2 reference portraits, 14 scenes), no retakes. The price depends on your image service; your own tool or your own photos cost nothing here. |
| Voice | 3 takes of every line on Fish Audio's free model `s2.1-pro-free`: $0 on the plan used; check your own plan. Your own recorded voice costs nothing. |
| Sound, timing, render, checks | $0, all on your computer, with `../punchline-reels` |

## Limits

- The example videos were made with an internal pipeline that puts cards over full-frame photos. Built with
  `../punchline-reels`, the same script gets that kit's look: a phone-video world and a paper card world. `SKILL.md`,
  section 7, lists what that kit cannot do and the way around each point.
- "We Read the Studies" ships as a script only. Its video shows real pages of the published studies and reports, which
  are the publishers' material, so it is not part of this public folder.
- The research files were verified on the dates they give. Reports get corrected and pages move: open the source again
  before you post.
- The counts in `research/AUDIENCE-QUESTIONS.md` are estimates from one research pass. Check every question yourself.
- The preview video's voice is a Fish Audio library voice; its audio stays with Fish Audio's terms.
- This kit gives the method and the research. Posting, captions for the post and the facts themselves are your job.
- Made by Florian Rolke. Not affiliated with 100 Dreams, HelpBnk, the 1 Billion Followers Summit, or any of the
  researchers, journals and survey publishers cited.
