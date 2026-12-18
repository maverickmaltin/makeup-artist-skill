#!/usr/bin/env python3
"""The look engine for the Makeup Artist skills.

  look.py list                          every look, from natural to full glam
  look.py show soft-glam                one look as JSON (copy its shape to write your own)
  look.py make --look "soft glam" --undertone warm --depth medium --eyes hooded
  look.py make --spec my-look.json      a celebrity or custom look, written in the same shape
  look.py ladder                        four looks for one selfie, from natural to full glam
  look.py tutorial                      the step-by-step for the last look (or --look / --spec)
  look.py stages                        three picture prompts: skin, then eyes and cheeks, then lips
  look.py page you.jpg look.jpg         a side-by-side page of the pictures

Saves to ~/.claude/makeup-artist/ (or $MUA_HOME). Python 3, nothing else to install.
"""
import argparse
import html
import json
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "looks.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)
LOOKS, SHADES, EYES, SKIN = DATA["looks"], DATA["shades"], DATA["eyes"], DATA["skin"]

LEVELS = {1: "barely there", 2: "fresh", 3: "polished", 4: "statement", 5: "full glam"}
CATS = {"prep": "PREP", "prime": "PRIMER", "base": "BASE", "conceal": "CONCEALER", "set": "POWDER",
        "bronze": "BRONZER", "cheeks": "BLUSH", "highlight": "HIGHLIGHT", "brows": "BROWS",
        "shadow": "EYESHADOW", "liner": "LINER", "lashes": "LASHES", "lips": "LIPS", "finish": "SET IT"}
CAT_WORDS = {"primer": "prime", "foundation": "base", "skin": "base", "tint": "base", "concealer": "conceal",
             "powder": "set", "setting powder": "set", "bronzer": "bronze", "contour": "bronze",
             "blush": "cheeks", "cheek": "cheeks", "highlighter": "highlight", "brow": "brows",
             "eyeshadow": "shadow", "eye shadow": "shadow", "eyes": "shadow", "eyeliner": "liner",
             "mascara": "lashes", "lash": "lashes", "lip": "lips", "lipstick": "lips",
             "setting spray": "finish", "spray": "finish", "skincare": "prep", "moisturizer": "prep",
             "gloss": "lips", "lip gloss": "lips", "lip liner": "lips", "false lashes": "lashes",
             "falsies": "lashes", "glow": "highlight"}
INVISIBLE = {"prep", "prime", "finish"}
STAGE = {"prep": 1, "prime": 1, "base": 1, "conceal": 1, "set": 1, "brows": 1,
         "bronze": 2, "cheeks": 2, "highlight": 2, "shadow": 2, "liner": 2, "lashes": 2,
         "lips": 3, "finish": 3}
QUICK = ["base", "conceal", "lashes", "lips", "cheeks", "brows", "bronze", "liner", "shadow",
         "highlight", "set", "prep", "prime", "finish"]
STAGE_EYES_FIRST = {"prep": 1, "prime": 1, "shadow": 1, "liner": 1, "lashes": 1,
                    "base": 2, "conceal": 2, "set": 2, "brows": 2, "bronze": 2, "cheeks": 2, "highlight": 2,
                    "lips": 3, "finish": 3}
QUICK_MIN = {"base": 2, "liner": 2, "shadow": 2}   # a quick version of anything else takes about a minute
QUICK_HINT = [("shadow", "one or two eyeshadow shades"), ("lashes", "one coat of mascara and no false lashes"),
              ("base", "base only where you need it"), ("brows", "tinted brow gel instead of pencil"),
              ("lips", "one lip product")]
WORDS = [("transition shade", "a soft matte shade a little darker than your skin, blended into the crease "
                              "first so the darker colour fades out with no hard edge"),
         ("crease", "the fold between the eyelid and the brow bone (no fold? about a third of the way up the lid)"),
         ("waterline", "the wet inner rim of the eyelid, just inside the lashes"),
         ("tightline", "liner pushed into the roots of the top lashes, from underneath"),
         ("kohl", "a soft, smudgy eye pencil"),
         ("t-zone", "the forehead, nose and chin, where skin gets shiniest"),
         ("fallout", "eyeshadow powder that drops onto the cheeks"),
         ("strip lashes", "false lashes on a thin band, glued along the lash line"),
         ("cluster lashes", "small bunches of false lashes, placed one by one"),
         ("spoolie", "a brush like a mascara wand, for brows"),
         ("windshield-wiper", "brushing side to side, like a car's wipers"),
         ("cupid's bow", "the dip in the middle of the top lip")]
SHADE_LABEL = {"blush": "blush", "nude": "lips", "red": "red", "bronzer": "bronzer",
               "highlight": "highlight", "neutrals": "eyes"}

DEPTHS = {"fair": ["fair", "pale", "porcelain", "very fair", "very light", "ivory"],
          "light": ["light", "light medium", "beige"],
          "medium": ["medium", "mid", "medium light"],
          "tan": ["tan", "tanned", "medium tan", "medium deep", "medium dark", "caramel", "golden brown"],
          "deep": ["deep", "dark", "rich", "very dark", "very deep", "ebony", "espresso", "deep brown",
                   "dark brown"]}
UNDERTONES = {"cool": ["cool", "pink", "pinkish", "rosy", "blue", "silver"],
              "warm": ["warm", "yellow", "golden", "peach", "peachy", "gold"],
              "neutral": ["neutral", "both", "mixed", "not sure", "unsure", "dont know"],
              "olive": ["olive", "green", "greenish"]}
EYE_WORDS = {"hooded": ["hooded", "hoods", "hooding"], "monolid": ["monolid", "monolids", "mono lid"],
             "downturned": ["downturned", "down turned", "droopy"], "upturned": ["upturned", "up turned"],
             "round": ["round"], "almond": ["almond"], "deep-set": ["deep set", "deepset"],
             "close-set": ["close set", "closeset"], "wide-set": ["wide set", "wideset"]}
SKIN_WORDS = {"dry": ["dry", "flaky", "dehydrated"], "oily": ["oily", "shiny", "greasy"],
              "combination": ["combination", "combo", "oily t zone"],
              "mature": ["mature", "older", "fine lines", "wrinkles", "50+", "60+"],
              "acne-prone": ["acne", "acne prone", "breakouts", "breakout", "breaks out", "break out",
                             "spots", "blemishes", "pimples"],
              "sensitive": ["sensitive", "rosacea", "eczema", "reactive"], "normal": ["normal"]}
EYE_PICTURE = {
    "hooded": "They have hooded eyes: keep any eyeshadow visible above the natural crease with their "
              "eyes open, and keep any liner thin and lifted.",
    "monolid": "They have monolids: blend the eyeshadow as a gradient, deepest at the lash line, so "
               "it shows with their eyes open.",
    "downturned": "Lift the outer corners of the eyes: angle the eyeshadow and any liner up and out.",
}
# The keep list names no feature the person may not have ("freckles", "a tattoo"): image models tend to
# add what a prompt names. In December 2026 a keep list that named tattoos put one on a bare arm.
KEEP = ("Keep everything else exactly the same: the same person, face shape and features, eye shape "
        "and eye colour, nose, lip shape, skin tone, real skin texture and pores, any marks and lines "
        "their skin already has (and no new ones), hair, clothes, any glasses or jewellery they already "
        "have on, pose, expression, background, lighting, camera angle and image quality. "
        "Only add the makeup: don't slim, reshape, smooth, retouch or de-age the face, and any "
        "foundation matches their real skin tone exactly. It should look like a real, unfiltered "
        "photo of the same person wearing makeup done well by a professional makeup artist.")
NOT_MAKEUP = ["look like", "her face", "his face", "their face", "lighter skin", "whiter skin",
              "skin whitening", "lighten the skin", "lighten their skin", "eye colour", "eye color",
              "coloured contacts", "colored contacts", "slimmer", "thinner face", "younger", "botox",
              "filler", "nose job"]


def norm(s):
    s = (s or "").lower().replace("-", " ").replace("_", " ").replace("'", "")
    s = s.replace("smokey", "smoky")
    return re.sub(r"\s+", " ", s).strip()


def has_word(word, text):
    return re.search(r"(^|[^a-z0-9])%s($|[^a-z0-9])" % re.escape(word), text) is not None


def pick_one(value, table, what):
    v = norm(value)
    for key, words in table.items():
        if v == key or v in [norm(w) for w in words]:
            return key
    for key, words in table.items():
        for w in sorted(words, key=len, reverse=True):
            if has_word(norm(w), v):
                return key
    sys.exit("I don't know the %s '%s'. Use one of: %s." % (what, value, ", ".join(table)))


def pick_many(value, table, what):
    v = norm(value)
    if v in ("", "none", "no", "not sure", "dont know", "normal eyes"):
        return []
    found = []
    for key, words in table.items():
        if any(has_word(norm(w), v) for w in [key] + words) and key not in found:
            found.append(key)
    if not found:
        sys.exit("I don't know the %s '%s'. Use any of: %s." % (what, value, ", ".join(table)))
    return found


def home(out=None):
    return out or os.environ.get("MUA_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "makeup-artist")


def tilde(path):
    h = os.path.expanduser("~")
    return "~" + path[len(h):] if path.startswith(h + os.sep) else path


def save(name, text, out=None):
    d = home(out)
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path


def load(name, out=None):
    path = os.path.join(home(out), name)
    if not os.path.exists(path):
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except ValueError:
        return None


def person(a):
    """Undertone, depth, eyes and skin: from the flags, else the saved profile, else a stated guess."""
    saved = load("profile.json", a.out) or {}
    p, guessed = {}, []
    p["undertone"] = pick_one(a.undertone, UNDERTONES, "undertone") if a.undertone else saved.get("undertone")
    p["depth"] = pick_one(a.depth, DEPTHS, "skin depth") if a.depth else saved.get("depth")
    p["eyes"] = pick_many(a.eyes, EYE_WORDS, "eye shape") if a.eyes is not None else saved.get("eyes", [])
    p["skin"] = pick_many(a.skin, SKIN_WORDS, "skin type") if a.skin is not None else saved.get("skin", [])
    if not p["undertone"]:
        p["undertone"] = "neutral"
        guessed.append("undertone")
    if not p["depth"]:
        p["depth"] = "medium"
        guessed.append("depth")
    keep = dict(saved)
    keep.update({k: v for k, v in p.items() if k not in guessed})
    keep["updated"] = date.today().isoformat()
    save("profile.json", json.dumps(keep, indent=2) + "\n", a.out)
    return p, guessed


def shades_for(p):
    return {k: SHADES[k][p["undertone"]][p["depth"]] for k in SHADES}


def slots(text):
    return re.findall(r"\{(\w+)\}", text)


def fill(text, sh):
    text = re.sub(r"\{(\w+)\}", lambda m: sh.get(m.group(1), m.group(1)), text)
    return re.sub(r"\b([Aa]) (?=[aeiouAEIOU])", r"\1n ", text)


def cap(text):
    return text[:1].upper() + text[1:]


def find_look(q):
    v = norm(q)
    if not v:
        return None
    for key, L in LOOKS.items():
        if v in (norm(key), norm(L["name"])) or v in [norm(x) for x in L["aka"]]:
            return key
    best = None
    for key, L in LOOKS.items():
        for x in [key, L["name"]] + L["aka"]:
            x = norm(x)
            if has_word(x, v) and (best is None or len(x) > best[1]):
                best = (key, len(x))
    return best[0] if best else None


def catalogue_look(name):
    key = find_look(name)
    if not key:
        sys.exit("No look called '%s'. Run `look.py list` to see them all, or write your own with --spec." % name)
    look = dict(LOOKS[key])
    look["key"] = key
    look["minutes"] = sum(st[3] for st in look["steps"])
    return look


def spec_look(path):
    try:
        with open(path, encoding="utf-8") as f:
            s = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit("Can't read the look file %s: %s" % (path, e))
    for k in ("name", "image", "steps"):
        if not s.get(k):
            sys.exit("The look file needs '%s'. Copy the shape from `look.py show soft-glam`." % k)
    steps = []
    for st in s["steps"]:
        if not isinstance(st, list) or len(st) < 3:
            sys.exit('Each step is [part, product, how, minutes], like ["lips", "Red lipstick", "Line, then fill", 2].')
        cat = norm(str(st[0]))
        cat = CAT_WORDS.get(cat, cat)
        if cat not in CATS:
            sys.exit("Unknown part '%s'. Use one of: %s." % (st[0], ", ".join(CATS)))
        try:
            mins = max(1, int(round(float(st[3])))) if len(st) > 3 else 2
        except (TypeError, ValueError):
            mins = 2
        steps.append([cat, str(st[1]).strip(), str(st[2]).strip(), mins])
    image, notes = str(s["image"]).strip(), []
    who = str(s.get("inspired_by") or "").strip()
    if who:
        names = [who] + [w for w in re.split(r"\s+", who) if len(w) > 3]
        before = image
        for n in names:
            image = re.sub(r"(?i)\b%s(['’]s)?\b" % re.escape(n), "", image)
        image = re.sub(r"\s{2,}", " ", re.sub(r"\s+([,.:;])", r"\1", image)).strip(" ,:;")
        if image != before:
            notes.append("Took %s's name out of the picture prompt, so the picture changes your makeup, not your face." % who)
    low = image.lower()
    bad = [b for b in NOT_MAKEUP if b in low]
    if bad:
        sys.exit("The picture description should only describe makeup. Take out: %s." % ", ".join(bad))
    try:
        level = min(5, max(1, int(s.get("level", 3))))
    except (TypeError, ValueError):
        level = 3
    sig = []
    for part in s.get("signature") or []:
        cat = norm(str(part))
        cat = CAT_WORDS.get(cat, cat)
        if cat not in CATS:
            sys.exit("Unknown part '%s' in signature. Use one of: %s." % (part, ", ".join(CATS)))
        if cat not in sig:
            sig.append(cat)
    look = {"key": "custom", "name": str(s["name"]).strip(), "about": str(s.get("about", "")).strip(),
            "image": image, "steps": steps, "level": level, "signature": sig,
            "minutes": sum(x[3] for x in steps), "inspired_by": who, "source": str(s.get("source", "")).strip()}
    return look, notes


def picture_prompt(look, sh, p, intensity=None):
    desc = fill(look["image"], sh)
    if intensity == "soft":
        desc = "a softer, sheerer version of " + desc
    elif intensity == "bold":
        desc = "a bolder, more intense version of " + desc
    text = "Edit this photo to show the person in it wearing %s." % desc.rstrip(".")
    if any(st[0] in ("shadow", "liner") for st in look["steps"]):
        extra = [EYE_PICTURE[e] for e in p["eyes"] if e in EYE_PICTURE]
        if extra:
            text += " " + " ".join(extra)
    return text + " " + KEEP


def products(look, sh):
    seen, out = set(), []
    for st in look["steps"]:
        item = cap(fill(st[1], sh))
        if item.lower() not in seen:
            seen.add(item.lower())
            out.append(item)
    return out


def used_shades(look, sh):
    text = look["image"] + " " + " ".join(st[1] + " " + st[2] for st in look["steps"])
    keys = []
    for k in slots(text):
        if k not in keys and k in sh:
            keys.append(k)
    return [(SHADE_LABEL.get(k, k), sh[k]) for k in keys]


def who_line(p, guessed):
    bits = ["%s undertone" % p["undertone"], "%s skin" % p["depth"]]
    bits += ["%s eyes" % e for e in p["eyes"]] + ["%s skin" % s for s in p["skin"] if s != "normal"]
    return " · ".join(bits) + (" (guessed)" if guessed else "")


def row(label, text=""):
    return "%-16s%s" % (label, text)


def rows(label, items):
    out = []
    for i, item in enumerate(items):
        out.append(row(label if i == 0 else "", item))
    return out


def level_text(look):
    return "%d of 5 (%s)" % (look["level"], LEVELS.get(look["level"], ""))


def last_look(a):
    """The look for tutorial/stages: --look, --spec, or the one saved by the last `make`."""
    notes = []
    if a.spec:
        look, notes = spec_look(a.spec)
    elif a.look:
        look = catalogue_look(a.look)
    else:
        rec = load("look.json", a.out)
        if not rec or "look" not in rec:
            sys.exit("No look saved yet. Pick one with --look (see `look.py list`), or make one first.")
        look = rec["look"]
    return look, notes


# ---------------------------------------------------------------- commands

def cmd_list(a):
    print(row("LOOKS", "from natural (1) to full glam (5)"))
    order = sorted(LOOKS.items(), key=lambda kv: (kv[1]["level"], kv[1]["minutes"]))
    for key, L in order:
        print("%d  %-18s %3d min  %s" % (L["level"], L["name"], L["minutes"], L["about"]))
    print()
    print("Say any of these, or describe your own (\"soft glam with a red lip\") and write it as a --spec.")


def cmd_show(a):
    look = catalogue_look(a.name)
    out = {"name": look["name"], "about": look["about"], "level": look["level"], "signature": look["signature"],
           "image": look["image"], "steps": look["steps"]}
    print(json.dumps(out, indent=2, ensure_ascii=False))


def cmd_make(a):
    if a.spec:
        look, notes = spec_look(a.spec)
    elif a.look:
        look, notes = catalogue_look(a.look), []
    else:
        sys.exit("Say which look: --look \"soft glam\" (see `look.py list`), or --spec my-look.json.")
    p, guessed = person(a)
    sh = shades_for(p)
    prompt = picture_prompt(look, sh, p, a.intensity)
    need = products(look, sh)
    shades = used_shades(look, sh)
    rec = {"made": date.today().isoformat(), "look": look, "person": p, "intensity": a.intensity,
           "shades": dict(shades), "products": need, "picture_prompt": prompt}
    path = save("look.json", json.dumps(rec, indent=2, ensure_ascii=False) + "\n", a.out)

    out = [row("LOOK", "%s · %s · about %d min" % (look["name"], level_text(look), look["minutes"]))]
    if look.get("inspired_by"):
        src = " (%s)" % look["source"] if look.get("source") else ""
        out.append(row("INSPIRED BY", look["inspired_by"] + src))
    if look.get("about"):
        out.append(row("WHAT IT IS", look["about"]))
    out.append(row("FOR", who_line(p, guessed)))
    if shades:
        out.append(row("YOUR SHADES", " · ".join("%s: %s" % s for s in shades)))
    out += rows("WHAT YOU NEED", need)
    if any(st[0] in ("shadow", "liner") for st in look["steps"]):
        out += rows("YOUR EYES", [EYES[e] for e in p["eyes"] if EYES.get(e) and e != "almond"])
    out += rows("YOUR SKIN", [SKIN[s] for s in p["skin"] if SKIN.get(s)])
    for n in notes:
        out.append(row("NOTE", n))
    if guessed:
        out.append(row("NOTE", "I guessed your %s. Tell me yours and the shades get more exact."
                       % " and ".join("skin depth" if g == "depth" else g for g in guessed)))
    out.append(row("SAVED", tilde(path)))
    out.append("")
    out.append("PICTURE PROMPT")
    out.append(prompt)
    print("\n".join(out))


def cmd_ladder(a):
    names = [x.strip() for x in (a.looks or "natural, soft glam, red lip, full glam").split(",") if x.strip()]
    if not 2 <= len(names) <= 6:
        sys.exit("A ladder is 2 to 6 looks.")
    p, guessed = person(a)
    sh = shades_for(p)
    looks = [catalogue_look(n) for n in names]
    items, out = [], [row("LADDER", "%d looks on one selfie, from %s to %s"
                          % (len(looks), looks[0]["name"].lower(), looks[-1]["name"].lower()))]
    for i, L in enumerate(looks, 1):
        fname = "look-%d-%s.jpg" % (i, L["key"])
        items.append({"name": L["name"], "key": L["key"], "file": fname,
                      "picture_prompt": picture_prompt(L, sh, p, None)})
        out.append("%d  %-18s %s · %d min   save as %s" % (i, L["name"], level_text(L), L["minutes"], fname))
    out.append(row("FOR", who_line(p, guessed)))
    shade_list = []
    for L in looks:
        for s in used_shades(L, sh):
            if s not in shade_list:
                shade_list.append(s)
    if shade_list:
        out.append(row("YOUR SHADES", " · ".join("%s: %s" % s for s in shade_list)))
    if guessed:
        out.append(row("NOTE", "I guessed your %s. Tell me yours and the shades get more exact."
                       % " and ".join("skin depth" if g == "depth" else g for g in guessed)))
    out.append(row("HOW", "Make every picture from the same original selfie, not from each other."))
    path = save("ladder.json", json.dumps({"made": date.today().isoformat(), "person": p, "looks": items},
                                          indent=2, ensure_ascii=False) + "\n", a.out)
    out.append(row("SAVED", tilde(path)))
    for i, it in enumerate(items, 1):
        out.append("")
        out.append("PROMPT %d (%s)" % (i, it["name"]))
        out.append(it["picture_prompt"])
    print("\n".join(out))


def signature(look):
    """The parts that make the look what it is. A look file can name them; otherwise the two
    longest steps you can see in a photo."""
    sig = [c for c in look.get("signature") or [] if c in CATS]
    if sig:
        return sig
    seen = [st for st in look["steps"] if st[0] not in INVISIBLE and st[0] not in ("conceal", "set")]
    return [st[0] for st in sorted(seen, key=lambda st: -st[3])[:2]]


def quick_steps(look, steps, minutes, must=()):
    """The short version: the look's signature parts always (about half their time, 2 min at
    least), then the steps that matter most, done quick (QUICK_MIN), while there's time. Returns
    [(index, quick minutes)] in tutorial order, the total, and the signature's own minimum."""
    sig = signature(look)
    chosen, used = {}, 0
    for i, st in enumerate(steps):
        if st[0] in sig:
            chosen[i] = min(st[3], max(2, (st[3] + 1) // 2))
            used += chosen[i]
        elif i in must:
            chosen[i] = 1
            used += 1
    floor = used
    for cat in QUICK:
        for i, st in enumerate(steps):
            t = min(st[3], QUICK_MIN.get(cat, 1))
            if st[0] == cat and i not in chosen and used + t <= minutes:
                chosen[i] = t
                used += t
    return sorted(chosen.items()), used, floor


def base_tip(product, p):
    low = product.lower()
    if "oily" in p["skin"] and ("satin" in low or "dewy" in low) and "matte" not in low:
        return "For your oily skin: the long-wear matte or soft-matte version."
    if "dry" in p["skin"] and "matte" in low and "satin" not in low:
        return "For your dry skin: a satin or hydrating version instead."
    if "mature" in p["skin"] and "full-coverage" in low:
        return "For mature skin: thin layers of a satin one sit better than full coverage."
    return None


def cmd_tutorial(a):
    look, notes = last_look(a)
    p, guessed = person(a)
    sh = shades_for(p)
    steps = [[st[0], cap(fill(st[1], sh)), fill(st[2], sh), st[3]] for st in look["steps"]]
    total = sum(st[3] for st in steps)
    eye_tip = " ".join(EYES[e] for e in p["eyes"] if EYES.get(e) and e != "almond")
    skin_tip = " ".join(SKIN[s] for s in p["skin"] if SKIN.get(s))
    tips = {}
    if skin_tip:
        at = next((i for i, st in enumerate(steps) if st[0] in ("prep", "prime", "base")), 0)
        tips.setdefault(at, []).append(skin_tip)
    if eye_tip:
        at = next((i for i, st in enumerate(steps) if st[0] in ("shadow", "liner")), None)
        if at is not None:
            tips.setdefault(at, []).append(eye_tip)
    for i, st in enumerate(steps):
        if st[0] == "base" and base_tip(st[1], p):
            tips.setdefault(i, []).append(base_tip(st[1], p))
            break
    if p["depth"] == "deep":
        at = next((i for i, st in enumerate(steps) if st[0] == "set" and "powder" in st[1].lower()), None)
        if at is not None:
            tips.setdefault(at, []).append("On deep skin: a translucent powder made for deep skin, or a tinted "
                                           "one. Some white powders flash white in photos.")

    out = [row("TUTORIAL", "%s · %d steps · about %d min" % (look["name"], len(steps), total)),
           row("FOR", who_line(p, guessed)), ""]
    md = ["# %s: step by step" % look["name"], "",
          "About %d minutes · for %s" % (total, who_line(p, guessed)), "",
          "**You need:** " + "; ".join(products(look, sh)) + ".", ""]
    for i, st in enumerate(steps):
        out.append("%2d  %-12s%s · %d min" % (i + 1, CATS[st[0]], st[1], st[3]))
        out.append("%-16s%s" % ("", st[2]))
        md.append("%d. **%s** (%d min): %s. %s" % (i + 1, CATS[st[0]].capitalize(), st[3], st[1], st[2]))
        for t in tips.get(i, []):
            out.append("%-16s%s" % ("", t))
            md.append("   - %s" % t)
    out.append("")
    budget = a.minutes or 10
    if total > budget:
        must = set()
        if "oily" in p["skin"] and "shadow" in signature(look):
            must = {i for i, st in enumerate(steps) if "eyelid primer" in st[1].lower()}
        chosen, used, floor = quick_steps(look, steps, budget, must)
        parts = ["%d %s %d min" % (i + 1, CATS[steps[i][0]].lower(), t) for i, t in chosen]
        sig = signature(look)
        cats = {steps[i][0] for i, _ in chosen if steps[i][0] not in sig or steps[i][0] == "shadow"}
        hints = [h for c, h in QUICK_HINT if c in cats]
        oily = " On oily lids, keep the eyelid primer: it stops the shadow creasing." if must else ""
        if floor > budget:
            head = "%s needs about %d minutes even done fast. That version, in this order:" % (look["name"], used)
        else:
            head = "about %d minutes, in this order, each step quicker and lighter:" % used
        out.append(row("SHORT ON TIME", head))
        out.append(row("", " · ".join(parts)))
        if hints or oily:
            out.append(row("", (("Quicker: %s." % ", ".join(hints)) if hints else "") + oily))
        md += ["", "**Short on time (about %d min):** %s.%s" % (
            used, ", ".join("step %d %s (%d min)" % (i + 1, CATS[steps[i][0]].lower(), t) for i, t in chosen),
            ((" Quicker: %s." % ", ".join(hints)) if hints else "") + oily)]
    order = [st[0] for st in steps]
    if "shadow" in order and "base" in order and order.index("shadow") < order.index("base"):
        out.append(row("WHY EYES FIRST", "Eyeshadow falls onto the cheeks. Doing eyes first means you wipe it away before the base."))
    level = (a.level or "").lower()
    new = level.startswith("new") or level.startswith("beg") or level.startswith("never")
    if new:
        out.append(row("NEW TO THIS", "Go lighter than you think: you can always add more. Do it facing a window, "
                                      "and blend every edge. Your first few times will take longer than these times."))
        if look["level"] >= 4:
            out.append(row("PRACTICE", "This one takes practice. Try it once on a quiet night before the day you need it."))
        text = " ".join(st[1] + " " + st[2] for st in steps).lower() + " " + (eye_tip + " " + skin_tip).lower()
        words = [(w, m) for w, m in WORDS if re.search(r"\b" + re.escape(w), text)]
        out += rows("WORDS", ["%s: %s" % wm for wm in words])
        tools = []
        if "shadow" in order:
            tools.append("a fluffy blending brush")
        if any(st[0] == "liner" and "smudge" in st[2].lower() for st in steps):
            tools.append("a small smudge brush")
        if "base" in order:
            tools.append("a damp makeup sponge or your fingers")
        if "lashes" in order:
            tools.append("a lash curler")
        if "brows" in order:
            tools.append("a spoolie")
        if tools:
            out.append(row("TOOLS", ", ".join(tools)))
            md += ["", "**Tools:** %s." % ", ".join(tools)]
    if new or "acne-prone" in p["skin"]:
        night = ("In the day, sunscreen goes on after moisturizer and before primer. At night, take it all off "
                 "before bed: micellar water or a cleansing balm, then your usual wash.")
        if "acne-prone" in p["skin"]:
            night += " That matters most for breakout-prone skin."
        out.append(row("DAY AND NIGHT", night))
        md += ["", "**Day and night:** %s" % night]
    for n in notes:
        out.append(row("NOTE", n))
    path = save("tutorial.md", "\n".join(md) + "\n", a.out)
    out.append(row("SAVED", tilde(path)))
    print("\n".join(out))


def cmd_stages(a):
    look, notes = last_look(a)
    p, guessed = person(a)
    sh = shades_for(p)
    finished = fill(look["image"], sh).rstrip(".")
    order = [st[0] for st in look["steps"]]
    eyes_first = "shadow" in order and "base" in order and order.index("shadow") < order.index("base")
    stage = STAGE_EYES_FIRST if eyes_first else STAGE
    parts = {1: [], 2: [], 3: []}
    for st in look["steps"]:
        if st[0] not in INVISIBLE:
            parts[stage[st[0]]].append(re.sub(r"\byour\b", "their", fill(st[1], sh).lower()))
    keep = KEEP.replace("Only add the makeup:", "Keep any makeup already on, and only add the new part:")
    if eyes_first:
        prompts = [
            ("Eyes", "Edit this photo to show the first stage of a makeup look on the person in it: only "
             "the eye makeup is done, with %s. No foundation, blush, bronzer or lip colour yet. The finished "
             "look will be %s. %s" % ("; ".join(parts[1]) or "a little mascara", finished, keep)),
            ("Skin and cheeks", "Edit this photo: the eyes are done. Now add only the skin, brows and cheeks, "
             "with %s. Leave the lips bare. The finished look will be %s. %s"
             % ("; ".join(parts[2]) or "a light even base", finished, keep)),
            ("Finished", "Edit this photo: finish the look by adding only the lips, with %s, so it's the "
             "complete look: %s. %s" % ("; ".join(parts[3]) or "a balm", finished, keep)),
        ]
    else:
        prompts = [
        ("Skin and brows", "Edit this photo to show the first stage of a makeup look on the person in it: "
         "only the skin and brows are done, with %s. No eye makeup, blush, bronzer or lip colour yet. "
         "The finished look will be %s. %s" % ("; ".join(parts[1]) or "a light even base", finished, keep)),
        ("Eyes and cheeks", "Edit this photo: the skin and brows are done. Now add only the cheeks and eye "
         "makeup, with %s. Leave the lips bare. The finished look will be %s. %s"
         % ("; ".join(parts[2]) or "a little colour on the cheeks", finished, keep)),
        ("Finished", "Edit this photo: finish the look by adding only the lips, with %s, so it's the "
         "complete look: %s. %s" % ("; ".join(parts[3]) or "a balm", finished, keep)),
        ]
    out = [row("STAGES", "%s on your selfie, in 3 pictures" % look["name"]),
           row("HOW", "Picture 1 from your selfie, picture 2 from picture 1, picture 3 from picture 2."),
           row("FILES", "stage-1.jpg, stage-2.jpg, stage-3.jpg"),
           row("PAGE LABELS", "You," + ",".join(name for name, _ in prompts))]
    for n in notes:
        out.append(row("NOTE", n))
    for i, (name, text) in enumerate(prompts, 1):
        out += ["", "PROMPT %d (%s)" % (i, name), text]
    print("\n".join(out))


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<style>
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;background:#f6f3f0;color:#1d1b1a}
header{padding:28px 24px 8px;text-align:center}
h1{margin:0;font-size:26px;letter-spacing:-.01em}
p.sub{margin:6px 0 0;color:#6d6560;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(%(min)dpx,1fr));gap:16px;padding:20px 24px 32px;max-width:1500px;margin:0 auto}
figure{margin:0;background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.08)}
img{display:block;width:100%%;height:auto}
figcaption{padding:10px 14px 12px;font-weight:600;font-size:15px}
figcaption span{display:block;font-weight:400;color:#6d6560;font-size:13px;margin-top:2px}
footer{text-align:center;color:#8b827c;font-size:12px;padding:0 24px 28px}
</style></head><body>
<header><h1>%(title)s</h1><p class="sub">%(sub)s</p></header>
<div class="grid">
%(cards)s
</div>
<footer>Made with the Makeup Artist skill · the pictures are AI edits of the same selfie, so judge the makeup, not the pixels</footer>
</body></html>
"""


def cmd_page(a):
    imgs = [os.path.abspath(x) for x in a.images]
    for x in imgs:
        if not os.path.exists(x):
            sys.exit("Can't find %s." % x)
    labels = [x.strip() for x in a.labels.split(",")] if a.labels else []
    if not labels:
        labels = ["You"] + ["Look %d" % i for i in range(1, len(imgs))] if len(imgs) > 1 else ["Look"]
    while len(labels) < len(imgs):
        labels.append("Look %d" % len(labels))
    captions = [x.strip() for x in a.captions.split("|")] if a.captions else []
    out = os.path.abspath(a.file) if a.file else os.path.join(os.path.dirname(imgs[-1]), "looks.html")
    base = os.path.dirname(out)
    cards = []
    for i, x in enumerate(imgs):
        src = os.path.relpath(x, base)
        cap = html.escape(labels[i])
        if i < len(captions) and captions[i]:
            cap += "<span>%s</span>" % html.escape(captions[i])
        cards.append('<figure><img src="%s" alt="%s"><figcaption>%s</figcaption></figure>'
                     % (html.escape(src), html.escape(labels[i]), cap))
    page = PAGE % {"title": html.escape(a.title or "Your looks"),
                   "sub": html.escape(a.sub or "%s %d, %d" % (date.today().strftime("%B"), date.today().day, date.today().year)),
                   "min": 260 if len(imgs) <= 3 else 200, "cards": "\n".join(cards)}
    os.makedirs(base, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(page)
    print(row("PAGE", tilde(out)))
    print(row("SHOWS", ", ".join(labels[:len(imgs)])))


def main():
    ap = argparse.ArgumentParser(description="The look engine for the Makeup Artist skills.")
    sub = ap.add_subparsers(dest="cmd")
    sub.required = True

    def who(p):
        p.add_argument("--undertone", help="cool, warm, neutral or olive")
        p.add_argument("--depth", help="fair, light, medium, tan or deep")
        p.add_argument("--eyes", help="hooded, monolid, downturned, upturned, round, almond, deep-set, close-set, wide-set")
        p.add_argument("--skin", help="dry, oily, combination, mature, acne-prone, sensitive, normal")
        p.add_argument("--out", help="data folder (default ~/.claude/makeup-artist)")

    sub.add_parser("list")
    s = sub.add_parser("show")
    s.add_argument("name")
    s = sub.add_parser("make")
    s.add_argument("--look")
    s.add_argument("--spec", help="a look file in the same shape as `look.py show`")
    s.add_argument("--intensity", choices=["soft", "bold"])
    who(s)
    s = sub.add_parser("ladder")
    s.add_argument("--looks", help='comma list, default "natural, soft glam, red lip, full glam"')
    who(s)
    for name in ("tutorial", "stages"):
        s = sub.add_parser(name)
        s.add_argument("--look")
        s.add_argument("--spec")
        if name == "tutorial":
            s.add_argument("--level", help="new, some or pro")
            s.add_argument("--minutes", type=int, help="the time they have, for the short version")
        who(s)
    s = sub.add_parser("page")
    s.add_argument("images", nargs="+")
    s.add_argument("--labels", help='comma list, like "You,Soft glam"')
    s.add_argument("--captions", help='"|" list of small lines under each label')
    s.add_argument("--title")
    s.add_argument("--sub")
    s.add_argument("--file", help="where to write the page (default looks.html next to the last image)")
    a = ap.parse_args()
    {"list": cmd_list, "show": cmd_show, "make": cmd_make, "ladder": cmd_ladder, "tutorial": cmd_tutorial,
     "stages": cmd_stages, "page": cmd_page}[a.cmd](a)


if __name__ == "__main__":
    main()
