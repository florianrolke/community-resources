---
name: win-post-story
description: Turn a win that somebody posted in your community into a true script for a 25 to 45 second vertical reel. Covers asking the author for permission, reading the whole post and the author's comments, a facts file with sources, choosing one real object that changes its state, the script with the author's own words as the opening, a soft ending without promises, and a checker that stops on wrong quotes, numbers without a source, private names and income promises. Use for "make a reel from this win", "turn this post into a script", "tell a member's success story", "which of these posts would make a good reel", or "check my story".
---

# From a win post to a true story

A win reel tells something that really happened to somebody. That makes it strong, and it makes it easy to hurt
somebody. So this skill puts two things before the writing: a yes from the author, and a file with the facts.

Work together with the person who asked. Keep messages short and explain a technical word the first time.

## Rules that are not optional

1. **Permission first.** Nobody's win leaves the community without a clear yes. Reading a post is not a yes. A like is
   not a yes. Write down what the yes covers: only the community, or also Instagram, TikTok, YouTube, ads.
2. **You never send the question yourself.** Write it, the person sends it.
3. **Only what the author wrote.** Quotes are word for word. Left something out? Write " ... ". Never add a feeling, a
   reason or a number they did not name.
4. **Name, face, user name and company stay covered,** unless the author asks to be shown.
5. **Leave out what could hurt:** health, family trouble, debts, the name of an old employer or a client. If the story
   does not work without it, take another post.
6. **No promise to the viewer.** No "you will earn", no "your next client". The win belongs to the author.
7. **Never overwrite.** A new script is `script-2.md`.

## Step 1: Pick the post

Asked to choose from several posts? Give each one point per yes and show a table:

| Question | Why |
|---|---|
| Is there a before and an after? | without a change there is no story |
| Is there a thing you could photograph? A lamp, a key, a tray, a drawing | the object will carry the reel |
| Is there one sentence nobody could invent? | it becomes the opening |
| Would a stranger see their own day in it? | that is why people keep watching |
| Is it still true and useful today? | old tool names make a reel look old |

Four or five points: go on. A large amount of money is not a point.

**Read the whole post on its page, and every comment the author wrote below it.** Exports and previews cut long posts,
and the best sentence is often in the comments. Check that the author is still a member before you call them one.

## Step 2: Ask

Write the message for the person to send. Adapt it to how they talk:

```text
Hi <first name>, your post about <the win, in five words> stayed with me.
I'd like to turn it into a short reel, about 30 seconds.
Your name and your face stay covered, and I only use what you wrote.
May I show it <in here / also on Instagram, TikTok and YouTube>?
If you'd like something left out, tell me. You'll see it before anybody else does.
```

While you wait you can prepare the script. Nothing is filmed or shown before the yes. A no is a no.

## Step 3: The story folder

Create a folder for the story outside the skill folder. `example/` next to this file shows a finished one. Everything
in it is invented.

| File | What is in it |
|---|---|
| `post.txt` | the whole post, copied. First line = title. After `--- comments ---` the author's own comments |
| `permission.md` | `permission: yes`, `covers: ...`, the date, the answer |
| `facts.md` | facts that are not in the post: `- fact \| source`, one per line |
| `private.txt` | name, user name, company, clients. One per line. This file never leaves the computer |
| `script.md` | the object, the turn, the text under `## Script`, and what a camera sees |

## Step 4: Find the one object

Offer three. For each one write: "<object> is <state> at the start and <state> at the end."

- "The desk lamp is on at ten. At the end it is off at five."
- The object comes from the author's own words or trade, never from a proverb. No chess, no mountains, no rockets.
- It has to **change its state** in a way you see without sound: on and off, empty and full, open and locked, covered and free.
- It opens the reel, it is there at the turn, and it closes the reel.

Wait for a choice.

## Step 5: Write the script

| Part | Rule |
|---|---|
| Opening | the strongest sentence of the author, word for word, at most 12 words. The first picture shows exactly this sentence |
| Who is it | "Somebody in our community wrote that." Then one fact about them: the trade, never the name |
| Before | one or two sentences, true and short. This is the only cold part of the film |
| The turn | what they did, in steps a camera can film |
| Their result | their words again. The result in their life is stronger than an amount |
| Ending | soft, see below |

- 60 to 110 words. Most sentences under 12 words.
- Every sentence names a thing or an action a camera could film. Write that picture beside it.
- He, she or they: use what the author uses. If you do not know, write "they".
- Say numbers the way people say them: "thirty-five hundred".
- What did people in the community do for them? One true sentence about that is worth more than any praise.

**The ending.** It invites and promises nothing:

```text
If you want to learn how she did it, and you're willing to put in the work, come join us.
```

Not allowed: "Want a client who pays you every month?", "You could be next", "Get the same result".

## Step 6: Check, then read it aloud

```bash
python <this folder>/tools/check_story.py <story folder>
```

It needs Python and nothing else. Every line with STOP has to be repaired. Lines with LOOK go to the person. The checker
compares words and numbers, it cannot tell whether the story is fair. So ask yourself at the end:

> Would the author show this script to their family and say: yes, that is how it was?

Show the script to the person, with the sentence you left out and why. Later the author sees the finished reel before
anybody else does.

## Next

The skill `win-post-reel` turns the script into the film.
