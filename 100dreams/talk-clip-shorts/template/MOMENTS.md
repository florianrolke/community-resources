# How to choose a moment

A talk short is one moment of a longer talk that works on its own: someone who never saw the talk understands it,
feels it, and hears the speaker finish the thought. Choosing the moment is most of the work. The edit only makes a
good moment easy to watch.

## The rules

1. **Self-contained.** The moment needs nothing from before it. No "as I said", no "that's why", no "she" without a
   name, no answer to a question the viewer never heard. If the first sentence leans on something earlier, start
   earlier or pick another moment.
2. **A strong first sentence.** The first words carry the hook, because the viewer decides in the first two seconds.
   A claim, a picture or a question: "It's impossible to make something successful on your own." "Money is just
   fuel for your car." Not "So, um, yeah, another thing is...".
3. **A finished last thought.** The moment ends where the speaker lands the point, in the pause after it:
   "We are stronger together." "Start small." Never in the middle of a sentence, and never on a sentence that opens a
   new thought.
4. **18 to 32 seconds of speech.** Shorter rarely carries a full thought; longer loses people. The end card adds
   3.6 s.
5. **At most 2 jump cuts.** A jump cut removes a pause, a filler, an aside or a stretch with burned-in text. Hide it
   where the picture changes anyway (a camera cut, or a new framing on a single-camera video), so it reads as a cut.
6. **Never cut so that the meaning changes.** Read the kept words alone, without the removed ones, and ask: would
   the speaker say this is what they meant? If the answer is not a plain yes, keep the words in, move the jump, or
   choose another moment.
7. **The speaker's real words, in order.** Segments stay in the order they were spoken. No sentence moves, no word is
   added, no voice is generated. The captions say exactly what is heard.

## The lesson from the example project

One of the six Simon Squibb shorts was rejected for rule 6. Its jump cut removed this sentence from his story of
surviving on his own at 15:

> "I somehow started a business, a gardening company. And somehow, a lot of people helped me along the way."

It was skipped because a line of burned-in text sat over it, not to change anything. But without "a lot of people
helped me along the way", the short said that he pushed through alone. In another short of the same set, from his
stage talk, he says the opposite: "Everything I've ever built, I did with help." The cut turned his story into a
story he does not tell, and the short was rejected.

The test that catches this: write down every removed sentence next to the kept ones, and check that the removed part
is a pause, a filler, an aside, or a repeat of what is kept. A removed sentence that adds a fact, a person, a doubt or
a "but" is not removable.

## How to find candidates

1. Transcribe the whole talk fast (`scripts/transcribe_words.py ... --model small.en`) and read the `.txt` with its
   times. Mark every sentence that could open a short (rule 2) and every sentence that lands a point (rule 3).
2. Look at the picture: a contact sheet of the talk (`scripts/sheet.py video ... 10`) shows where the cameras are
   good. A strong moment on an extreme wide shot, where the speaker is a speck, cannot be cropped to 9:16.
3. On edited videos (a channel's own talking-head videos), find burned-in text and inserts first
   (`scripts/detect_overlays.py`). A window that shows any of it either moves, or gets a jump cut placed on the
   speaker's own edit cut, with nothing from the covered stretch kept.
4. Fill in a shortlist like the one below, choose, then transcribe the chosen window again with `--model large-v3`
   for exact word times.

| # | Window (source) | First sentence | Last sentence | Speech | Theme | Footage | Jumps and what they remove | Verdict |
|---|---|---|---|---|---|---|---|---|
| A | 0:20.8 to 0:47.5 | "..." | "..." | 26.7 s | asking for help | 5 s wide, then a 21 s medium close-up | none | chosen |
| B | 3:45.1 to 4:17.8 | "..." | "..." | 32.7 s | purpose over money | mostly wide from the audience | one pause | runner-up: weak footage |
| C | 5:25.3 to 5:58.0 | "..." | "..." | 29 s | ... | 22 s of an extreme wide shot | none | rejected: the speaker is a speck in 9:16 |
| D | 12:49.3 to 13:36.1 | "..." | "..." | 47 s | a story | good close-up, then extreme wide | 3 or more | rejected: too long, too many cuts |

Write the shortlist before you open the builder, and keep it: it is how you explain later why a moment was chosen.

## Several shorts from one talk

Give each short a different angle (finding a dream, getting help, purpose over money), a different first sentence
and a different title. Check them side by side: if two of them land on the same point, keep the stronger one.
