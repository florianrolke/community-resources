# The Kinetic Impact kit

This folder draws a vertical video from code. One real object carries the story, and every stressed word lands on something you can see. The rules of the style are in [STYLE-GUIDE.md](../STYLE-GUIDE.md). This page is about running it.

The kit is small on purpose: one web page, one file of drawing tools, five Python scripts and one finished example.

**The example:** [three-flavors.mp4](example/three-flavors.mp4), 13.6 seconds, 408 pictures. A jar of jam falls, becomes a photo, becomes three products and ends in a shop.

![Every 12th picture of the example film](example/three-flavors-sheet.jpg)

## Run the example (7 commands)

You need three free programs on your computer first:

| Program | What it does here | Where |
|---|---|---|
| Python 3.9 or newer | runs the scripts | [python.org](https://www.python.org/downloads/) |
| Google Chrome | draws the pictures | [google.com/chrome](https://www.google.com/chrome/) |
| ffmpeg | turns pictures and sound into a video file | [ffmpeg.org](https://ffmpeg.org/download.html) |

Then open a terminal (the window where you type commands) and enter these lines one by one. On a Mac or on Linux, type `python3` where you see `python`.

```
git clone https://github.com/florianrolke/community-resources.git
cd community-resources/kinetic-impact-reels/kit
python -m pip install -r tools/requirements.txt
python tools/render.py example sheet
python tools/render.py example film
python tools/sound.py example
python tools/check.py example
```

The finished film is `example/out/v1/film.mp4`.

- Line 3 installs three Python packages: Playwright (lets a script use Chrome), NumPy (fast math, we use it for sound) and Pillow (writes the overview picture).
- Line 4 makes one overview picture, `example/out/v1/sheet.jpg`. Look at it before you make the film. It takes a few seconds.
- Line 5 draws the film. It took 19 seconds on our computer with a fast graphics card. With the graphics card switched off we measured 0.6 seconds per picture, so plan 4 to 5 minutes.
- No git? Press the green **Code** button on the GitHub page, choose **Download ZIP**, unpack it and start with line 2.

Want to watch the story and step through it picture by picture? Run `python tools/render.py example preview` and open the address it prints. The space bar plays, the arrow keys move one picture.

## What is in the folder

| File | What it does |
|---|---|
| `page/index.html` | The stage. An empty 1080 x 1920 picture, plus a play bar for you |
| `page/kinetic.js` | The toolbox: falling, hitting, blurring, cards, captions. Plain JavaScript with comments |
| `example/words.json` | Every spoken word with its start time, and which words hit |
| `example/story.js` | The story: what is where in which picture |
| `example/pictures/` | The jar, the fruit and the three rooms |
| `tools/render.py` | Makes an overview, single pictures or the whole film |
| `tools/sound.py` | Makes the hits, adds your voice and your music, sets the loudness |
| `tools/check.py` | Looks for problems before anybody else sees them |
| `tools/green.py` | Takes the green out of a clip of a person, or out of the display of a monitor |
| `tools/words.py` | Makes a first `words.json` for your own voice |

## How it works, in four ideas

**1. A video is a stack of pictures.** We use 30 a second. One picture is called a frame. Frame 12 is the picture at 0.4 seconds.

**2. One function draws any frame.** It is called `render(12)`. It never remembers what came before. So you can look at frame 300 without drawing the 299 before it, you can repair one second without touching the rest, and a slow computer makes the same film as a fast one.

**3. The words lead.** `words.json` says that "jar" starts at 0.40 seconds. The story asks `K.at('jar')` and gets frame 12. The jar starts to fall early enough to land on frame 12. Move the word, and the landing moves with it. So does the sound.

**4. A hit is several small things at once.** In the frame where something lands, the whole picture shakes by 3 to 10 pixels, moves 0.8 to 3.5 percent closer, and calms down within 6 to 10 frames. The object gets slightly flatter for a moment, a ring of light runs out, some dust flies up. While it falls it is blurred, because a real camera would blur it. The landing frame is sharp.

The blur is made honestly: for a fast frame the page draws 8 or 16 moments inside that one frame and takes the average. The landing frame is drawn once. The frames right after it are blurred a little by the shake.

## Make your own film

Make a new, empty folder called `my-film` inside the kit folder, and inside it a folder `pictures`. The example stays as it is. Do not copy its `words.json`: the kit would go on using the words of the example.

The fast way is to let Claude Code do the typing. Open the kit folder in Claude Code and say:

> Read README.md, ../STYLE-GUIDE.md and example/story.js. I want my own film in the folder my-film. My script is: "...". My object is: ... . First tell me, word by word, what lands on each stressed word. Wait for my OK. Then write words.json and story.js, make a sheet, look at it, and fix what does not land.

The five steps by hand:

### 1. Record your voice

Any recording works. Save it as `my-film/voice.wav` (`.mp3`, `.m4a` and `.flac` work too). `sound.py` finds it by itself.

### 2. Get the time of every word

[Whisper](https://github.com/openai/whisper) is a free program by OpenAI. It listens to a recording and writes down which word starts when. It runs on your own computer, so the recording stays with you. Its page explains how to install it. Then:

```
whisper my-film/voice.wav --model small --word_timestamps True --output_format json --output_dir my-film
python tools/words.py my-film --whisper my-film/voice.json
```

No recording yet? This guesses the times from the text, so you can start to draw:

```
python tools/words.py my-film --text "One jar. One photo. But you sell three flavors."
```

The page, the sound and the check all read `words.json` and no other file. `words.py` never overwrites, so if there is already a `words.json`, the new file is called `words-2.json`. To use it, rename the old file to `words-old.json` and the new one to `words.json`. You need this when the real voice replaces the guessed times.

Check a few times by ear. Whisper can be off by a tenth of a second, and a tenth of a second is 3 frames.

### 3. Choose the words that hit

`words.py` marks the last word of every caption as stressed. That is only a guess, and nothing shakes yet. Open `words.json` and decide yourself. A finished line looks like this:

```json
{ "word": "jar.", "start": 0.40, "stress": 3, "hit": "heavy" }
```

| Field | Meaning |
|---|---|
| `start` | when the word begins, in seconds |
| `new` | `true` starts the next caption. Keep a caption to 3 words, about 17 characters |
| `stress` | `3` = the word of the sentence, `2` = also stressed. `check.py` tests these words |
| `hit` | how hard the picture shakes: `tap`, `hit` or `heavy`. Add it only where something really lands. Use `heavy` at most twice in a film |
| `from` | `"side"` if the thing comes from the side. Leave it out if it falls from above |
| `sound` | another sound: `tick`, `knock`, `thud`, `click`, `swish` or `none` |

`seconds` at the top is the length of the film. `extra` at the bottom holds hits between the words, for example a second card.

Say the sentence out loud. The words you press on are the words that hit. If every word hits, no word does. The example is denser than a real reel, because it shows most of the tools in 13.6 seconds. In a real reel, leave about 2 seconds between two strong hits. The [style guide](../STYLE-GUIDE.md) has the numbers.

### 4. Bring your own pictures

You need a background and one object without a background.

- **Background:** a photo or a generated picture, upright, at least 1080 x 1920 pixels.
- **Object:** a PNG or WebP file with a see-through background, about 1000 pixels high. On an iPhone, hold your finger on the object in the photo until it lifts off, then share it. On any computer, the free program [rembg](https://github.com/danielgatis/rembg) removes the background.
- Take both in the same light. If the light in the room comes from the left, the object needs its bright side on the left too.

This is a complete `story.js` with one object that lands on the word "product":

```js
K.story({
  pictures: { table: 'pictures/my-table.jpg', product: 'pictures/my-product.png' },
  scenes: [[0, (g, t) => {
    const land = K.at('product'), age = t - land;       // the word it lands on, and the frames since then
    K.fill(g, 'table', 1 + t * .0005);                  // the background, with a slow push of the camera
    K.cutout(g, 'product', { x: 540, y: 1400, h: 900, up: K.drop(t, land, 700), squash: K.impact(age).squash, shadow: .5 });
    K.ring(g, 540, 1390, age, { size: 700 });
    K.dust(g, 540, 1390, age);
  }]]
});
```

`x` and `y` are the point where the object stands, measured in pixels from the upper left corner. `h` is its height.

**A person in front of green** (a guest scene, or you with a green cloth behind you) goes into the same place, as a folder of numbered frames without the green. This makes the frames from second 1.5 to second 4 of the clip:

```
python tools/green.py cut guest.mp4 my-film/clips/guest 1.5 4
```

Leave out the two numbers to take the whole clip. The green has to be flat and evenly lit. The tool measures its color in your clip and also takes the green light off hair and hands. Then name the clip in the story, on its own line under `pictures`, and draw it like a picture:

```js
clips: { guest: { path: 'clips/guest/####.png', count: 75, from: 30 } },    // 75 frames, starts at frame 30 of the film
// inside a scene:
K.cutout(g, 'guest', { x: 540, y: 1920, h: 800 });           // stands at the lower edge, in the middle
```

`green.py` prints the `clips` line for you. Change `from` to the frame on which the guest comes in. Look at one `still` at full size: hair, fingers, fast hands.

Is the background already see-through, for example in a `.mov` from an editing program? Then create the folder `my-film/clips/guest` and use this command:

```
ffmpeg -i guest.mov -vf fps=30 -start_number 0 my-film/clips/guest/%04d.png
```

**Your own screen on a monitor.** Take a picture in which the monitor has an empty, pure green display ([prompt 4](../PROMPTS.md) makes one). This turns the display into a hole:

```
python tools/green.py screen office.png my-film/pictures/office.png
```

It prints the four corners of the hole. Copy them into the story, and your own screen is drawn behind the picture. A hand in front of the display stays in front:

```js
pictures: { office: 'pictures/office.png' },
// inside a scene. The numbers are the corners that green.py printed
K.monitor(g, 'office', [[110, 342], [1037, 302], [1078, 1258], [152, 1298]], (g, w, h) => {
  g.fillStyle = '#fff8ea'; g.fillRect(0, 0, w, h);
  K.text(g, 'New booking', 80, 180, { size: 110 });
  K.check(g, w - 160, 150, 70, K.part(t, K.at('booking'), K.at('booking') + 5));
});
```

The monitor should face the camera more or less. If you see it strongly from the side, use an editing program instead. The function is called "corner pin".

### 5. Draw, listen, check

```
python tools/render.py my-film sheet
python tools/render.py my-film still 12,88
python tools/render.py my-film film
python tools/sound.py my-film
python tools/check.py my-film
```

`still` writes single frames in full size. Look at them large. Many mistakes are invisible on the overview. `sheet 30-60:2` shows only frames 30 to 60, every second one. That is the best way to look at one movement.

**The sound.** `sound.py` puts a short sound on every hit. Our three reels do without: the hits are silent, and music runs under the voice. This is the command for that:

```
python tools/sound.py my-film --music my-music.mp3 --hits 0
```

- The music lies 18 dB below the voice (dB is the unit for loudness), and 21 dB while somebody speaks. `--music-from 12` starts the track at second 12. The kit brings no music. Use a track you have a license for.
- `--hits 0` makes the hits silent, `--hits 0.6` makes them softer.
- A whoosh is a line in `extra` in `words.json`: `{ "start": 3.33, "sound": "swish" }`. It is loudest a quarter of a second after its start. Two in a film are enough. `--hits 0` keeps them.
- The finished film has -14 LUFS, a standard measure for how loud a video feels.

Each new film goes into a new folder (`v1`, `v2`, `v3`), so you can always compare with the last one.

## The toolbox

All tools start with `K.` and are explained in `page/kinetic.js`. The ones you will use most:

| Tool | What it gives you |
|---|---|
| `K.at('jar')` | the frame on which a word starts. `K.at('jar', 2)` is the second "jar" |
| `K.part(t, 10, 20)` | a number from 0 to 1 while the film runs from frame 10 to frame 20 |
| `K.fall`, `K.out`, `K.inOut`, `K.over` | how a movement runs: speeds up into the hit, slows down softly, travels, goes a little too far and settles |
| `K.drop(t, land, height)` | the height of a falling thing. It reaches the ground exactly on frame `land` |
| `K.impact(age, 'hit')` | shake, zoom, squash and ring for the frames after a hit |
| `K.cutout`, `K.ground`, `K.ring`, `K.dust`, `K.glint` | your object, its shadow, the ring of light, the dust, a band of light that runs over it |
| `K.wave(g, x, y, age, draw)` | X becomes Y: a new world spreads in a circle from the point of the hit |
| `K.flash` | a camera flash |
| `K.card`, `K.chip`, `K.button`, `K.check`, `K.lock`, `K.phone`, `K.touch` | simple pieces of a screen: card, label, button, check mark, lock, phone, finger tap |
| `K.marker` with `K.spoken(t, 'jar')` | the yellow marker that runs while the word is spoken |
| `K.corners` | four yellow corners that snap around a thing |
| `K.monitor` | your own screen on the display of a monitor in a photo |
| `K.split(g, age, top, bottom)` | two pictures, one above the other, with the bright line between them |

Captions, camera shake and motion blur happen by themselves. They come from `words.json`. If something moves fast without a hit, add its frames to the story: `fast: [[40, 49]]`. The example does this for the photo.

## When something looks wrong

| You see | Do this |
|---|---|
| `words.json has no word "jar" number 2` | the story asks for a word that is not in your text. Change the `K.at(...)` lines |
| `picture not found` | check the file name and the folder. Capital letters count |
| "Google Chrome was not found" | install Chrome. The small browser that Playwright can download is not needed |
| `externally-managed-environment` on a Mac or Linux | run `python3 -m venv .venv` and then `source .venv/bin/activate`, and repeat line 3 |
| The computer runs out of memory | add `--pages 1` to the film command |
| `check.py` says "only the camera shakes" | the word has a `hit`, but nothing lands. Let something land, or take the `hit` out |
| `check.py` says "nothing happens on" | give the word an event, or lower its `stress` |
| `check.py` says "does not come to rest" | something is still on its way on that word. Let it arrive on the word |
| The film has the words of the example, or old words | the new words are in `words-2.json`. See step 2 |
| The hits are too loud under your voice | `python tools/sound.py my-film --hits 0.6` |

## Good to know

- `check.py` measures. It finds a black frame, a frozen second, strong leftover green, a wrong loudness or a stressed word on which nothing lands. For the landings it draws the frames around each word again with the shake switched off, so a shake alone does not pass. That takes about as long as drawing the film.
- If you check a film from another program (`python tools/check.py my-film other.mp4`), the shake cannot be switched off. Then it only says whether the picture moves.
- It misses pale or very thin green edges, and it cannot tell you whether the picture is good or true. Look at the film yourself, on a phone, with and without sound.
- The example has no voice. The captions show where the words would be. A quiet chord made by `sound.py` fills the space. With a voice file the chord stays off, unless you add `--chord on`.
- The example film was drawn on Windows with the system font Segoe UI. A Mac uses Helvetica Neue, so letters look a little different there. Our own reels use the free font [Inter](https://rsms.me/inter/). If you put the file `InterVariable.woff2` from its download into a new folder `page/fonts`, the kit uses it.
- Drawn twice, a frame looks the same. On a graphics card a few pixels at the edge of the color wave can differ by up to 5 of 255 brightness steps. You cannot see that.
- The jar, the fruit, the rooms and all sounds were computed for this kit. There is no stock picture, no bought sound and no real brand in it. The shop and its $9 price are invented, which is why the screen says "Example".
- We tested the kit on Windows 11. The scripts use nothing that only exists on Windows, but we have not run them on a Mac or on Linux yet.
