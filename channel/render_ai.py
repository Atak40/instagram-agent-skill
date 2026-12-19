"""Yapay zekâ sahne görselleriyle video (Ken Burns hareketi + geçişler).
Kullanım: python3 render_ai.py <slug> <tarz-harfi> <ad> [tr|en]
Görseller: videolar/<slug>/ai-sahneler/<tarz>_s1.png, _s2, _s3, _s5 (+ istenirse _dusunce.png)"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from timeline import intro, duration, timeline
from videos import VIDEOS

slug, key, name = sys.argv[1], sys.argv[2], sys.argv[3]
lang = sys.argv[4] if len(sys.argv) > 4 else "tr"
v = next(x for x in VIDEOS if x["slug"] == slug)
d0 = os.path.join(R.HERE, "videolar", slug)
src = os.path.join(d0, "ai-sahneler")
W, H = R.W, R.H


def load(n):
    im = Image.open(os.path.join(src, f"{key}_{n}.png")).convert("RGB")
    s = max(W / im.width, H / im.height) * 1.12   # hareket payı
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)


SC = {0: load("s1"), 1: load("s2"), 2: load("s3"), 4: load("s5")}
# her sahne için kamera hareketi: (başlangıç zoom, bitiş zoom, x kayma, y kayma)
MOVE = {0: (1.0, 1.08, -0.3, 0.0), 1: (1.06, 1.0, 0.3, -0.2), 2: (1.0, 1.07, 0.0, 0.3), 4: (1.0, 1.1, 0.0, -0.3)}
THINK = os.path.join(src, f"{key}_dusunce.png")
THINK = Image.open(THINK).convert("RGB") if os.path.exists(THINK) else None
# düşünce balonu merkezi ve babanın başının yeri (fabrika sahnesi, tarza göre)
BUBBLE_AT, HEAD = {"a": ((270, 250), (470, 360)), "c": ((270, 270), (450, 430))}.get(key, ((270, 250), (470, 360)))
qbg = SC[4].filter(ImageFilter.GaussianBlur(30)).resize((W, H))
QBG = Image.blend(qbg, Image.new("RGB", (W, H), (250, 244, 232)), 0.78)


def kenburns(img, i, t):
    z0, z1, dx, dy = MOVE[i]
    e = t * t * (3 - 2 * t)
    z = z0 + (z1 - z0) * e
    cw, ch = W / z * (img.width / (W * 1.12)), H / z * (img.height / (H * 1.12))
    cw, ch = min(cw, img.width), min(ch, img.height)
    cx = img.width / 2 + dx * (img.width - cw) / 2 * (e * 2 - 1)
    cy = img.height / 2 + dy * (img.height - ch) / 2 * (e * 2 - 1)
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return img.resize((W, H), Image.BICUBIC, box=box)


def bubble(img, ts):
    """Babanın başının üstünde, içinde oğlunun olduğu düşünce balonu."""
    k = min(1, max(0, (ts - 0.6) / 0.8))
    if k <= 0 or THINK is None:
        return img
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    bx, by = BUBBLE_AT
    hx, hy = HEAD  # kafaya doğru küçük daireler
    for j, r in enumerate((16, 24, 34)):
        if k > j * 0.2:
            x, y = hx - (hx - bx) * (j + 1) / 4.5, hy - (hy - by) * (j + 1) / 4.5
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 235), outline=(60, 60, 70, 255), width=4)
    R0 = int(185 * min(1, k * 1.3))
    if R0 > 20:
        # bulut kenarı
        for a in range(0, 360, 30):
            px, py = bx + R0 * 0.95 * math.cos(math.radians(a)), by + R0 * 0.8 * math.sin(math.radians(a))
            rr = R0 * 0.32
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(255, 255, 255, 240), outline=(60, 60, 70, 255), width=4)
        for a in range(0, 360, 30):
            px, py = bx + R0 * 0.95 * math.cos(math.radians(a)), by + R0 * 0.8 * math.sin(math.radians(a))
            rr = R0 * 0.32 - 4
            d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=(255, 255, 255, 240))
        d.ellipse([bx - R0, by - R0 * 0.85, bx + R0, by + R0 * 0.85], fill=(255, 255, 255, 240))
        # içindeki oğul resmi (yuvarlak)
        ir = int(R0 * 0.82)
        ph = THINK.resize((2 * ir, int(2 * ir * THINK.height / THINK.width)), Image.LANCZOS)
        ph = ph.crop((0, (ph.height - 2 * ir) // 3, 2 * ir, (ph.height - 2 * ir) // 3 + 2 * ir))
        m = Image.new("L", ph.size, 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * ir, 2 * ir], fill=int(255 * k))
        lay.paste(ph, (bx - ir, by - ir), m)
    lay.putalpha(Image.eval(lay.getchannel("A"), lambda a: int(a * k)))
    out = img.convert("RGBA"); out.alpha_composite(lay)
    return out.convert("RGB")


tmp = os.path.join(d0, ".tmp_ai"); os.makedirs(tmp, exist_ok=True)
AUD = R.audio(v, tmp, lang)  # önce ses: 25 sn zaman çizelgesini kurar
tl, DUR = timeline(v, lang), duration(v, lang)
out = os.path.join(d0, "ai-video", f"{name}_{'instagram' if lang == 'tr' else 'youtube'}.mp4")
os.makedirs(os.path.dirname(out), exist_ok=True)
p = R.enc(out, AUD)
FADE = 0.35
for n in range(int(DUR * R.FPS)):
    sec = n / R.FPS
    if sec < intro(v):
        img = R.cover_frame(v, sec, lang)
    else:
        i = next(j for j, (a, b) in enumerate(tl) if sec < b or j == len(tl) - 1)
        st, en = tl[i]
        ts = sec - st
        if i == 3:
            img = QBG.copy()
            R.quote_scene(img, v, lang, ts, None)
        else:
            img = kenburns(SC[i], i, ts / (en - st))
            if i == 2:
                img = bubble(img, ts)
            # alt kısımda okunabilirlik için hafif karartma
            if lang == "tr":
                dk = Image.new("L", (W, H), 0)
                ImageDraw.Draw(dk).rectangle([0, 1280, W, 1560], fill=110)
                img.paste((0, 0, 0), (0, 0), dk.filter(ImageFilter.GaussianBlur(60)))
            if lang == "tr" and st + 0.1 <= sec <= min(en, DUR - 0.6) - 0.1:
                R.subtitle(ImageDraw.Draw(img), v["lines"]["tr"][i])
        edge = min(ts, en - ts)
        if edge < FADE:
            img = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, max(0, edge / FADE))
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
print("✓", out)
if lang == "en":
    R.write_srt(v)  # YouTube: 6 dil altyazı, İngilizce sesin zamanlamasına göre
    print("✓ altyazılar")
