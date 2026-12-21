#!/usr/bin/env python3
"""
shotcheck.py - check that the direction made it into the composition.

Reads a Hyperframes index.html and its GSAP tweens and checks motion, light,
camera and sound, plus the things that break a frame-by-frame render. It reads
code, not pictures: a pass means the decisions are present, not that they are
good. Look at the frames as well.

Usage
  python3 shotcheck.py index.html

Exit code is 1 if anything FAILs.
"""

import re
import sys
from html.parser import HTMLParser

CALL_RE = re.compile(r"\.(to|from|fromTo)\(")
EASE_RE = re.compile(r"\bease\s*:\s*[\"']([^\"']+)")
FLAT = {"none", "linear", "power0"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags, self.scripts, self.in_script = [], [], False

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        self.in_script = tag == "script"

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_script = False

    def handle_data(self, data):
        if self.in_script:
            self.scripts.append(data)


def split_args(js, start):
    """Top-level arguments of the call whose '(' ends at start."""
    args, depth, quote, cur, i = [], 0, None, "", start
    while i < len(js):
        c = js[i]
        if quote:
            if c == "\\":
                cur += c
                i += 1
                c = js[i] if i < len(js) else ""
            elif c == quote:
                quote = None
        elif c in "\"'`":
            quote = c
        elif c in "([{":
            depth += 1
        elif c in ")]}":
            if depth == 0:
                break
            depth -= 1
        elif c == "," and depth == 0:
            args.append(cur.strip())
            cur = ""
            i += 1
            continue
        cur += c
        i += 1
    return args + [cur.strip()] if cur.strip() else args


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def tweens(js):
    default = re.search(r"defaults\s*:\s*\{[^}]*\bease\s*:\s*[\"']([^\"']+)", js)
    found = []
    for m in CALL_RE.finditer(js):
        args = split_args(js, m.end())
        head = 3 if m.group(1) == "fromTo" else 2
        if len(args) < head:
            continue
        ease = EASE_RE.search(args[head - 1])
        found.append({
            "target": args[0].strip("\"'`"),
            "ease": ease.group(1) if ease else default.group(1) if default else None,
            "at": number(args[head]) if len(args) > head else None,
        })
    return found


def check(html):
    page = Page()
    page.feed(html)
    js = re.sub(r"/\*.*?\*/|(?<!:)//[^\n]*", "", "\n".join(page.scripts), flags=re.S)
    tw = tweens(js)
    out = []

    def add(ok, name, good, bad, level="FAIL"):
        out.append(("PASS" if ok else level, name, good if ok else bad))

    add(tw, "TWEENS", f"{len(tw)} found", "no .to/.from/.fromTo calls found")
    if tw:
        flat = [t for t in tw if t["ease"] and t["ease"].split(".")[0] in FLAT]
        unset = [t for t in tw if t["ease"] is None]
        eases = {t["ease"] for t in tw if t["ease"]}
        add(len(flat) <= len(tw) / 4, "MOTION: SPEED", f"{len(flat)} constant-speed moves",
            f"{len(flat)} of {len(tw)} moves run at constant speed")
        add(not unset, "MOTION: CHOSEN", "every move has an ease",
            f"{len(unset)} moves use the default ease: " + ", ".join(t["target"] for t in unset[:3]))
        add(len(eases) >= 3, "MOTION: VARIETY", f"{len(eases)} different eases",
            f"only {len(eases)} different eases, so everything moves alike", "WARN")
        starts = [t["at"] for t in tw if t["at"] is not None]
        crowd = max((starts.count(s) for s in starts), default=0)
        add(crowd <= 4, "MOTION: STAGGER", f"at most {crowd} moves share a start",
            f"{crowd} moves start on the same frame", "WARN")

    keys = sum("data-key-light" in a for _, a in page.tags)
    add(keys >= 1, "LIGHT", f"{keys} key light(s) marked", "nothing marked data-key-light")

    has_cam = any(a.get("id") == "camera" for _, a in page.tags)
    moves = sum(t["target"] == "#camera" for t in tw)
    add(has_cam and moves, "CAMERA", f"{moves} camera move(s)",
        "#camera never moves. Fine if the sheet says it holds still" if has_cam
        else "no #camera element", "WARN" if has_cam else "FAIL")

    audio = [a for t, a in page.tags if t == "audio" or (t == "video" and "data-has-audio" in a)]
    add(audio, "SOUND", f"{len(audio)} sound(s)", "the shot is silent")
    known = [t["at"] for t in tw if t["at"] is not None]
    loose = [a.get("id") or a.get("src", "?") for a in audio
             if (number(a.get("data-start")) or 0) > 0
             and known and min(abs(number(a["data-start"]) - k) for k in known) > 0.1]
    if audio:
        add(not loose, "SOUND: SYNC", "every hit starts with a move",
            "no move starts within 0.1s of: " + ", ".join(loose), "WARN")

    breaks = re.findall(r"Math\.random|Date\.now|performance\.now|repeat\s*:\s*-1", js)
    if re.search(r"@keyframes", html):
        breaks.append("@keyframes")
    add(not breaks, "RENDER: SEEKABLE", "deterministic", "found " + ", ".join(sorted(set(breaks))))
    remote = [a["src"] for _, a in page.tags if re.match(r"(https?:)?//", a.get("src") or "")]
    add(not remote, "RENDER: LOCAL", "all sources are local", "remote: " + ", ".join(remote), "WARN")
    return out


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        sys.exit(0 if sys.argv[1:] in (["-h"], ["--help"]) else 2)
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            html = f.read()
    except OSError as e:
        sys.exit(f"shotcheck: {e}")
    results = check(html)
    print("\nSHOT CHECK\n" + "=" * 72)
    for level, name, note in results:
        print(f"  {level}  {name:<18}{note}")
    print()
    sys.exit(any(r[0] == "FAIL" for r in results))


if __name__ == "__main__":
    main()
