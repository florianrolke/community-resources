# How we got here

This style took about a day of trying, on December 23 and 24, 2026. Florian watched the versions and said what he
thought. Claude Code built the next one. Here are the eight steps, with his words and with the things that failed.

## Step 1: Pictures that carry the message

**The question.** Most motion graphics look good and say nothing. Florian wanted "motion graphics that actually carry
the message, not just that look good because we reverse engineered them from some other reel."

**What we did.** We took 63 reels by other creators and had Claude judge 553 single pictures without sound. In 278 of
them, about half, the picture alone told the sentence. 92 were decoration.

**What stayed.** One object the viewer knows, one visible change, and the object does the verb of the sentence.

## Step 2: The small shake

**What happened.** An earlier reel had a small jump of the picture in some places. Florian noticed it: "it seems like
the screen is shaking, but just like a little bit, not extensively, but it really helps maintain the attention."

**What we did.** We measured it. 9 to 10 jumps in 38 seconds, each 4 to 10 pixels, gone after 6 to 10 frames, and
always in the frame in which something landed.

**What failed.** Some films had 13 to 18 shakes, and that was too many. In another one the zoom swallowed the shake,
so nobody could see it.

**What stayed.** Three strengths, each with fixed numbers, and never a shake without a landing. The numbers are in the
[style guide](STYLE-GUIDE.md#6-the-hit).

## Step 3: The word decides the frame

**What happened.** Florian praised one reel because the graphics were "synced with the emphasis of my voice."

**What we did.** Every script now becomes a list: each stressed word, the frame on which it starts, and what lands
there. A small program compares the finished film with this list.

**What failed.** Version 5 of the boat charter reel lands only about two thirds of the stressed words. The real estate
reel lands 40 of 44. The goal is 9 of 10.

## Step 4: The guest arrives

![The same second of the boat charter reel, first with the booking screen alone, then with Florian and the captain clapping a high five under it](images/before-and-after-the-guest.jpg)

**What happened.** Version 2 of the boat charter reel was clear and a little lonely. In version 3 a captain came in at
the end. In version 4 he stormed in at second 4, clapped a high five, leaped and landed on the word "price".

**What failed.** Both men roared, and it looked grim. Florian: "We just need to make sure that we both smile, that it
doesn't look so grim."

**What stayed.** Version 5, the one in this guide: the same moves, now laughing. The pace was right already. He called
version 4 "really fast-paced but doesn't feel erratic."

## Step 5: Too much comedy

**What happened.** The guest worked, so we made more of it: costumes, giant objects, gags, dancing.

**What he said.** "That's a little bit too cute and a little bit too corny." And: "We gotta show self-expression, but
like with a composure."

**What stayed.** The guest is a successful person of the trade with one real thing in the hand. The big celebration
happens once. At the end there is only an arm around the shoulders and a finger into the lens.

## Step 6: Copying ourselves

**What happened.** The opening with the yacht was so well liked that the next reels copied it. A sign raced through
the picture and split it open, for topics that had nothing to do with water.

**What he said.** "You really took the feedback with the boat too literally ... It's cheap, it's low effort."

**What stayed.** Copy the method and invent the picture. The method: one large thing moves from frame 0, and its
movement uncovers the subject. Every reel has to find its own thing.

## Step 7: How strong is right?

**What happened.** After a calm reel, Florian asked for more: "As if like the stamp gets put on, this kind of shaking
that gives like a visceral feeling to it." So cards, prices and seals now slam down, 10 to 14 times per reel. The next
morning he wondered whether it was too strong and asked for a second version with 20 percent less.

**What we did.** One number now controls the strength of all hits in a film. We drew the same reel twice and put both
versions side by side.

**What he said.** "I like the normal strength." Since then we only draw that one.

## Step 8: Five tests for every picture

**What happened.** One picture looked fine at first glance and made no sense in real life. Florian: "This would never
happen in real life ... was there no quality assurance?"

**What stayed.** Every picture has to pass five tests before the film is drawn:

1. **Real life:** could a camera see exactly this on a normal day?
2. **This sentence:** does the still picture say it without sound?
3. **Built right:** legs, fingers, handles and letters, looked at in full size.
4. **Large:** one person or one thing, no tiny crowds.
5. **It explains something.** Decoration goes out.

## Small things that failed, so you can skip them

| What went wrong | What we do now |
|---|---|
| All energy was spent in the first 1.5 seconds, then nothing moved for 2 seconds | one big movement, a short breath, then the guest |
| A counter showed the final number too early | the number stops on the last syllable |
| The video model misspelled the sign on the wall behind Florian | crop it, cover it or paint it over, and look at every clip at full size |
| Green edges on a fast hand | cut on the clap and leave out the frames after it |
| Two people became three in a generated clip | the prompt starts with "There are exactly two people in the whole video" |
| Fake screens with gray bars instead of text | believable invented names and prices, never a real customer, photos, and the word "Example" |
| The voice was correct in the transcript, but words had clicks and cut endings | listen to the sound, a transcript hides such faults |
| A whoosh on every cut | two in the whole reel |

## What we would still like to know

We have no numbers from viewers yet. If you build a reel in this style and post it, tell us how it did, especially
when it did badly.
