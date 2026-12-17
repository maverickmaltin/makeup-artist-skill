# Sample run: /dupe-finder

A real run of `/dupe-finder` in Claude Code on December 17, 2026, for a made-up person, Dana, who
shops in the US. The prices are what the store pages showed that day. They'll have changed by the
time you read this, which is why the skill checks them live every time you ask.

## What went in

```text
/dupe-finder find me the cheapest dupes for these: Charlotte Tilbury Hollywood Flawless Filter
(shade 4 Medium), Rare Beauty Soft Pinch Liquid Blush in Hope, Too Faced Better Than Sex Mascara,
Laura Mercier Translucent Loose Setting Powder.
```

## What the tool checked

```
DUPES           Dana's list · 4 products · prices checked Dec 17, 2026 (US)
Complexion booster / glow primer
                Charlotte Tilbury Hollywood Flawless Filter, 4 Medium $50 → e.l.f. Halo Glow Liquid Filter, 4 Medium $15 at Ulta · save $35
                Same liquid glow-booster type, dewy soft-focus finish, the most-named dupe across beauty editors and TikTok; 4 Medium is neutral vs Charlotte Tilbury's olive 4 Medium, so swatch it. · 71% less per ml
Liquid blush    Rare Beauty Soft Pinch Liquid Blush, Hope $25 → e.l.f. Camo Liquid Blush, Suave Mauve $8 at Ulta · save $17
                Liquid blush with a dewy finish like Hope; Suave Mauve is mauve pink, the closest of its 12 shades to Hope's nude mauve. · 37% less per ml
Mascara         Too Faced Better Than Sex Volumizing & Lengthening Mascara, Black $29 → L'Oreal Paris Voluminous Lash Paradise Volume Mascara, Blackest Black $13.99 at Ulta · save $15.01
                Same volume-and-length wet mascara with a curved, wavy brush, the dupe most often named for Better Than Sex. Sky High is the same price, but this one has a little more in the tube. · 54% less per ml · picked from 2 priced
Loose setting powder
                Laura Mercier Translucent Loose Setting Powder, Translucent $43 → Wet n Wild Photo Focus Loose Setting Powder, Translucent $5.59 at Ulta · save $37.41
                A loose, translucent setting powder with the same soft matte finish, named the best dupe by beauty editors. · 81% less per g · on sale today, usually $7.99
THE WHOLE LOOK  $147.00 with the originals · $42.58 with the dupes · you save $104.42 (71%)
SAVED           ~/.claude/makeup-artist/dupes.md (your shopping list, with links)
```

## What Claude said

Here's your list with the cheapest real dupes I could find. I checked the prices today (Dec 17,
2026) on Charlotte Tilbury's own site and on Ulta, for the US.

| For | Instead of | Get | Price | You save |
|---|---|---|---|---|
| Glow booster | [Charlotte Tilbury Hollywood Flawless Filter, 4 Medium](https://www.charlottetilbury.com/us/product/hollywood-flawless-filter-shade-4-medium), $50 (30 ml) | [e.l.f. Halo Glow Liquid Filter, 4 Medium](https://www.ulta.com/p/halo-glow-liquid-filter-pimprod2036949?sku=2604925) (Ulta, 1.06 oz) | $15 | $35 |
| Liquid blush | [Rare Beauty Soft Pinch Liquid Blush, Hope](https://www.ulta.com/p/soft-pinch-liquid-blush-pimprod2055883?sku=2647882), $25 (0.25 oz) | [e.l.f. Camo Liquid Blush, Suave Mauve](https://www.ulta.com/p/camo-liquid-blush-pimprod2042954?sku=2617737) (Ulta, 0.13 oz) | $8 | $17 |
| Mascara | [Too Faced Better Than Sex, Black](https://www.ulta.com/p/better-than-sex-volumizing-lengthening-mascara-xlsImpprod5530007), $29 (0.27 oz) | [L'Oreal Voluminous Lash Paradise, Blackest Black](https://www.ulta.com/p/voluminous-lash-paradise-volume-mascara-xlsImpprod16151007?sku=2510037) (Ulta, 0.28 oz) | $13.99 | $15.01 |
| Loose setting powder | [Laura Mercier Translucent Loose Setting Powder](https://www.ulta.com/p/translucent-loose-setting-powder-pimprod2012342?sku=2559917), $43 (1.0 oz) | [Wet n Wild Photo Focus Loose Setting Powder, Translucent](https://www.ulta.com/p/photo-focus-loose-setting-powder-pimprod2007361?sku=2548494) (Ulta, 0.7 oz) | $5.59 | $37.41 |

**The whole look: $147.00 → $42.58. You save $104.42 (71%).**

Things worth knowing:

- The e.l.f. blush comes in a much smaller tube (0.13 oz vs 0.25 oz), so per ml you save about 37%,
  not 68%.
- The Wet n Wild powder is on sale at $5.59 today (usually $7.99), and the jar is smaller (0.7 oz).
- For the mascara, Maybelline Sky High is the same $13.99 at Ulta. I picked the L'Oreal one because
  it has a little more in the tube and a wavy brush closer to Too Faced's.
- Charlotte Tilbury describes its 4 Medium as olive, and e.l.f. describes its 4 Medium as neutral,
  so check swatches or reviews for your skin first.

Your shopping list, with tick boxes and links, is saved at `~/.claude/makeup-artist/dupes.md`.

Dupes match closely, not exactly. The base products matter most, so swatch the glow booster and
the powder, or read reviews for your skin tone, before you buy. (Laura Mercier's Translucent shade
is listed for fair to medium skin.)

Want me to look for a cheaper version of anything here, or is this your list?

## How it was checked

- **Every price came from the store's own page that day:** Charlotte Tilbury's site for the
  Flawless Filter, and Ulta for the rest. Sephora and some of the brands' own sites turned the
  automated visit away, so it used Ulta, a big beauty store, for those.
- **Two pages were opened again separately the same day:** Charlotte Tilbury showed $50 for 30 ml,
  and Ulta showed the Wet n Wild powder at $5.59, on sale from $7.99.
- **Search results got some of it wrong:** a $16 version of the blush, and a "5.9 oz" powder. That's
  why the skill only uses what the store page says.
- **A dupe has to match on formula, finish and shade,** not just price. When the sizes differ, the
  tool works out the saving per ml or gram too, so a small cheap tube can't pass as a bargain.
