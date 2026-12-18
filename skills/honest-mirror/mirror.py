#!/usr/bin/env python3
"""The honest mirror: which parts of the makeup in a selfie are adding years, and what to swap them for.

  mirror.py checklist                  what to look for in the selfie, by area
  mirror.py example                    the shape of findings.json
  mirror.py verdict findings.json      the ranked verdict, the swaps, and the after-picture prompt

Claude looks at the selfie, goes through the checklist and writes findings.json. This turns it into
the verdict, biggest first. Saves to ~/.claude/makeup-artist/ (or $MUA_HOME). Python 3 only.
"""
import argparse
import json
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "culprits.json"), encoding="utf-8") as _f:
    CULPRITS = json.load(_f)["culprits"]
BY_ID = {c["id"]: c for c in CULPRITS}

STRENGTH = {"strong": 3, "clear": 3, "obvious": 3, "heavy": 3, "some": 2, "medium": 2, "moderate": 2,
            "slight": 1, "a little": 1, "mild": 1, "light": 1}
CORRECTOR = {"fair": "pink-peach", "light": "peach", "medium": "peach or apricot", "tan": "apricot or orange",
             "deep": "orange or red-orange"}
GENERIC = {"blush": "soft rosy", "nude": "rosy nude", "bronzer": "soft", "highlight": "champagne",
           "neutrals": "soft brown"}
DEPTH_WORDS = {"fair": ["fair", "pale", "porcelain", "very fair", "very light"], "light": ["light", "light medium"],
               "medium": ["medium", "mid"], "tan": ["tan", "tanned", "medium deep", "medium dark"],
               "deep": ["deep", "dark", "rich", "very dark", "very deep"]}
TONE_WORDS = {"cool": ["cool", "pink", "rosy"], "warm": ["warm", "yellow", "golden", "peach"],
              "neutral": ["neutral", "not sure", "unsure"], "olive": ["olive", "green"]}
# Names no feature the person may not have: image models tend to add what a prompt names (try-look/look.py).
KEEP = ("Keep everything else exactly the same: the same person and face, face shape and features, skin tone, "
        "real skin texture and pores, any marks and lines their skin already has (and no new ones), the rest "
        "of their makeup, hair, clothes, any glasses or jewellery they already have on, pose, expression, "
        "background, lighting, camera angle and image quality. Don't smooth, retouch, slim or de-age the face: only the makeup in the list "
        "changes. It should look like a real, unfiltered photo of the same person with those parts of their "
        "makeup redone.")
EXAMPLE = {
    "makeup": "full",
    "photo": {"light": "daylight from a window", "filter": False, "neck_visible": True},
    "undertone": "warm",
    "depth": "medium",
    "found": [
        {"id": "powder-lines", "strength": "strong",
         "seen": "white powder sitting in the lines under both eyes, most on the left"},
        {"id": "lower-liner", "strength": "some",
         "seen": "black pencil along the lower lash line and the waterline on both eyes"},
        {"id": "low-blush", "strength": "slight",
         "seen": "the blush sits below the cheekbones, closer to the jaw than the eyes"}
    ],
    "keep": ["the brows: soft, the right shade, and they look like hair"],
    "cant_tell": []
}


def norm(s):
    return re.sub(r"\s+", " ", str(s or "").lower().replace("-", " ").replace("_", " ")).strip()


def word_pick(value, table):
    v = norm(value)
    for key, words in table.items():
        if v == key or v in words:
            return key
    for key, words in table.items():
        if any(re.search(r"\b%s\b" % re.escape(w), v) for w in words):
            return key
    return None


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


def shades(undertone, depth):
    """Shades from the try-look skill's table when it's installed next to this one, else plain words."""
    sh = dict(GENERIC)
    table = os.path.join(HERE, "..", "try-look", "looks.json")
    if undertone and depth and os.path.exists(table):
        try:
            with open(table, encoding="utf-8") as f:
                data = json.load(f)["shades"]
            sh.update({k: data[k][undertone][depth] for k in data})
        except (ValueError, KeyError):
            pass
    sh["corrector"] = CORRECTOR.get(depth, "peach")
    return sh


def fill(text, sh):
    text = re.sub(r"\{(\w+)\}", lambda m: sh.get(m.group(1), m.group(1)), text)
    return re.sub(r"\b([Aa]) (?=[aeiouAEIOU])", r"\1n ", text)


def cap(text):
    text = text.strip()
    return text[:1].upper() + text[1:]


def sentence(text):
    text = cap(text)
    return text if text.endswith((".", "!", "?")) else text + "."


def row(label, text=""):
    return "%-16s%s" % (label, text)


def cmd_checklist(a):
    areas = []
    for c in CULPRITS:
        if c["area"] not in areas:
            areas.append(c["area"])
    print(row("CHECKLIST", "%d things in makeup that add years. Judge only what the photo shows." % len(CULPRITS)))
    for area in areas:
        print()
        print(area.upper())
        for c in CULPRITS:
            if c["area"] != area:
                continue
            print("%-18s%s (weight %d)" % (c["id"], c["name"], c["weight"]))
            print("%-18s%s" % ("  look for", c["look_for"]))
            print("%-18s%s" % ("  not this", c["not_this"]))
    print()
    print("Strength: strong (anyone would notice), some (you see it when you look), slight (only up close).")
    print("Write what you see, in your own words, for each one you find. Then: mirror.py verdict findings.json")


def cmd_example(a):
    print(json.dumps(EXAMPLE, indent=2))


def cmd_verdict(a):
    try:
        with open(a.findings, encoding="utf-8") as f:
            fd = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit("Can't read %s: %s. See the shape with `mirror.py example`." % (a.findings, e))

    photo = fd.get("photo") or {}
    if photo.get("filter"):
        print(row("HONEST MIRROR", "This selfie has a beauty filter on it."))
        print(row("WHY I STOP", "A filter smooths out exactly what this checks, so any verdict would be a guess."))
        print(row("NEXT", "Send the same selfie with no filter: facing a window, phone at eye level."))
        sys.exit(2)
    if norm(fd.get("makeup")) in ("none", "no", "bare", "no makeup", "barefaced"):
        print(row("HONEST MIRROR", "There's no makeup in this photo, so there's nothing in it adding years."))
        print(row("NEXT", "To see a look on this face first, try /try-look."))
        sys.exit(3)

    saved = {}
    prof = os.path.join(home(a.out), "profile.json")
    if os.path.exists(prof):
        try:
            with open(prof, encoding="utf-8") as f:
                saved = json.load(f)
        except ValueError:
            saved = {}
    tone = word_pick(a.undertone or fd.get("undertone") or saved.get("undertone"), TONE_WORDS)
    depth = word_pick(a.depth or fd.get("depth") or saved.get("depth"), DEPTH_WORDS)
    sh = shades(tone, depth)

    found, seen_ids = [], set()
    for i, item in enumerate(fd.get("found") or []):
        cid = norm(item.get("id")).replace(" ", "-")
        if cid not in BY_ID:
            sys.exit("Unknown id '%s'. Use one from `mirror.py checklist`: %s." % (item.get("id"), ", ".join(BY_ID)))
        if cid in seen_ids:
            continue
        what = str(item.get("seen") or "").strip()
        if not what:
            sys.exit("Say what you see for '%s': the exact spot and what it looks like in this photo." % cid)
        strength = STRENGTH.get(norm(item.get("strength") or "some"))
        if not strength:
            sys.exit("Strength for '%s' is strong, some or slight." % cid)
        seen_ids.add(cid)
        c = BY_ID[cid]
        found.append({"id": cid, "name": c["name"], "score": c["weight"] * strength, "weight": c["weight"],
                      "order": i, "strength": strength, "seen": what, "why": c["why"],
                      "swap": fill(c["swap"], sh), "free": fill(c.get("free", ""), sh),
                      "buy": [fill(b, sh) for b in c["buy"]], "fix": fill(c["fix"], sh)})
    found.sort(key=lambda x: (-x["score"], -x["strength"], -x["weight"], x["order"]))
    shown, extra = found[:5], found[5:]

    keep = [sentence(k) for k in (fd.get("keep") or []) if str(k).strip()]
    cant = [sentence(k) for k in (fd.get("cant_tell") or []) if str(k).strip()]
    if photo and photo.get("neck_visible") is False and "wrong-shade" not in seen_ids:
        if not any("shade" in c.lower() or "neck" in c.lower() for c in cant):
            cant.append("Whether the foundation shade matches: your neck isn't in the photo.")

    out, md = [], ["# The honest mirror", "", "%s %d, %d" % (date.today().strftime("%B"), date.today().day, date.today().year), ""]
    if not shown:
        out.append(row("HONEST MIRROR", "Nothing in this makeup is adding years. Honestly."))
        md.append("Nothing in this makeup is adding years.")
    else:
        n = len(found)
        out.append(row("HONEST MIRROR", "%s in this makeup %s adding years. Biggest first."
                       % ("One thing" if n == 1 else "%d things" % n, "is" if n == 1 else "are")))
        md.append("%s adding years, biggest first." % ("One thing" if n == 1 else "%d things" % n))
    for i, x in enumerate(shown, 1):
        tag = "  · the biggest one" if i == 1 and len(shown) > 1 else ""
        out += ["", "%d  %s%s" % (i, x["name"].upper(), tag),
                "   %-13s%s" % ("WHAT I SEE", sentence(x["seen"])),
                "   %-13s%s" % ("WHY", x["why"]),
                "   %-13s%s" % ("SWAP TO", sentence(x["swap"]))]
        md += ["", "## %d. %s" % (i, x["name"]), "", "- **What I see:** " + sentence(x["seen"]),
               "- **Why it adds years:** " + x["why"], "- **Swap to:** " + sentence(x["swap"])]
        if x["free"]:
            out.append("   %-13s%s" % ("OR, FREE", sentence(x["free"])))
            md.append("- **Or, for free:** " + sentence(x["free"]))
    out.append("")
    if extra:
        out.append(row("SMALLER", "; ".join("%s (%s)" % (x["name"].lower(), x["seen"]) for x in extra)))
    for label, items in (("KEEP", keep), ("CAN'T TELL", cant)):
        for j, k in enumerate(items):
            out.append(row(label if j == 0 else "", k))
        if items:
            md += ["", "**%s:** %s" % ("Keep" if label == "KEEP" else "Can't tell from this photo", " ".join(items))]
    buy = []
    for x in found:
        for b in x["buy"]:
            if b not in buy:
                buy.append(b)
    if found:
        free_n = sum(1 for x in found if x["free"])
        if free_n:
            out.append(row("COSTS NOTHING", "%d of %d have a free fix to start with (the OR, FREE lines)."
                           % (free_n, len(found))))
        mains = []
        for x in found:
            if x["buy"] and x["buy"][0] not in mains:
                mains.append(x["buy"][0])
        if mains:
            more = len(buy) - len(mains)
            out.append(row("TO BUY", " · ".join(mains) + (" (and %d small extras in mirror.md)" % more if more > 0 else "")))
            md += ["", "**If you'd rather swap the products:** " + "; ".join(buy) + "."]
    prompt = ""
    if shown:
        fixes = "; ".join("%d) %s" % (i, x["fix"]) for i, x in enumerate(shown, 1))
        prompt = "Edit this photo: change only these things in the person's makeup: %s. %s" % (fixes, KEEP)
    rec = {"made": date.today().isoformat(), "undertone": tone, "depth": depth,
           "found": [{k: x[k] for k in ("id", "name", "seen", "why", "swap", "free", "buy")} for x in found],
           "keep": keep, "cant_tell": cant, "buy": buy, "after_prompt": prompt}
    save("mirror.json", json.dumps(rec, indent=2, ensure_ascii=False) + "\n", a.out)
    path = save("mirror.md", "\n".join(md) + "\n", a.out)
    out.append(row("SAVED", tilde(path)))
    if prompt:
        out += ["", "AFTER PROMPT", prompt]
    print("\n".join(out))


def main():
    ap = argparse.ArgumentParser(description="The honest mirror: what in this makeup is adding years.")
    sub = ap.add_subparsers(dest="cmd")
    sub.required = True
    sub.add_parser("checklist")
    sub.add_parser("example")
    s = sub.add_parser("verdict")
    s.add_argument("findings", help="the findings.json you wrote from the selfie")
    s.add_argument("--undertone", help="cool, warm, neutral or olive")
    s.add_argument("--depth", help="fair, light, medium, tan or deep")
    s.add_argument("--out", help="data folder (default ~/.claude/makeup-artist)")
    a = ap.parse_args()
    {"checklist": cmd_checklist, "example": cmd_example, "verdict": cmd_verdict}[a.cmd](a)


if __name__ == "__main__":
    main()
