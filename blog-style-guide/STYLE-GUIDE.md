# The style guide

The rules behind `examples/after.html`. Sizes are in pixels (px) on a normal computer screen. The names in `code` are the
class names in `blog-style.css`.

## The idea in five lines

1. The answer comes first. The reader should not have to scroll for it.
2. One calm background. No stripes, no boxes around everything.
3. Large headline, normal text, small labels. Three clear steps.
4. Gold is a line, never a color for text.
5. Every decoration sits outside the reading column or between two sections.

## What changed

| | Before | After |
|---|---|---|
| Headline | about 30 px | 34 to 51 px, grows with the screen |
| Text | 17 px, line height 1.65 | 18 px, line height 1.75 |
| Section headline | about 22 px | 30 px, small gold ridge above it |
| Reading width | 704 px | 800 px, with a list "On this page" beside it |
| Accent color | brick red `#b33a1a` | gold brown `#7a5320` |
| Background | four beige tones in turn, green mountains | one paper tone, thin gold lines |
| Menu and small labels | typewriter capitals | a plain font, normal letters |

## Colors

| Use | Color | Contrast |
|---|---|---|
| Page background "paper" | `#f5f0e7` | |
| Text "ink" | `#221a11` | 15.1 to 1 on paper |
| Captions, author line, FAQ answers | `#5a4c3c` | 7.3 to 1 on paper |
| Links, labels, buttons | `#7a5320` | 6.0 to 1 on paper |
| Answer box | `#efe8da` | links on it 5.6 to 1 |
| Tables and recognition box | `#faf6ee` | |
| Text on the dark band | `#f2ece1` | 14.6 to 1 on ink |
| Links on the dark band | `#dcb96f` | 9.2 to 1 on ink |

The accessibility standard WCAG asks for at least 4.5 to 1 for normal text. Bright gold such as `#d4a941` reaches only 1.9
to 1 on paper. That is why gold is used for lines and never for words.

**Your own color:** replace `#7a5320` with your brand color and check that it reaches 4.5 to 1 on your background. Keep one
accent color.

## Fonts

- Headlines and text: Spectral, a free serif font. Fallback: Georgia.
- Menu, tables, captions, FAQ questions, small labels: the reader's system font.
- No third font.

## Reading width

- Article column: 800 px. Space: 65 px. List "On this page": 240 px. Whole page: at most 1220 px.
- 800 px gives about 90 characters per line in this font. That is generous. For a quieter page set `--gb-measure` to 640 px,
  which gives about 70.
- No side list? Use `gb-layout gb-single`.

## Headlines

- One main headline (`h1`) per page: 34 to 51 px, line height 1.14, normal weight, not bold.
- Section headlines (`h2`): 30 px, 46 px of space above, 18 px below.
- Smaller headlines (`h3`): 21 px.
- Never skip a step. After `h2` comes `h3`, not `h4`.
- Write a section headline as the question a reader would ask. The first sentence below it answers it.
- Under the main headline: one line with the author and the blog name, 12.5 px.

## The golden banner

There are two pieces.

**1. The headline area (`gb-hero`).** The headline stands on the left. Fine mountain lines run in from the right, and short
strokes of gold sit on some of them. The drawing fades out toward the headline, so no line runs behind the words at
full strength. A gold line of 1 px closes the area. The drawing is `assets/ridge-lines.svg`, less than 5 KB.

**2. The dark band (`gb-band` with `gb-banner`).** One section in the middle of the article stands on dark ink. It ends with
golden mountains and the name of your blog. The drawing is `assets/gold-banner.svg`, about 14 KB. Open it in a text editor
and replace "Your Blog Name".

- One dark band per article, for the section you most want people to remember.
- The gold line is a gradient of six tones, from `#c59a35` to `#f7e3a0`. A single flat gold looks like mustard.
- The same thin gold line stands below the site header, above each FAQ question, above the related links and at the sides
  of pictures. Nowhere else.

## The answer box (`gb-answer`)

- It is the first thing below the headline, before any introduction.
- 40 to 70 words. The example has 57.
- It answers the headline completely. Somebody who reads only this box should leave with the answer.
- Label "The short answer" in small capitals, 11.5 px. Text 18.5 px. A line of 3 px on the left.
- No link and no button in it.

**Weak:** "Many people struggle to finish projects. In this article we look at the reasons."

**Good:** "Because the last stretch is where a private thing turns into a public one. While the work stays unfinished it stays
potential, and potential cannot be marked."

## The recognition box (`gb-recognize`), optional

- Three to five sentences a reader would say about the problem, in quotation marks and italics.
- One button below them, at most.
- The sentences are typical thoughts. Do not present them as quotes from real customers unless they are.

## Text

- Two to six sentences per paragraph, 18 px of space between paragraphs.
- Lists only for steps or for real lists.
- Bold for the start of a step or for a term, never for whole sentences.

## Tables (`gb-table`)

- Use a table when the reader compares things. Two to four columns.
- 15 px, 14 px of space above and below the text, thin lines between the rows only, no vertical lines.
- The first row holds column headings (`th`), so screen readers can use them.
- On a phone the table scrolls sideways inside its own frame. The page itself never does.
- No table as a picture. Nobody can search or copy it.

## Pictures (`gb-photo`)

- Format 16 to 9, as wide as the text, a thin gold line on the left and on the right.
- Few pictures. The full article has three in 29 sections. Never place one above the answer box.
- Save it at 1600 px width or less, as JPG or WebP. Aim for less than 200 KB.
- The caption says what is shown. Say so when a picture was made with an image model.
- Every picture gets an alt text. That is the sentence a screen reader reads aloud.

| Rule for alt text | Example |
|---|---|
| Describe what is visible, in about 5 to 15 words, at most about 125 characters | "Garden with blue hydrangeas beside a stone building, bare brown mountains behind" |
| Do not start with "Image of" | not: "Image of a garden" |
| Every picture has its own text | not: "blog picture" five times |
| No sales words and no list of keywords | not: "best garden hotel garden Peru" |
| Pure decoration gets an empty text | `alt=""` |

When you replace a picture, write a new alt text at the same time.

## FAQ (`gb-faq`)

- It stands at the end, before the related links.
- Use questions people really ask you. Write them the way people say them.
- Each answer stands alone, in two to five sentences. The first words answer the question.
- Do not repeat the section headlines. The example has four questions, the full article has thirty.
- Question 17 px in the system font, answer 16.5 px.
- If your blog also sends the FAQ as structured data (FAQPage), the text there must match the text on the page word for word.

## Links

- Gold brown and underlined in the text. Color alone is not enough for people who see colors differently.
- The words of the link say where it leads. Never "click here".
- Three to six related articles at the end.

## Phones and tablets

- Below 1040 px the side list disappears and the text takes the full width, with 18 px of space on both sides.
- The headline shrinks to 34 px. The text stays at 18 px.
- Nothing scrolls sideways except a wide table inside its frame.
- Look at every new page once at 390 px width.

## Before you publish

- [ ] One main headline, and it is a question or a clear promise
- [ ] Answer box with 40 to 70 words directly below it
- [ ] No headline step skipped
- [ ] One dark band at most
- [ ] Every picture has its own alt text
- [ ] No link that says "click here"
- [ ] Tables have column headings
- [ ] Looked at on a wide screen and at 390 px
- [ ] No fact, number or quote in the new version that was not in the old one
