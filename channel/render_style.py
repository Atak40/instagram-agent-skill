"""Aynı video, aynı ses: sadece çizim tarzı değişir. Kullanım: python3 render_style.py <slug> <tarz-no> [tr|en]"""
import os, sys
from PIL import ImageDraw
import render as R
from styles import STYLES
from timeline import intro, duration, timeline
from videos import VIDEOS
from scenes import SCENES

slug, k = sys.argv[1], int(sys.argv[2]) - 1
lang = sys.argv[3] if len(sys.argv) > 3 else "tr"
v = next(x for x in VIDEOS if x["slug"] == slug)
fs, A = SCENES[slug]
name, title, f = STYLES[k]
d0 = os.path.join(R.HERE, "videolar", slug)
out_dir = os.path.join(d0, "stiller"); os.makedirs(out_dir, exist_ok=True)
tmp = os.path.join(d0, f".tmp_{name}_{lang}"); os.makedirs(tmp, exist_ok=True)
p = R.enc(os.path.join(out_dir, f"{name}_{'instagram' if lang == 'tr' else 'youtube'}.mp4"), R.audio(v, tmp, lang))
tl = timeline(v)
DUR = duration(v)
for n in range(int(DUR * R.FPS)):
    sec = n / R.FPS
    img, i = R.frame(v, fs, A, sec, lang)
    if i >= 0:
        img = f(img, sec)
        if lang == "tr" and fs[i] != "QUOTE":
            st, en = tl[i]
            if st + 0.1 <= sec <= min(en, DUR - 1.0) - 0.1:
                R.subtitle(ImageDraw.Draw(img), v["lines"]["tr"][i])
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
for x in os.listdir(tmp):
    os.remove(os.path.join(tmp, x))
os.rmdir(tmp)
print("✓", title)
