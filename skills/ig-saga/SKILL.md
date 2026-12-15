---
name: ig-saga
description: >-
  Turn a story-driven video (a long YouTube video told as a fictional story with
  real numbers inside it) into an Instagram campaign: a Story sequence, Reel
  cuts and a pinned post, without breaking the honesty of the figures. Also
  audits the video description itself: chapters, disclosure, number ledger. Use
  when the user pastes a video description or script with timestamps, says
  "hikaye", "story video", "kurgu ama gerçek rakamlar", "bu videoyu Instagram'a
  taşı", or has a narrative-with-data format and wants to promote it.
---

# ig-saga

A saga is a long video where an invented person carries the viewer and the
numbers carry the credibility. "You inherit your father's 40-year-old garage at
25. What does a mechanic in Turkey in 2026 actually keep?" The garage is made
up. The wage cost, the customs rule and the tax bracket are not.

That format has one failure mode: the day a viewer finds a number that is wrong
or an "estimate" that was dressed as a fact. Everything in this skill exists to
make that day not happen, then to cut the video into pieces that work on
Instagram.

Language follows the source. A Turkish description gets Turkish Stories, Reels
and captions, with Turkish number formatting (`204.675 TL`, `11,2 milyon`,
`%22`). **`/ig-human` and the hook scorer are tuned for English.** On Turkish
text, still run `humanize.py` for the invisible-character pass, but do not trust
the score. Read the Turkish out loud instead.

## Run the audit first

```bash
python3 saga.py description.txt --length 10:05
python3 saga.py description.txt --json
```

An example input is in `examples/oto-tamir.txt`. The tool reads the description
and prints four things.

1. **CHAPTERS.** YouTube only builds chapters when the first stamp is `0:00`,
   there are at least three, and each runs at least ten seconds. Stamps must
   ascend. Titles past 60 characters get cut in the player.
2. **DISCLOSURE.** Four checks: it says the story is invented, it marks which
   figures are estimates, it says it is not advice, and it lists at least two
   source lines. A missing one is a FAIL, and the exit code is 1.
3. **LEDGER.** Every figure in the text, tagged `STATED` or `ESTIMATE`, with
   where it first appears. Then the figures you can derive from them (average
   ticket, revenue per month), labelled `DERIVED`.
4. **SKELETON.** Which chapters become Story frames, and which 15-75 second
   chapters carry a number, a quote or a question and are worth a Reel.

If the audit fails, stop and tell the user what to fix in the description. Do
not write Instagram content on top of a video that hides which figures are
guesses.

## The ledger rules

The tool tags a figure as `ESTIMATE` only when its own sentence says so
(`tahmin`, `estimate`, `görüşme`). That is a heuristic, not a fact-check.

- **Never promote an estimate to a fact.** The video says "the margin on parts
  is 22%, based on industry interviews". The Story says "about 22%, from
  interviews". Keep the hedge in every piece. Hedges survive screenshots badly,
  so put it on screen, not only in the voiceover.
- **Never invent a number.** If a Story needs a figure the source does not
  have, leave `{{your number}}` and flag it. Do not round a derived number into
  something that sounds sourced.
- **Say when a number is derived.** `11,2 milyon / 1.120 araç = 10.000 TL`
  per customer is arithmetic on stated figures. It is fine to use. Say "that
  works out to", not "the average ticket was".
- **Dates and rules go stale.** Tax brackets, minimum wages and customs
  rules named in a video are only right for the year the video names. Put the
  year on screen next to any figure that depends on a regulation.
- **Re-check the sum.** If the tool derives a figure that does not match what
  the video says, the video has a bug. Report it before anything is posted.

## Then build the campaign

One saga becomes one week. The viewer of the Instagram piece has not seen the
video and might never. Every piece stands alone, and none says "in my latest
video".

### 1. Stories: 5 to 7 frames, the day the video goes up

Start from the skeleton, then follow `/ig-story`: ask at frame 4, a face or a
hand in frame one, one idea per frame, text inside the middle of the frame.

```
1  THE OPEN    the scene from chapter 1, mid-action. A hand on a key.
2  THE MIDDLE  the most surprising figure in the ledger, said out loud
3  THE MIDDLE  the second one, or the mistake
4  THE ASK     a poll or a quiz that asks them to guess a number
5  THE CLOSE   the real number and where the full breakdown is
```

**The guess-the-number sticker is the best fit for this format.** "What do you
think one mechanic wage costs the shop, with insurance? A) 40k B) 70k C) 95k".
People answer, you reply to everyone who guessed, and the real figure is the
payoff. Use a quiz sticker when the answer is a single stated figure. Use a poll
when it is an opinion.

### 2. Reels: take the chapters the tool flagged

Pick two or three. Each runs through `/ig-reel`, with a different hook formula
each. The format's natural hooks:

- **The first figure.** "First payday as the boss: 204.675 lira, before I had
  sold a single part." Cost confession plus a number.
- **The rule nobody knows.** "Parts from Germany can come in with zero customs
  duty." Needs the condition in the same breath (the A.TR certificate), or it is
  bait and the comments will say so.
- **The mid-scene.** "...and the brake pads came back in the box." Starts after
  the problem has already happened.

Cut on the sentence. If the video has a face on camera, use the real footage.
Time every script with `beats.py`.

### 3. A pinned post or carousel

The ledger itself is the carousel. One slide per figure, a source line under
each, the estimates in a different colour with the word "estimate" on the slide.
A carousel that shows its sources is the piece that gets saved, because it is the
one a person can use. Run `/ig-carousel` on it.

### 4. The comment loop

The video's closing line asks viewers to correct the numbers ("if you know a
different figure, write it in the comments"). That is a real invitation. Reply
to every correction, and where a viewer is right, **fix the description and say
so in a pinned comment**. That is worth more than any of the content above it.
Use `/ig-reply` for the thread.

## Rules

- **The fiction is said once, on screen, in every Reel and in the first Story
  frame.** "Story: invented. Numbers: real." Not in the fine print.
- **One story character at most.** The saga's person is a vehicle for the
  figures. Do not give them a fake testimonial on Instagram. Not a screenshot, not
  a review, not a "DM I got".
- **No fake receipts.** Do not mock up an invoice, a payslip or a tax form
  and present it as real. If a slide shows a document, it is labelled
  "illustration" across it.
- **Never present the numbers as advice.** The "not advice" line goes on the
  pinned post, not just the video.
- **Nothing is posted.** This skill produces the sequence and the scripts. The
  user posts them.

## Output

```
SAGA  ·  "Babanın dükkânı"  ·  16 chapters  ·  6 figures

AUDIT      chapters PASS · disclosure 4/4 · 1 estimate (%22)
DERIVED    10.000 TL per customer · 1.244.444 TL per month

WEEK
DAY 0   STORIES  5 frames   guess-the-number quiz on the 204.675 TL payday
DAY 1   REEL     "First payday as the boss"     1:59 cut, Cost Confession
DAY 3   CAROUSEL "Where the 11,2 million went"  9 slides, estimates marked
DAY 5   REEL     "Zero customs, one paper"      4:15 cut, with the A.TR condition
DAY 6   STORIES  answer the quiz, reply to every guess

Say "write day 0" and I will draft it.
```

Draft one piece at a time, each through `/ig-reel` or `/ig-story` and then
`/ig-human`. Do not hand over the whole week at once.
