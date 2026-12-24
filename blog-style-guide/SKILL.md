---
name: blog-style-guide
description: Bring an existing blog article into a calm paper and gold style without changing its words. Builds a new page with a large headline over fine gold mountain lines, an answer box at the top, an "On this page" list, clean tables, pictures with alt text, one dark band with a golden banner, and an FAQ. Use for "bring my article into this style", "make my blog look like the after example", "style this post", "add the golden banner", or "check my article against the blog style guide".
---

# Blog style guide

Take an article the person already has and set it in the style of `examples/after.html`. The words stay. The order, the
building blocks and the design change.

Read `STYLE-GUIDE.md` before you start. It holds the numbers and the reasons. `blog-style.css` is the finished design. Use it
as it is and do not write a new one.

## Rules that are not optional

1. **Keep the words.** Do not rewrite, shorten or correct the article without a yes. List suggestions separately.
2. **Invent nothing.** No new facts, numbers, quotes, customer voices, sources or author details. If the answer box, the FAQ
   or an alt text has no basis in the article or in the picture, ask or leave it out.
3. **Never overwrite the original.** Write a new file, for example `my-article-styled.html`.
4. **Publish nothing.** Hand over the file. The person puts it online.
5. **Look at each picture before you write its alt text.** A file name is not a description.
6. **Use the person's own name and drawings.** The words of the example article and the name in its banner are not theirs.

## Workflow

### 1. Ask only what you cannot find

- The article: file or address
- The name of the blog and of the author
- The main color, if they have one
- Where the page will live: own files, WordPress, Ghost, another system, or only a preview for now

### 2. Read the article and make a plan

Tell the person in a few lines:

- what the main question of the article is
- which sentences can become the answer box (40 to 70 words)
- which parts are comparisons and fit a table
- which one section deserves the dark band
- which pictures exist and which have no alt text

If no passage in the article works as an answer box, write one from its own statements and mark it as new, so that the person
can approve it.

### 3. Build the page

Use this frame. Leave out every block the article has no content for.

```html
<link rel="stylesheet" href="blog-style.css">

<main class="gb">
  <div class="gb-hero">
    <div class="gb-hero-in">
      <nav class="gb-crumbs" aria-label="Breadcrumb"><a href="/">Home</a> &rsaquo; Topic</nav>
      <h1>The question the article answers?</h1>
      <p class="gb-meta">By Author Name · Blog Name</p>
    </div>
  </div>

  <div class="gb-layout">
    <nav class="gb-toc" aria-label="On this page">
      <p>On this page</p>
      <ul><li><a href="#first-section">First section?</a></li></ul>
    </nav>

    <article class="gb-article">
      <div class="gb-answer">
        <p class="gb-label">The short answer</p>
        <p>40 to 70 words.</p>
      </div>

      <p>Introduction.</p>

      <h2 id="first-section">First section?</h2>
      <p>Text.</p>
    </article>
  </div>
</main>
```

The other blocks:

```html
<!-- Sentences the reader would say. Optional. -->
<div class="gb-recognize">
  <p>One line that introduces them.</p>
  <ul><li>"First sentence."</li><li>"Second sentence."</li></ul>
  <p><a class="gb-button" href="/next-step/">What the button leads to</a></p>
</div>

<!-- Table. The frame scrolls on phones, the page does not. -->
<div class="gb-table" tabindex="0" role="region" aria-label="What the table compares">
  <table>
    <thead><tr><th scope="col">Option</th><th scope="col">Fits when</th></tr></thead>
    <tbody><tr><td>A</td><td>...</td></tr></tbody>
  </table>
</div>

<!-- Picture -->
<figure class="gb-photo">
  <img src="picture.jpg" width="1600" height="900" loading="lazy" alt="What is visible, in 5 to 15 words">
  <figcaption>What the picture shows.</figcaption>
</figure>

<!-- Quiet note -->
<div class="gb-note"><p><strong>About this page.</strong> Scope or disclaimer.</p></div>

<!-- Dark band with the golden banner. Once per article. -->
<div class="gb-band">
  <h2 id="key-section">The section to remember?</h2>
  <p>Text.</p>
  <div class="gb-banner"><!-- paste the content of assets/gold-banner.svg here --></div>
</div>

<!-- FAQ -->
<section class="gb-faq">
  <h2 id="questions">Questions about the topic</h2>
  <div class="gb-faq-item"><h3>Question?</h3><p>Answer.</p></div>
</section>

<!-- Related links -->
<section class="gb-related">
  <h2>Related articles</h2>
  <ul><li><a href="/other-article/">Title of the other article</a></li></ul>
</section>
```

Golden banner: replace "Your Blog Name" in the drawing. Paste the SVG into the page instead of using `<img>`, otherwise the
name appears in Georgia instead of Spectral. For a name longer than about 25 letters lower `font-size` from 78 to 60.

One file for sending around: put the CSS into a `<style>` block and turn the font files and `ridge-lines.svg` into data
addresses, as in `examples/after.html`.

### 4. Adapt it

- **Color:** change `--gb-accent` and `--gb-accent-dark` at the top of a copy of `blog-style.css`. Calculate the contrast on
  `--gb-paper`. It must be 4.5 to 1 or more. If it is lower, say so and suggest a darker tone.
- **Drawings:** a blog with a different subject gets different lines (a skyline, a coast, waves). Keep the size of the drawing
  (`viewBox="0 0 1600 330"`), thin dark lines, and a few short gold strokes on top.
- **WordPress, Ghost, Webflow:** the CSS goes into the field for custom CSS, the article into a custom HTML block. Relative
  addresses such as `fonts/...` and `assets/...` have to become full addresses after the upload. Work on a draft. If the theme
  already shows the title, remove the `h1` from one of the two places. If the theme column is narrow, use
  `gb-layout gb-single` without the side list.

### 5. Check it

- Compare the words of the old and the new version with a short script. Every difference must be one the person approved.
- One `h1`, and no headline step skipped.
- Answer box between 40 and 70 words.
- Every link in "On this page" has a matching `id`.
- Every content picture has its own alt text, at most about 125 characters.
- No link text such as "click here".
- No tracking code, key or phone number that was not meant for the page.
- Ask the person to look at the page wide and at 390 px. If you have a browser tool, look yourself first.

### 6. Hand over

Give the path of the new file, the list of blocks you used, every sentence you added, and what is still open. Do not promise
rankings or traffic.
