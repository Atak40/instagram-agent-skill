"""3D tarzı videolar (three.js + Chromium). Kullanım: python3 render_3d.py <slug> <cel|clay|realistic|lowpoly|voxel|vector> [tr|en]"""
import os, sys, json, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import render as R
from timeline import intro, duration, timeline
from videos import VIDEOS
from scenes import SCENES

slug, style = sys.argv[1], sys.argv[2]
lang = sys.argv[3] if len(sys.argv) > 3 else "tr"
NAMES = {"cel": "2-cel-3d", "realistic": "3-gercekci", "clay": "4-claymation", "voxel": "5-voxel",
         "vector": "6-arcade-vector", "lowpoly": "8-lowpoly",
         "silhouette": "10-siluet", "paper": "11-kagit", "watercolor": "12-suluboya"}
v = next(x for x in VIDEOS if x["slug"] == slug)
fs, A = SCENES[slug]
d0 = os.path.join(R.HERE, "videolar", slug)
tmp = os.path.join(d0, f".tmp_3d_{style}_{lang}"); os.makedirs(tmp, exist_ok=True)
os.makedirs(os.path.join(d0, "stiller"), exist_ok=True)
AUD = R.audio(v, tmp, lang)  # önce ses: 25 sn zaman çizelgesini kurar
tl, DUR = timeline(v, lang), duration(v, lang)
SCENE_IDX = {0: 0, 1: 1, 2: 2, 4: 3}  # zaman çizelgesi parçası -> 3D sahne

jobs, plan = [], []
for n in range(int(DUR * R.FPS)):
    sec = n / R.FPS
    if sec < intro(v):
        plan.append(("cover", sec)); continue
    i = next(j for j, (a, b) in enumerate(tl) if sec < b or j == len(tl) - 1)
    st, en = tl[i]
    ts = sec - st
    if fs[i] == "QUOTE":
        plan.append(("quote", sec)); continue
    jobs.append([n, SCENE_IDX[i], ts / (en - st), ts]); plan.append(("3d", n, i, sec, ts, en))
json.dump(jobs, open(os.path.join(tmp, "jobs.json"), "w"))
subprocess.run(["node", os.path.join(R.HERE, "three", "frames.js"), style, os.path.join(tmp, "jobs.json"), tmp], check=True)

rng = np.random.default_rng(1)
GRAIN = rng.normal(0, 1, (960, 540, 1)).astype(np.float32)
yv, xv = np.mgrid[0:1920, 0:1080]
VIG = np.clip(np.sqrt(((xv - 540) / 540) ** 2 + ((yv - 960) / 960) ** 2) - 0.45, 0, 1)[..., None].astype(np.float32)


def post(img, n):
    if style == "realistic":
        a = np.asarray(img, np.float32)
        b = np.asarray(Image.fromarray(np.clip((a - 215) * 2, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(35)), np.float32)
        g = np.repeat(np.repeat(np.roll(GRAIN, n * 37, 1), 2, 0), 2, 1) * 7
        a = ((a - 128) * 1.1 + 122 + b * 0.25 + g) * (1 - 0.6 * VIG)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if style == "vector":
        th = img.filter(ImageFilter.MaxFilter(5))
        a = np.asarray(th, np.float32)
        glow = np.asarray(th.filter(ImageFilter.GaussianBlur(14)), np.float32)
        a = a + glow * 1.4
        a[::6] *= 0.8
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if style == "clay":
        a = np.asarray(img, np.float32) * (1 - 0.4 * VIG)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if style == "watercolor":
        small = img.resize((360, 640), Image.LANCZOS).filter(ImageFilter.MedianFilter(5))
        a = np.asarray(small.resize((1080, 1920), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2)), np.float32)
        a = 255 - (255 - a) * (0.78 + 0.3 * BLOT)  # şeffaf, lekeli boya
        edge = np.asarray(small.convert("L").filter(ImageFilter.FIND_EDGES).resize((1080, 1920), Image.BICUBIC)
                          .filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None]
        a = a * (1 - np.clip(edge / 255 * 2.6, 0, 0.6)) * PAPER * PAPER
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if style == "paper":
        a = np.asarray(img, np.float32) * (0.94 + 0.06 * PAPER) * (1 - 0.3 * VIG)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if style == "silhouette":
        a = np.asarray(img, np.float32)
        b = np.asarray(img.resize((270, 480)).filter(ImageFilter.GaussianBlur(20)).resize((1080, 1920)), np.float32)
        a = (a + b * 0.35) * (1 - 0.35 * VIG)
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return img


_pp = np.asarray(Image.fromarray((rng.normal(0, 1, (480, 270)) * 40 + 128).clip(0, 255).astype(np.uint8))
                 .resize((1080, 1920), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3)), np.float32)
PAPER = (0.93 + 0.07 * (_pp / 255))[..., None]
_bl = np.asarray(Image.fromarray((rng.normal(0, 1, (24, 14)) * 60 + 128).clip(0, 255).astype(np.uint8))
                 .resize((1080, 1920), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40)), np.float32)
BLOT = ((_bl - _bl.min()) / (np.ptp(_bl) + 1e-6))[..., None]

p = R.enc(os.path.join(d0, "stiller", f"{NAMES[style]}_{'instagram' if lang == 'tr' else 'youtube'}.mp4"), AUD)
for item in plan:
    if item[0] == "cover":
        img = R.cover_frame(v, item[1], lang)
    elif item[0] == "quote":
        img, _ = R.frame(v, fs, A, item[1], lang)
    else:
        _, n, i, sec, ts, en = item
        img = Image.open(os.path.join(tmp, f"f{n:05d}.jpg")).convert("RGB").resize((1080, 1920), Image.LANCZOS)
        img = post(img, n)
        st = tl[i][0]
        if lang == "tr" and st + 0.1 <= sec <= min(en, DUR - 0.6) - 0.1:
            R.subtitle(ImageDraw.Draw(img), v["lines"]["tr"][i])
        edge = min(ts, en - ts)
        if edge < 0.25:
            img = Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, max(0, edge / 0.25))
    p.stdin.write(img.tobytes())
p.stdin.close(); p.wait()
shutil.rmtree(tmp)
print("✓", style)
