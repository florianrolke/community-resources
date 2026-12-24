# Blog style guide

A calm, golden look for long blog articles, with the rules behind it and a skill that lets Claude Code apply it to your
own article. The same words, easier to read.

![The same article in the old and the new look, side by side](images/before-after.jpg)

*Screenshots of one article on Florian Rolke's seminar blog, before and after the change in November 2026.*

## What you get

| File | What it is for |
|---|---|
| [`examples/before.html`](examples/before.html) and [`examples/after.html`](examples/after.html) | One article in the old and the new look. Open both in your browser. |
| [`STYLE-GUIDE.md`](STYLE-GUIDE.md) | The rules with numbers: widths, sizes, colors, boxes, tables, pictures, FAQ, links, phones. |
| [`blog-style.css`](blog-style.css) | The design file for your own blog. |
| [`SKILL.md`](SKILL.md) | The instructions Claude Code follows. |
| [`prompts/bring-my-article-into-this-style.md`](prompts/bring-my-article-into-this-style.md) | The prompt to copy. |
| `assets/`, `fonts/` | The gold line drawings and the font Spectral. |
| `examples/garden.jpg` | The picture inside the example, as a separate file. |

## First use, about ten minutes

1. Download the repository (green button "Code", then "Download ZIP"), unpack it and go to this folder. Open `examples/before.html` and `examples/after.html` and decide whether you like the look.
2. Copy the whole folder into your project as `.claude/skills/blog-style-guide`.
3. Put one article into the project. A web page, a Markdown file or plain text all work.
4. Open Claude Code in that project and paste the prompt from `prompts/bring-my-article-into-this-style.md`. Fill in the
   file name, your blog name and your main color.
5. Open the new page in your browser. Look at it once wide and once as narrow as a phone.
6. Read it once from top to bottom. Claude is told to keep your words, but you sign the article, so you check it.

Your original file stays as it is. The result is a new file.

## Put it on your blog

- **Your own website files:** upload `blog-style.css` together with the folders `fonts` and `assets`, link the file in the
  page, and put `class="gb"` on the element around the article.
- **WordPress, Ghost, Webflow and similar:** ask Claude Code to prepare it for your system. You need a place for custom
  CSS and a place for custom HTML. Try it on a draft first.

All styles belong to the class `gb`, so the rest of your site keeps its own look.

## What it costs

Nothing beyond your Claude plan. There are no keys, no paid services and nothing to install.

## Limits

- The original design runs on a hand-built website. This version has simpler names and fewer parts. It has not been tested
  inside WordPress, Ghost or Webflow.
- A strong theme can override some of the rules. Claude Code can fix that when you show it the page.
- The look makes an article easier to read. It does not promise better rankings, more visitors or more mentions in AI
  answers.
- The mountains fit a blog about the Andes. Swap the two drawings in `assets/` when your subject is a different one.
- The font files cover English, Spanish, French, German, Portuguese and similar languages. Other alphabets fall back to
  the reader's own font.
- The two example pages are shortened. The [full article](https://florianrolke.com/sacred-valley-seminars/patterns/abandoning-things-at-ninety-percent/)
  is on the live blog. The garden picture in the example was made with an image model.

## License

MIT, see [LICENSE](LICENSE). The font Spectral has its own free license, the
[SIL Open Font License](fonts/OFL.txt). The text of the example article belongs to Florian Rolke and is included to show the
style. Please use your own words on your own blog.
