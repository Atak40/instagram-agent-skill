#!/usr/bin/env python3
"""
saga.py - audit a story-driven video description and cut it into Instagram
pieces before anything is written.

A "saga" here is a long video told as a story with real numbers inside it: a
founder takes over a shop, a nurse opens a clinic, a family buys a farm. The
invented characters carry the viewer, the figures carry the credibility. That
only works while the figures are honest, so this tool checks the three things
that break first:

  CHAPTERS    the timestamp list. YouTube only makes chapters out of it when
              the first stamp is 0:00, there are at least three, and each runs
              at least ten seconds.
  DISCLOSURE  is it said that the story is invented, which figures are
              estimates, and that this is not advice. A viewer who finds out
              later is a viewer lost.
  LEDGER      every number in the text, tagged STATED or ESTIMATE, plus the
              figures you can derive from them, so a bad sum is caught here
              and not in the comments.

Then it prints the skeleton of a Story sequence and the chapters worth cutting
into Reels. It does not write them. That is the skill's job.

Turkish and English both work: numbers like 204.675 TL, 11,2 milyon and %22
are read the Turkish way, and the disclosure checks look for both languages.

Usage
  python3 saga.py description.txt
  python3 saga.py description.txt --length 10:05
  python3 saga.py description.txt --json
  pbpaste | python3 saga.py -
"""

import argparse
import json
import re
import sys

MIN_CHAPTERS = 3
MIN_CHAPTER_SECONDS = 10
MAX_TITLE = 60
REEL_MIN, REEL_MAX = 15, 75        # seconds a chapter should run to cut as a Reel.
MAX_FRAMES = 7

CHAPTER_RE = re.compile(r"^\s*((?:\d{1,2}:)?\d{1,2}:\d{2})\s*[-–—.)]?\s+(\S.*?)\s*$")
BULLET_RE = re.compile(r"^\s*(?:[•·\-\*▪●]|\d+[.)])\s+(\S.*)$")
SOURCE_HEAD_RE = re.compile(
    r"(?i)nasıl hesapla|rakamları|kaynak|how we (?:calculated|checked)|sources|methodology|where.*numbers")

FICTION_RE = re.compile(
    r"(?i)\bkurgu|hikâye kurgu|hikaye kurgu|\bfictional|\bdramati[sz]|\bnot a real\b|"
    r"\bcharacters? (?:is|are) (?:invented|fictional)|\bstory is (?:invented|made up)")
ESTIMATE_RE = re.compile(r"(?i)\btahmin|\bestimate|\bapproximat|\bassum|\bgörüşme")
ADVICE_RE = re.compile(
    r"(?i)tavsiye(?:si)? değildir|yatırım tavsiyesi|not (?:financial|investment|legal|medical)? ?advice|"
    r"for informational purposes")
SOURCE_PROMISE_RE = re.compile(r"(?i)en az (\w+) kaynak|at least (\w+) sources|\b(\d+|iki|üç|two|three) kaynak")

# A number, read the Turkish way: 1.120 is one thousand one hundred and twenty,
# 11,2 is eleven point two. An English-style 1,120 still resolves correctly
# because a comma followed by exactly three digits and no more is a thousands mark.
NUM = r"(?:\d{1,3}(?:[.,]\d{3})+(?!\d)|\d+(?:[.,]\d+)?)"
UNIT = (r"(?:TL|₺|USD|EUR|\$|€|milyon|milyar|bin|million|billion|thousand|k\b|"
        r"araç|müşteri|ay\b|yıl|gün|hafta|lift|kişi|adet|kalem|vehicles?|months?|years?|days?|customers?)")
NUMBER_RE = re.compile(rf"(?:%\s?(?P<pct1>{NUM}))|(?P<val>{NUM})\s?(?P<unit>{UNIT}|%)", re.IGNORECASE)
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-ZÇĞİÖŞÜ0-9\"“])|\n+")


def secs(stamp):
    parts = [int(p) for p in stamp.split(":")]
    total = 0
    for p in parts:
        total = total * 60 + p
    return total


def clock(s):
    s = int(round(s))
    return f"{s // 3600}:{(s % 3600) // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def to_float(token):
    """'204.675' -> 204675, '11,2' -> 11.2, '1,120' -> 1120, '22' -> 22."""
    t = token.strip()
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", t):
        return float(re.sub(r"[.,]", "", t))
    return float(t.replace(",", "."))


def unit_norm(u):
    u = u.lower().strip()
    table = {"₺": "tl", "milyon": "milyon", "million": "milyon", "milyar": "milyar", "billion": "milyar",
             "bin": "bin", "thousand": "bin", "k": "bin", "$": "usd", "€": "eur", "vehicle": "araç",
             "vehicles": "araç", "month": "ay", "months": "ay", "year": "yıl", "years": "yıl",
             "day": "gün", "days": "gün", "customer": "müşteri", "customers": "müşteri"}
    return table.get(u, u)


def sentences(text):
    return [s.strip() for s in SENT_SPLIT.split(text) if s.strip()]


def split_sections(text):
    """Return (chapters, body_lines). Chapter lines are pulled out of the body."""
    chapters, body = [], []
    for line in text.splitlines():
        m = CHAPTER_RE.match(line)
        if m:
            chapters.append({"stamp": m.group(1), "start": secs(m.group(1)), "title": m.group(2)})
        else:
            body.append(line)
    return chapters, body


def check_chapters(chapters, length):
    rows, notes, status = [], [], "PASS"
    for i, c in enumerate(chapters):
        end = chapters[i + 1]["start"] if i + 1 < len(chapters) else length
        c["end"] = end
        c["dur"] = (end - c["start"]) if end is not None else None
    if not chapters:
        return ["No timestamps found. Chapters need lines like '0:00 Title'."], "FAIL"
    if chapters[0]["start"] != 0:
        notes.append(f"First chapter starts at {chapters[0]['stamp']}, not 0:00. YouTube ignores the whole list.")
        status = "FAIL"
    if len(chapters) < MIN_CHAPTERS:
        notes.append(f"{len(chapters)} chapters. YouTube needs at least {MIN_CHAPTERS}.")
        status = "FAIL"
    for a, b in zip(chapters, chapters[1:]):
        if b["start"] <= a["start"]:
            notes.append(f"'{b['stamp']} {b['title']}' is not after '{a['stamp']}'. Timestamps must ascend.")
            status = "FAIL"
    short = [c for c in chapters if c["dur"] is not None and 0 <= c["dur"] < MIN_CHAPTER_SECONDS]
    for c in short:
        notes.append(f"'{c['stamp']} {c['title']}' runs {c['dur']}s. Under {MIN_CHAPTER_SECONDS}s breaks chapters.")
        status = "FAIL"
    for c in chapters:
        if len(c["title"]) > MAX_TITLE:
            notes.append(f"'{c['stamp']}' title is {len(c['title'])} characters. Past {MAX_TITLE} it is cut in the player.")
            status = "WARN" if status == "PASS" else status
    if length is None:
        notes.append("Last chapter has no end. Pass --length 10:05 to check it and to size the last cut.")
    elif chapters[-1]["start"] >= length:
        notes.append(f"Last chapter starts at {chapters[-1]['stamp']}, past the stated length {clock(length)}.")
        status = "FAIL"
    return notes, status


def check_disclosure(text, body):
    out = []
    fiction = FICTION_RE.search(text)
    estimate = ESTIMATE_RE.search(text)
    advice = ADVICE_RE.search(text)
    out.append(("STORY IS FICTION", bool(fiction),
                "stated" if fiction else "Nothing says the characters and scenes are invented. Say it once, plainly."))
    out.append(("ESTIMATES LABELLED", bool(estimate),
                "stated" if estimate else "No figure is marked as an estimate. Every sourced-from-interviews number should be."))
    out.append(("NOT ADVICE", bool(advice),
                "stated" if advice else "No 'not financial/legal advice' line. Add it when money, health or law is in the story."))
    # Sources: bullets under a methodology heading.
    in_src, n_src = False, 0
    for line in body:
        if SOURCE_HEAD_RE.search(line) and not BULLET_RE.match(line):
            in_src = True
            continue
        if in_src:
            if BULLET_RE.match(line):
                n_src += 1
            elif line.strip() and n_src:
                break
    promised = SOURCE_PROMISE_RE.search(text)
    ok = n_src >= 2
    detail = f"{n_src} source lines listed" + (f", and the text promises '{promised.group(0)}'" if promised else "")
    if not ok:
        detail = "Fewer than two source lines under a methodology heading. A claim of 'real data' needs the list."
    out.append(("SOURCES LISTED", ok, detail))
    return out


def build_ledger(text, chapters):
    """Every number, once, tagged STATED or ESTIMATE, with where it first shows up."""
    ledger, seen = [], set()
    sents = sentences("\n".join(l for l in text.splitlines() if not CHAPTER_RE.match(l)))
    sources = [(s, "text") for s in sents] + [(c["title"], f"{c['stamp']}") for c in chapters]
    for s, where in sources:
        tag = "ESTIMATE" if ESTIMATE_RE.search(s) else "STATED"
        for m in NUMBER_RE.finditer(s):
            if m.group("pct1"):
                raw, unit, val = "%" + m.group("pct1"), "%", to_float(m.group("pct1"))
            else:
                raw, unit, val = m.group("val"), unit_norm(m.group("unit")), to_float(m.group("val"))
                raw = f"{raw} {m.group('unit')}".strip()
            key = (val, unit)
            if key in seen:
                if tag == "ESTIMATE":
                    for row in ledger:
                        if (row["value"], row["unit"]) == key:
                            row["tag"] = "ESTIMATE"
                continue
            seen.add(key)
            ledger.append({"raw": raw, "value": val, "unit": unit, "tag": tag, "where": where,
                           "context": s[:90] + ("..." if len(s) > 90 else "")})
    return ledger


def scaled(value, unit):
    return value * {"milyon": 1e6, "milyar": 1e9, "bin": 1e3}.get(unit, 1)


def derive(ledger):
    """Figures you can compute from the ones that are stated. Labelled DERIVED."""
    out = []
    by = lambda u: [r for r in ledger if r["unit"] == u]
    vehicles = [r for r in by("araç")]
    months = [r for r in by("ay")]
    money = [r for r in ledger if r["unit"] in ("milyon", "milyar") and
             re.search(r"(?i)ciro|revenue|gelir|sales", r["context"])]
    if vehicles and money:
        v, m = vehicles[0], money[0]
        total = scaled(m["value"], m["unit"])
        out.append({"label": "Average ticket per customer", "value": total / v["value"], "unit": "TL",
                    "from": f"{m['raw']} / {fmt_num(v['value'])} {v['unit']}"})
        if months:
            mo = months[0]
            out.append({"label": "Revenue per month", "value": total / mo["value"], "unit": "TL",
                        "from": f"{m['raw']} / {int(mo['value'])} ay"})
            out.append({"label": "Customers per month", "value": v["value"] / mo["value"], "unit": "",
                        "from": f"{fmt_num(v['value'])} / {int(mo['value'])} ay"})
    return out


def score_chapter(c):
    t = c["title"]
    s = 0
    s += 3 if re.search(r"\d", t) else 0
    s += 2 if re.search(r"[\"“”'‘’]", t) else 0
    s += 1 if "?" in t or ":" in t else 0
    s += 1 if re.search(r"%|TL|\$|€", t) else 0
    return s


def frame_plan(chapters):
    """Pick the chapters that make five to seven Story frames. Skeleton only."""
    if not chapters:
        return []
    n = min(MAX_FRAMES, max(3, min(len(chapters), 5)))
    opener = chapters[0]
    closer = chapters[-1]
    middle = [c for c in chapters[1:-1]]
    ranked = sorted(middle, key=lambda c: (-score_chapter(c), c["start"]))[: n - 3]
    ranked.sort(key=lambda c: c["start"])
    plan = [("THE OPEN", opener, "face or hand in frame one, mid-scene, no greeting")]
    for c in ranked:
        plan.append(("THE MIDDLE", c, "one idea, one number, said out loud"))
    ask_at = min(4, len(plan) + 1)
    plan.insert(ask_at - 1, ("THE ASK", None, "one sticker, picked by the job in SKILL.md, placed at frame 4"))
    plan.append(("THE CLOSE", closer, "the answer, or tomorrow's setup"))
    return plan


def reel_candidates(chapters, ledger):
    rows = []
    for c in chapters:
        if c["dur"] is None or not (REEL_MIN <= c["dur"] <= REEL_MAX):
            continue
        rows.append((score_chapter(c), c))
    rows.sort(key=lambda r: (-r[0], r[1]["start"]))
    return [c for s, c in rows if s > 0][:5]


def analyse(text, length):
    chapters, body = split_sections(text)
    chap_notes, chap_status = check_chapters(chapters, length)
    disclosure = check_disclosure(text, body)
    ledger = build_ledger(text, chapters)
    derived = derive(ledger)
    return {
        "chapters": chapters,
        "chapter_status": chap_status,
        "chapter_notes": chap_notes,
        "disclosure": [{"check": a, "pass": b, "detail": c} for a, b, c in disclosure],
        "ledger": ledger,
        "derived": derived,
        "frames": [{"role": r, "chapter": (c["stamp"] + " " + c["title"]) if c else None, "note": n}
                   for r, c, n in frame_plan(chapters)],
        "reel_cuts": [{"stamp": c["stamp"], "title": c["title"], "seconds": c["dur"]}
                      for c in reel_candidates(chapters, ledger)],
    }


def fmt_num(v):
    return f"{v:,.0f}".replace(",", ".") if abs(v) >= 1000 else (f"{v:.1f}".rstrip("0").rstrip(".").replace(".", ","))


def render(a, out=sys.stdout):
    w = lambda s="": print(s, file=out)
    ch = a["chapters"]
    w(f"SAGA AUDIT  ·  {len(ch)} chapters  ·  {len(a['ledger'])} figures")
    w("=" * 78)
    w(f"  {a['chapter_status']:<5} CHAPTERS")
    for n in a["chapter_notes"]:
        w(f"        - {n}")
    if not a["chapter_notes"]:
        w("        - first stamp is 0:00, three or more, every one over ten seconds")
    w()
    for d in a["disclosure"]:
        w(f"  {'PASS' if d['pass'] else 'FAIL':<5} {d['check']:<20} {d['detail']}")
    w()
    w("  LEDGER")
    w(f"  {'figure':<18} {'tag':<9} {'first seen':<10} context")
    for r in a["ledger"]:
        w(f"  {r['raw']:<18} {r['tag']:<9} {r['where']:<10} {r['context']}")
    est = sum(1 for r in a["ledger"] if r["tag"] == "ESTIMATE")
    w(f"  {est} of {len(a['ledger'])} figures sit in a sentence that calls itself an estimate.")
    if a["derived"]:
        w()
        w("  DERIVED  (computed here, not in the source. Say so if you use them.)")
        for d in a["derived"]:
            w(f"  {fmt_num(d['value']):>12} {d['unit']:<3} {d['label']:<30} = {d['from']}")
    w()
    w("  STORY SKELETON")
    for i, f in enumerate(a["frames"], 1):
        src = f["chapter"] or "-"
        w(f"  {i}  {f['role']:<11} {src:<44} {f['note']}")
    if a["reel_cuts"]:
        w()
        w("  REEL CUTS  (chapters of 15-75s that carry a number, a quote or a question)")
        for r in a["reel_cuts"]:
            w(f"  {r['stamp']:>7}  {r['seconds']:>3}s  {r['title']}")
    w()
    w("  Nothing is written yet. Run the skill on this skeleton.")


def main():
    ap = argparse.ArgumentParser(description="Audit a story-driven video description and cut it for Instagram.")
    ap.add_argument("file", help="description text file, or - for stdin")
    ap.add_argument("--length", help="video length, e.g. 10:05. Sizes the last chapter.")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    text = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    length = secs(args.length) if args.length else None
    a = analyse(text, length)
    if args.json:
        print(json.dumps(a, ensure_ascii=False, indent=2))
    else:
        render(a)
    failed = a["chapter_status"] == "FAIL" or any(not d["pass"] for d in a["disclosure"])
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
