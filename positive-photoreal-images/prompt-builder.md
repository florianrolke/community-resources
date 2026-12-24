# Prompt builder for pictures of people

Copy `prompts/template.txt`, fill in every slot in curly brackets, and keep the rest as it is. The fixed sentences are
there because each one stops a fault we had in real pictures.

## The slots

| Slot | What to write | Example |
|---|---|---|
| `{SHAPE}` and `{RATIO}` | the shape you need | `A landscape`, `16:9` |
| `{USE}` | where the picture goes; it sets the overall style | `a premium retreat website` |
| `{LENS}` | `35mm` for people in a place, `50mm` for two people, `85mm` for one face | `35mm` |
| `{LIGHT}` | one light, named exactly | `golden hour, warm wall lights coming on` |
| `{PLACE}` | materials, furniture, plants, what is outside the window | `a lounge with tall windows, striped sofas, a carved wooden coffee table, a snow-dusted peak outside` |
| `{PEOPLE AND ACTION}` | how many, rough ages, what they do together, where they are in the frame | `Two women in their fifties sit on a sofa in the middle of the frame, talking and smiling at each other` |
| `{BACKGROUND PEOPLE}` | who else is there | `two other guests talk in armchairs by the window` |
| `{DRESS LEVEL}` | the clothes your customers really wear | `smart blazers with trousers or skirts and proper shoes` |
| `{OUTFIT COLORS}` | from the outfit table below | `mid-tone blazers in sage, stone and camel with white shirts` |
| `{FOOD AND DRINK}` | exactly what may stand on tables | `fruit, glass jugs of water` |
| `{BANNED ITEMS}` | what the model likes to add and you do not want | `coffee cups, bread, wine` |
| `{CROP REASON}` | how the picture will be cut | `the picture is cropped at the sides on phones` |

Use numbers for people. "A group" gives you faces in the wrong places. "Three guests" gives you three guests more often.

## Colors: start from the place, then choose the clothes

Name the main color of the place, whether it is warm or cool, and how light it is. Then pick one of two harmonies:

- **Tone on tone:** clothes from the same color family as the place, clearly lighter or darker.
- **Contrast:** the opposite temperature. Warm camel in front of blue water. Navy in front of warm beige.

Same color and same lightness is the combination that fails: the person disappears into the wall.

| Place | Suit or blazer | Shirt and small accent | Casual instead |
|---|---|---|---|
| Cool gray room | taupe, stone, warm light gray | white shirt, navy tie or scarf | camel, cream, olive, rust |
| Warm beige or cream room | light navy, blue-gray, sage, olive | white shirt, burgundy or brown accent | navy, olive, chocolate, soft blue |
| Warm wood, candlelight | light gray, stone, navy | white or light blue shirt, deep green or burgundy accent | cream or oatmeal knit, light blue |
| White or very light room | navy, mid blue, mid gray | light blue shirt, burgundy accent | navy, olive, forest green |
| Green garden | light gray, tan, stone, taupe | white shirt, burgundy or navy accent | navy, denim, cream |
| Blue sky, sea or pool | tan, stone, light gray, camel | white or light blue shirt, navy accent | white linen, sand, camel |
| Golden hour | stone, tan, light navy, burgundy | white shirt, navy or burgundy accent | mustard, khaki, cream |
| City at night | mid or light gray, navy | white shirt, navy or burgundy accent | camel coat, cream |

A guide that works for most scenes: about 60 percent place, 30 percent clothes, 10 percent one accent. Two or three
colors in total. The face is the brightest and warmest point.

## Your own place and your own face

- **Your place:** if your model takes reference photos, add one or two photos of your real room or garden. Start the
  prompt with: `Reference images 1 and 2 show the place. Use its architecture, materials, plants and light.`
- **You as the host:** add one to three clear photos of yourself. Write: `Reference image 3 shows the host. Keep this
  exact face, hair, beard and build. The host appears exactly once.` Then name your outfit, and add: `Nobody else wears
  this outfit.` Without that sentence, guests copied the host's suit in 7 of 28 pictures of one of our sets.
- **Host not in the picture:** say that too, if other pictures in the set show you.
- Only use photos of people who said yes. The photos are uploaded to the image provider.

## Shapes for different uses

| Use | Shape | Change in the prompt |
|---|---|---|
| Blog or website header | 16:9 | main people in the middle, calm space left and right |
| Phone header, story ad, reel | 9:16 | make a separate upright picture; do not cut it from the wide one |
| Feed ad | 4:5 | two or three people, closer, calm area at the top if you add words later |
| Thumbnail | 16:9 | one face, large, `85mm`, a simple place, one accent color, empty area for your title |

## Example of filled slots (a business, not a retreat)

This one shows how to fill the slots. We have not made this picture.

```text
{USE}                a law firm's website
{LIGHT}              clear morning light from tall windows
{PLACE}              a bright meeting room with a light oak table, cream walls and a city view
{PEOPLE AND ACTION}  A lawyer in her fifties and two clients in their sixties stand beside the table in the
                     middle of the frame, looking at each other and smiling after good news
{BACKGROUND PEOPLE}  two colleagues talk by the window
{OUTFIT COLORS}      light navy, blue-gray and sage blazers with white shirts
```
