---
name: makeup-tutorial
description: "The step-by-step tutorial for any makeup look, written for the user's own face: every step in order with the product, the shade, how to apply it and how long it takes, adapted to their eye shape (hooded, monolid and more) and skin type, with a short version for busy mornings, and optional pictures of each stage on their own selfie. Uses the last look from /try-look or /celeb-look, or any look by name. Use for /makeup-tutorial, \"how do I do this look\", \"step by step\", \"teach me soft glam\", \"tutorial for hooded eyes\", \"I'm new to makeup\"."
argument-hint: "[a look, or nothing to use the one you just tried]"
---

# /makeup-tutorial

Seeing a look on your face is one thing. Doing it yourself on a Tuesday morning is another. This
skill gives the step-by-step a makeup artist would talk you through: the order, the product, how
it goes on and how long it takes, adapted to the user's eyes and skin.

## The tool

It uses the look engine from `/try-look`:

```bash
python3 "${CLAUDE_SKILL_DIR}/../try-look/look.py" tutorial --level new --minutes 10
```

If `${CLAUDE_SKILL_DIR}` isn't filled in, it's `~/.claude/skills/try-look/look.py`.

- No `--look`: the last look made with `/try-look` or `/celeb-look` (saved in `look.json`).
- `--look "red lip"`: any look from `look.py list`. `--spec file.json`: their own.
- `--eyes hooded --skin "oily, acne-prone"`: their eyes and skin, everything they said,
  comma-separated. These replace what's saved in `profile.json`. Leave them out to use what's saved.
- `--level new|some|pro` adds the right tips. New to it adds the words, the tools and the day-and-night
  care a beginner needs. `--minutes 15` sets the short version (10 by default).

It saves `tutorial.md` (the steps, ready to print) in `~/.claude/makeup-artist/`.

## 1. Which look, and for whom

If they've already said the look, how much makeup they do, their eyes, their skin and their time,
don't ask anything: run it. If they didn't name a look and one is saved, check in one line: "The
soft glam you tried earlier?" Then ask only what's missing, in one message:

- How much makeup they usually do: new to it, some, or a lot.
- Anything they know about their eyes or skin: hooded eyes, dry skin, sensitive skin. With a
  selfie, you can see the eye shape yourself.

## 2. Run it and hand back the steps

Run the tutorial and turn the panel into something easy to follow on a phone. If they said how
much time they have, lead with the short version, then give the full steps for when there's time.

- **One numbered step per line:** the product (with its shade) in bold, then how it goes on, then
  the minutes. For example: **1. Primer** (2 min): moisturizer and a primer for dry skin, thin
  layers, wait a minute.
- **Their tips in the step where they matter.** The tool puts the eye-shape tip at the eyeshadow
  or liner step and the skin tip at the prep step. Keep them there, shortened to the part that
  changes what they do.
- **The short version:** use the tool's `SHORT ON TIME` list as it is. It keeps the steps that
  make the look (a smoky eye keeps its eyeshadow), at quicker times that add up. If it says the look
  needs longer than they have, even done fast, tell them, and offer a quicker look: natural, clean
  girl or the five-minute face.
- **New to it:** explain each word from `WORDS` in brackets the first time it comes up in a step,
  add the `TOOLS` to what they need, and keep the `DAY AND NIGHT` line.
- **Why eyes first,** when the look does eyes before the base (fallout wipes away clean).
- **What they need**, as a short list, if they don't have it yet. `/dupe-finder` gets it for less.

Keep the panel's wording when it's already plain. Don't add steps the look doesn't have.

## 3. The stages on their face (optional)

Offer it once. With Higgsfield: **"Want to see each stage on your own face? Three pictures, each
built on the one before. It costs about N credits."** (Price it as `pictures.md` says.) Without
Higgsfield, offer the three prompts instead: they're free to use in ChatGPT or Gemini.

After a yes, run `look.py stages` (with the same `--look`/`--spec` if you used one). It prints
three prompts. Make them the way `pictures.md` says, each building on the one before: picture 1
from the selfie, picture 2 from picture 1's job, picture 3 from picture 2's. Save them as
`stage-1.jpg`, `stage-2.jpg` and `stage-3.jpg`. Check each one: the same face, and only that
stage's makeup added. Then make the page with the `PAGE LABELS` the tool printed (a look that does
the eyes first starts with the eyes):
`look.py page selfie.jpg stage-1.jpg stage-2.jpg stage-3.jpg --labels "<page labels>"`.

## The tips that matter most

Use these where they fit. Don't dump them all at once.

- Do it facing a window, with the mirror at eye level.
- Start with less than you think: you can always add more.
- Blend every edge. Edges are what make makeup look like makeup.
- New to it and the look is a 4 or a 5? Practise once on a quiet night before the day.
- **Sensitive skin:** patch-test anything new on the jawline for a day first. Stop if it stings,
  itches or burns.
- Replace mascara every 3 months, and don't share eye products.

## The gate

With Higgsfield, nothing is uploaded and no credits are spent until they say yes to the cost. The
last line of every run is the question: **want to see the stages on your face, or are you ready to try it?**
