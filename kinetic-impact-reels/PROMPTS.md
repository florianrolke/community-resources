# Prompts to fill in

Replace everything in `<angle brackets>`. A prompt is the text you give to an AI model. These work in Claude for the
text parts, and in most picture and video models for the rest.

Three words you will meet: a **storyboard** is the plan of the film, here a table with one row per stressed word. A **key
picture** is one of the few pictures the whole film is built from. A **negative prompt** is a list of things the model
should leave out.

1. [Script](#1-script)
2. [Storyboard](#2-storyboard)
3. [Key picture: the object](#3-key-picture-the-object)
4. [Key picture: a person using the tool](#4-key-picture-a-person-using-the-tool)
5. [Guest clip, first scene](#5-guest-clip-first-scene)
6. [Guest clip, ending](#6-guest-clip-ending)
7. [Critic with the five tests](#7-critic-with-the-five-tests)

---

## 1. Script

```text
Write a voice-over for a vertical reel of 30 to 35 seconds.

Topic: <the tool or offer, and what it does, in two sentences>
Viewer: <trade, for example owner of a boat charter company>
What they get: <the result they can see>
What they lose without it: <one true loss, no exaggeration>
Who built it: <name and where, one sentence>
Keyword for the comment: <one short English word>
What I really send when somebody comments: <link, replay, file>
Facts you may use: <list, with numbers and sources>

Rules:

- 105 to 125 words, 9 to 14 sentences, 8 to 12 words per sentence on average.
- The trade is named by word 10. The gain is clear by word 18.
- Every sentence contains a thing or an action that a camera could film.
- Lists have two or three concrete words. Each word will become its own picture.
- One sentence starts with "Because" and says the loss.
- One sentence says who built it.
- The last sentence is: "Comment <KEYWORD>, and I'll send you the link."
- Everyday words. No hype, no closing question, no promise about income.
- Write numbers as people say them.
- Use only the facts above. If a fact is missing, ask me.

First give me three different first sentences and wait for my choice. Then write the script.
After the script, list every sentence with the noun and the verb a camera would film.
```

## 2. Storyboard

```text
Here is the script with the start time of every word: <paste>.
The film has 30 frames a second.

1. Choose ONE object from the viewer's working day that can carry the whole story. Give me three candidates with
   one line each: "<object> becomes <result> at second <n>", with n at 6 or lower. Wait for my choice.
2. Then write a table with one row per stressed word:
   frame | word | what lands | how it moves | what announces it | who or what is below | strength (none, tap, hit, heavy)
3. The thing in the row shows this very word. A picture of the general topic does not count.
4. At most two heavy hits, about 60 frames between strong ones (40 in the guest scene), 7 to 14 hits in total.
5. The "Because" sentence is cold gray blue from its first frame to its last.
6. The guest comes in between second 3 and 4, and again on "Comment".
7. Mark the two weakest rows and suggest something better for each.
```

## 3. Key picture: the object

One clean picture of the object is enough for the whole film.

```text
Photorealistic high-end studio photograph of exactly one <object>, seen exactly from the front at the height of its
middle, perfectly upright, sharp from edge to edge, on a completely uniform pure white background with no shadow, no
reflection and no surface under it.
The object: <material, color, proportions, surface, light inside it, small details>.
<If it has a label or a screen:> The <label, screen> is completely empty: no letters, no signs, no emblem.
Warm light from the upper left, a soft strip of light on the left edge. The edges are clearly separated from the white
background. No text anywhere, no logo, no watermark.
```

Put names, prices and text on top later, in the page or in your editor. Picture models misspell words.

## 4. Key picture: a person using the tool

```text
Photorealistic candid photograph in <bright real place of this trade>, full frame camera at eye level, 35 mm lens, locked
tripod. <Light, for example warm morning sun through a tall window on the left>.
<Person: age, hair, clothes, where they sit or stand, what each hand does, which way the body points, what the eyes look at>.
<Second person, the same way, if you need one>.
On the <left, right> stands a large monitor, about <40 to 50> percent of the picture width. Its display is one completely
uniform flat bright green surface, pure #00FF00, no reflections, nothing on it, and nobody covers more than a small
corner of it. No green light on hands or faces.
They look like people who run a company. Natural necks, natural posture, correct hands with five fingers. Real skin, not a
stock photo. No text, no letters, no logos, no watermarks.
```

The green display is replaced with your own screen afterwards, with `tools/green.py screen` and `K.monitor` from the
[kit](kit/README.md#4-bring-your-own-pictures). That is how the monitor can show the same thing as the
upper half.

**The loss** uses the same prompt with this light: `Flat, cool gray morning light, slightly blue.` Keep the same
people and the same room, so that viewers feel the change.

## 5. Guest clip, first scene

**Start picture:** a real photo of you, cut out, on flat green, 4:3. You sit small in the lower left, your head begins
a little below the middle of the height. The rest of the picture is free, so that somebody can run, leap and land in
it.

**Length:** 6 to 8 seconds. Order one clip, look at it, then decide.

```text
There are exactly two people in the whole video, nobody else ever appears: <you: hair, beard, clothes as in the start
picture>, who is already in the first picture, and one guest.
One continuous shot of two good friends who celebrate a success.
Seconds 0 to 1: <guest: a successful <trade> of about <age>, hair, clothes, one real thing of the trade> comes in fast
from the right. Both turn face to face, look each other in the eyes and laugh with joy.
Seconds 1 to 2.5: <you> springs up from the chair. Both swing their arms all the way back and clap one strong high five.
Seconds 2.5 to 5: <ONE big move, see the list below>.
Seconds 5 to 8: <you> turns to the camera and pulls one fist down, yes. The guest stands behind with a wide stance, both
keep a broad, proud smile.
Every movement ends with a sudden stop. Nobody ever looks up: they look at each other or straight into the camera.
The background is one flat, evenly lit, bright green studio wall and floor for the whole shot, with no shadows and no
furniture. <You> keeps exactly the face, hair and clothes of the first picture. Real people, natural skin, correct hands
with five fingers. The camera is locked and never moves, everybody stays completely inside the picture. No text.
```

One exception from us: in the perfume reel, both people lean back into the scent and look up. That fits perfume. For
every other trade, keep the line "Nobody ever looks up".

**One big move, choose one:**

| Move | Words for the prompt |
|---|---|
| Leap | the guest turns around, runs three steps back, seen from head to feet and from behind, leaps high, spins half around in the air and lands hard facing the camera with a wide stance, both arms thrown down and back |
| Hug | they fall into a warm hug and sway from left to right twice, laughing |
| Chest bump | both take one step back, push off with full strength and bump their chests in the air, fists clenched |
| The thing of the trade | the guest hands over <the keys, the helmet, the case>, <you> takes it, and both laugh |

**What must not happen (negative prompt):**

```text
third person, twins, duplicate person, crowd, weak movement, tiny hops, dancing, slapstick, costume, mouth torn wide open,
screaming, shocked face, heads touching, hand on the head, looking up, slow motion, blur, extra fingers, third arm,
deformed hands, morphing faces, changed face, changed beard, objects that appear or disappear, text, logos, watermark,
camera shake, zoom, office, room, furniture, shadows on the wall
```

## 6. Guest clip, ending

**Start picture:** a real still from your webcam or camera, close, looking into the lens and smiling.

**Length:** 5 seconds. You use the best 2 to 3.

```text
Warm, funny moment in one take. There are exactly two people in the whole video.
In the first half second <guest, described as before, with the same thing of the trade> leans in from the right and puts one
arm around the shoulders of <you>, the hand rests on the far shoulder. There is a hand's width between their heads.
Seconds 1 to 2.5: both laugh warmly, like two good friends after a great day, and look into the camera together.
Seconds 2.5 to 5: the guest points one index finger straight into the lens and holds it until the end. <You> does not
point. Both keep smiling.
<You> keeps exactly the face, hair and clothes of the first picture, the wall behind stays unchanged. Locked webcam shot,
natural office light, real people, correct hands with five fingers, no text.
```

Use the negative prompt from above and take out "office, room, furniture".

**Look at the clip before you use it:** 8 pictures per second, at full size. Your own face, five fingers, one thing in
the hand, eyes, letters on the wall behind you. One wrong hand means a new clip, or a cut that leaves it out.

## 7. Critic with the five tests

Give this to a fresh chat that has not seen the reel before.

```text
You are a strict viewer who sees this for the first time. I show you one still picture per scene, and the words spoken
during it. First cover the words and tell me what you believe the picture says. Then read the words.

Test every picture:
1. Real life: could a camera see exactly this on a normal day?
2. This sentence: does the still say it without sound and without caption?
3. Built right: legs, fingers, handles, shadows and letters, at full size.
4. Large: one person or one thing, no tiny crowds, no wallpaper of copies.
5. It explains something. Would anything be missing without it?

Answer as a table: scene | what I see | yes or no for each test | the smallest change that fixes it.
Then name:

- the two weakest pictures, and a new idea for each that belongs to this sentence only
- every place where above and below do not show the same moment
- every stressed word on which nothing lands
- anything that is untrue, unreadable, private, or somebody else's brand
- every screen with invented names, prices or ads that does not carry the word "Example"
Do not praise. If everything passes, say so in one line.
```
