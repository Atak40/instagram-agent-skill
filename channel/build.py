"""Her video için klasör üretir: senaryo, 6 dil SRT, YouTube/Instagram metni, 2 kapak.
Kullanım:  python3 build.py
Kapağa kendi görselini koymak için: videonun klasörüne bg.png koy, tekrar çalıştır."""
import os, textwrap, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from videos import VIDEOS, STYLE
from timeline import cues, timeline, tts_lines, intro, duration

SLOT = 4.5          # her satır 4.5 sn
LANGS = {"en": "English", "tr": "Türkçe", "es": "Español", "pt": "Português", "de": "Deutsch", "fr": "Français"}
START = datetime.date(2026, 12, 16)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "videolar")


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def srt(cs):
    return "\n".join(f"{i+1}\n{ts(a)} --> {ts(b)}\n{l}\n" for i, (a, b, l) in enumerate(cs))


def cover(path, text, color, bg=None, tag="30s PSYCHOLOGY", tr=False):
    W, H = 1080, 1920
    has_bg = bool(bg and os.path.exists(bg))
    if has_bg:
        img = Image.open(bg).convert("RGB")
        s = max(W / img.width, H / img.height)
        img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1))
        img = img.crop(((img.width - W) // 2, (img.height - H) // 2, (img.width - W) // 2 + W, (img.height - H) // 2 + H))
    else:
        img = Image.new("RGB", (W, H))
        d = ImageDraw.Draw(img)
        for y in range(H):
            k = y / H
            d.line([(0, y), (W, y)], fill=tuple(int(c * (1 - k) + 8 * k) for c in color))
        img = img.filter(ImageFilter.GaussianBlur(2))
    d = ImageDraw.Draw(img)
    up = text.replace("i", "İ").upper() if tr else text.upper()
    wrapped = textwrap.wrap(up, 14)
    size = 110
    while True:  # en uzun satır 900 px'e sığana kadar küçült
        f = ImageFont.truetype(FONT, size)
        if max(d.textlength(l, font=f) for l in wrapped) <= 900: break
        size -= 4
    lh = size + 25
    top = 1330 if has_bg else 1050 - len(wrapped) * lh // 2
    box_h = len(wrapped) * lh + 110
    d.rounded_rectangle([50, top - 30, W - 50, top + box_h], 40, fill=(25, 25, 30))
    y = top
    for line in wrapped:
        w = d.textlength(line, font=f)
        d.text(((W - w) / 2, y), line, font=f, fill="white")
        y += lh
    ft = ImageFont.truetype(FONT, 44)
    w = d.textlength(tag, font=ft)
    d.text(((W - w) / 2, y + 15), tag, font=ft, fill=(255, 210, 120))
    img.save(path)


SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
RED, BLACK, PAPER = (205, 30, 40), (20, 20, 22), (244, 238, 226)
PORTRAITS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "portreler")


def fit(d, text, path, size, maxw, width_chars):
    while True:
        f = ImageFont.truetype(path, size)
        rows = textwrap.wrap(text, width_chars)
        if max(d.textlength(r, font=f) for r in rows) <= maxw:
            return f, rows
        size -= 4


def centered(d, rows, f, y, col, gap=1.25):
    for r in rows:
        w = d.textlength(r, font=f)
        d.text(((1080 - w) / 2, y), r, font=f, fill=col)
        y += f.size * gap
    return y


def portrait_circle(name, r):
    im = Image.open(os.path.join(PORTRAITS, name)).convert("L").convert("RGB")
    side = min(im.width, im.height)
    im = im.crop(((im.width - side) // 2, int((im.height - side) * 0.15),
                  (im.width - side) // 2 + side, int((im.height - side) * 0.15) + side)).resize((2 * r, 2 * r))
    mask = Image.new("L", (2 * r, 2 * r))
    ImageDraw.Draw(mask).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    return im, mask


def quote_cover(path, v, lang):
    W, H = 1080, 1920
    q = v["quote"]
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    hook = v["hook_" + lang]
    f, rows = fit(d, hook, REG, 66, 940, 26)
    y = centered(d, rows, f, 300, BLACK)
    topic = v["topic_" + lang]
    ft, rows = fit(d, topic, FONT, 260, 960, 20)
    y = centered(d, rows, ft, y + 10, RED, 1.05)
    r = 250
    cy = int(y + 40 + r)
    d.ellipse([540 - r - 14, cy - r - 14, 540 + r + 14, cy + r + 14], fill=RED)
    im, mask = portrait_circle(q["portrait"], r)
    img.paste(im, (540 - r, cy - r), mask)
    y = cy + r + 40
    fn = ImageFont.truetype(REG, 54)
    y = centered(d, [q.get("name_" + lang, q["name"])], fn, y, BLACK)
    fq, rows = fit(d, "“" + q[lang] + "”", SERIF, 50, 940, 34)
    centered(d, rows, fq, y + 20, BLACK)
    img.save(path)


def main():
    for n, v in enumerate(VIDEOS):
        day = START + datetime.timedelta(days=n)
        d = os.path.join(OUT, v["slug"])
        os.makedirs(os.path.join(d, "altyazi"), exist_ok=True)
        for code in LANGS:
            with open(os.path.join(d, "altyazi", f"{code}.srt"), "w", encoding="utf-8") as fh:
                fh.write(srt(cues(v, code)))
        sc = [f"# {v['slug']}  ({v['theme']})  →  {day:%d.%m.%Y} 21:00\n",
              "## Seslendirme (EN) + sahne görseli\n",
              "Her satırı kendi saniyesine koy. Görseli aynı aralığa koy.\n"]
        for (a, b), line, scene in zip(timeline(v), tts_lines(v), v["scenes"]):
            sc.append(f"**{a:.1f}–{b:.1f} sn** — 🎙️ {line}\n\n"
                      f"🎨 `{scene}, {STYLE}`\n")
        sc.append(f"\nİlk {intro(v)} sn kapak görseli. Toplam süre: {duration(v)} sn.\n")
        open(os.path.join(d, "senaryo.md"), "w", encoding="utf-8").write("\n".join(sc))
        open(os.path.join(d, "youtube.txt"), "w", encoding="utf-8").write(
            f"BAŞLIK:\n{v['yt_title']}\n\nAÇIKLAMA:\n{v['yt_desc']}\n\n{v['yt_tags']}\n\n"
            f"YAYIN: {day:%d.%m.%Y} 21:00 (Türkiye)\nALTYAZILAR: altyazi/ klasöründeki 6 .srt dosyası\n")
        open(os.path.join(d, "instagram.txt"), "w", encoding="utf-8").write(
            f"AÇIKLAMA:\n{v['ig_caption']}\n\n{v['ig_tags']}\n\n"
            f"YAYIN: {day:%d.%m.%Y} 21:00\nALTYAZI: altyazi/tr.srt videoya gömülü\n")
        bg = os.path.join(d, "bg.png")
        if "quote" in v:
            quote_cover(os.path.join(d, "kapak_youtube.png"), v, "en")
            quote_cover(os.path.join(d, "kapak_instagram.png"), v, "tr")
            print("✓", v["slug"], day)
            continue
        cover(os.path.join(d, "kapak_youtube.png"), v["cover_en"], v["color"], bg)
        cover(os.path.join(d, "kapak_instagram.png"), v["cover_tr"], v["color"], bg, tag="30 SANİYEDE PSİKOLOJİ", tr=True)
        print("✓", v["slug"], day)


if __name__ == "__main__":
    main()
