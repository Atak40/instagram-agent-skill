"""Her video için klasör üretir: senaryo, 6 dil SRT, YouTube/Instagram metni, 2 kapak.
Kullanım:  python3 build.py
Kapağa kendi görselini koymak için: videonun klasörüne bg.png koy, tekrar çalıştır."""
import os, textwrap, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from videos import VIDEOS, STYLE

SLOT = 4.5          # her satır 4.5 sn
LANGS = {"en": "English", "tr": "Türkçe", "es": "Español", "pt": "Português", "de": "Deutsch", "fr": "Français"}
START = datetime.date(2026, 12, 16)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "videolar")


def ts(t):
    ms = int(round(t * 1000))
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def srt(lines):
    return "\n".join(f"{i+1}\n{ts(i*SLOT+0.1)} --> {ts((i+1)*SLOT-0.1)}\n{l}\n" for i, l in enumerate(lines))


def cover(path, text, color, bg=None, tag="30s PSYCHOLOGY", tr=False):
    W, H = 1080, 1920
    if bg and os.path.exists(bg):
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
    # alttan karartma, yazı okunur olsun
    shade = Image.new("L", (W, H))
    ImageDraw.Draw(shade).rectangle([0, 0, W, H], fill=0)
    for y in range(H // 3, H):
        ImageDraw.Draw(shade).line([(0, y), (W, y)], fill=int(190 * (y - H // 3) / (H * 2 / 3)))
    img = Image.composite(Image.new("RGB", (W, H)), img, shade)
    d = ImageDraw.Draw(img)
    up = text.replace("i", "İ").upper() if tr else text.upper()
    wrapped = textwrap.wrap(up, 14)
    size = 110
    while True:  # en uzun satır 940 px'e sığana kadar küçült
        f = ImageFont.truetype(FONT, size)
        if max(d.textlength(l, font=f) for l in wrapped) <= 940: break
        size -= 4
    y = 1050 - len(wrapped) * 65
    for line in wrapped:  # Reels/Shorts ızgarasında ortadaki güvenli alan
        w = d.textlength(line, font=f)
        d.text(((W - w) / 2, y), line, font=f, fill="white", stroke_width=6, stroke_fill="black")
        y += 135
    ft = ImageFont.truetype(FONT, 44)
    w = d.textlength(tag, font=ft)
    d.text(((W - w) / 2, y + 30), tag, font=ft, fill=(255, 210, 120))
    img.save(path)


for n, v in enumerate(VIDEOS):
    day = START + datetime.timedelta(days=n)
    d = os.path.join(OUT, v["slug"])
    os.makedirs(os.path.join(d, "altyazi"), exist_ok=True)
    for code in LANGS:
        with open(os.path.join(d, "altyazi", f"{code}.srt"), "w", encoding="utf-8") as fh:
            fh.write(srt(v["lines"][code]))
    sc = [f"# {v['slug']}  ({v['theme']})  →  {day:%d.%m.%Y} 21:00\n",
          "## Seslendirme (EN) + sahne görseli\n",
          "Her satırı kendi saniyesine koy. Görseli aynı aralığa koy.\n"]
    for i, (line, scene) in enumerate(zip(v["lines"]["en"], v["scenes"])):
        sc.append(f"**{i*SLOT:.1f} sn** — 🎙️ {line}\n\n"
                  f"🎨 `{scene}, {STYLE}`\n")
    sc.append(f"\nToplam süre: {6*SLOT+1:.0f} sn (sona 1 sn sessiz kapanış).\n")
    open(os.path.join(d, "senaryo.md"), "w", encoding="utf-8").write("\n".join(sc))
    open(os.path.join(d, "youtube.txt"), "w", encoding="utf-8").write(
        f"BAŞLIK:\n{v['yt_title']}\n\nAÇIKLAMA:\n{v['yt_desc']}\n\n{v['yt_tags']}\n\n"
        f"YAYIN: {day:%d.%m.%Y} 21:00 (Türkiye)\nALTYAZILAR: altyazi/ klasöründeki 6 .srt dosyası\n")
    open(os.path.join(d, "instagram.txt"), "w", encoding="utf-8").write(
        f"AÇIKLAMA:\n{v['ig_caption']}\n\n{v['ig_tags']}\n\n"
        f"YAYIN: {day:%d.%m.%Y} 21:00\nALTYAZI: altyazi/tr.srt videoya gömülü\n")
    bg = os.path.join(d, "bg.png")
    cover(os.path.join(d, "kapak_youtube.png"), v["cover_en"], v["color"], bg)
    cover(os.path.join(d, "kapak_instagram.png"), v["cover_tr"], v["color"], bg, tag="30 SANİYEDE PSİKOLOJİ", tr=True)
    print("✓", v["slug"], day)
