"""Bir aracın ürettiği sahne karelerini kapak, alıntı, altyazı ve sesle birleştirir.
Kullanım: python3 birlestir.py <kare klasörü> <çıkış.mp4> [altyazı yok: --nosub]
Kareler: f00000.jpg ... (sahne olmayan anlarda dosya gerekmez)."""
import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw, ImageFilter
import render as R
from videos import VIDEOS
import timeline as T

HERE = os.path.dirname(os.path.abspath(__file__))
plan = json.load(open(os.path.join(HERE, "plan_05_tr.json")))
v = next(x for x in VIDEOS if x["slug"] == "05-kiyaslama")
T.set_dynamic(v, "tr", [tuple(x) for x in plan["timeline"]])
tl, DUR, W, H = plan["timeline"], plan["duration"], R.W, R.H


def jobs():
    """Sahne kareleri için iş listesi: [kare, sahne(0-3), t]."""
    out = []
    for n in range(int(DUR * R.FPS)):
        sec = n / R.FPS
        if sec < plan["intro"]:
            continue
        i = next(j for j, (a, b) in enumerate(tl) if sec < b or j == len(tl) - 1)
        if i == 3:
            continue
        st, en = tl[i]
        out.append([n, {0: 0, 1: 1, 2: 2, 4: 3}[i], (sec - st) / (en - st)])
    return out


def main(frames, out_path, sub=True):
    src = os.path.join(R.HERE, "videolar", "05-kiyaslama", "ai-sahneler", "a_s5.png")
    qbg = Image.blend(Image.open(src).convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(30)),
                      Image.new("RGB", (W, H), (250, 244, 232)), 0.78)
    p = R.enc(out_path, os.path.join(HERE, "ses_tr.wav"))
    for n in range(int(DUR * R.FPS)):
        sec = n / R.FPS
        if sec < plan["intro"]:
            img = R.cover_frame(v, sec, "tr")
        else:
            i = next(j for j, (a, b) in enumerate(tl) if sec < b or j == len(tl) - 1)
            st, en = tl[i]; ts = sec - st
            if i == 3:
                img = qbg.copy(); R.quote_scene(img, v, "tr", ts, None)
            else:
                img = Image.open(os.path.join(frames, f"f{n:05d}.jpg")).convert("RGB").resize((W, H), Image.LANCZOS)
                if sub:
                    dk = Image.new("L", (W, H), 0); ImageDraw.Draw(dk).rectangle([0, 1280, W, 1560], fill=110)
                    img.paste((0, 0, 0), (0, 0), dk.filter(ImageFilter.GaussianBlur(60)))
                    if st + 0.1 <= sec <= min(en, DUR - 0.6) - 0.1:
                        R.subtitle(ImageDraw.Draw(img), v["lines"]["tr"][i])
            edge = min(ts, en - ts)
            if edge < 0.35:
                img = Image.blend(Image.new("RGB", (W, H)), img, max(0, edge / 0.35))
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    print("✓", out_path)


if __name__ == "__main__":
    if sys.argv[1] == "--jobs":
        json.dump(jobs(), open(sys.argv[2], "w")); print(len(jobs()), "kare")
    else:
        main(sys.argv[1], sys.argv[2], "--nosub" not in sys.argv)
