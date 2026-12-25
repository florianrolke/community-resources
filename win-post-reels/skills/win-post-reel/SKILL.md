---
name: win-post-reel
description: Build a 25 to 45 second vertical reel (1080 x 1920) from a member's win post, in the Kinetic Impact style. The post appears as a card with the name and picture covered, a yellow marker follows the author's own words as they are spoken, one real object changes its state from the first frame to the last, a face is in the picture by second 3, and the ending invites without a promise. Uses the drawing kit of the skill kinetic-impact-reels. Use for "build the win reel", "film this story", "make the reel from my script", "show the post with the name covered", or "add a guest who looks like the member".
---

# The win reel

You turn a finished story into a film. The story comes from the skill `win-post-story`: a folder with `post.txt`,
`permission.md`, `facts.md`, `private.txt` and `script.md`. If it is missing, make it first. If `permission.md` does
not say `permission: yes`, stop here and say so.

## What you need

| Part | Where |
|---|---|
| The drawing kit | the skill `kinetic-impact-reels`, folder `kit`. In the commands below it is called `KIT` |
| Style numbers | `kinetic-impact-reels/STYLE-GUIDE.md`. They count here too |
| Post cards and a finished example | `kit/example/` next to this file: `cards.js`, `story.js`, `words.json`, `post.json`, `desk-lamp.mp4` |
| Prompts for pictures and guests | `PROMPTS.md` next to this file |

Kit not there? It is free: `github.com/florianrolke/community-resources`, folder `kinetic-impact-reels`. On a Mac or on
Linux, type `python3` for `python`. Look at `kit/example/desk-lamp-sheet.jpg` once before you start.

Rules that always count: ask before anything costs money and before you install anything. Never overwrite, a new version
gets a new number. Never write a key into a file. Publish nothing.

## What makes it a win reel

1. **The author's own sentence opens it,** and frame 0 shows exactly this sentence. "I switched my desk lamp off at
   five today" shows a desk lamp that goes out.
2. **One object carries the story.** It opens the reel, it stands at the turn, it closes the reel.
3. **Real words are on real cards.** What the author wrote is shown on a post card. What you built to explain it carries
   the small word "Example" and never claims a result.
4. **A face by second 3,** large enough to read the expression, and it belongs to the story.
5. **Cold light only for the time before.** It changes in one frame, and it changes back in one frame.
6. **The guest is like the author, but is not the author.** About the same age and trade. Nobody can be recognized.

## Step 1: Folder and voice

Make a folder `REEL` for the film. Copy `cards.js` from `kit/example/` into it. Write `post.json`:

```json
{ "date": "December 9, 2026", "category": "Wins", "title": "...", "text": "First paragraph\nSecond paragraph" }
```

Copy title and text word for word from `post.txt`. A long post can be shortened with ` ... ` in the place where words are
missing. Add `"example": true` only when the post is invented.

Record the voice, or use a text-to-speech service, and save it as `REEL/voice.wav`. Then get the word times with
`KIT/tools/words.py`, as described in `KIT/README.md`. Listen to the voice once. A transcript hides clicks.

## Step 2: Storyboard

Write a table, one row per stressed word, and show it before you build:

| Word | What lands | Above | Below | Strength |
|---|---|---|---|---|
| off | the lamp goes out, the room gets calm | full picture | | heavy |
| five | the time card, 5:00 PM | full picture | | hit |
| Somebody | the post, name covered | post | her face | tap |
| ten | the time card, 10:00 PM, at night | full picture | | heavy |
| records | the recording | notes | she reads on a tablet | hit |
| home | the desk becomes the dinner table | full picture | | hit |

- Nine of ten stressed words have a row. At most two are heavy.
- At most two scenes in a row in which only a text card is above. Then something real has to be seen again.
- The object is in at least three scenes, in at least two states.

## Step 3: Pictures

Use `PROMPTS.md`. Most win reels need 5 to 8 pictures.

**Make the states of the object by editing one picture.** First the picture with the object in its place. Then the same
picture with one change: "the lamp is off", "it is ten at night". Camera and position stay the same, so you can jump from
one state to the other in one frame. That is the strongest effect in the whole reel.

Look at every picture at full size and take the five tests: could a camera see this on a normal day? Does it say this
sentence without sound? Is the hand built right, and every letter? Is there one large thing? Would something be missing without it?

## Step 4: The page

Read `kit/example/story.js`, then write `REEL/story.js`. These functions come from `cards.js`:

```js
Cards.use(post)                                                          // once, at the top
Cards.quote(g, t, { text: 'Tonight I was home for dinner.', y: 116, pop: ['home', 'dinner'] });
Cards.card(g, t, { x: 540, y: 478, w: 960, marks: [{ text: "I'm an architect.", word: 'architect' }] });
Cards.time(g, t, { text: '5:00', small: 'PM', land: K.at('five'), x: 540, y: 470 });
```

- `quote` shows one sentence large. The marker runs over each word while it is spoken. **If the sentence is not word for
  word in `post.json`, or the voice does not say it in one piece, the film stops with an error.** Repair the text, never
  the guard.
- `card` shows the whole post. Picture and name are drawn as gray shapes. The real name is never in the file, so nobody
  can bring it back. `marks` says which words turn yellow, and on which spoken word.
- `time` is a time of day that falls onto its word.
- Where a quote is on the screen, park the caption outside (`captionY` returns -200). Nobody wants to read the same
  sentence twice.
- Leave the right 120 and the bottom 320 pixels free of anything important.

## Step 5: The guest (optional, costs money)

A short clip in which somebody like the author celebrates with you. We paid $0.31 to $0.54 per clip of 5 to 8 seconds in
December 2026. Ask for a yes first, with the number of clips and the price. Without a guest, use a still picture of the
person at work, as in the example. That costs a few cents or nothing.

- **Who:** same trade, about the same age, dressed for that trade. If the author is a man in his fifties, the guest is
  too. A viewer who asks "who is that?" is gone.
- **Never** the author's real face, and never a copy of it, unless they asked for it.
- **When:** early, on the sentence that says who they are, and again at the end. At most two big moves in the whole reel.
- **Looks:** at each other or into the camera. Nobody looks up or down. At the end the guest points at the viewer.
- Cutting out, placing on words and checking: `kinetic-impact-reels/SKILL.md`, step 6.

## Step 6: Draw, listen, check

```bash
python <win-post-story>/tools/check_story.py <story folder>
python KIT/tools/render.py REEL sheet
python KIT/tools/render.py REEL still 12,88,240
python KIT/tools/render.py REEL film
python KIT/tools/sound.py REEL
python KIT/tools/check.py REEL
```

Copy `post.json` into the story folder before the first command, then the checker reads the card too. Look at the stills
large, best with a fresh pair of eyes that does not know the plan. Then one repair round for the two weakest seconds, and
stop.

**Five checks that belong to win reels only:**

| Check | Pass |
|---|---|
| Watch it with the author's name in your head | no name, face, company, file name or address anywhere |
| Cover the text | the object alone tells before and after |
| Second 3 | a face, and you know who it is |
| Every built screen | carries "Example" and claims no result |
| Last sentence | invites, promises nothing |

## Step 7: Before it goes out

1. The author sees the finished film first. Only then anybody else.
2. The person switches on the AI label if voice, people or pictures were made with AI.
3. Write down which version the author approved, and for which places.

## What you hand over

At most ten lines: the file and its length, the opening sentence, the object, what the checks said, what you could not
check (how the voice sounds, whether the story is fair), what it cost, the weakest second, and the message to the author
that asks for the last yes.
