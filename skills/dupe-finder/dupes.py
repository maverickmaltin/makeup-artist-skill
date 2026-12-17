#!/usr/bin/env python3
"""The dupe finder's calculator: checks every dupe has a real price and a link, and adds up the savings.

  dupes.py example              the shape of dupes.json
  dupes.py check dupes.json     every swap, the totals, anything to double-check, and the shopping list

Claude finds the originals and the dupes with web search and writes dupes.json. This checks it and
adds it up. Saves dupes.md (the shopping list, with links) to ~/.claude/makeup-artist/ (or $MUA_HOME).
"""
import argparse
import json
import os
import re
import sys
from datetime import date, datetime

EXAMPLE = {
    "look": "Soft glam",
    "country": "US",
    "currency": "$",
    "checked": date.today().isoformat(),
    "items": [
        {"for": "Primer",
         "original": {"name": "<brand and product, the one a makeup artist would use>", "price": 38,
                      "size": "45 ml", "store": "<store>", "url": "https://<the page you checked the price on>"},
         "dupe": {"name": "<brand and product, shade>", "price": 10, "size": "24 ml", "store": "<store>",
                  "url": "https://<the page you checked the price on>",
                  "match": "<why it's a real dupe: same formula, finish and shade family>"},
         "also_checked": [{"name": "<another dupe you priced on a live page>", "price": 14, "store": "<store>",
                           "why_not": "<only if it was cheaper: why it isn't as good a match>"}]},
        {"for": "Setting spray", "have": True},
        {"for": "Lips",
         "original": {"name": "<brand and product, shade>", "price": 24, "store": "<store>", "url": "https://..."},
         "no_dupe": "<why nothing cheaper matches, so keep the original>"}
    ]
}
ML = {"ml": 1.0, "fl oz": 29.5735, "floz": 29.5735}
G = {"g": 1.0, "oz": 28.3495, "mg": 0.001}


def home(out=None):
    return out or os.environ.get("MUA_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "makeup-artist")


def tilde(path):
    h = os.path.expanduser("~")
    return "~" + path[len(h):] if path.startswith(h + os.sep) else path


def row(label, text=""):
    if len(label) > 15:
        return "%s\n%-16s%s" % (label, "", text)
    return "%-16s%s" % (label, text)


def price(v, what):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        p = float(v)
    else:
        m = re.search(r"\d+(?:[.,]\d{1,2})?", str(v or ""))
        if not m:
            sys.exit("%s has no price. Write the number you saw on the store page, like 12.99." % what)
        p = float(m.group(0).replace(",", "."))
    if p <= 0:
        sys.exit("%s has a price of %s. Write the number you saw on the store page." % (what, v))
    return p


def amount(size):
    """'45 ml' -> (45.0, 'ml'), '1.5 oz' -> (42.5, 'g'), '0.5 fl oz' -> (14.8, 'ml')."""
    s = str(size or "").lower().replace(",", ".")
    m = re.search(r"(\d+(?:\.\d+)?)\s*(fl\.?\s*oz|floz|ml|mg|g|oz)\b", s)
    if not m:
        return None
    n, unit = float(m.group(1)), re.sub(r"[\s.]", "", m.group(2))
    if unit in ("floz",):
        return n * ML["floz"], "ml"
    if unit == "ml":
        return n, "ml"
    return n * G[unit], "g"


def money(v, cur, whole):
    return "%s%s" % (cur, ("{:,.0f}" if whole else "{:,.2f}").format(v))


def cmd_example(a):
    print(json.dumps(EXAMPLE, indent=2))


def cmd_check(a):
    try:
        with open(a.file, encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError) as e:
        sys.exit("Can't read %s: %s. See the shape with `dupes.py example`." % (a.file, e))
    cur = str(d.get("currency") or "$")
    items = d.get("items") or []
    if not items:
        sys.exit("No items in %s." % a.file)
    checked = str(d.get("checked") or "")
    try:
        when = datetime.strptime(checked, "%Y-%m-%d").date()
    except ValueError:
        sys.exit('Add "checked": the date you looked the prices up, like "%s".' % date.today().isoformat())

    rows, notes, shop, have = [], [], [], []
    total_orig = total_dupe = 0.0
    prices = []
    for i, it in enumerate(items, 1):
        name = str(it.get("for") or "Item %d" % i)
        if it.get("have"):
            have.append(name)
            continue
        o = it.get("original") or {}
        if not o.get("name"):
            sys.exit("'%s' needs the original: its name, price, store and link." % name)
        op = price(o.get("price"), "The original for '%s'" % name)
        prices.append(op)
        if not str(o.get("url", "")).startswith("http"):
            notes.append("%s: no link for the original's price." % name)
        dp, du = None, it.get("dupe") or {}
        if it.get("no_dupe") or not du:
            reason = str(it.get("no_dupe") or "no cheaper match found")
            rows.append(row(name, "%s %s · keep it: %s" % (o["name"], money(op, cur, op == int(op)), reason)))
            shop.append({"name": o["name"], "price": op, "store": o.get("store", ""), "url": o.get("url", ""),
                         "why": "Keep the original: " + reason, "instead": ""})
            total_orig += op
            total_dupe += op
            continue
        if not du.get("name"):
            sys.exit("The dupe for '%s' needs a name." % name)
        dp = price(du.get("price"), "The dupe for '%s'" % name)
        prices.append(dp)
        if not str(du.get("url", "")).startswith("http"):
            notes.append("%s: no link for %s. Find the store page before you buy it." % (name, du["name"]))
        if not str(du.get("match", "")).strip():
            notes.append("%s: say why %s is a real match (formula, finish, shade)." % (name, du["name"]))
        line_note = []
        if dp >= op:
            notes.append("%s: %s isn't cheaper (%s vs %s), so the list keeps the original. Find another dupe."
                         % (name, du["name"], money(dp, cur, False), money(op, cur, False)))
            rows.append(row(name, "%s %s · keep it: %s costs %s" % (
                o["name"], money(op, cur, op == int(op)), du["name"], money(dp, cur, dp == int(dp)))))
            shop.append({"name": o["name"], "price": op, "store": o.get("store", ""), "url": o.get("url", ""),
                         "why": "Keep the original: the dupe I found wasn't cheaper", "instead": ""})
            total_orig += op
            total_dupe += op
            continue
        else:
            dp_used = dp
            oa, da = amount(o.get("size")), amount(du.get("size"))
            if oa and da and oa[1] == da[1] and oa[0] > 0 and da[0] > 0:
                per_o, per_d = op / oa[0], dp / da[0]
                if per_d > per_o:
                    notes.append("%s: %s is cheaper to buy but smaller (%g %s vs %g %s), so it costs %d%% more per %s."
                                 % (name, du["name"], round(da[0], 1), da[1], round(oa[0], 1), oa[1],
                                    round(100 * (per_d / per_o - 1)), da[1]))
                else:
                    line_note.append("%d%% less per %s" % (round(100 * (1 - per_d / per_o)), da[1]))
        sale = ""
        if du.get("was") not in (None, ""):
            wp = price(du.get("was"), "The usual price of the dupe for '%s'" % name)
            if wp > dp:
                sale = "on sale today, usually %s" % money(wp, cur, wp == int(wp))
                line_note.append(sale)
        priced = []
        for c in it.get("also_checked") or []:
            if isinstance(c, dict) and c.get("price") not in (None, ""):
                priced.append((price(c.get("price"), "A dupe you also priced for '%s'" % name), c))
        if priced:
            line_note.append("picked from %d priced" % (len(priced) + 1))
        for cp, c in priced:
            if cp < dp and not str(c.get("why_not", "")).strip():
                notes.append('%s: %s was cheaper (%s). Pick it, or add "why_not" saying why it isn\'t as good a match.'
                             % (name, c.get("name") or "another dupe", money(cp, cur, False)))
        save = op - dp_used
        rows.append(row(name, "%s %s → %s %s%s · save %s" % (
            o["name"], money(op, cur, op == int(op)), du["name"], money(dp, cur, dp == int(dp)),
            " at %s" % du["store"] if du.get("store") else "", money(save, cur, save == int(save)))))
        extra = [str(du.get("match", "")).strip()] + line_note
        extra = [x for x in extra if x]
        if extra:
            rows.append(row("", " · ".join(extra)))
        shop.append({"name": du["name"], "price": dp, "store": du.get("store", ""), "url": du.get("url", ""),
                     "why": str(du.get("match", "")).strip(), "instead": "%s, %s" % (o["name"], money(op, cur, False)),
                     "sale": sale})
        total_orig += op
        total_dupe += dp_used

    whole = all(p == int(p) for p in prices)
    saved = total_orig - total_dupe
    pct = round(100 * saved / total_orig) if total_orig else 0
    look = str(d.get("look") or "").strip()
    head = "%s%d products · prices checked %s%s" % (
        look + " · " if look else "", len(items) - len(have), "%s %d, %d" % (when.strftime("%b"), when.day, when.year),
        " (%s)" % d["country"] if d.get("country") else "")
    out = [row("DUPES", head)] + rows
    if have:
        out.append(row("YOU HAVE", ", ".join(have) + " (not counted)"))
    out.append(row("THE WHOLE LOOK" if look else "ALL OF IT", "%s with the originals · %s with the dupes · you save %s (%d%%)"
                   % (money(total_orig, cur, whole), money(total_dupe, cur, whole), money(saved, cur, whole), pct)))
    age = (date.today() - when).days
    if age > 30:
        notes.append("These prices are %d days old. Check them again before you buy." % age)
    for j, n in enumerate(notes):
        out.append(row("CHECK" if j == 0 else "", n))

    md = ["# Your dupes%s" % (": " + look if look else ""), "",
          "Prices checked %s%s. Prices change, so check the price at checkout." % (
              "%s %d, %d" % (when.strftime("%B"), when.day, when.year), " (%s)" % d["country"] if d.get("country") else ""), "",
          "**%s:** %s with the originals, %s with the dupes. You save %s (%d%%)." % (
              "The whole look" if look else "All of it", money(total_orig, cur, whole),
              money(total_dupe, cur, whole), money(saved, cur, whole), pct), "", "## Shopping list", ""]
    for s in shop:
        line = "- [ ] **%s**, %s%s" % (s["name"], money(s["price"], cur, False), " at %s" % s["store"] if s["store"] else "")
        if s.get("sale"):
            line += " (%s)" % s["sale"]
        if s["instead"]:
            line += " (instead of %s)" % s["instead"]
        if s["why"]:
            line += ". " + s["why"][:1].upper() + s["why"][1:].rstrip(".") + "."
        if s["url"]:
            line += " %s" % s["url"]
        md.append(line)
    if have:
        md += ["", "## Already have", ""] + ["- %s" % h for h in have]
    if notes:
        md += ["", "## Check before you buy", ""] + ["- %s" % n for n in notes]
    d_out = home(a.out)
    os.makedirs(d_out, exist_ok=True)
    path = os.path.join(d_out, "dupes.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    out.append(row("SAVED", "%s (your shopping list, with links)" % tilde(path)))
    print("\n".join(out))


def main():
    ap = argparse.ArgumentParser(description="Checks the dupes and adds up the savings.")
    sub = ap.add_subparsers(dest="cmd")
    sub.required = True
    sub.add_parser("example")
    s = sub.add_parser("check")
    s.add_argument("file", help="the dupes.json you wrote")
    s.add_argument("--out", help="data folder (default ~/.claude/makeup-artist)")
    a = ap.parse_args()
    {"example": cmd_example, "check": cmd_check}[a.cmd](a)


if __name__ == "__main__":
    main()
