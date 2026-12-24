---
name: kinetic-impact-reels
description: Make a 30 to 35 second vertical reel (1080 x 1920) in the Kinetic Impact style, where one real object carries the story and every stressed word lands on something you can see, with a small screen shake, a warm guest from the viewer's trade, one cold sentence about the loss and one comment keyword. Covers script, voice, word timing, storyboard, key pictures, guest clips, the drawn page, rendering, sound and checks, using the kit in kit/. Use for "make a kinetic impact reel", "make a reel like the boat charter", "like the perfume reel", "turn this tool into a reel", "make every word land", "add screen shake on the stressed words", or "check my reel against the Kinetic Impact style".
---

# Kinetic Impact reels

You make one vertical reel together with the person who asked. They know their business, you do the craft. Many of
them have never edited a video, so explain each technical word the first time and keep your messages short.

## Read first

These files lie next to this one. In a project that uses the skill, that is `.claude/skills/kinetic-impact-reels/`.

1. `STYLE-GUIDE.md`: all numbers. If this file and the style guide differ, the style guide counts.
2. `kit/README.md`: how the page, the tools and the example work, with the exact commands. Never guess a command.
3. `PROMPTS.md`: the templates for script, pictures, clips and critic.
4. `TECHNIQUES.md` only when you need the name or the reason for a technique.
5. Look at the pictures in `images/` once. They show what "lands" means.

In the commands below, `KIT` stands for the kit folder, usually `.claude/skills/kinetic-impact-reels/kit`, and `REEL`
stands for the folder of the reel. Put the real paths in, with quotes if a path has spaces. On a Mac or on Linux, type
`python3` for `python`.

## Rules that are not optional

1. **Invent nothing about the business.** Every number and claim comes from the person or from a source you opened
   today. Customers on a drawn screen are always invented, and a screen with invented names, prices or ads carries the
   small word "Example", once per screen.
2. **Ask before anything costs money.** Say what you want to order, how many clips and the estimated price. Wait for a
   yes. One approval covers only what was named.
3. **Ask before you install anything.** Name the package, its source and why it is needed.
4. **Faces and voices only with permission.** The person's own are fine. For anybody else, ask whether they said yes.
5. **Never write a key into a file, a chat or a command that is stored.** Keys stay in the person's own settings.
6. **Never overwrite.** Each new version gets a new number: `v1`, `v2`. The person's originals stay untouched.
7. **Publish nothing.** Hand over the file and remind them to switch on the AI label when they post.
8. **No promises about income, no foreign logos, no private data** in any picture. Never a real customer's name, message
   or photo, even if the person sends you a screenshot with one.
9. **Invent your own opening.** The yacht, the bottle and the buyer card are examples. Copy the method.

## Step 1: Ask only what you cannot find

Ask at most five questions, all in one message:

- What is the tool or offer, and what does it do for the customer?
- Who is the viewer? One trade, for example "dentists with their own practice".
- What happens when somebody comments the keyword? What will you really send?
- Do you record the voice yourself, or do you use a text-to-speech service?
- Do you want a guest scene? It needs a paid video model. Without it the reel can cost nothing.

Create a folder for the reel in the person's project, outside the skill folder. It will hold:

| File | What it is |
|---|---|
| `script.md`, `storyboard.md`, `notes.md` | text, the plan as a table, the state of the work |
| `voice.wav` | the voice (`.mp3`, `.m4a` and `.flac` work too) |
| `words.json` | every word with its start in seconds, the stressed words and the hits |
| `story.js` | what is drawn in which frame |
| `pictures/`, `clips/` | your material |
| `out/v1/`, `out/v2/` | the results. The kit makes these folders and counts up by itself |

After every step, write into `notes.md` what exists and what comes next, so that work can go on in a new chat.

## Step 2: Script

Use prompt 1. Offer three first sentences and wait for a choice. Then write 105 to 125 words.

**Go on when:** the trade is named by word 10, the gain is clear by word 18, one sentence starts with "Because", every
sentence has a noun and a verb a camera could film, and the person approved the text.

## Step 3: Voice and word times

You need the start time of every word. Record or generate the voice first and save it as `REEL/voice.wav`. Then get the
times with Whisper, as described in `kit/README.md`, or with any speech-to-text program that returns word times:

```bash
python KIT/tools/words.py REEL --whisper REEL/voice.json
```

- This writes `REEL/words.json`. Times in it are seconds. The kit turns them into frames: `round(second * 30)`.
- Mark the stressed words with `"stress": 3` (the word of the sentence) or `"stress": 2`. Read the script the way the
  voice does. Usually it is one word in three or four. The tool has put a first guess on the last word of every caption.
  Correct it.
- Compare the words with the script, and ask the person to listen once. A transcript hides clicks and cut endings, and
  you cannot hear them.

**Go on when:** `words.json` has every word with `start` and the right `stress`, and the voice is final. A new voice moves
everything.

## Step 4: One object and the storyboard

Use prompt 2. Offer three candidates for the object, each as "X becomes Y at second Z", with Z at 6 or lower. Then
write the table, one row per stressed word:

| Frame | Word | What lands | How | Announced by | Below | Strength |
|---|---|---|---|---|---|---|
| 58 | quote | the quote card | shoots out of the phone, stops | the button is pressed at 52 | nobody | none |
| 167 | trip | "Sunset" is chosen | the finger taps | the hand comes in from the right | high five | hit |
| 218 | price | the card falls around the price | drops 7 frames | shadow | the guest lands | heavy |

**Go on when:** nine of ten stressed words have a row, at most two are heavy, and strong hits lie about 60 frames
apart (in the guest scene at least 40). Show the table to the person. Changing a row costs a minute now and an hour
later.

## Step 5: Key pictures

Most reels need 4 to 8: the object, one full world of the trade, the person at a screen, the same person in cold
light, the first picture of each clip. Use prompts 3 and 4, or the person's own photos.

- Look at every picture at full size and write down what you see: hands, fingers, neck, eyes, letters. Then decide.
- Add names and prices later, on the page. Picture models misspell words.
- A monitor with a green display becomes a monitor with your own screen: `python KIT/tools/green.py screen office.png
  REEL/pictures/office.png` prints the corners, and `K.monitor` draws the screen. `kit/README.md` has an example.
- Every picture passes the five tests below, or it is made again.

## Step 6: Clips with people (paid, only after a yes)

Use prompts 5 and 6. Order one clip, look at it as 8 pictures per second at full size, and only then order the next
one.

- Repeat a clip only when you can name the fault.
- Cut the guest out of the green. This writes numbered frames without the green, from second 1.5 to 4 of the clip:

  ```bash
  python KIT/tools/green.py cut guest.mp4 REEL/clips/guest 1.5 4
  ```

  Look at a still at full size: hair, fingers, green edges.
- Place the pieces **by the words, in any order you need.** The words lead, the clip follows.
- Pieces of 6 to 16 frames in three sizes: both people, one face, whole body. The big move runs without a cut.
- Leave out the swing back, closed eyes, dark spots after a high five and everything with a wrong hand.

Without a guest: use a filmed reaction of the person, or a full picture of the object. The style works without the
guest scene.

## Step 7: Build the page

The film is a web page that draws any frame you ask for. Read `KIT/example/story.js`, then write `REEL/story.js` scene by
scene. Leave the example as it is. `kit/README.md` explains the parts.

- Every movement is a function of the frame number. No timers and no random numbers that change between two runs.
- Draw the scene, then shake the finished picture, then draw the caption, so that the words stay still.
- All hits live in `REEL/words.json`. Shake and sound both read them there. A word gets the field `hit` with the value
  `"tap"`, `"hit"` or `"heavy"`, plus `"from": "side"` if the thing comes from the side. Add it only where something
  really lands. A hit between two words goes into the list `extra`,
  with `start` in seconds, `hit` and `from`. The frame in your storyboard divided by 30 gives the second.
- Use the three layouts and the safe areas from the style guide.
- Turn cold on the first frame of "Because" and warm on the first frame of the next sentence.

## Step 8: Stills before film

```bash
python KIT/tools/render.py REEL sheet
python KIT/tools/render.py REEL still 12,58,167
```

`sheet` makes one overview picture, `still` writes single frames in full size. Both land in `REEL/out/v1/`.

Render one still per scene, on the frame where the main thing has landed. Run the critic (prompt 7) on them, best in a
fresh chat or with a separate agent that has not seen the plan.

**The five tests for every picture:**

1. **Real life:** could a camera see exactly this on a normal day?
2. **This sentence:** does the still say it without sound and without caption?
3. **Built right:** legs, fingers, handles, letters, at full size.
4. **Large:** one person or one thing, no tiny crowds, no wallpaper of copies.
5. **It explains something.** Decoration goes out.

Throw out the two weakest pictures and build them again. Show the stills to the person before you render.

## Step 9: Render, sound, checks

```bash
python KIT/tools/render.py REEL film
python KIT/tools/sound.py REEL --music music.mp3 --hits 0
python KIT/tools/check.py REEL
```

While one command runs, do not start a second one.

- `render.py` draws `REEL/out/v1/silent.mp4`. The next film goes to `v2`.
- `sound.py` adds `REEL/voice.wav`, puts the music 18 dB below it (21 dB while somebody speaks) and writes
  `REEL/out/v1/film.mp4` at -14 LUFS. `--hits 0` gives silent hits, as in the three reels. Without it, every hit gets a
  short sound.
- The kit brings no music. Ask the person for an instrumental track they have a license for. No track: leave out
  `--music music.mp3`.
- Two soft whooshes at most. A whoosh is a line in `extra` in `words.json`: `{ "start": 3.33, "sound": "swish" }`.
- `check.py` looks at the newest film: format, black and frozen pictures, strong leftover green, stressed words on which
  nothing lands (a shake alone does not count), loudness. Look yourself at every line that says LOOK.

Go through this table and write the results into `notes.md`. `check.py` covers a part of it, the rest needs your eyes:

| Check | Pass |
|---|---|
| Length | 30 to 35 seconds, plus your own ending if you have one |
| Size | 1080 x 1920, 30 frames a second |
| Black or frozen frames | none |
| Stressed words with an event on the word, at most 3 frames off | 9 of 10 |
| Shakes | visible, 3 to 10 pixels, each one on a landing |
| Longest scene without a cut inside | about 2.5 seconds |
| Captions | never on a mouth, never lower than height 1580 |
| Loudness | -14 LUFS, give or take 0.5 |
| Guest scenes | seen as single pictures: hands, faces, green edges, letters |

For a film that was not made with the kit, ffmpeg finds black and frozen parts:

```bash
ffmpeg -hide_banner -i finished-reel.mp4 -an -vf "blackdetect=d=0.05:pix_th=0.05,freezedetect=n=0.0008:d=0.25" -f null -
```

and measures the loudness:

```bash
ffmpeg -hide_banner -i finished-reel.mp4 -vn -af loudnorm=print_format=summary -f null -
```

## Step 10: One repair round

Name the two weakest seconds, repair them, run the three commands from step 9 again (the new film goes to
`REEL/out/v2/film.mp4`), check again. Then stop and show it. More rounds only when the person asks for something.

## What you hand over

At most ten lines:

- the file, and its length
- the first sentence and the object
- what the guest does, and on which words
- the results of the checks, and what you could not check, for example how the voice sounds
- what it cost
- the weakest second that is left
- what the person has to do before posting: watch it once on a phone with sound, confirm the facts, switch on the AI
  label

## When they bring a finished reel

Do not rebuild it. Get the word times, take one still per scene, run the critic, and compare with `CHECKLIST.md`. Hand
over a table: second, what is wrong, the smallest fix. Put the three fixes with the largest effect first. In most
reels these are frame 0, stressed words on which nothing lands, and missing rest after a landing.
