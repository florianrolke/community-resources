# Bring my article into this style

Copy the text below into Claude Code. Replace the words in square brackets.

```text
Bring my article into this style. Use the skill blog-style-guide.

Article: [file name or web address]
Blog name: [name]
Author: [name]
Main color: [color code, or "keep the gold brown"]
Where it will live: [my own website files / WordPress / Ghost / only a preview]

First read STYLE-GUIDE.md and look at examples/after.html.

Then show me a short plan before you build anything:
1. The question my article answers.
2. The text for the answer box, 40 to 70 words. Use my own sentences where you can. Mark every sentence you wrote yourself.
3. The one section for the dark band.
4. Parts that would be clearer as a table.
5. Pictures without an alt text, with your suggestion for each one. Look at the picture first.

Wait for my OK. Then build the page as a new file and leave my original as it is.

Rules: keep my words. Add no facts, numbers, quotes or sources. Publish nothing.

At the end, compare the old and the new text and show me every difference. Tell me what I should look at in the browser.
```

## Smaller prompts

**Only check, change nothing**

```text
Check [file name] against STYLE-GUIDE.md in the skill blog-style-guide. Give me a table with three columns: the rule, what my
page does, and what I should change. Change nothing.
```

**Only the golden banner**

```text
Add only the dark band with the golden banner from the skill blog-style-guide to [file name]. Use the section "[headline]" and
the name "[blog name]". Save it as a new file and leave everything else as it is.
```

**My own color**

```text
Make a copy of blog-style.css with my color [color code] instead of the gold brown. Calculate the contrast on the paper
background and tell me if it is at least 4.5 to 1. If not, suggest the closest darker tone that is.
```
