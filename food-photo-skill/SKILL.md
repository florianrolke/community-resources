---
name: food-photo-skill
description: Make beautiful, believable food pictures for restaurants, hotels, food blogs, menus and travel guides with any good image model, through your own API key or by pasting the prompt into a chat app. Starts from the real ingredient list, builds the prompt from slots (dish, light, surface, steam, garnish, angle, place), checks that the dish is right with no invented ingredients and no melted cutlery, repairs faults and writes the alt text. Use for "make a photo of this dish", "food pictures for my menu or blog", "this AI food looks fake", "fix the fork in this picture" or "write alt text for my food photos".
---

# Food pictures

One finished plate, seen from the seat of a guest, in side light, in a place that belongs to the business.

## Rules

1. **Start from the real ingredients.** Get the list from the recipe, the menu or the person. Never invent one. If you
   do not know what is in the dish, ask.
2. **Give every ingredient a place.** Main part in front, separate heaps behind, sauce in a small bowl.
3. **Name sauce and garnish, then write "Nothing else."**
4. **Light comes from the side.** Say which side and what time of day.
5. **One plate, one cloth, one table.** Matte plate, few props.
6. **Low three-quarter view** for plated meals. Other angles are in `prompt-builder.md`.
7. **The background shows the region**, out of focus. No landmark that cannot be seen from there.
8. **Served, not cooked.** No kitchen, hands or people unless the person asks for them.
9. **Keep cutlery simple.** One fork, one knife, apart from each other. Always check them at full size.
10. **Steam only for hot dishes,** and only a little.

## Two rules about money and honesty

- **Ask before paid generation.** Say how many pictures, which model and what they cost now, then wait for a yes.
  `scripts/make_picture.py` sends nothing without `--send`.
- **The picture must not promise another dish.** If the business sells this dish, compare the picture with the real
  plate: portion, ingredients and look. If it differs, change the picture or take a real photo. Do not show a generated
  plate as a photo from a named restaurant.

## Workflow

1. **Ask what is missing.** What is in the dish, how is it cut and cooked, how is it served? Where will the picture be
   used? Is there a phone photo of the real plate or the room? Look for existing pictures first.
2. **Write the ingredient list** and let the person confirm it.
3. **Write the prompt.** Copy `prompts/template.txt` to a new file and fill every slot with `prompt-builder.md`. The
   three complete prompts in `prompts/` show the finished form.
4. **Make one picture.** Use any of these ways:
   - An image tool that is already connected: send the prompt, the shape and the reference photos in the order the
     prompt names them.
   - A chat app: the person pastes the prompt there and saves the picture.
   - An API key: `python scripts/make_picture.py prompts/<file>.txt` shows the plan. Add `--send` after the yes.
5. **Check it** with `checklist.md`, at full size. Go through the ingredient list one by one, then the cutlery, glasses
   and plate rim. Say what you see. The person who knows the dish makes the final decision.
6. **Repair** with the table in `checklist.md`. Keep every version; new files get a new number.
7. **Make the set.** Full meal, main ingredient, one variation. Change plate, light and view between dishes.
8. **Finish.** Export for the web, look at the page on a computer and on a phone, and write the alt text from the
   finished picture.

## Files

```text
README.md                 short introduction for people
prompt-builder.md         ingredient list, slots, light, surface, steam, garnish, angle, place
checklist.md              full-size check, repairs, alt text, one real fault
prompts/template.txt      the prompt with empty slots
prompts/01 to 03          three complete prompts
scripts/make_picture.py   optional: one picture with an OpenAI or Google key, no installs
examples/                 five finished pictures and one close-up of a fault
```
