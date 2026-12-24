# Food photo skill

Food pictures that look appetizing and still show the right dish. For restaurants, hotels, food blogs, menus
and travel guides.

![Trout fillet with chard, lentils and a lemon wedge on a terrace table, mountains behind](examples/trout-chard-lentils.jpg)

This is a skill for Claude Code. It is also a set of plain text files, so you can use it with any chat app that makes
pictures.

## What you get

- Three complete prompts you can paste today: trout, roast duck, and a vegetable plate
- A prompt builder for dish, light, surface, steam, garnish, angle and place
- A checklist: is it the right dish, did the model invent an ingredient, is the cutlery whole
- A repair for each typical fault, and rules for alt text
- One small optional script that makes a picture with your own API key

| | |
|---|---|
| ![Sliced roast duck with plum wedges, dark red grain and greens](examples/duck-plum-grain.jpg) | ![Steamed romanesco with sesame and a lemon wedge](examples/romanesco-lemon-sesame.jpg) |
| ![Alpaca slices with red tamarillo sauce at dusk](examples/alpaca-tamarillo-evening.jpg) | ![Sliced duck with roasted parsnips by a window](examples/duck-parsnip-window.jpg) |

These pictures are AI-generated. They come from a food guide about Peru. The green panel is part of that guide, and the
prompts here make pictures without it.

## Your first picture in about ten minutes

**Without a key, in a chat app**

1. Open `prompts/01-trout-chard-lentils.txt` and copy all of it.
2. Paste it into a chat app that can make pictures. Ask for a wide 16:9 picture.
3. Open the result at full size and go through `checklist.md`.
4. Write down what is in your own dish. Replace the lines "Dish", "Sauce and garnish" and "Background". Paste again.

**With Claude Code**

1. Download this repository from GitHub (green "Code" button, "Download ZIP") and unzip it.
2. Copy the folder `food-photo-skill` into the folder `.claude/skills/` in your user folder.
3. Start Claude Code and write what you need, for example:

```text
Use the food-photo-skill. I run a small fish restaurant by a lake. The dish is grilled perch with new potatoes,
green beans and dill butter. Write the ingredient list and the prompt first.
```

**With your own API key**

You need Python 3.9 or newer. There is nothing to install. Set the key as an environment variable and do not paste it
into a chat. On Windows, type `setx OPENAI_API_KEY "your key"` and open a new terminal. On a Mac, use
`export OPENAI_API_KEY="your key"`, and write `python3` instead of `python`.

```text
python scripts/make_picture.py prompts/01-trout-chard-lentils.txt           shows the plan, sends nothing
python scripts/make_picture.py prompts/01-trout-chard-lentils.txt --send    makes one picture, costs money
```

Add `--provider gemini` for Google (`GEMINI_API_KEY`), `--shape feed` for a 4:5 post, and `--refs plate.jpg` for a photo
of your real plate or room. The result lands in the folder `pictures`.

## What it costs

The skill is free. The pictures cost what your provider charges. List prices on December 23, 2026:

| Way | Price per picture |
|---|---|
| Chat app | part of your plan, within its limits |
| OpenAI `gpt-image-2.6-sunburst`, high quality, 1536 x 1024 | about 4 cents, plus a little for the prompt and reference photos |
| Google `gemini-nano-banana-3`, 2K | about 5 cents |

The script's normal OpenAI size is larger (2048 x 1152), so it costs more than the line above. Prices change: see
[OpenAI](https://developers.openai.com/api/docs/guides/image-generation) and
[Google](https://aistudio.google.com/docs/pricing). Plan for a second or third try.

## Limits

- **You know the dish, the model does not.** It can add leaves, seeds or a sauce that are not in the recipe. The
  checklist finds them. The prompt alone does not prevent them.
- **Cutlery is a weak spot.** `checklist.md` shows a fork from one of our own pictures that turned into a knife.
- **Unusual ingredients need a real photo** as a reference, or the model guesses.
- **Your picture will differ from ours.** The examples were made with longer prompts and private reference pictures. The
  three prompts here are rebuilt from them. We have not run the rebuilt versions ourselves.
- **The script is new.** Its request formats follow the OpenAI and Google documentation of December 23, 2026. We tested
  it without sending paid requests. If a provider changes its format, use the chat app way or ask Claude Code to update it.

## Honest use

If you sell the dish, the picture must look like what the guest gets. When it does not, take a real photo. Do not present
a generated plate as a photo from a real restaurant. Do not write health promises on a picture. Some platforms and
countries ask for a label on AI pictures, so check the rules where you publish.

## License

MIT, see [LICENSE](LICENSE). Pictures of people are covered by the neighbor folder
[positive-photoreal-images](../positive-photoreal-images/).
