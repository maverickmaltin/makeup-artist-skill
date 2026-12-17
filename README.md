# The Makeup Artist skill

**Turn Claude into your own makeup artist. It shows you any look on your own face before you buy a
single product.** It's completely free, and it's not just one skill. It's 5 of them, and every one
does a different job:

- **Try any look.** From natural to full glam, on your own face, in shades picked for your skin.
- **Copy any celebrity look.** Send a photo of the look, or name a famous one, and it puts that
  makeup on your face. Your face stays yours.
- **The step-by-step tutorial.** Every step for your eyes and your skin, a 10-minute version, and
  pictures of each stage on your own face if you want them.
- **The dupe finder.** The cheapest real dupe for every product, priced today with a link, so you
  get the whole look for a fraction of the price.
- **The honest mirror.** Upload a selfie, and it tells you exactly which part of your makeup is
  making you look older, and what to swap it for.

Free and MIT. No signup, no API key. **Your selfie stays in your chat, and nothing gets spent,
until you say yes.**

## Install in 30 seconds

1. Open the **Claude desktop app** and choose **Code**. Under the message box, keep **Local** picked
   and choose a folder.
2. Paste this in and press Enter:

```
https://github.com/maverickmaltin/makeup-artist-skill
Install this skill, then confirm /try-look works.
```

Just the link and "install this skill" works too. Then start a new Code chat and type `/try-look`.

You need a paid Claude plan (Pro or higher), because the Code tab isn't on the Free plan. It has to
be **Code**: pasting the link into a normal chat doesn't install anything.

### What "install this skill" does

It puts the 5 skill folders in `~/.claude/skills/`, where Claude Code finds your skills in every
session. On a Mac, Linux, or Windows with Git Bash, that's one command, and it doesn't need Git:

```bash
mkdir -p ~/.claude/skills && cd ~/.claude/skills && curl -fsSL https://github.com/maverickmaltin/makeup-artist-skill/archive/refs/heads/main.tar.gz | tar -xz && cp -R makeup-artist-skill-main/skills/* . && rm -rf makeup-artist-skill-main && ls -d try-look celeb-look makeup-tutorial dupe-finder honest-mirror
```

It downloads this repo, copies the 5 skill folders across, deletes the download and lists what's
installed: `try-look`, `celeb-look`, `makeup-tutorial`, `dupe-finder` and `honest-mirror`. To check
the tools work:

```bash
python3 ~/.claude/skills/try-look/look.py list
```

A list that starts `LOOKS` means it worked. Claude, if you're installing this for someone: first
check whether `~/.claude/skills/` already has a folder with one of those 5 names that isn't from
this pack, and ask before replacing it. Then run those two commands, and tell them to type
`/try-look` in a new Code chat, or `/reload-skills` in this one.

After that:

- **New skills show up in a new Code chat.** If typing `/try` shows nothing, start one, or type
  `/reload-skills`.
- **Python 3 runs the tools.** Check with `python3 --version`. On a Mac, if it's missing, a box from
  Apple offers to install it for free. Click Install, wait, and try again.
- **To update**, run the same command again. Your looks, verdicts and shopping lists in
  `~/.claude/makeup-artist/` are left alone.
- **To remove it all**, say "remove the makeup artist skills", or run
  `rm -rf ~/.claude/skills/{try-look,celeb-look,makeup-tutorial,dupe-finder,honest-mirror} ~/.claude/makeup-artist`
  (the last folder holds your skin details, looks and lists: leave it off to keep them).

## The 5 skills

| Command | What it does |
| --- | --- |
| `/try-look` | Reads your selfie for your skin depth, undertone and eye shape, then shows any of 14 looks on your face (natural, clean girl, glass skin, latte, soft glam, red lip, smoky, siren eyes, bridal, full glam and more), in shades picked for you, with what you need. Or four looks at once, from natural to full glam. |
| `/celeb-look` | Breaks a celebrity's makeup down like a makeup artist (skin, cheeks, eyes, brows, lips) from a photo of the look, or a famous look by name, then puts it on your face. It copies the makeup in words, so it never touches your face. |
| `/makeup-tutorial` | The step-by-step for the look you picked: the order, the product and shade, how it goes on and how long it takes, with tips for your eye shape and skin, a short version for busy mornings, and optional pictures of each stage on your face. |
| `/dupe-finder` | For every product in the look (or your own list, or a photo of your makeup bag), finds the original a makeup artist would use and the cheapest dupe that really matches its formula, finish and shade, priced today on a real store page with a link. Then adds up what you save. |
| `/honest-mirror` | Looks at a selfie of your makeup the way a pro would, against 18 habits that add years (powder in the lines, creased concealer, dark lower liner, harsh brows, low blush and more). Tells you which ones it sees, biggest first, what to swap each for and what you can fix for free, and can show you the same selfie with just those swaps. |

See it work first: [a sample `/dupe-finder` run](examples/dupe-finder-sample.md).

## Your first 15 minutes

1. **Install it** (above). One minute.
2. **Take a selfie:** facing a window, phone at eye level, no filter.
3. **Try the looks.** In a new Code chat, drag the selfie in and type `/try-look natural to full
   glam`. With Higgsfield connected, you see four looks on your own face, side by side. Without it,
   you get the prompts to paste into ChatGPT or Gemini with your selfie.
4. **Learn your favourite.** Type `/makeup-tutorial`. You get every step, made for your eyes and
   skin.
5. **Get it for less.** Type `/dupe-finder`. You get the cheapest real dupe for every product, and
   your shopping list.
6. **Next time you do your makeup,** take the same selfie and type `/honest-mirror`.

## Connect Higgsfield (once)

Everything works without it, but with it the pictures get made right inside Claude. Without it, you
get the exact prompt to paste into ChatGPT or Gemini with your selfie.

To connect it, go to [higgsfield.ai/mcp](https://higgsfield.ai/mcp) and click **Add Higgsfield to
Claude**. It opens Claude's add-connector form already filled in: click **Add**, then **Connect**,
and sign in to Higgsfield. (Or add it by hand: click **Plugins** in Claude's left sidebar, then
**Add**, then **Add custom connector**. Name it **Higgsfield**, paste `https://mcp.higgsfield.ai/mcp`
as the URL, click **Continue**, then **Add**, and sign in. On some accounts it's **Customize**, then
**Connectors**, then **+ Add**.) Test it by asking "What is my Higgsfield credit balance?" It needs a
paid Higgsfield plan, and each picture uses a few credits: the skills tell you the cost and wait for
your OK before making one.

## The fine print

**The pictures are previews.** They're made by AI from your selfie. Real products look a little
different on real skin, and the shades are a starting point: swatch on your jawline in daylight
before you buy.

**Your face stays yours.** Every picture is told to add makeup and change nothing else: not your
face, not your skin texture, not your age. If a picture changes your face anyway, the skill says so
and doesn't pass it off as the result. `/celeb-look` never edits a celebrity's photo and never
makes you look like anyone: it copies the makeup, in words.

**Your selfie stays yours.** Claude reads it in your chat, like any photo you send it. It only goes
to Higgsfield if you say yes to making a picture. Use your own selfie, or a friend's who said yes. Pictures are
for adults only.

**The dupes are real.** Every dupe is checked on a live store page on the day you ask, with the
price and a link, and it has to match on formula, finish and shade. Prices change, and dupes match
closely, not exactly, so swatch your foundation and concealer before you buy.

**The honest mirror judges makeup, not faces.** It talks about products and how they're put on,
never your face, skin or age, and it never puts a number of years on anything. If nothing in your
makeup is adding years, it says so.

**Sensitive skin?** Patch-test anything new on your jawline for a day. This is makeup advice, not
medical advice: for acne, rosacea or eczema, see a dermatologist.

**Nothing happens without you.** It gives you links but never buys anything, and no credits get
spent until you say yes to the cost.

**Your files stay yours.** Everything the skills save is in `~/.claude/makeup-artist/`: your skin
details, your last look, your tutorial, your verdict and your shopping list.

**Not made by them.** This isn't affiliated with any makeup brand, store or celebrity, or with
Higgsfield, OpenAI or Google.

## For power users

- **As a plugin**, inside Claude Code: `/plugin marketplace add maverickmaltin/makeup-artist-skill`,
  then `/plugin install makeup-artist@makeup-artist-skill`. Plugin commands get a prefix:
  `/makeup-artist:honest-mirror`.
- **For one project only:** copy the `skills/` folders into that project's `.claude/skills/`.
- **No Claude Code?** Paste any single `SKILL.md` at the top of a chat and it runs as a mode. You
  lose the Python tools.

The three tools run on plain Python 3.9 or newer with nothing else installed:

```bash
python3 skills/try-look/look.py list                       # the 14 looks, natural to full glam
python3 skills/try-look/look.py make --look "soft glam" --undertone warm --depth medium --eyes hooded
python3 skills/try-look/look.py tutorial --minutes 10      # the steps for the last look
python3 skills/honest-mirror/mirror.py checklist           # the 18 habits that add years
python3 skills/dupe-finder/dupes.py example                # the shape of a dupe list
```

## License

MIT. Use it, change it, share it.
