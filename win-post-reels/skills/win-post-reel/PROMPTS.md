# Prompts for a win reel

Replace everything in `<angle brackets>`. The first two are for Claude, the others for a picture or video model.

## 1. The object

```text
Here is a win post, word for word: <paste post.txt>.

Find one real object that can carry a 30 second film. Give me three candidates. For each one:
- the state at the beginning, the state at the end, and the sentence of the post it belongs to
- three scenes in which it is seen, in at least two states
- how the change looks without sound

The object comes from the author's words or trade. No proverbs, no symbols, nothing you would have to explain.
```

## 2. A strict look at the stills

```text
You have never heard of this film. Here are <8> stills in order, without the script.

1. Tell me the story you see, in three sentences.
2. For each still: what is the one thing it shows? What is wrong with hands, faces, letters, sizes?
3. Is there anything that could tell you who the real person is? Look at names, logos, streets, screens, file names.
4. Which two stills would you throw out, and what should they show instead?

Be strict. Do not praise.
```

## 3. The object in its place

```text
Photorealistic vertical photo for a film, 9:16, taken with a 35 mm lens at eye level. <A room of this trade> in <time of
day> light. In the middle of the picture, large and complete, stands <the object in its first state>. Around it, in
small: <two or three things of this trade>. Colors: <three colors>. Calm, tidy, real. The upper third is quiet. No
people, no hands, no text, no letters, no logos.
```

Example: *an architect's desk, late afternoon, one brass desk lamp with a cream shade, switched on, a white model of a
house, two rolled drawings; oak, cream, brass, soft green.*

## 4. The same place in another state

Give the model the picture from prompt 3 and write:

```text
Edit this photo. Change only one thing: <the lamp is now switched off, the warm light under it is gone>. Everything else
stays exactly the same: same camera position, same crop, same place and size of <the object>, same background.
No people, no text.
```

For the cold part:

```text
Edit this photo. It is now <ten o'clock at night in winter>. The room is cold, dim and gray blue, <the lamp is the only
light>. Everything else stays exactly the same: same camera position, same crop, same place and size of <the object>.
No people, no text.
```

Lay both pictures on top of each other and switch between them. If the object jumps, ask again.

## 5. A person like the author

```text
Photorealistic photo of one invented person: <trade>, about <age>, <hair, clothes of this trade>. Natural skin with real
pores, awake, a warm honest smile, looks straight into the camera. <The place from prompt 3> behind them. Upper body,
the head in the upper middle with room above it, arms relaxed, hands not visible. Nobody else, no text, no logos.
```

Describe a type, never the real person. Do not upload the author's photo.

## 6. The same person at work

Give the model the pictures from prompts 3 and 5:

```text
The first picture shows the place, the second picture shows the person. Use both, it has to be the same person in the
same clothes. <She sits at the desk and reads on a tablet, the back of the tablet faces us.> <Eyes on the tablet, a small
satisfied smile.> Correct hands with five fingers each. One person only, no text, no letters, no logos.
```

For the time before: *seen from behind, late at night, one lamp, a stack of paper.* From behind, nobody has to act sad.

## 7. Guest clip

Prompts 5 and 6 in the folder `kinetic-impact-reels`, file `PROMPTS.md`, work here too. Change three things:

- the guest is a person like the author: same trade, about the same age
- they bring one thing of their trade: <a rolled drawing, a jacket, a key>
- one high five, one more warm moment, then calm
