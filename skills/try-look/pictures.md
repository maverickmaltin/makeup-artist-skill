# Making the pictures

`/try-look`, `/celeb-look`, `/makeup-tutorial` and `/honest-mirror` all make pictures the same way.
Read this before the first one. The tools print the prompts. This is how to turn a prompt and a
selfie into a picture, and how to check it.

## Whose photo

- **Their own selfie, or a friend's who said yes.** If it isn't clear, ask once: "Is this you, or
  someone who's OK with it?"
- **Adults only, for pictures.** If the person looks or says they're under 18, give the advice and
  the steps, but don't make pictures.
- **Never edit a photo of a celebrity**, or of anyone who didn't say yes, and never change a face to
  look like someone else. The makeup changes. The face never does.

## A selfie that works

Facing a window in daylight (no lamp behind them), phone at eye level, face straight on, hair off
the face, no filter or beauty mode. A `.HEIC` from an iPhone: convert it first with
`sips -s format jpeg selfie.HEIC --out selfie.jpg` on a Mac. Get the size for the aspect ratio:
`sips -g pixelWidth -g pixelHeight selfie.jpg`.

## With Higgsfield

Use this when the Higgsfield connector is connected (its tools include `generate_image`,
`media_upload` and `estimate_image_cost`).

1. **Pick the model.** Run `models_explore` with action `list` and type `image`, and take the one
   whose purpose is *an edit of a supplied image that keeps everything else unchanged, including
   faces on real photos*. Check its reference role and aspect ratios with action `get`.
2. **Price it, then ask.** Run `estimate_image_cost` for the number of pictures, then ask: **"Make
   [the pictures] with Higgsfield? It costs about N credits."** Nothing is uploaded or spent until
   they say yes. If Higgsfield asks which balance to pay from (a free allowance or credits), ask
   them that too.
3. **Upload the selfie.** Run `media_upload` with the filename, then
   `curl -X PUT -T selfie.jpg "<upload_url>"` with the content type it gives, then `media_confirm`.
4. **Make it.** Call `generate_image` with these params:
   - the model;
   - the prompt exactly as the tool printed it;
   - `medias`: the selfie's id in the role the model wants;
   - `count` 1;
   - the aspect ratio closest to the selfie;
   - `use_case` `ugc`.

   For several looks on the same selfie (the ladder), use `generate_image_batch`, one item per
   prompt, every item from the original selfie. For a picture that builds on the last one (the
   tutorial stages), pass the last picture's job id as the reference. When a job finishes
   (`jobs_wait`), download the image into the folder they're working in, with the file name the
   skill gives: `curl -fsSL "<image url>" -o look.jpg`.
5. **Look at every picture before you show it.** Check five things:
   - The same person: the same eyes, nose, lips and face shape.
   - Real skin texture.
   - The same hair, clothes and background.
   - Nothing added that isn't in the selfie: no new freckles, moles, lines, glasses or jewellery.
   - Makeup that matches the look.

   If it changed the face, smoothed the skin, slimmed the face, added something, or got the makeup
   wrong, say so plainly. Ask before spending credits on one more try, with "keep the face exactly
   the same" put first in the prompt. Never pass off a picture that changed the face.
6. **Show it side by side.** Run
   `python3 "<try-look folder>/look.py" page selfie.jpg look.jpg --labels "You,Soft glam"`, which
   writes `looks.html` next to the pictures. Open it with `open looks.html` on a Mac, or
   `start looks.html` on Windows.

## Without Higgsfield

Give them the prompt in a code block and say: open ChatGPT or Gemini, upload your selfie, paste
this, and send. Then save the picture in this folder with the file name the skill gave, and drop
it in here. When it arrives, check it the same way (step 5) and make the page (step 6). If they'd
like it done right here next time, point them to the Higgsfield part of the README.

## What to tell them about the pictures

It's a preview, made by AI from their selfie. Real products look a little different on real skin,
and the shades are a starting point: swatch on the jawline in daylight before buying.
