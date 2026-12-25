# Kinetic Impact reels

This folder explains how we make vertical reels with a story of 30 to 35 seconds, in which every stressed word lands
on something you can see. It holds the style rules with numbers, the name of every technique, the prompts (texts you
give to an AI model), a checklist to print, a skill (written instructions that Claude Code follows) and a small kit
that runs on your computer. Copy it, change it and make it yours.

![Five frames from the boat charter reel: a yacht from above, its wake uncovering a website, a finger on a gold button, a quote card flying out of the phone, and the owner smiling at his phone under a sent quote](images/every-word-lands.jpg)

*Frames from the boat charter reel. The numbers under the pictures are seconds.*

Three reels made on December 23, 2026 are the examples in this guide. Each one shows a tool that Kevin Farrugia built
live in the community AI Automations by Jack, led by Jack Roberts. The screens in the reels are drawn by us to explain
the idea. All customer names, prices and ads on them are invented. Never put a real customer into a public reel.

After the story, our finished reels have about 7 more seconds that show the community. The numbers in this guide leave
that part out, and you do not need it.

| Reel | The object that carries it | The first sentence |
|---|---|---|
| Boat charter | a yacht and one quote card | "If you charter boats, here's how to send a quote the second somebody asks." |
| Perfume | one amber bottle | "One of your perfume ads works. Here's how to turn it into dozens." |
| Real estate | one buyer card with a gold key | "If you run a real estate team, here's how to stop two agents from calling the same buyer." |

## What is this style called?

"Kinetic Impact" is our own name. *Kinetic* means moving, *impact* means something hits. The look is a mix of
techniques that already have names, and with these names you can search for tutorials or brief an editor.

| What you see | What people call it | Where the name is used |
|---|---|---|
| Words, prices and buttons move with the voice | kinetic typography | film titles, motion design |
| A card slams down and the picture jumps for a quarter of a second | screen shake, impact, "juice" | video games |
| It lands with weight and swings a little | overshoot and settle, follow through | animation |
| One thing turns into the next | match cut, object transition | film editing |
| One object runs through the whole story | hero prop | film sets |
| The word is shown exactly as spoken | visual metaphor made literal | advertising, comics |
| Tool above, laughing people below | split screen with a reaction shot | film, TV, short video |
| Every cut lies on the music | cutting on the beat | music videos |

[TECHNIQUES.md](TECHNIQUES.md) explains 18 of them in plain words, with the typical mistake for each.

## What you get

| File | What it is for |
|---|---|
| [STYLE-GUIDE.md](STYLE-GUIDE.md) | The rules with numbers: length, pace, layouts, captions, shakes in pixels, sound, ending. |
| [TECHNIQUES.md](TECHNIQUES.md) | The names, where they come from, when to use them, how we make them. |
| [HOW-WE-GOT-HERE.md](HOW-WE-GOT-HERE.md) | Eight steps of trying, with what failed. |
| [CHECKLIST.md](CHECKLIST.md) | One page to print: before, during, after, and five tests for every picture. |
| [PROMPTS.md](PROMPTS.md) | Fill-in prompts for the script, for the pictures and clips you need, and for a strict check of your reel. |
| [SKILL.md](SKILL.md) | The instructions Claude Code follows to make such a reel with you. |
| [kit/](kit/README.md) | The page that draws the film, the tools around it and an example. |

**Next step:** [win-post-reels](../win-post-reels/) uses this kit to turn somebody's win into a reel: permission, facts,
script, film, and a cover image with the people behind the wins.

## Get the files

1. Open [github.com/florianrolke/community-resources](https://github.com/florianrolke/community-resources).
2. Press the green **Code** button and choose **Download ZIP**. A ZIP is one file with many files packed inside.
3. Unpack it: on Windows, right-click it and choose **Extract All**. On a Mac, double-click it.
4. Open the unpacked folder. Inside it is the folder `kinetic-impact-reels`. That is this guide with everything in it.

## Three ways to use it

**1. By hand, in the editor you already have.** Print [CHECKLIST.md](CHECKLIST.md). Write your script, underline the
stressed words, and give each one a thing that lands. The shake table in [STYLE-GUIDE.md](STYLE-GUIDE.md#6-the-hit)
gives you the keyframes, the points in your editor where you set a position by hand. This way works in
CapCut, Premiere, After Effects and DaVinci Resolve.

**2. With Claude Code.** Claude Code is Anthropic's assistant that works with the files on your computer. It looks for
skills in a folder called `.claude/skills`. Make a new folder for your reels, put the folder `kinetic-impact-reels`
into it, open Claude Code there and write:

```text
Copy the folder kinetic-impact-reels to .claude/skills/kinetic-impact-reels, so that I can use it as a skill.
```

Then start a new chat in the same folder and write:

```text
Make a kinetic impact reel about <your tool or offer> for <your customer>. Start with three first sentences and wait for my choice.
```

**3. Run the kit.** Open [kit/README.md](kit/README.md) and start with the example. Change one word and one picture,
look at the result, then build your own.

## What it needs and what it costs

| Part | What you need | Cost |
|---|---|---|
| Drawing the film | Python, Playwright (it lets a program control Chrome), Chrome, ffmpeg (a free video tool) | $0 |
| Voice | your own recording, or a text-to-speech service | $0 with your own voice |
| Pictures | your own photos, or an image model | $0 with your own photos, otherwise a few cents each |
| Clips with people | a paid video model that turns a picture into a short clip | we paid $0.31 to $0.54 per clip of 5 to 8 seconds |
| Music | a track you have the license for | depends on the track |

With people in it, one of our reels cost about $2 to $3 in clips, repeats included (December 2026). Without people it
can cost nothing.

## Honest limits

- **It takes time.** Our three reels took between one and a little over three hours each, from the finished voice to
  the version shown here, and our tools already existed. That is mostly computer work and checking. Plan more for your
  first one.
- **Clips with people need a paid video model.** The kit has none inside. Hands, faces and lettering come out wrong
  now and then, so somebody has to look at every clip at full size.
- **AI people must be labeled.** The captain, the perfume owner, the realtor and the people in the offices are
  generated. In the guest scenes, Florian is generated too, from a real photo of him. The voice is an AI copy of his
  own voice. Check the current rules before you post: [Instagram](https://help.instagram.com/761121959519495),
  [TikTok](https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content) and YouTube ask you to
  disclose realistic AI content.
- **Only use a face or a voice with permission.** Your own is fine. Anybody else has to say yes first.
- **Check the license of your video model** for commercial use in your country before you run ads with it.
- **We have no audience numbers yet.** "Works" in this guide means that Florian approved it after many rounds. It does
  not promise views or customers.

## License

MIT, see [LICENSE](LICENSE). You may use, change and share the guide and the code, also for paid work.

The pictures in `images/` show Florian Rolke and generated people. They are here to explain the style. Please do not
use them, or the name and face of Florian Rolke, in your own ads.

The reels use the fonts [Inter](https://fonts.google.com/specimen/Inter) and
[Fraunces](https://fonts.google.com/specimen/Fraunces). Both are free under the SIL Open Font License. The music in
our reels is not included.
