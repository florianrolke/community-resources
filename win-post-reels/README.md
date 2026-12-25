# Win post reels

Somebody in your community posts a win. These three skills help you turn that post into a true, moving reel, and into a
cover image with the people behind the wins. A skill is a set of written instructions that Claude Code follows. You can
also read them and work by hand.

This is the next step after [kinetic-impact-reels](../kinetic-impact-reels/). That folder explains the editing style and
holds the drawing kit. This one is about the story: whose win it is, what is true, and what stays private.

![Seven frames of the example: a desk lamp goes out, 5:00 PM, the post with a covered name above an architect, the same desk at night with 10:00 PM, three meetings to type up, notes with three check marks, and a dinner table](images/the-desk-lamp.jpg)

*The example reel, "The desk lamp". The architect, her post and all pictures are invented.*
[Watch it](skills/win-post-reel/kit/example/desk-lamp.mp4) *(25 seconds, without a voice: the captions show what would be
said).*

## The idea in five sentences

1. The author's own sentence opens the reel, word for word.
2. One real object carries the story and changes its state: the lamp is on at ten, and off at five.
3. Nobody can see who it was, and nothing goes out without the author's yes.
4. A face is in the picture by second 3, so you feel that this happened to somebody.
5. The ending invites. It never promises money, a client or the same result.

## What you get

| Skill | What it does for you |
|---|---|
| [win-post-story](skills/win-post-story/SKILL.md) | From the post to the script: ask for permission, collect the facts, choose the object, write the text. With a checker that stops on a wrong quote, a number without a source, a private name or a promise |
| [win-post-reel](skills/win-post-reel/SKILL.md) | From the script to the film: the post as a card with a covered name, a yellow marker that follows the voice, pictures, guest, checks. With the finished example and [prompts](skills/win-post-reel/PROMPTS.md) |
| [wins-cover](skills/wins-cover/SKILL.md) | The square cover image with everybody in circles. One script, no cost |

[CHECKLIST.md](CHECKLIST.md) is the whole way on one page.

| The post, name covered | The cover |
|---|---|
| ![A post card with a gray circle instead of a picture, a gray bar instead of a name, and two passages marked in yellow](images/post-card.jpg) | ![A bright square image with the title Your Wins, twelve portraits in colored rings with first names, and the headline Now They're Reels](images/cover-example.jpg) |

*All people on both pictures are invented.*

## Start with Claude Code

1. Open [github.com/florianrolke/community-resources](https://github.com/florianrolke/community-resources), press the
   green **Code** button, choose **Download ZIP** and unpack it.
2. Make a new folder for your reels and put two folders from the ZIP into it: `kinetic-impact-reels` and `win-post-reels`.
3. Open Claude Code in your new folder and write:

```text
Copy the folder kinetic-impact-reels to .claude/skills/kinetic-impact-reels.
Then copy the three folders inside win-post-reels/skills to .claude/skills, so that I can use all four as skills.
```

4. Start a new chat in the same folder and write:

```text
Here is a win from my community. Use the skill win-post-story. First write the message in which I ask for permission.
<paste the whole post>
```

When the script stands and the author said yes:

```text
Use the skill win-post-reel. Show me the storyboard first and wait for my OK.
```

And for the cover:

```text
Use the skill wins-cover. The pictures are in the folder pictures.
```

## Run the example yourself

You need Python, Google Chrome and ffmpeg. The page [kinetic-impact-reels/kit](../kinetic-impact-reels/kit/README.md)
explains where to get them. Open a terminal in the folder `community-resources` and enter these lines one by one. On a
Mac or on Linux, type `python3` for `python`.

```bash
python -m pip install -r kinetic-impact-reels/kit/tools/requirements.txt
python win-post-reels/skills/win-post-story/tools/check_story.py win-post-reels/skills/win-post-story/example
python kinetic-impact-reels/kit/tools/render.py win-post-reels/skills/win-post-reel/kit/example sheet
python kinetic-impact-reels/kit/tools/render.py win-post-reels/skills/win-post-reel/kit/example film
python kinetic-impact-reels/kit/tools/sound.py win-post-reels/skills/win-post-reel/kit/example
python win-post-reels/skills/wins-cover/cover.py win-post-reels/skills/wins-cover/example/members.json cover-v1.png
```

- Line 2 checks the example story. Change a word inside a quotation mark in its `script.md` and run it again: it stops you.
- Line 5 finishes `out/v1/film.mp4` in the example folder.
- Line 6 draws the cover.

## What it costs

| Part | Cost |
|---|---|
| The three skills, the checker, the film, the cover | $0 on your own computer |
| Claude Code | your own plan |
| Pictures | $0 with your own photos. The example has 7 generated pictures, made with an image model |
| Voice | $0 with your own voice |
| A guest clip | optional. We paid $0.31 to $0.54 per clip of 5 to 8 seconds (December 2026) |

## Honest limits

- **The checker does not understand the story.** It compares words and numbers. A script can pass every check and still
  be unfair. Read it once with the author's eyes.
- **A covered name is not always enough.** A rare job, a town and an exact date together can point to one person. Leave
  one of them out.
- **It takes time.** Plan an evening for your first reel. Most of it is looking at pictures.
- **We have no audience numbers yet.** This is how we work, not proof that it brings views.

## Fair use of somebody's win

- Ask first, in writing, and say where the reel will be shown. A yes for the community is not a yes for Instagram.
- The author sees the finished film before anybody else does.
- If they change their mind, take it down. No discussion.
- Platforms limit claims about income. The amount is rarely the best part of a story anyway.
- If voice, people or pictures were made with AI, switch on the AI label when you post. The rules of
  [Instagram](https://help.instagram.com/761121959519495) and
  [TikTok](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content) explain when it is needed.

These are our own habits, not legal advice.

## License

MIT, see [LICENSE](LICENSE). Use it, change it, share it, also for paid work. The people in the pictures were generated
for this guide and do not exist.
