---
name: ig-director
description: >-
  Direct an animated Reel before drawing it. Makes the four decisions a prompt
  usually leaves out (motion, light, camera, sound), writes them down as a
  direction sheet, then builds the shot as an HTML composition and renders a
  1080x1920 MP4 with Hyperframes. Use whenever the user wants an animation,
  motion graphics, an animated or faceless Reel, kinetic text, "make this move",
  "animasyon yap", "hareketli video yap", or says an animation looks cheap,
  flat, generic or AI-made.
---

# ig-director

"Make me an animation" leaves a hundred decisions open, and every one of them
gets filled with the safest answer: everything fades in, at the same speed,
evenly lit, in silence. This skill makes the decisions first and draws second.

Two tools and one finished shot live in this folder.

```bash
python3 sfx.py sounds/ --length 8     # synthesise bed, whoosh, thud, chime
python3 shotcheck.py index.html       # is the direction actually in the file?
```

`starter.html` is a complete 8 second shot with no errors in either check. Read it for
the wiring. Do not reuse its lantern: the subject comes from the user's idea.

## Before you direct

1. Read `~/.claude/instagram/voice.md` if it exists. On-screen words use it.
2. If there is a script, use it. If there is only an idea and it needs spoken
   lines, run `/ig-reel` first. Direction cannot rescue a missing idea.
3. Write on-screen text in the user's language, with its real characters.

## Step 1: the direction sheet

Fill this in and show it **before writing any code**. If a line comes out as
"looks nice" or "dynamic", it is not a decision yet.

```
DIRECTION
the shot:   one sentence. Who or what, and what changes by the end.
subject:    the one thing on screen that acts. Its weight: light, heavy, soft.
motion:     the main move, what warns us it is coming, what is still moving after.
light:      where the brightest point is in each beat, and why the eye goes there.
camera:     starts at, ends at, and the event that makes it move.
sound:      the bed, then one line per hit: time, sound, what it belongs to.
stillness:  the moment nothing moves, and what it sets up.
```

Then the beats, one row each: time, what happens, on-screen text.
Get a yes or a change, then build. If the user has already said to just make
it, print the sheet and keep going.

## Step 2: the four decisions

**Motion.** Things have weight.
- Ease every move. Constant speed is for machines and scrolling backgrounds.
- **Anticipate**: a small move the other way, 0.15 to 0.3s, before a big one.
- **Follow through**: the body stops, the loose parts arrive late and settle.
  Offset each attached part by 0.05 to 0.15s.
- Heavy things start slowly and barely bounce. Light things overshoot.
- Move on arcs, not straight lines. Never start everything on the same frame.

**Light.** The eye goes to the brightest, highest-contrast point.
- One key light per beat. Everything else sits at least a step darker.
- Move attention by moving light: dim the old subject as the new one comes up.
- Text is part of the lighting. The line that matters now is the bright one.

**Camera.** It moves because something happened.
- Write down start, end and reason. No reason means the camera holds still.
- One camera move per beat. Ease both ends.
- Put the world inside one `#camera` element and move that. Keep captions
  outside it, so they stay readable and in the safe zone.

**Sound.** Movement without sound has no weight.
- A quiet bed for the whole shot, then a hit only where something lands.
- Hits start on the frame of the contact, not near it. A whoosh starts with the
  move and peaks in the middle.
- Leave a gap before the biggest hit. Voice always sits on top of the mix.
- Many people watch muted, so the shot has to read without any of this too.

## Step 3: build it

Needs Node 22+, FFmpeg and Hyperframes. If Hyperframes is missing, say so and
ask before installing it.

```bash
npx hyperframes init shot --example blank --resolution portrait --skip-skills --non-interactive
cd shot && npm i gsap && cp node_modules/gsap/dist/gsap.min.js .
python3 {this folder}/sfx.py sounds/ --length 8
```

Then write `index.html`, following `starter.html`:

- One paused GSAP timeline on `window.__timelines["main"]`. The renderer seeks
  it frame by frame, so no `Math.random()`, no `Date.now()`, no infinite repeats
  and no CSS animations.
- Timed elements get `class="clip"`, `data-start` and `data-duration`.
- Mark the light source `data-key-light` and the world wrapper `id="camera"`.
  `shotcheck.py` looks for both.
- Load GSAP, fonts and media from the project folder, not from a URL.
- **Safe zone:** text stays between y=230 and y=1440 and out of the right 230
  pixels. Centred text is safe at 620px wide or less. Hook text is up at frame 1.
  `hyperframes check` uses a stricter bottom edge and may still warn, on the
  starter too. Move the text up if the shot allows it.

For narration, transcribe it with word timings and place the beats on the words.

## Step 4: check it, then look at it

```bash
python3 {this folder}/shotcheck.py index.html
npx hyperframes check
npx hyperframes snapshot --at 0,1,2,3
npx hyperframes render -o reel.mp4
```

Fix every FAIL. **Then open the snapshots and look.** The checks read code, not
pictures. For each frame ask: where does my eye go first, and is that what the
sheet says? Is anything cut off or overlapping? Is the hook readable at frame 0?
Fix what is wrong and look again before showing the user.

Finish with:

```
SHOT READY
file:       reel.mp4, 8.0s, 1080x1920
motion:     the main move, in one line
light:      where it starts -> where it ends
camera:     start -> end, because ...
sound:      bed + N hits
caption:    run /ig-caption next
```

## Rules

- **One subject, one change.** Two ideas are two shots.
- **Stay original.** Direct from principles. Do not rebuild another creator's
  shot, character or branding, even when the user sends it as a reference. Take
  the pacing or the lighting idea and give it a new subject.
- **Never fabricate.** No invented numbers, clients or results on screen. Use
  `{{your number}}` and flag it.
- **Say what you did not check.** You can look at frames, but you cannot hear
  the mix. Tell the user to listen once before posting.
- **Never publish.** The user posts it.
