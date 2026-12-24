---
name: proposal-generator
description: Turn call notes, a transcript or a message thread into a client proposal and a finished proposal page. Uses the client's own words, prices exactly as they were said, a plan with dates, a fair exit and one next step, then checks quotes and amounts against the notes. Use when someone says "write a proposal", "make a proposal from this call", "send them an offer", "quote for this client", or gives sales call notes. Optional video header with story-telling-header.
---

# Proposal generator

People say yes when they feel understood and when the way forward is clear. So the first part of the proposal is about
them, and every item in it leads to something they said they want.

## Rules

1. **Nothing invented.** No quote, number, date, result or reference that is not in the notes. If something important is
   missing, ask the user.
2. **A price said on the call is a promise.** Use it exactly. If the user wants another price, ask how they want to
   explain it.
3. **No pressure tricks.** Urgency comes only from the client's own dates. No fake deadlines, no "only two places left".
4. **Nothing gets sent.** You build a page. The user sends it.
5. **Client files stay in `clients/`.** Git ignores that folder. Never put a client page on an open address.

## Steps

### 1. Read everything

Notes, transcript, messages. Save them as `clients/NAME/call-notes.md`. Do not smooth the client's words, because the
check compares them.

### 2. Write down for the user, not for the client

- What they say they want, and what it is really for. The second one often comes in a side remark.
- What worries them, said or hinted.
- What limits them: time, money, people.
- Who else decides, and what that person cares about.
- How they will know that it worked.
- Every number, date and promise that was already said, also by the user.

Show this list to the user in the chat, with the open questions. Do not put it into the proposal.

### 3. Write the proposal

Copy `examples/proposal.json` to `clients/NAME/proposal.json` and replace the content. The parts, in this order:

| Part | Field | How |
|---|---|---|
| Headline | `title`, `highlight`, `subtitle` | The result in the client's world, not the name of your service |
| Four facts | `facts` | Length, goal, price, the client's own date. The price is not hidden |
| In short | `opening` | One paragraph: where they are, where they want to be, what this project does |
| What you told me | `you_said`, `you_said_note` | Three to five quotes, word for word. After each one, what it means for the project. Invite them to correct you |
| Why now | `why_now`, `compare` | Their dates and their numbers. `compare` draws two or more bars |
| How it works | `steps` | Three to five steps in everyday words. Answer their worries here |
| What you get | `deliverables` | Each one ends with "So that ...". If you cannot finish that sentence, take the item out |
| Not included | `not_included` | What they might expect and will not get |
| The plan | `timeline` | One thing at a time. Something they can see within two to four weeks |
| What I need from you | `your_part` | Honest and small. The hours, the people, the files |
| Investment | `investment` | As said on the call. One main option |
| If it does not work out | `fair_exit` | Only what the user really offers. Ask if the notes say nothing |
| What success looks like | `success`, `honest_note` | In their terms. Also say what will still be difficult |
| Next step | `next_step` | One action that takes a minute. Name the second person who decides |
| P.S. | `ps` | One warm, true thought about something they said |

Leave out a field and the part disappears. Delete the example's content completely: nothing about timber homes may stay.

**Style.** Short sentences. The client's vocabulary. "You" more often than "we". No jargon, no superlatives, no
long dashes. A second person who was not on the call must understand every line.

Show the text in the chat and wait for the user's yes before you work on the look.

### 4. Choose the header

- `plain`: nothing needed.
- `photo`: a picture that belongs to the client's world and that the user may use. Name the photographer in `credit`.
- `video`: see `../story-telling-header`. A new video costs money, so give the price and wait for a yes. The result is
  the folder `assets/hero` with `ascent.mp4` and `scene1.jpg` to `scene4.jpg`. Put its path into `folder` (seen from the
  proposal file) and write three headlines into `scenes`. `examples/proposal-with-video.json` shows it.

### 5. Build

```bash
python -X utf8 scripts/build_proposal.py clients/NAME/proposal.json --notes clients/NAME/call-notes.md --output dist/NAME.html
```

When the check reports a problem, correct the proposal. Never change the notes to make the check pass. An amount you
worked out yourself, such as half of the price, goes into `calculated` with the calculation.

### 6. Read it once more as the second decision maker

Someone who was not on the call and looks at the money: is the cost clear and limited, is the risk limited, is it clear
what they get and when? Then look at the page on a phone width and in the print preview, and hand it over with the open
points.
