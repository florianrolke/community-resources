# Checklist, repairs and alt text

## Check every picture before you use it

Open the picture at 100 percent zoom. Do not judge it from a preview. Go across the top half in three steps, then
across the bottom half in three steps.

**People, one by one, also in the background**
- [ ] One head, two arms, two legs, and you can tell whose they are.
- [ ] Hands: five fingers each. Nothing melts into the glass, the paper or the other hand.
- [ ] Feet stand on the ground. Shoes match.
- [ ] No two people have the same face.
- [ ] Eyes look at a person or at something real in the scene.
- [ ] The smile is natural. Nobody stares, leans in or looks frozen.
- [ ] If you are in the picture: it looks like you, and you are in it once.

**Scene**
- [ ] The people are together. Nobody important sits alone.
- [ ] The place could be real: doors, stairs, chairs and shadows make sense.
- [ ] Every table, also at the back, holds only what you allowed.
- [ ] No letters, signs or logos.

**Color**
- [ ] Clothes stand out from the background. Turn the picture gray to test it.
- [ ] Two or three main colors. The face is the brightest, warmest point.

**Use**
- [ ] No head is cut off on a computer, a tablet and a phone.
- [ ] For a thumbnail: still clear at 168 x 94 pixels.
- [ ] The picture does not claim something untrue. See "Honest use" in the README.

An automatic check can help you find faults, but do not let it decide. In our own work an AI check missed a third leg
twice. A person has to look.

## How to repair typical faults

| Fault | Repair |
|---|---|
| Extra arm, third leg, melted hand | Make the picture again. If it returns, use fewer people or a simpler pose: hands on the lap, hands around one glass. |
| Only one small spot is wrong | Ask an editing model: `Change only the left hand of the woman in sage. It rests on her knee, five fingers. Keep everything else exactly as it is.` Then check the whole picture again, because other parts can change. |
| Everybody looks alike | Give each main person an age, a hairstyle and a build. |
| Grins that look false | Write `relaxed, attentive, a small natural smile`. Give them a reason: `laughing at something she just said`. |
| People stare or look tense | Write `at a comfortable distance`. Turn both a little toward the camera. |
| Coffee, bread or wine on the table | Replace words like "breakfast" or "dinner" with a list of what stands there, and ban the rest. |
| Juice looks like a cocktail | `Plain water or orange juice, nothing floating in the glass.` Red drinks look like wine at dusk. |
| Skin looks like plastic | Add `real skin texture with fine pores, no retouched look`. Remove words such as "perfect" and "flawless skin". |
| Suit vanishes into the wall | Change its lightness first, then its color. Use the outfit table. |
| Heads cut off on phones | Move the crop point of the page, or make an upright picture. |
| All pictures on the site look the same | Change the place, the light and the number of people from one picture to the next. |
| Three tries and still wrong | Change the scene, not the wording. Our terrace scene took three rounds. In the last one we went from five people on the sofas to three sitting close together, which also fits a phone crop better. |

## Alt text

Alt text is the short description that screen readers read aloud and search engines use. Write it from the finished
picture, never from the prompt or the file name.

1. Say what is visible, in the language of the page.
2. About 5 to 15 words, at most 125 characters.
3. Do not start with "Image of" or "Photo of".
4. Name a place or a person only if it is true.
5. Every picture gets its own text. Do not repeat a search phrase.
6. A purely decorative picture gets an empty alt text: `alt=""`.
7. If you change the picture, write the alt text again in the same step.

| Picture | Alt text |
|---|---|
| `garden-path-pair.jpg` | Man and woman in blazers talk as they walk a garden path, two guests on a bench behind |
| `evening-terrace-three.jpg` | Three guests talk and smile on a terrace sofa at dusk, with candles and a bowl of fruit |
| `poolside-walk-three.jpg` | Two women and a man in light suits walk beside a pool, laughing |
| `lounge-afternoon.jpg` | Two women talk on a striped sofa while a man reads, a snowy peak in the window |
| `courtyard-dusk-four.jpg` | Four guests with juice stand around a fire in a lit courtyard at dusk |
