"""Tarz denemeleri: aynı sahne (baba-oğul sarılma), farklı çizim tarzları, tek resim.
Kullanım: python3 stills.py  -> videolar/02-babalar/tarz-resimleri/*.png"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "videolar", "02-babalar", "tarz-resimleri")
W, H, S = 1080, 1920, 2          # S: kenar yumuşatma için 2x çizim
GY = 1500                        # zemin
rng = np.random.default_rng(7)

# ------------------------------------------------------------ karakter etiket haritası
PARTS = ["bg", "f_leg_far", "f_leg", "f_shoe", "f_arm_far", "f_jacket", "f_shirt", "f_skin", "f_hair", "f_must",
         "c_leg_far", "c_leg", "c_shoe", "c_arm_far", "c_shirt", "c_skin", "c_hair", "f_arm", "f_hand", "c_arm"]
ID = {p: i for i, p in enumerate(PARTS)}


def P(x, y):
    return (x * S, y * S)


def capsule(d, a, b, r, c):
    d.line([P(*a), P(*b)], fill=c, width=int(2 * r * S))
    for x, y in (a, b):
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=c)


def poly(d, pts, c):
    d.polygon([P(*p) for p in pts], fill=c)


def circle(d, x, y, r, c):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=c)


def labels(dx=0):
    """Karakterleri parça numaralarıyla çiz (renk = parça kimliği)."""
    L = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(L)
    fx, cx = 640 + dx, 455 + dx
    # --- baba (sola bakıyor, hafif eğik)
    capsule(d, (fx + 22, 1120), (fx + 34, GY - 22), 36, ID["f_leg_far"])
    capsule(d, (fx - 8, 1120), (fx - 22, GY - 22), 38, ID["f_leg"])
    for x in (fx + 30, fx - 26):
        poly(d, [(x - 52, GY - 40), (x + 30, GY - 40), (x + 34, GY), (x - 62, GY), (x - 62, GY - 18)], ID["f_shoe"])
    capsule(d, (fx + 10, 880), (cx + 70, 1120), 30, ID["f_arm_far"])          # sırtı saran kol
    poly(d, [(fx - 92, 860), (fx + 60, 850), (fx + 72, 1000), (fx + 62, 1150), (fx - 60, 1150), (fx - 84, 1000)],
         ID["f_jacket"])
    poly(d, [(fx - 64, 862), (fx - 10, 860), (fx - 30, 1010), (fx - 58, 1000)], ID["f_shirt"])     # gömlek önü
    capsule(d, (fx - 20, 840), (fx - 26, 800), 26, ID["f_skin"])                # boyun
    circle(d, fx - 40, 745, 76, ID["f_skin"])                                    # baş
    d.chord([(fx - 40 - 80) * S, (745 - 84) * S, (fx - 40 + 80) * S, (745 + 60) * S], 170, 330, fill=ID["f_hair"])
    poly(d, [(fx + 10, 700), (fx + 40, 720), (fx + 38, 790), (fx + 18, 800)], ID["f_hair"])
    circle(d, fx - 4, 760, 16, ID["f_skin"])                                     # kulak
    poly(d, [(fx - 112, 778), (fx - 66, 770), (fx - 60, 790), (fx - 112, 796)], ID["f_must"])
    poly(d, [(fx - 112, 745), (fx - 128, 772), (fx - 108, 776)], ID["f_skin"])   # burun
    # --- çocuk (sağa bakıyor, babasına sarılıyor)
    capsule(d, (cx - 16, 1250), (cx - 30, GY - 16), 27, ID["c_leg_far"])
    capsule(d, (cx + 14, 1250), (cx + 20, GY - 16), 28, ID["c_leg"])
    for x in (cx - 28, cx + 22):
        poly(d, [(x - 24, GY - 30), (x + 40, GY - 30), (x + 44, GY), (x - 30, GY)], ID["c_shoe"])
    capsule(d, (cx + 20, 1090), (fx + 20, 1130), 22, ID["c_arm_far"])
    poly(d, [(cx - 58, 1062), (cx + 52, 1058), (cx + 60, 1180), (cx + 50, 1270), (cx - 54, 1270), (cx - 62, 1180)],
         ID["c_shirt"])
    capsule(d, (cx + 6, 1050), (cx + 8, 1030), 20, ID["c_skin"])
    circle(d, cx + 14, 965, 74, ID["c_skin"])
    d.chord([(cx + 14 - 80) * S, (965 - 86) * S, (cx + 14 + 80) * S, (965 + 40) * S], 175, 345, fill=ID["c_hair"])
    poly(d, [(cx - 66, 930), (cx - 36, 920), (cx - 40, 1000), (cx - 62, 990)], ID["c_hair"])
    circle(d, cx - 18, 975, 14, ID["c_skin"])
    capsule(d, (cx + 30, 1090), (fx - 40, 1110), 23, ID["c_arm"])               # ön kol: babanın beline
    # --- babanın öndeki kolu: çocuğun başını okşar
    capsule(d, (fx - 30, 890), (fx - 120, 1000), 32, ID["f_arm"])
    capsule(d, (fx - 120, 1000), (cx + 60, 905), 28, ID["f_arm"])
    circle(d, cx + 46, 900, 30, ID["f_hand"])
    return L.resize((W, H), Image.NEAREST), (fx, cx)


def face_lines(d, fx, cx, col, w=5):
    # kapalı, gülümseyen gözler + ağız
    d.arc([fx - 100, 722, fx - 74, 744], 200, 340, fill=col, width=w)
    d.arc([fx - 104, 800, fx - 76, 820], 20, 160, fill=col, width=w)
    d.arc([cx + 50, 948, cx + 78, 968], 200, 340, fill=col, width=w)
    d.arc([cx + 52, 1004, cx + 80, 1024], 20, 160, fill=col, width=w)
    d.ellipse([cx + 44, 980, cx + 70, 996], fill=(240, 140, 130))  # yanak


def edges(L, width=3):
    a = np.asarray(L).astype(np.int16)
    e = np.zeros(a.shape, bool)
    e[1:] |= a[1:] != a[:-1]; e[:, 1:] |= a[:, 1:] != a[:, :-1]
    m = Image.fromarray((e * 255).astype(np.uint8))
    return m.filter(ImageFilter.MaxFilter(width)) if width > 1 else m


def colorize(L, pal):
    lut = np.zeros((256, 3), np.uint8)
    for k, v in pal.items():
        lut[ID[k]] = v
    return Image.fromarray(lut[np.asarray(L)])


def mask(L, ids=None):
    a = np.asarray(L)
    m = a > 0 if ids is None else np.isin(a, [ID[i] for i in ids])
    return Image.fromarray((m * 255).astype(np.uint8))


def vgrad(c1, c2, h=H, w=W, stops=None):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c1, np.float32) * (1 - t) + np.array(c2, np.float32) * t
    return Image.fromarray(np.repeat(a, w, 1).astype(np.uint8))


def hills(d, base, amp, freq, phase, col, top=None):
    pts = [(0, H)]
    for x in range(0, W + 20, 20):
        y = base + amp * math.sin(x * freq + phase) + amp * 0.4 * math.sin(x * freq * 2.7 + phase * 1.7)
        pts.append((x, y))
    pts.append((W, H))
    d.polygon(pts, fill=col)


def noise_img(scale, blur, lo=0.9, hi=1.0):
    n = rng.normal(0, 1, (H // scale, W // scale))
    im = Image.fromarray(((n - n.min()) / np.ptp(n) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    im = im.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im, np.float32) / 255
    return (lo + (hi - lo) * a)[..., None]


PAL = {"f_leg_far": (52, 50, 66), "f_leg": (70, 66, 86), "f_shoe": (40, 30, 28), "f_arm_far": (96, 70, 54),
       "f_jacket": (124, 90, 66), "f_shirt": (120, 160, 200), "f_skin": (236, 190, 156), "f_hair": (176, 176, 184),
       "f_must": (150, 150, 158), "c_leg_far": (44, 66, 120), "c_leg": (60, 86, 150), "c_shoe": (240, 240, 240),
       "c_arm_far": (190, 60, 60), "c_shirt": (226, 82, 76), "c_skin": (244, 200, 168), "c_hair": (96, 62, 40),
       "f_arm": (124, 90, 66), "f_hand": (236, 190, 156), "c_arm": (226, 82, 76)}


# ------------------------------------------------------------ tarzlar
def flat():
    """Düz vektör illüstrasyon: gün batımı, katmanlı tepeler, uzun gölge."""
    L, (fx, cx) = labels()
    im = vgrad((255, 196, 120), (244, 120, 110)).convert("RGB")
    d = ImageDraw.Draw(im)
    d.ellipse([230, 980, 630, 1380], fill=(255, 232, 170))
    hills(d, 1250, 40, 0.006, 1.0, (222, 120, 120))
    hills(d, 1340, 30, 0.009, 2.5, (176, 92, 110))
    d.rectangle([0, GY, W, H], fill=(120, 64, 92))
    sh = mask(L).transform((W, H), Image.AFFINE, (1, 1.6, -1.6 * GY, 0, 3.2, -2.2 * GY)).filter(ImageFilter.GaussianBlur(6))
    im.paste((92, 46, 74), (0, 0), sh.point(lambda v: v * 0.6))
    ch = colorize(L, PAL)
    # gölge tarafı: sağdan gelen ışık yok, soldan güneş -> sağ kenar koyu
    shade = mask(L).filter(ImageFilter.GaussianBlur(1))
    sh2 = ImageChops.subtract(shade, ImageChops.offset(shade, -22, 0))
    ch = Image.composite(Image.blend(ch, Image.new("RGB", ch.size, (70, 40, 70)), 0.35), ch, sh2)
    rim = ImageChops.subtract(shade, ImageChops.offset(shade, 10, 0))
    ch = Image.composite(Image.blend(ch, Image.new("RGB", ch.size, (255, 230, 180)), 0.55), ch, rim)
    im.paste(ch, (0, 0), mask(L))
    d = ImageDraw.Draw(im)
    face_lines(d, fx, cx, (70, 40, 40))
    for i, (x, y, s) in enumerate([(560, 560, 34), (620, 470, 24), (520, 420, 18)]):
        heart(d, x, y, s, (236, 70, 90))
    return im


def heart(d, x, y, s, c):
    d.ellipse([x - s, y - s * 0.6, x, y + s * 0.4], fill=c)
    d.ellipse([x, y - s * 0.6, x + s, y + s * 0.4], fill=c)
    d.polygon([(x - s * 0.97, y), (x + s * 0.97, y), (x, y + s * 1.1)], fill=c)


def silhouette():
    L, (fx, cx) = labels()
    im = vgrad((40, 30, 90), (250, 150, 90)).convert("RGB")
    a = np.asarray(im, np.float32)
    t = np.linspace(0, 1, H)[:, None, None]
    a = a * (1 - 0.6 * np.clip((t - 0.55) * 3, 0, 1)) + np.array([255, 120, 80]) * 0.6 * np.clip((t - 0.55) * 3, 0, 1)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    glow = Image.new("RGB", (W, H)); gd = ImageDraw.Draw(glow)
    gd.ellipse([140, 900, 940, 1700], fill=(255, 200, 120)); glow = glow.filter(ImageFilter.GaussianBlur(120))
    im = ImageChops.add(im, glow)
    d = ImageDraw.Draw(im)
    d.ellipse([340, 1080, 740, 1480], fill=(255, 236, 180))
    for i in range(80):
        x, y = rng.integers(0, W), rng.integers(0, 700)
        r = rng.random() * 3 + 1
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255))
    hills(d, 1400, 30, 0.005, 0.4, (60, 30, 60))
    d.rectangle([0, GY, W, H], fill=(18, 10, 22))
    tree(d, 900, GY, (18, 10, 22))
    im.paste((18, 10, 22), (0, 0), mask(L))
    heart(d, 540, 760, 30, (255, 90, 110))
    # yerde yansıma
    refl = mask(L).transpose(Image.FLIP_TOP_BOTTOM).transform((W, H), Image.AFFINE, (1, 0, 0, 0, 1, H - 2 * GY))
    return im


def tree(d, x, y, c):
    d.polygon([(x - 14, y), (x + 14, y), (x + 6, y - 300), (x - 6, y - 300)], fill=c)
    for k, (dx, dy, r) in enumerate([(0, -380, 110), (-90, -320, 80), (90, -330, 90), (-40, -460, 80), (60, -450, 70)]):
        d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=c)


def lineart():
    """Krem kâğıt üstüne mürekkep çizgi + hafif suluboya + tek kırmızı vurgu."""
    L, (fx, cx) = labels()
    paper = np.full((H, W, 3), (246, 239, 226), np.float32) * noise_img(3, 1.5, 0.94, 1.0)
    im = Image.fromarray(paper.astype(np.uint8))
    wash = colorize(L, PAL).filter(ImageFilter.GaussianBlur(5))
    m = mask(L).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(10)).point(lambda v: v * 0.55)
    im.paste(wash, (14, -10), m)
    ink = edges(L, 5).filter(ImageFilter.GaussianBlur(0.8))
    im.paste((40, 34, 40), (0, 0), ink)
    d = ImageDraw.Draw(im)
    d.line([(120, GY + 4), (960, GY - 2)], fill=(40, 34, 40), width=5)
    for k in range(6):
        x = 220 + k * 120
        d.line([(x, GY + 30 + (k % 2) * 8), (x + 60, GY + 30 + (k % 2) * 8)], fill=(120, 110, 110), width=3)
    face_lines(d, fx, cx, (40, 34, 40), 6)
    heart(d, 545, 690, 46, (214, 52, 64))
    return im


def chalk():
    L, (fx, cx) = labels()
    board = np.full((H, W, 3), (38, 58, 50), np.float32) * noise_img(6, 8, 0.85, 1.05)
    im = Image.fromarray(np.clip(board, 0, 255).astype(np.uint8))
    # pastel dolgu: yatık tebeşir çizgileri
    fill = colorize(L, {k: tuple(int(c * 0.5 + 255 * 0.5) for c in v) for k, v in PAL.items()})
    hatch = Image.new("L", (W, H), 0); hd = ImageDraw.Draw(hatch)
    for i in range(-H, W + H, 9):
        hd.line([(i, 0), (i + H * 0.5, H)], fill=int(150 + rng.random() * 90), width=4)
    hatch = ImageChops.multiply(hatch, mask(L))
    grit = Image.fromarray((rng.random((H, W)) > 0.35).astype(np.uint8) * 255)
    im.paste(fill, (0, 0), ImageChops.multiply(hatch, grit))
    line = ImageChops.multiply(edges(L, 5), Image.fromarray((rng.random((H, W)) > 0.25).astype(np.uint8) * 255))
    im.paste((240, 240, 230), (0, 0), line)
    d = ImageDraw.Draw(im)
    for k in range(3):
        d.line([(80, GY + k * 3), (1000, GY - 6 + k * 4)], fill=(220, 220, 210), width=3)
    face_lines(d, fx, cx, (240, 240, 230), 6)
    heart(d, 545, 690, 46, (240, 120, 140))
    d.arc([90, 120, 330, 360], 0, 360, fill=(250, 220, 120), width=6)
    for a in range(0, 360, 30):
        r1, r2 = 140, 190
        d.line([(210 + r1 * math.cos(math.radians(a)), 240 + r1 * math.sin(math.radians(a))),
                (210 + r2 * math.cos(math.radians(a)), 240 + r2 * math.sin(math.radians(a)))], fill=(250, 220, 120), width=6)
    dust = Image.fromarray((rng.random((H, W)) > 0.996).astype(np.uint8) * 120)
    im.paste((230, 230, 220), (0, 0), dust.filter(ImageFilter.GaussianBlur(1)))
    return im


def neon():
    L, (fx, cx) = labels()
    im = vgrad((10, 6, 24), (30, 10, 40)).convert("RGB")
    d = ImageDraw.Draw(im)
    for k in range(14):  # perspektif zemin ızgarası
        y = GY + (k ** 1.7) * 6
        d.line([(0, y), (W, y)], fill=(90, 30, 120), width=2)
    for k in range(-10, 11):
        d.line([(540 + k * 40, GY), (540 + k * 220, H)], fill=(90, 30, 120), width=2)
    a = np.asarray(L)
    f = Image.fromarray(np.where(np.isin(a, [i for p, i in ID.items() if p.startswith("f_")]), 1, np.where(a > 0, 2, 0)).astype(np.uint8))
    lines = Image.new("RGB", (W, H))
    lines.paste((60, 240, 255), (0, 0), edges(L, 5))
    # çocuk parçaları pembe
    lines = Image.composite(Image.new("RGB", (W, H), (255, 70, 200)), lines,
                            ImageChops.multiply(edges(L, 5), mask(L, [p for p in PARTS if p.startswith("c_")]).filter(ImageFilter.MaxFilter(5))))
    ld = ImageDraw.Draw(lines)
    face_lines(ld, fx, cx, (255, 255, 255), 5)
    heart(ld, 545, 690, 46, (255, 60, 120))
    glow = lines.filter(ImageFilter.GaussianBlur(14))
    im = ImageChops.add(ImageChops.add(im, glow), ImageChops.add(glow, lines))
    d = ImageDraw.Draw(im)
    d.ellipse([240, 260, 840, 860], outline=(255, 120, 60), width=6)
    for k in range(6):
        y = 640 + k * 40
        d.rectangle([240, y, 840, y + 14 - k * 2], fill=(10, 6, 24))
    return ImageChops.add(im, im.filter(ImageFilter.GaussianBlur(30)), scale=1.6)


def storybook():
    """Çocuk kitabı: yumuşak pastel boya kalemi dokusu, kalın sıcak kontur."""
    L, (fx, cx) = labels()
    im = Image.new("RGB", (W, H), (250, 240, 222))
    d = ImageDraw.Draw(im)
    # pencere ve duvar
    d.rectangle([0, 0, W, GY], fill=(244, 222, 196))
    for x in range(0, W, 90):
        d.line([(x, 0), (x, GY)], fill=(236, 210, 182), width=4)
    d.rounded_rectangle([180, 220, 900, 900], 30, fill=(140, 90, 70))
    d.rounded_rectangle([206, 246, 874, 874], 20, fill=(255, 206, 150))
    d.ellipse([560, 430, 760, 630], fill=(255, 244, 200))
    d.line([(540, 246), (540, 874)], fill=(140, 90, 70), width=20)
    d.line([(206, 560), (874, 560)], fill=(140, 90, 70), width=20)
    d.rectangle([0, GY, W, H], fill=(196, 140, 100))
    for y in range(GY + 40, H, 70):
        d.line([(0, y), (W, y)], fill=(176, 122, 86), width=5)
    d.ellipse([280, GY - 30, 820, GY + 40], fill=(170, 116, 84))
    pal = {k: tuple(int(c * 0.85 + 255 * 0.15) for c in v) for k, v in PAL.items()}
    ch = colorize(L, pal)
    tex = noise_img(2, 0.6, 0.82, 1.08)
    ch = Image.fromarray(np.clip(np.asarray(ch, np.float32) * tex, 0, 255).astype(np.uint8))
    im.paste(ch, (0, 0), mask(L))
    im.paste((92, 58, 46), (0, 0), edges(L, 7).filter(ImageFilter.GaussianBlur(1)))
    d = ImageDraw.Draw(im)
    face_lines(d, fx, cx, (92, 58, 46), 7)
    for x, y, s in [(540, 650, 40), (600, 560, 26)]:
        heart(d, x, y, s, (230, 80, 90))
    a = np.asarray(im, np.float32) * noise_img(2, 0.8, 0.95, 1.02)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def papercut():
    """Katman katman kesilmiş kâğıt: her katman gölge bırakır."""
    L, (fx, cx) = labels()
    im = vgrad((250, 214, 160), (246, 170, 140)).convert("RGB")
    layers = [(1180, 70, 0.004, 0.3, (240, 150, 130)), (1290, 55, 0.007, 1.9, (214, 110, 110)),
              (1400, 40, 0.010, 3.1, (170, 80, 100)), (1520, 30, 0.013, 0.7, (120, 56, 86))]
    sun = Image.new("L", (W, H), 0); ImageDraw.Draw(sun).ellipse([330, 700, 750, 1120], fill=255)
    im.paste((255, 240, 200), (0, 0), sun)
    tex = noise_img(2, 0.7, 0.93, 1.03)
    for i, (base, amp, fq, ph, col) in enumerate(layers):
        m = Image.new("L", (W, H), 0); hills(ImageDraw.Draw(m), base, amp, fq, ph, 255)
        if i == 2:
            m = ImageChops.lighter(m, mask(L))
        shadow = m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * 0.45)
        im.paste((60, 20, 40), (6, -10), shadow)
        layer = Image.fromarray(np.clip(np.full((H, W, 3), col, np.float32) * tex, 0, 255).astype(np.uint8))
        im.paste(layer, (0, 0), m)
    d = ImageDraw.Draw(im)
    heart(d, 545, 700, 44, (226, 60, 80))
    for x, y in [(200, 400), (260, 360), (320, 410)]:
        d.arc([x - 20, y - 10, x, y + 10], 200, 340, fill=(120, 56, 86), width=5)
        d.arc([x, y - 10, x + 20, y + 10], 200, 340, fill=(120, 56, 86), width=5)
    return im


STYLES = [("A-duz-illustrasyon", flat), ("B-siluet-gunbatimi", silhouette), ("C-cizgi-suluboya", lineart),
          ("D-tebesir", chalk), ("E-neon", neon), ("F-cocuk-kitabi", storybook), ("G-kagit-katman", papercut)]

if __name__ == "__main__":
    import sys
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]
    for name, fn in STYLES:
        if only and not any(name.startswith(o) for o in only):
            continue
        fn().convert("RGB").save(os.path.join(OUT, name + ".png"))
        print("✓", name)
