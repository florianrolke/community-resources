# Positive photoreal images

Warm, colorful, photorealistic pictures of people for ads, seminars, blogs and thumbnails. People talk to each other,
the light is warm, the clothes match the place, and every hand gets checked.

![Two guests talk as they walk a garden path, another pair on a bench behind](examples/garden-path-pair.jpg)

This is a skill for Claude Code. It is also a set of plain text files, so you can use it with any chat app that makes
pictures.

## What you get

- Three complete prompts you can paste today
- A prompt builder with slots for your place, your people and your colors
- An outfit table: which clothing colors work in front of which background
- A checklist for hands, faces and legs, and a repair for each typical fault
- Rules for alt text, with examples
- One small optional script that makes a picture with your own API key

| | |
|---|---|
| ![Three guests talk and smile on a terrace sofa at dusk](examples/evening-terrace-three.jpg) | ![Three guests walk beside a pool](examples/poolside-walk-three.jpg) |
| ![Two women talk on a sofa while a man reads](examples/lounge-afternoon.jpg) | ![Four guests around a fire in a courtyard](examples/courtyard-dusk-four.jpg) |

All five pictures are AI-generated. The people do not exist. The buildings follow reference photos of real places, so the
pictures are not photos of a hotel, and no hotel is connected with them.

## Your first picture in about ten minutes

**Without a key, in a chat app**

1. Open `prompts/01-garden-path-pair.txt` and copy all of it.
2. Paste it into a chat app that can make pictures. Ask for a wide 16:9 picture.
3. Open the result at full size and go through `checklist.md`.
4. Replace the "Setting" and "Scene" lines with your own place and people. Paste again.

**With Claude Code**

1. Download this repository from GitHub (green "Code" button, "Download ZIP") and unzip it.
2. Copy the folder `positive-photoreal-images` into the folder `.claude/skills/` in your user folder.
3. Start Claude Code and write what you need, for example:

```text
Use the positive-photoreal-images skill. I need a wide header picture for my accounting firm's website:
three people around a light oak table, morning light. Show me the prompt first.
```

**With your own API key**

You need Python 3.9 or newer. There is nothing to install. Set the key as an environment variable and do not paste it
into a chat. On Windows, type `setx OPENAI_API_KEY "your key"` and open a new terminal. On a Mac, use
`export OPENAI_API_KEY="your key"`, and write `python3` instead of `python`.

```text
python scripts/make_picture.py prompts/01-garden-path-pair.txt           shows the plan, sends nothing
python scripts/make_picture.py prompts/01-garden-path-pair.txt --send    makes one picture, costs money
```

Add `--provider gemini` for Google (`GEMINI_API_KEY`), `--shape tall` for a phone picture, and `--refs photo.jpg` for a
photo of your place. The result lands in the folder `pictures`.

## What it costs

The skill is free. The pictures cost what your provider charges. List prices on December 23, 2026:

| Way | Price per picture |
|---|---|
| Chat app | part of your plan, within its limits |
| OpenAI `gpt-image-2.6-sunburst`, high quality, 1536 x 1024 | about 4 cents, plus a little for the prompt and reference photos |
| Google `gemini-nano-banana-3`, 2K | about 5 cents |

The script's normal OpenAI size is larger (2048 x 1152), so it costs more than the line above. Prices change: see
[OpenAI](https://developers.openai.com/api/docs/guides/image-generation) and
[Google](https://aistudio.google.com/docs/pricing). Plan for retakes. Of the pictures shown here, some worked on the
first try and the terrace took three.

## Limits

- **You still have to look.** Image models make mistakes with hands, legs and faces. The prompt lowers the number of
  faults. It does not remove them.
- **Your picture will differ from ours.** Our examples were made with `gpt-image-2.6` and private reference photos of
  the places. The prompts here are edited versions without those references and names. We have
  not run the edited versions ourselves.
- **The script is new.** Its request formats follow the OpenAI and Google documentation of December 23, 2026. We tested
  it without sending paid requests. If a provider changes its format, use the chat app way or ask Claude Code to update it.
- **No promise about results.** We have not measured whether these pictures bring more clicks or sales.

## Honest use

Use these pictures to show a mood or an idea. Do not present generated people as your customers, your team or guests of
a real event. Do not put a testimonial next to a generated face. Only upload photos of people and places when you are
allowed to. Some ad platforms and countries ask for a label on AI pictures, so check the rules where you publish.

## License

MIT, see [LICENSE](LICENSE). Pop-up pictures with a cut-out background are covered by the neighbor folder
[popup-art](../popup-art/), food by [food-photo-skill](../food-photo-skill/).
