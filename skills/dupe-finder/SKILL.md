---
name: dupe-finder
description: "Find the cheapest real dupe for every makeup product in a look or a makeup bag: for each product, the original a makeup artist would use and cheaper dupes that match its formula, finish and shade, with today's prices and links checked on the web, the cheapest true match picked, and what the whole look costs both ways. Works on the last look from /try-look or /celeb-look, the swaps from /honest-mirror, a list, or a photo of their products. Use for /dupe-finder, \"find me a dupe\", \"cheaper version of\", \"drugstore alternative\", \"get this look for less\", \"is there a dupe for Charlotte Tilbury\"."
argument-hint: "[a product, a list, or nothing to use your last look]"
---

# /dupe-finder

Half of what a makeup artist knows is which cheap product does the same job as the expensive one.
This skill finds the cheapest real dupe for every product: matched on formula, finish and shade,
priced today, with a link, so the whole look costs a fraction of the price.

## The tool

```bash
python3 "${CLAUDE_SKILL_DIR}/dupes.py" check dupes.json
```

If `${CLAUDE_SKILL_DIR}` isn't filled in, the folder is `~/.claude/skills/dupe-finder/`. It needs
Python 3 and nothing else. `dupes.py example` prints the shape of `dupes.json`. The check makes
sure every dupe has a price and a link, is really cheaper, and isn't just a smaller size. It adds up
the savings and saves the shopping list as `dupes.md` in `~/.claude/makeup-artist/`.

## 1. What to dupe

Take the first of these that applies:

1. **What they name now:** a product, a list, or a photo of their makeup bag. With a photo, read the
   brand and product names off the packaging, and ask about anything you can't read.
2. **The last look** from `/try-look` or `/celeb-look`: the `products` in
   `~/.claude/makeup-artist/look.json`.
3. **The swaps from `/honest-mirror`:** the `buy` list in `~/.claude/makeup-artist/mirror.json`.

Leave out what they already have ("have": true in the file). Ask which country they shop in,
unless they've said or it's in `profile.json`: prices and stores differ. Then save it there as
`"country"`.

## 2. Find each one for real

This needs web search. Without it, say you can't check today's prices, and stop. Never price from
memory: prices change and products get discontinued.

For each product:

1. **The original.** Take the one they named. For a look's product ("apricot coral cream blush"),
   take the well-known one a makeup artist would reach for, in that shade. Check that it exists,
   the shade name, the size, and today's price, on a real store page.
2. **The candidates.** Search "<original> dupe" (beauty editors, Reddit, dupe sites) and take the 2
   or 3 that people agree on. A real dupe matches on all three counts:
   - the same type and formula (cream or powder, liquid or stick);
   - the same finish (matte, satin, dewy, shimmer);
   - a close shade, or the shade that suits the user.
3. **The price.** Price each candidate on a real store page and note the size. Use the brand's own
   site or big beauty and drug stores (Ulta, Sephora, Target, Walmart, Boots, Superdrug). On Amazon,
   only the brand's official storefront: fake makeup is common there. Search results and AI
   summaries often get prices and sizes wrong, so open the store page and use what it says. On
   sale? Use today's price, and put the usual price in `"was"`.
4. **The pick.** Take the cheapest one that truly matches. If the cheapest is known to be worse
   (patchy, the wrong finish), say so and take the next. Two the same price? Take the closer match,
   then the bigger size.
5. **No real dupe?** Say so and keep the original (`"no_dupe": "<why>"`).

The rules: only products you saw on a live page today. Write the exact price you saw and link that
page. Never invent a product, a shade or a price. If a store page won't open, use another store.

## 3. Write dupes.json and run the check

Run `dupes.py example` for the shape and fill it in: today's date in `"checked"`, and in
`"match"`, why the dupe is a real match. In `"also_checked"`, list the other candidates you priced
on a live page, each with its price; for any that was cheaper than your pick, add `"why_not"`. Run
`dupes.py check dupes.json`. Fix anything under `CHECK` (a missing link, a dupe that isn't cheaper,
a smaller size that costs more per ml or gram, a cheaper one skipped without a reason) and run it
again.

## 4. What to hand back

1. **A table:** For · Instead of · Get · Price · You save. Every dupe is linked. Say so when a dupe
   is a much smaller size, or on sale.
2. **The whole-look line**, from the check: what it costs with the originals and with the dupes,
   and what they save. For example: "$142 → $72, you save 49%".
3. **The shopping list:** `~/.claude/makeup-artist/dupes.md`, with tick boxes and links.
4. **One honest line:** dupes match closely, not exactly. The base products (foundation and
   concealer) matter most to get right, so swatch them or read reviews for their shade first.

## Never

Never buy anything, add anything to a cart, or sign in anywhere. Links only: they buy it
themselves.

## The gate

The last line of every run is the question: **want me to look for a cheaper version of anything
here, or is this your list?**
