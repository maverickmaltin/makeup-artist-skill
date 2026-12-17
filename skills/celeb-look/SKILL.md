---
name: celeb-look
description: "Copy any celebrity's makeup look onto the user's own face: from a photo of the look, or a famous look by name, break the makeup down like a makeup artist (skin, cheeks, eyes, brows, lips), then show it on the user's selfie with the products and the steps. It copies the makeup, never the face. Use for /celeb-look, \"give me Hailey Bieber's makeup\", \"copy this red carpet look\", \"I want Zendaya's makeup from this photo\", \"how do I get this look\" with a photo of someone famous."
argument-hint: "[the celebrity and the look, or a photo of it, plus your selfie]"
---

# /celeb-look

What makeup artists get asked for more than anything: "Can you do this?", with a photo of someone
famous. This skill reads the celebrity's makeup the way a pro would, part by part, and puts it on
the user's face. Their face stays theirs. It copies the makeup, never the person.

## The tool

It uses the look engine from `/try-look`:

```bash
python3 "${CLAUDE_SKILL_DIR}/../try-look/look.py" make --spec celeb-look.json
```

If `${CLAUDE_SKILL_DIR}` isn't filled in, it's `~/.claude/skills/try-look/look.py`. It saves
`look.json`, so `/makeup-tutorial` and `/dupe-finder` pick this look up next. How the pictures get
made: `pictures.md` in the try-look folder. Read it before the first picture.

## 1. Get the look

The best input is a photo of the exact look: a red carpet photo, a screenshot or a saved post.

- **With a photo:** read the makeup in it, and only the makeup.
- **With only a name, for a famous signature look** ("Hailey Bieber's glazed donut skin",
  "Rihanna's red lip"): go from what's widely known about it. If you have web search, check one or
  two articles that break the look down, and say which look you're copying.
- **A specific event you can't verify** ("her look at last night's premiere"), or a name with no
  well-known look: ask for a photo. Don't guess.

## 2. Break it down like a makeup artist

Go part by part, and be specific about colour, placement and finish:

- **Skin:** coverage (sheer to full), finish (matte, satin, dewy, glazed), and where it glows.
- **Cheeks:** the blush colour and where it sits; bronzer or contour and how strong; the highlight
  and where.
- **Eyes:** shadow colours and where they go (lid, crease, outer corner, lower lash line); the liner
  (tightline, thin, winged, smudged, graphic); lashes (natural, mascara, falsies).
- **Brows:** colour, thickness, shape, brushed up or sleek.
- **Lips:** colour, finish (matte, satin, gloss), and the liner (blended, darker, overlined).

Then write `celeb-look.json` in the folder they're working in, in the shape `look.py show soft-glam`
prints:

- `"name"`: short, like "Glazed donut skin".
- `"inspired_by"`: the celebrity's name.
- `"source"`: where the look came from, like "from your photo" or "her signature look".
- `"about"`: one line on the look.
- `"level"`: 1 to 5, natural to full glam.
- `"signature"`: the 2 or 3 parts that make the look what it is, like `["prep", "base", "highlight"]`
  for glazed skin (the glow starts with the skincare), or `["lips", "liner"]` for a red lip and a wing. The tutorial's short version always
  keeps these.
- `"image"`: one sentence that describes the makeup only, with the real colours. Leave out the
  celebrity's name (the tool takes it out anyway) and anything about the face itself: no "make her
  look like", nothing slimmer, lighter, younger or reshaped. The tool refuses those.
- `"steps"`: 6 to 14 steps, each `[part, product, how, minutes]`, in the order you'd do them.
  Parts are prep, prime, base, conceal, set, bronze, cheeks, highlight, brows, shadow, liner,
  lashes, lips and finish.

## 3. Copy it, then check it suits them

Copy the look as she wears it, with her real colours: that's what they asked for. Foundation and
concealer always match the user's own skin (the picture prompt says so).

Then check the other colours against their skin. If one won't work on them (a cool blue-red on very
warm skin, a pale nude on deep skin), say so in one line and offer the adapted version. To make it,
write those colours as slots instead: `{blush}`, `{nude}`, `{red}`, `{bronzer}`, `{highlight}` or
`{neutrals}`. The tool fills in the shade that suits their undertone and depth. Save it as
`celeb-look-adapted.json`, so the original stays. It's their call. If they've already told you a
colour doesn't suit them ("pale pink gloss makes me look ashy"), go straight to the adapted version
and say what you changed.

## 4. Run it and make the picture

Run `look.py make --spec celeb-look.json` with their undertone, depth and eyes. Then make the
picture the way `pictures.md` says, using the `PICTURE PROMPT` the tool printed. Save it as
`celeb-look.jpg`, and make the page:
`look.py page selfie.jpg celeb-look.jpg --labels "You,Glazed donut skin"`.

**The celebrity's photo never goes to the image model.** Only the user's selfie and the written
description do. That's what keeps their face their own.

No Higgsfield? Give them the prompt now, in a code block with the selfie tips, so they can make the
picture whenever they have the selfie. With Higgsfield, wait for the selfie.

## 5. What to hand back

1. **The page** (or the prompt, without Higgsfield).
2. **The breakdown** in five short lines: skin, cheeks, eyes, brows, lips.
3. **What they need**, as a short list.
4. **What's next:** `/makeup-tutorial` for the steps (it uses this look), and `/dupe-finder` to get
   it for a fraction of the price.

## Never

- Never edit the celebrity's own photo, put their face (or anyone's) on the user, or make the user
  look like them. If they ask for that, say what this does instead: her makeup, on your face.
- If they ask to look more like her (her cheekbones, her nose, her face shape), say kindly that this
  copies makeup, not faces. Then say what the makeup can do for their own features: blush and
  highlight placed high lift the cheekbones, and liner shapes the eye. One line, no lecture.
- Never guess a specific look you can't see. Ask for the photo.

## The gate

With Higgsfield, nothing is uploaded and no credits are spent until they say yes to the cost. The
last line of every run is the question: **want it closer to the original, adapted to your skin, or is this the
one?**
