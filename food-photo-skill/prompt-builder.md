# Prompt builder for food pictures

Copy `prompts/template.txt`, fill in every slot in curly brackets, and keep the fixed sentences. They stop faults we had
in real pictures.

## Before you write: the ingredient list

Write down what is really in the dish: from the recipe, the menu or the cook. For each ingredient note four things:

| | Example |
|---|---|
| What it is | Swiss chard |
| How it is cut | whole leaves with pale thick stems |
| How it is cooked | tender, dark green, not crisp |
| Where it lies | behind the fish, on the left |

This list is also your check at the end. If something on the plate is not on the list, the model invented it.

## The slots

| Slot | What to write | Example |
|---|---|---|
| `{USE}` | where the picture goes | `a restaurant's menu page` |
| `{MAIN INGREDIENT, CUT AND PLACE ON THE PLATE}` | the star, in front | `roast duck breast, cut into four slices and fanned in front` |
| `{SECOND INGREDIENT}`, `{THIRD INGREDIENT}` | separate heaps, each with its place | `a small mound of brown lentils at the back right` |
| `{SAUCE}` | color, thickness, on the plate or in a bowl | `a small bowl of pale sesame dressing beside the plate` |
| `{GARNISH}` | one or two small things that belong to the dish | `a little chopped parsley and lemon zest` |
| `{PLATE}` | shape, material, color | `a wide speckled cream stoneware plate with a thin brown rim` |
| `{TABLE SURFACE}` | wood, linen or stone, with one textile | `a dark wooden table with a woven runner` |
| `{ANGLE}` | see below | `low three-quarter view from the seat of a guest` |
| `{LIGHT}` | direction, time of day, softness | `soft daylight from the left side, gentle shadows` |
| `{PLACE}` | your region, out of focus | `a garden terrace with a low stone wall and hills` |
| `{DONENESS AND TEXTURE}` | how it looks when cooked right | `The fish is cooked through, moist and flaky` |
| `{BANNED ITEMS}` | what the model likes to add | `bread, dessert, wine, extra side dishes` |

Name three to five ingredients. With more, the model starts to mix them.

## Light

Light from the side makes food look good because it shows texture. Say which side. Our examples use light from the left:
soft daylight, afternoon sun, or a lamp and candles at dusk. Avoid light from the front. It makes the plate look flat.

## Surface

One plate, one cloth, one table. A matte plate with a small irregular rim looks handmade and does not reflect much.
Choose a plate that is lighter than the food for most dishes, and a dark plate for pale food such as white asparagus.
Take textiles and wood from your own region.

## Steam

Use steam only for a dish that is served hot, and only a little: `a thin, faint wisp of steam rising from the soup,
visible against the dark background`. It needs a dark background and light from behind or from the side. Skip it for
salad, fruit and anything at room temperature. Our own examples show no steam.

## Garnish

A garnish must belong to the recipe. Name it and add `Nothing else.` Without that sentence, models like to add herbs,
seeds and flower petals.

## Angle

| Angle | Good for |
|---|---|
| Low three-quarter view from the seat of a guest | plated meals, height, a view behind; all our examples use it |
| Straight from above | bowls, a table with several dishes, flat food such as pizza |
| Straight from the side | burgers, cakes, layered food, drinks |
| Close-up of one part | texture, an ingredient, the second picture on a page |

## Background

The place tells the guest where they are. Keep it out of focus and let it show your region: your stone, your wood, your
plants, your view. If you have a real dining room, add a photo of it as a reference:
`Reference image 1 shows the place. Use its materials, furniture and light. Do not copy the food in it.`

Be exact about the region, and say what it is not if the model keeps drifting: `no Tuscan or Moroccan styling`.
Leave famous landmarks out unless you can really see them from your table.

## Unusual ingredients

Models guess when they do not know a plant or grain. Two things help:

- Describe it by size, color and shape: `very fine reddish-brown grain, much smaller than quinoa`.
- Add a real photo as a reference: `Reference image 2 shows the true color and shape of this vegetable. Do not show the
  package or its text.`

## Three pictures for one page

1. The full meal
2. The main ingredient, alone and close
3. The same dish with another place, plate or time of day

## A text panel on the picture (optional)

Our examples carry a small green panel, because they come from a food guide. The three prompts here make pictures
without a panel. The safest way is to add words later in a design tool. Then you can change them without a new picture.

If the model should draw the panel, use one that spells well, and replace the last line of the prompt with:

```text
A small panel in the upper right corner, at most 20 percent of the picture, not covering any food: {PANEL COLOR},
{LETTER STYLE}, one thin line between the two texts. Headline, exactly: "{HEADLINE}". Second line, exactly:
"{SECOND LINE}". No other words anywhere.
```

Read every letter of the result. Say something useful about the food: a taste, a use, a fact you have checked. Do not
write a health promise.
