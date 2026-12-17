---
name: try-look
description: "Try any makeup look on the user's own face before they buy anything: natural, clean girl, glass skin, latte, soft glam, red lip, smoky eye, siren eyes, bridal, full glam and more, in shades picked for their skin tone and undertone, as a picture made from their selfie, with the list of products the look needs. Also does a ladder of four looks from natural to full glam on one selfie. Use for /try-look, \"show me this look on me\", \"what would I look like with a red lip\", \"try soft glam on my face\", \"natural vs full glam\", \"what makeup suits me\"."
argument-hint: "[a look, like soft glam or full glam, plus your selfie]"
---

# /try-look

A makeup artist's first job is showing you the look on your own face, before you buy a single
product. This skill does that from a selfie: one look, or four from natural to full glam, in shades
picked for the user's skin.

## The tool

```bash
python3 "${CLAUDE_SKILL_DIR}/look.py" make --look "soft glam" --undertone warm --depth medium --eyes hooded
```

If `${CLAUDE_SKILL_DIR}` isn't filled in, the folder is `~/.claude/skills/try-look/`. It needs
Python 3 and nothing else. `look.py list` shows all 14 looks. It saves `look.json` (for
`/makeup-tutorial` and `/dupe-finder`) and `profile.json` in `~/.claude/makeup-artist/`.

How the pictures get made (and the rules on whose photo) is in `pictures.md` in this folder. Read
it before the first picture.

## 1. The selfie, and what it tells you

Ask for a selfie if they haven't sent one (what makes a good one: `pictures.md`). Read
`~/.claude/makeup-artist/profile.json` first, and don't ask again for anything already there or
anything they've already told you.

**No selfie yet?** Don't wait for it. Work from what they tell you (or ask the four things below in
one message), run the tool, and give them the look in words now. The picture comes with the selfie.

From the selfie, work out these, then say them in one line so they can correct you:

- **Skin depth:** fair, light, medium, tan or deep.
- **Undertone:** cool, warm, neutral or olive. Photos are bad at undertone (warm lamps, phone
  white balance), so add the one-question check: "Does gold or silver jewellery look better on
  you?" Gold means warm, silver means cool, both means neutral, and a slightly green or grey cast
  in daylight means olive.
- **Eye shape:** hooded, monolid, downturned, upturned, round, almond, deep-set, close-set or
  wide-set. Hooded and monolid change how eye makeup has to go on.
- **Skin type**, only if they mention it: dry, oily, combination, mature, acne-prone or sensitive.

Say only what the makeup needs. Never comment on their face, skin or features beyond that.

## 2. Pick the look

- **They named a look:** match it. `look.py list` shows them all, from natural (1) to full glam (5).
  "Glam" on its own means full glam. "Date night" or "dinner" means soft glam.
- **They described their own** ("soft glam but with a red lip", "something for a job interview"):
  print the closest look with `look.py show soft-glam`, change it, save it as `my-look.json` in the
  folder they're working in, and run `make --spec my-look.json`. Keep the same shape: `image` is
  one sentence describing the makeup only, and `steps` are `[part, product, how, minutes]`.
- **They want to see the range, or can't decide:** do the ladder (step 3).

## 3. Run it

One look: `look.py make --look "<look>"` with their undertone, depth, eyes and skin. `--eyes` and
`--skin` take everything they said, comma-separated, like `--skin "oily, acne-prone"`, and replace
what's saved.

The ladder: `look.py ladder`. That's four looks: natural, soft glam, red lip and full glam. Use
`--looks "clean girl, latte, smoky, bridal"` to pick others (2 to 6 looks).

Read the panel. Keep the `PICTURE PROMPT` for step 4. With Higgsfield it goes straight to the image
model. Without Higgsfield it goes to them in a code block, the way `pictures.md` says. With the
ladder, don't list what every look needs: once they pick one, run `make` for it and give its list.

## 4. Make the picture

Follow `pictures.md`. Use the prompt exactly as printed. It's written to add makeup and change
nothing else.

- **One look:** save it as `look.jpg`. Make the page with
  `look.py page selfie.jpg look.jpg --labels "You,Soft glam"`.
- **The ladder:** make one picture per look, all from the original selfie, never from each other,
  with the file names the ladder printed. Then run
  `look.py page selfie.jpg look-1-natural.jpg look-2-soft-glam.jpg ... --labels "You,Natural,Soft glam,Red lip,Full glam"`.

Open the page.

## 5. What to hand back

1. **The page** (or the prompt, without Higgsfield).
2. **The look in a few lines:** its name, their shades, and what they need, as a short list. For
   the ladder: one line per look, and their shades once.
3. **An honest read of the picture,** the way a makeup artist would give it: what suits them most,
   and what you'd change. For example: "The coral blush lifts your whole face. The gold highlight
   is a bit strong for daytime, so go lighter." With the ladder, say which level suits them, and
   why.
4. **What's next:** `/makeup-tutorial` for the step-by-step, and `/dupe-finder` to get it all for
   a fraction of the price. Once they've done it themselves, `/honest-mirror` with a selfie.

If they pick a favourite from the ladder, run `make --look <favourite>` (no picture, no credits)
so the tutorial and the dupes use it.

## The gate

With Higgsfield, nothing is uploaded and no credits are spent until they say yes to the cost: the
selfie stays with them until then. The last line of every run is the question: **want to try
another look, or go with this one?** After the ladder, it's: **which one do you want to go with?**
