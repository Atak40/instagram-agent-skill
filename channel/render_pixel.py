"""Piksel tarzı videolar (aynı ses, aynı senaryo). Kullanım: python3 render_pixel.py <slug> <hd2d|8bit|lcd> [tr|en]"""
import os, sys, textwrap
from PIL import Image, ImageDraw
import render as R
import pixelart as P
from timeline import intro, duration, timeline
from videos import VIDEOS

slug, style = sys.argv[1], sys.argv[2]
lang = sys.argv[3] if len(sys.argv) > 3 else "tr"
v = next(x for x in VIDEOS if x["slug"] == slug)
fs = P.SCENES[slug]
NAMES = {"hd2d": "1-hd2d", "8bit": "7-8bit", "lcd": "9-yesil-lcd"}
BG = {"hd2d": (40, 30, 50), "8bit": (32, 32, 72), "lcd": (139, 172, 15)}
TXT = {"hd2d": (255, 240, 210), "8bit": (252, 252, 252), "lcd": (15, 56, 15)}
SUB = {"hd2d": (255, 225, 160), "8bit": (252, 160, 68), "lcd": (48, 98, 48)}


def stylize(small, ts):
    return {"hd2d": lambda s: P.hd2d(s, ts), "8bit": P.nes, "lcd": P.lcd}[style](small)


def quote(ts):
    q = v["quote"]
    sm = Image.new("RGB", (P.CW, P.CH), BG[style])
    d = ImageDraw.Draw(sm)
    port = P.portrait_small(os.path.join(R.HERE, "portreler", q["portrait"])).resize((56, 56), Image.BOX)
    d.rectangle([29, 13, 90, 74], fill=TXT[style])
    sm.paste(port, (32, 16))
    big = stylize(sm, ts)
    d = ImageDraw.Draw(big)
    R.centered(d, [q.get("name_" + lang, q["name"])], R.font_reg(52), 720, TXT[style])
    R.centered(d, [q["years"]], R.font_reg(36), 790, SUB[style])
    full = "“" + q[lang] + "”"
    f, rows = R.fit(d, full, R.REG, 60, 940, 28)
    words = full.split()
    shown = int(len(words) * min(1, max(0, ts - 0.4) / ((en - st) * 0.55)))
    y, c = 880, 0
    for row in rows:
        rw = row.split()
        w = d.textlength(row, font=f)
        d.text(((1080 - w) / 2, y), " ".join(rw[: max(0, shown - c)]), font=f, fill=TXT[style])
        c += len(rw); y += f.size * 1.3
    return big


d0 = os.path.join(R.HERE, "videolar", slug)
out_dir = os.path.join(d0, "stiller"); os.makedirs(out_dir, exist_ok=True)
tmp = os.path.join(d0, f".tmp_{style}_{lang}"); os.makedirs(tmp, exist_ok=True)
AUD = R.audio(v, tmp, lang)  # önce ses: 25 sn zaman çizelgesini kurar
tl, DUR = timeline(v, lang), duration(v, lang)
p = R.enc(os.path.join(out_dir, f"{NAMES[style]}_{'instagram' if lang == 'tr' else 'youtube'}.mp4"), AUD)
for n in range(int(DUR * R.FPS)):
    sec = n / R.FPS
    if sec < intro(v):
        img = R.cover_frame(v, sec, lang)
    else:
        i = next(j for j, (a, b) in enumerate(tl) if sec < b or j == len(tl) - 1)
        st, en = tl[i]
        ts = sec - st
        if fs[i] == "QUOTE":
            img = quote(ts)
        else:
            img = stylize(P.shot(fs[i], ts / (en - st), ts), ts)
            if lang == "tr" and st + 0.1 <= sec <= min(en, DUR - 0.6) - 0.1:
                R.subtitle(ImageDraw.Draw(img), v["lines"]["tr"][i])
        edge = min(ts, en - ts)
        if edge < 0.25:
            img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, max(0, edge / 0.25))
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
for x in os.listdir(tmp):
    os.remove(os.path.join(tmp, x))
os.rmdir(tmp)
print("✓", style)
