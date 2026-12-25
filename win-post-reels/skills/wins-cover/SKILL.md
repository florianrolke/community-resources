---
name: wins-cover
description: Make a square cover image (1536 x 1536) that shows the people behind the wins in circles, with their first names, a colored ring and a small play sign, plus a headline. Free, drawn on your own computer with one Python script. Use for "make a cover for my wins post", "put the members in circles", "image with everybody's profile picture", or "thumbnail for the community post".
---

# The cover with the people

`cover.py` draws the whole image: background, title, circles, names and headline. It needs Python and Pillow, costs
nothing and sends nothing anywhere. The faces in `example/` are invented.

## Before you start

- **Use it where these people already show their pictures,** for example in a post inside the community they belong to.
  For anything public, ask each of them first.
- Check that everybody is still a member and that every number on the image is true.
- Never change a picture. It is only cropped to a circle. No smoothing, no new background, no AI version of a face.

## Steps

1. Save the pictures in a folder `pictures`, one file per person. Ask the person who runs the community for them, or save
   them by hand from the profiles.
2. Copy `example/members.json` and change it:

| Field | What it does |
|---|---|
| `title` | two short words: the first in italic, the second in bold |
| `bar` | the dark bar: white part, orange part |
| `headline` | at most 20 characters look best. The last word gets the orange line |
| `line` | one sentence below it |
| `steps` | up to three short pieces for the bottom row, or `[]` |
| `play` | `false` leaves out the small play signs |
| `members` | 1 to 28 people with `name` and `picture`, in the order in which they appear |
| `font`, `font_italic` | optional: your own font files |

3. Draw it:

```bash
python cover.py my-post/members.json my-post/cover-v1.png
```

4. **Look at every face at full size.** Is a forehead cut off, is somebody too small? Then add three numbers to that
   person: `"x": 0.48, "y": 0.20, "side": 0.56`. `x` and `y` are the middle of the face as a part of the width and height,
   `side` is how much of the picture is shown. Draw it again as `cover-v2.png`.
5. Look at it once at 360 pixels, the size of a phone. Can you still read the headline?

Two people with the same first name get a letter: "Adam H." and "Adam W."

Pillow is missing? Ask before you install it: `python -m pip install pillow`.
