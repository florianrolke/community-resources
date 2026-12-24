---
name: positive-photoreal-images
description: Make positive, colorful, photorealistic pictures of people for ads, seminars, blogs, websites and thumbnails with any good image model, through your own API key or by pasting the prompt into a chat app. Builds the prompt from slots, chooses clothing colors that fit the place, checks every person at full size, repairs typical faults and writes the alt text. Use for "make a photo of people for my website", "warm friendly pictures for my ad", "seminar photos", "these AI people look fake", "fix the hands in this picture" or "write alt text for these pictures".
---

# Positive photorealistic pictures of people

The result looks like a good editorial photo: people who enjoy each other's company, in a real-looking place, in warm
light, in colors that belong together.

## Rules

1. **People are together and in contact.** They look at each other, talk, walk or laugh. A main person is never alone;
   others are visible behind.
2. **One warm, named light.** Golden hour, soft morning light, or lanterns at dusk.
3. **Colors are chosen from the place.** Tone on tone, or a clear contrast. Mid-tone clothes, a light shirt, nothing
   near-black. Use the outfit table in `prompt-builder.md`.
4. **A real place.** Use one or two photos of the person's own location as references if the model takes them. Without
   photos, describe materials, furniture, plants and the view.
5. **Natural smiles.** Relaxed and attentive. No wide grins, no stares, no pointing into the distance, no phones.
6. **Different people.** Vary age, build, hair and skin tone. Dress them the way the customers really dress.
7. **Name the food and drinks, and ban the rest.** Otherwise the model adds coffee, bread or wine.
8. **Compose for the crop.** Main people in the middle. A narrow phone space gets its own upright picture.
9. **No text in the picture.** Add words later in the design.
10. **Every person is checked at full size** before the picture is shown or used.

## Two rules about money and people

- **Ask before paid generation.** Say how many pictures, which model and what they cost now, then wait for a yes.
  `scripts/make_picture.py` sends nothing without `--send`.
- **Real people only with their permission.** Do not make a picture that looks like a known person, a customer or an
  employee who has not agreed. Never put a real name or a testimonial next to a generated face.

## Workflow

1. **Ask what is missing.** Where will the picture be used, in what shape? What should the viewer feel? Who are the
   customers, how old, how dressed? Are there photos of the place? Look for existing pictures first.
2. **Write the prompt.** Copy `prompts/template.txt` to a new file and fill every slot with `prompt-builder.md`. The
   three complete prompts in `prompts/` show the finished form. Show the scene in one sentence and wait for the go.
3. **Make one picture.** Use any of these ways:
   - An image tool that is already connected: send the prompt, the shape and the reference photos in the order the
     prompt names them.
   - A chat app: the person pastes the prompt there and saves the picture.
   - An API key: `python scripts/make_picture.py prompts/<file>.txt` shows the plan. Add `--send` after the yes.
4. **Check it** with `checklist.md`. View the picture at full size in six parts if you can crop it; otherwise ask the
   person to zoom to 100 percent. Say what you see person by person. Do not call it good from a small preview. The
   person makes the final decision about hands, faces and legs.
5. **Repair** with the table in `checklist.md`. After three failed tries, change the scene. Keep every version; new
   files get a new number.
6. **Make the set.** Change the place, the light and the number of people from picture to picture. Keep the color rules.
7. **Finish.** Export for the web, look at the page on a computer and on a phone, and write the alt text from the
   finished picture.

## Files

```text
README.md                 short introduction for people
prompt-builder.md         slots, outfit table, reference photos, shapes
checklist.md              full-size check, repairs, alt text
prompts/template.txt      the prompt with empty slots
prompts/01 to 03          three complete prompts
scripts/make_picture.py   optional: one picture with an OpenAI or Google key, no installs
examples/                 five pictures made with this method
```
