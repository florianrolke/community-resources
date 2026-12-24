# Checklist, repairs and alt text

## Check every picture before you use it

Open the picture at 100 percent zoom. Keep your ingredient list next to it.

**The dish**
- [ ] It is the right dish. A cook would recognize it.
- [ ] Every ingredient on the list is there, in the right cut and size.
- [ ] Nothing else is there. No invented leaves, seeds, nuts or sauces.
- [ ] Grains and vegetables have their true shape. Compare unusual ones with a real photo.
- [ ] Meat and fish look cooked the way you serve them.
- [ ] The portion is believable.

**The table**
- [ ] The fork has equal tines and one handle. The knife has one blade. They do not melt into each other.
- [ ] Glasses, bowls and the plate rim are whole and round.
- [ ] Shadows all fall in one direction.
- [ ] The glass holds what you allowed.

**The rest**
- [ ] The background fits your region and has no landmark that is not there.
- [ ] No hands, people or kitchen, unless you asked for them.
- [ ] No letters, or every letter is right.
- [ ] The page crop does not cut the plate in a strange place.
- [ ] If you sell this dish: the picture looks like what the guest gets.

## A fault that is easy to miss

![Close-up of a fork with a knife blade growing between its three tines](examples/fault-fork-and-knife-merged.jpg)

This is a part of one of our own pictures. The plate was beautiful, so nobody looked at the cutlery. The fork has three
tines, and a knife blade grows out of the same handle. At normal size you can overlook it. At 100 percent you cannot.

## How to repair typical faults

| Fault | Repair |
|---|---|
| Fork and knife merged, bent or doubled | Ask an editing model: `Replace the cutlery with one plain fork with four tines on the napkin. Keep everything else exactly as it is.` Or crop it away. Or leave the knife out of the prompt. |
| Invented ingredient | Repeat the list and add `Nothing else on the plate.` Name the thing: `no nuts, no flower petals`. |
| Wrong grain or vegetable | Describe size, color and shape. Add a real photo as a reference. |
| Meat looks raw | `Cooked through, no blood.` Or name the doneness you serve. |
| Food looks like plastic | `Honest edible texture with small natural irregularities.` Remove words such as "perfect" and "glossy". |
| Everything glows orange | Name a neutral light: `soft daylight, natural white balance`. |
| Sauce everywhere | Put it in a small bowl beside the plate. |
| Heaps run into each other | Give each ingredient its place: front, back left, back right. |
| Wine, bread or dessert appear | List them under what is not in the picture. Then check. Two pictures in our set still had wine although the prompt forbade alcohol. |
| It looks like a cooking show | `The food is finished and served for a guest. No kitchen.` |
| All pictures look the same | Change plate, time of day and view. Keep the angle. |
| A word on the panel is misspelled | Use another word, or add the text in a design tool. |

An editing model can change more than you asked. Check the whole picture again after every repair.

## Alt text

Write it from the finished picture, never from the prompt or the file name.

1. Name the dish and what is visible on the plate, about 5 to 15 words, at most 125 characters.
2. Do not start with "Image of" or "Photo of".
3. Do not name an ingredient you cannot see.
4. If the picture carries words that matter, add them: `text reads: ...`
5. Every picture gets its own text. Write it again when the picture changes.

| Picture | Alt text |
|---|---|
| `trout-chard-lentils.jpg` | Trout fillet with chard, lentils and a lemon wedge on a terrace table, mountains behind |
| `duck-plum-grain.jpg` | Sliced roast duck with plum wedges, dark red grain and greens on a speckled plate |
| `romanesco-lemon-sesame.jpg` | Steamed romanesco with sesame and a lemon wedge, a bowl of dressing beside the plate |
| `alpaca-tamarillo-evening.jpg` | Alpaca slices with red tamarillo sauce, quinoa and greens on a candlelit table at dusk |
| `duck-parsnip-window.jpg` | Sliced duck with roasted parsnips and herbed grain by a window with a valley view |
