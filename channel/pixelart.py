"""Piksel-sanat sahneleri (180x320 tuval, 6x büyütülür). Detaylı karakterler, konturlar, gölgeler.
Aynı sahne 3 tarza dönüşür: 8-bit (NES paleti), yeşil LCD (4 yeşil), HD-2D (ışık, bloom, alan derinliği)."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PW, PH, S = 180, 320, 6
GROUND = 214
OUTLINE = (24, 20, 28)

FATHER = dict(skin=(226, 178, 140), skin_d=(190, 136, 104), hair=(150, 150, 155), hair_d=(110, 110, 118),
              shirt=(70, 110, 160), shirt_d=(48, 78, 120), pants=(70, 60, 54), pants_d=(50, 42, 38),
              shoes=(40, 32, 30), mustache=True)
CHILD = dict(skin=(236, 192, 156), skin_d=(200, 150, 118), hair=(60, 40, 30), hair_d=(40, 26, 20),
             shirt=(200, 90, 80), shirt_d=(150, 62, 56), pants=(60, 70, 100), pants_d=(42, 50, 74),
             shoes=(50, 40, 36), mustache=False)
WORKER = dict(FATHER, shirt=(214, 140, 40), shirt_d=(170, 100, 24), helmet=True)


def dv(a):
    r = math.radians(a)
    return math.sin(r), math.cos(r)


def limb(d, p, a1, a2, l1, l2, w, col, col2):
    k = (p[0] + l1 * dv(a1)[0], p[1] + l1 * dv(a1)[1])
    e = (k[0] + l2 * dv(a2)[0], k[1] + l2 * dv(a2)[1])
    d.line([p, k], fill=col, width=w)
    d.line([k, e], fill=col2, width=w)
    return e


def person(layer, x, fy, look, face=1, sit=False, lean=0, arms=((15, 10), (-15, -10)), legs=None,
           blink=False, mouth="flat", tear=None):
    """x: merkez, fy: ayak tabanı (oturunca kalça yüksekliği+). face: 1 sağ, -1 sol."""
    d = ImageDraw.Draw(layer)
    if sit:
        hip = (x, fy - 14)
        legs = legs or ((90 * face, 0), (90 * face, 0))
    else:
        hip = (x, fy - 22)
        legs = legs or ((-6, 2), (6, -2))
    lx, ly = dv(180 + lean)
    sh = (hip[0] + lx * 17, hip[1] + ly * 17)
    # arka kol
    a_back = arms[1]
    limb(d, (sh[0] - face, sh[1] + 2), a_back[0], a_back[1], 8, 8, 4, look["shirt_d"], look["skin_d"])
    # bacaklar
    for i, (a1, a2) in enumerate(legs):
        e = limb(d, (hip[0] + (2 if i else -2), hip[1]), a1, a2, 10, 10, 5,
                 look["pants_d"] if i == 0 else look["pants"], look["pants_d"] if i == 0 else look["pants"])
        d.rectangle([e[0] - 2 + (2 * face if True else 0), e[1] - 1, e[0] + 2 + 2 * face, e[1] + 1], fill=look["shoes"])
    # gövde
    tw = 6
    pts = [(hip[0] - tw, hip[1]), (hip[0] + tw, hip[1]), (sh[0] + tw + 1, sh[1]), (sh[0] - tw - 1, sh[1])]
    d.polygon(pts, fill=look["shirt"])
    d.polygon([(hip[0] - tw * face, hip[1]), (hip[0] - (tw - 3) * face, hip[1]),
               (sh[0] - (tw - 2) * face, sh[1]), (sh[0] - (tw + 1) * face, sh[1])], fill=look["shirt_d"])
    d.line([(hip[0] - tw, hip[1] - 1), (hip[0] + tw, hip[1] - 1)], fill=look["pants_d"], width=2)  # kemer
    # baş
    hx, hy = sh[0] + lx * 9, sh[1] + ly * 9
    d.rectangle([hx - 2, sh[1] - 3, hx + 1, sh[1]], fill=look["skin_d"])
    d.ellipse([hx - 9, hy - 10, hx + 9, hy + 8], fill=look["skin"])
    d.ellipse([hx - 9 * face - 1, hy - 1, hx - 9 * face + 2, hy + 3], fill=look["skin_d"])  # kulak
    if look.get("helmet"):
        d.chord([hx - 8, hy - 9, hx + 8, hy + 3], 180, 360, fill=(240, 200, 40))
        d.line([(hx - 9, hy - 3), (hx + 9, hy - 3)], fill=(200, 160, 30), width=2)
    else:
        d.chord([hx - 10, hy - 12, hx + 10, hy + 2], 180, 360, fill=look["hair"])
        d.polygon([(hx - 10 * face, hy - 5), (hx - 4 * face, hy - 6), (hx - 9 * face, hy + 2)], fill=look["hair"])
        d.line([(hx - 5, hy - 10), (hx + 2, hy - 11)], fill=tuple(min(255, c + 40) for c in look["hair"]))  # parlama
    ex = hx + 2 * face
    if blink:
        d.line([(ex - 1, hy), (ex + 1, hy)], fill=OUTLINE)
        d.line([(ex + 4 * face - 1, hy), (ex + 4 * face + 1, hy)], fill=OUTLINE)
    else:
        for exx in (ex, ex + 5 * face):
            d.rectangle([exx - 1, hy - 2, exx, hy + 1], fill=OUTLINE)
            d.point((exx - (1 if face > 0 else 0), hy - 2), fill=(255, 255, 255))
    d.line([(ex - 1, hy - 4), (ex + 1, hy - 4)], fill=look["hair_d"]); d.line([(ex + 5 * face - 1, hy - 4), (ex + 5 * face + 1, hy - 4)], fill=look["hair_d"])
    d.point((ex + 7 * face, hy + 3), fill=(240, 150, 140))  # yanak
    if look.get("mustache"):
        d.line([(ex - 1, hy + 4), (ex + 5 * face, hy + 4)], fill=look["hair_d"], width=2)
    my = hy + 6
    if mouth == "smile":
        d.point([(ex, my), (ex + 1 * face, my + 1), (ex + 2 * face, my + 1), (ex + 3 * face, my)], fill=OUTLINE)
    elif mouth == "sad":
        d.point([(ex, my + 1), (ex + 1 * face, my), (ex + 2 * face, my), (ex + 3 * face, my + 1)], fill=OUTLINE)
    else:
        d.line([(ex, my), (ex + 3 * face, my)], fill=look["skin_d"])
    if tear is not None:
        ty = hy + 1 + int(tear * 8)
        d.rectangle([ex + 4 * face, ty, ex + 4 * face + 1, ty + 2], fill=(120, 190, 255))
    # ön kol
    a_f = arms[0]
    hand = limb(d, (sh[0] + face, sh[1] + 2), a_f[0], a_f[1], 8, 8, 3, look["shirt"], look["skin"])
    d.rectangle([hand[0] - 1, hand[1] - 1, hand[0] + 1, hand[1] + 1], fill=look["skin"])
    return hand, (hx, hy)


def outlined(layer, col=OUTLINE):
    """RGBA katmanın etrafına 1 piksel kontur."""
    a = np.asarray(layer)[:, :, 3] > 0
    dil = a.copy()
    dil[1:] |= a[:-1]; dil[:-1] |= a[1:]; dil[:, 1:] |= a[:, :-1]; dil[:, :-1] |= a[:, 1:]
    ring = dil & ~a
    out = np.asarray(layer).copy()
    out[ring] = (*col, 255)
    return Image.fromarray(out)


def dither_cone(d, top, bl, br, col, k=0.5):
    """Lamba ışığı: dama tahtası titreşimli koni."""
    (tx, ty), (lx, ly) = top, bl
    for y in range(int(ty), int(ly)):
        f = (y - ty) / max(1, ly - ty)
        x0 = tx + (bl[0] - tx) * f
        x1 = tx + (br[0] - tx) * f
        for x in range(int(x0), int(x1)):
            if (x + y) % 2 == 0 or f < k * 0.6:
                d.point((x, y), fill=col)


# ------------------------------------------------------------------ sahneler (t: 0..1, ts: saniye)
def wall_floor(d, wall=(92, 84, 110), wall_d=(74, 66, 92), floor=(110, 80, 60), floor_d=(90, 64, 48)):
    d.rectangle([0, 0, PW, GROUND], fill=wall)
    for y in range(0, GROUND, 16):
        d.line([(0, y), (PW, y)], fill=wall_d)
    d.rectangle([0, GROUND, PW, PH], fill=floor)
    for x in range(-40, PW + 40, 14):
        d.line([(x, GROUND), (x - 30, PH)], fill=floor_d)
    d.rectangle([0, GROUND - 3, PW, GROUND], fill=(60, 50, 70))


def sc_kitchen(t, ts):
    im = Image.new("RGB", (PW, PH)); d = ImageDraw.Draw(im)
    wall_floor(d, (52, 52, 84), (44, 44, 72), (86, 62, 48), (70, 50, 38))
    # pencere + ay + yıldızlar
    d.rectangle([118, 62, 160, 104], fill=(20, 24, 50)); d.rectangle([118, 62, 160, 104], outline=(140, 110, 80), width=2)
    for i, (sx, sy) in enumerate(((126, 70), (150, 92), (132, 96), (154, 72))):
        if math.sin(ts * 3 + i * 2) > -0.3:
            d.point((sx, sy), fill=(250, 240, 200))
    d.ellipse([138, 68, 152, 82], fill=(250, 236, 180)); d.ellipse([142, 66, 156, 80], fill=(20, 24, 50))
    d.line([(139, 62), (139, 104)], fill=(140, 110, 80), width=2); d.line([(118, 83), (160, 83)], fill=(140, 110, 80), width=2)
    # lamba ve ışık
    fl = 1 if math.sin(ts * 13) > -0.9 else 0
    d.line([(70, 0), (70, 48)], fill=(30, 30, 30))
    dither_cone(d, (70, 54), (34, 172), (106, 172), (180, 150, 90) if fl else (120, 100, 70))
    d.polygon([(60, 54), (80, 54), (75, 46), (65, 46)], fill=(60, 80, 70))
    d.ellipse([66, 52, 74, 58], fill=(255, 240, 170))
    # masa
    d.rectangle([28, 170, 116, 174], fill=(140, 90, 56)); d.rectangle([28, 174, 116, 176], fill=(100, 64, 40))
    for x in (34, 108):
        d.rectangle([x, 176, x + 3, GROUND], fill=(100, 64, 40))
    d.rectangle([60, 162, 68, 170], fill=(230, 230, 230)); d.rectangle([68, 164, 70, 168], fill=(230, 230, 230))  # fincan
    for i in range(3):  # buhar
        y = 158 - ((ts * 6 + i * 4) % 12)
        d.point((63 + (i % 2), y), fill=(200, 200, 210))
    # baba + sandalye
    layer = Image.new("RGBA", (PW, PH))
    ld = ImageDraw.Draw(layer)
    ld.rectangle([10, 188, 26, 191], fill=(110, 70, 44)); ld.rectangle([10, 150, 13, GROUND], fill=(110, 70, 44))
    ld.rectangle([24, 191, 26, GROUND], fill=(110, 70, 44))
    br = math.sin(ts * 1.5)
    person(layer, 22, 202 + br * 0.4, FATHER, face=1, sit=True, lean=28, arms=((80, 100), (70, 95)),
           legs=((90, 0), (88, 2)), blink=(ts % 3.2) < 0.15, mouth="sad")
    im.paste(outlined(layer), (0, 0), outlined(layer))
    return im


def sc_door(t, ts):
    im = Image.new("RGB", (PW, PH)); d = ImageDraw.Draw(im)
    wall_floor(d, (150, 120, 96), (132, 104, 82), (120, 92, 70), (100, 76, 58))
    d.rectangle([126, 96, 170, GROUND - 3], fill=(110, 66, 40)); d.rectangle([130, 100, 166, GROUND - 3], fill=(140, 86, 52))
    d.rectangle([156, 150, 160, 154], fill=(220, 190, 80))
    d.rectangle([20, 70, 50, 100], fill=(90, 120, 90)); d.rectangle([20, 70, 50, 100], outline=(80, 60, 40), width=2)  # tablo
    layer = Image.new("RGBA", (PW, PH))
    k = min(1, t * 2.2)
    hand, _ = person(layer, 62, GROUND, FATHER, face=1, arms=((40 + 30 * k, 80 + 10 * k), (-12, -6)), mouth="flat",
                     blink=(ts % 2.7) < 0.15)
    person(layer, 112, GROUND, CHILD, face=-1, arms=((-40 - 30 * k, -80 - 10 * k), (12, 6)), mouth="smile")
    ld = ImageDraw.Draw(layer)
    sw = int(2 * math.sin(ts * 6))
    kx, ky = hand[0] + 3, hand[1] + 2
    ld.line([(kx, ky), (kx + sw, ky + 5)], fill=(200, 200, 210))
    ld.rectangle([kx + sw - 2, ky + 5, kx + sw + 2, ky + 9], fill=(230, 200, 60))
    im.paste(outlined(layer), (0, 0), outlined(layer))
    # konuşma balonu
    d.rounded_rectangle([20, 116, 70, 136], 6, fill=(250, 250, 250)); d.polygon([(48, 136), (56, 136), (58, 144)], fill=(250, 250, 250))
    for i in range(3):
        d.rectangle([32 + i * 9, 125, 34 + i * 9, 127], fill=OUTLINE)
    return im


def sc_factory(t, ts):
    im = Image.new("RGB", (PW, PH)); d = ImageDraw.Draw(im)
    wall_floor(d, (60, 64, 72), (50, 54, 62), (70, 70, 74), (58, 58, 62))
    for i, (gx, gy, r, sp) in enumerate(((120, 80, 22, 1), (150, 112, 14, -1.6))):  # dişliler
        a0 = ts * 60 * sp
        pts = []
        for j in range(24):
            ang = math.radians(a0 + j * 15)
            rr = r if (j // 2) % 2 else r * 0.78
            pts.append((gx + rr * math.cos(ang), gy + rr * math.sin(ang)))
        d.polygon(pts, fill=(130, 130, 140)); d.ellipse([gx - 5, gy - 5, gx + 5, gy + 5], fill=(60, 64, 72))
    d.rectangle([96, 150, 176, GROUND - 3], fill=(90, 96, 110)); d.rectangle([100, 156, 172, 170], fill=(70, 74, 86))
    for i in range(4):
        on = math.sin(ts * 5 + i) > 0
        d.rectangle([104 + i * 16, 160, 110 + i * 16, 166], fill=(240, 80, 60) if on else (100, 40, 40))
    d.rectangle([60, 0, 120, 14], fill=(40, 40, 44))
    for x in range(64, 120, 12):
        d.rectangle([x, 14, x + 6, 18], fill=(255, 240, 180))
    layer = Image.new("RGBA", (PW, PH))
    hit = abs(math.sin(ts * 4))
    hand, head = person(layer, 70, GROUND, WORKER, face=1, lean=6,
                        arms=((150 - 70 * hit, 160 - 60 * hit), (40, 70)), mouth="flat", blink=(ts % 2.4) < 0.15)
    ld = ImageDraw.Draw(layer)
    ld.line([hand, (hand[0] + 8, hand[1] - 4 + 6 * hit)], fill=(120, 90, 60), width=2)
    ld.rectangle([hand[0] + 6, hand[1] - 8 + 6 * hit, hand[0] + 12, hand[1] - 3 + 6 * hit], fill=(150, 150, 160))
    im.paste(outlined(layer), (0, 0), outlined(layer))
    if hit < 0.25:
        for i in range(6):
            a = i * 60 + ts * 200
            d.point((hand[0] + 12 + 8 * math.cos(math.radians(a)), hand[1] + 2 + 6 * math.sin(math.radians(a))), fill=(255, 220, 90))
    for i in range(3):  # ter damlası
        y = head[1] - 4 + ((ts * 20 + i * 5) % 14)
        d.point((head[0] - 8, y), fill=(130, 190, 255))
    return im


def sc_hug(t, ts):
    """Son kare: çocuk koşup babasına sarılır; baba eğilip saçını okşar."""
    im = Image.new("RGB", (PW, PH)); d = ImageDraw.Draw(im)
    wall_floor(d, (226, 186, 148), (212, 170, 132), (150, 110, 80), (130, 94, 68))
    # pencereden akşam güneşi
    d.rectangle([62, 88, 118, 140], fill=(120, 84, 60))
    for k in range(26):
        c = tuple(int(x + (y - x) * k / 26) for x, y in zip((255, 200, 120), (255, 150, 110)))
        d.line([(65, 91 + k * 2), (115, 91 + k * 2)], fill=c, width=2)
    d.line([(90, 91), (90, 139)], fill=(120, 84, 60), width=2); d.line([(65, 115), (115, 115)], fill=(120, 84, 60), width=2)
    d.ellipse([96, 120, 108, 132], fill=(255, 236, 170))
    beam = Image.new("RGBA", (PW, PH)); bd = ImageDraw.Draw(beam)
    bd.polygon([(66, 140), (116, 140), (130, GROUND + 4), (56, GROUND + 4)], fill=(255, 220, 150, 60))
    im.paste(beam, (0, 0), beam)
    d.ellipse([70, GROUND - 3, 116, GROUND + 4], fill=(170, 126, 92))  # gölge
    come = min(1.0, t * 3.0)  # çocuk 1/3 sürede gelir
    layer = Image.new("RGBA", (PW, PH))
    # baba: hafif öne eğilmiş, kolları çocuğu sarıyor
    person(layer, 100, GROUND, FATHER, face=-1, lean=-8 * come,
           arms=((-75, -35), (-65, -30)) if come >= 1 else ((-15, -10), (15, 10)),
           mouth="smile", tear=(ts * 0.5) % 1 if come >= 1 else None, blink=(ts % 3) < 0.15)
    # çocuk: daha küçük çizilip ölçeklenir (baş babanın göğsüne gelir)
    kid = Image.new("RGBA", (PW, PH))
    step = math.sin(ts * 14) * 25 * (1 - come)
    person(kid, 60, GROUND, CHILD, face=1, lean=6 if come >= 1 else 0,
           arms=((80, 40), (70, 35)) if come >= 1 else ((step, 20), (-step, 20)),
           legs=None if come >= 1 else ((step, 10), (-step, -10)),
           mouth="smile", blink=come >= 1)
    sc = 0.74
    kid = kid.resize((int(PW * sc), int(PH * sc)), Image.NEAREST)
    kx = int(42 + 46 * come - 60 * sc)
    layer.alpha_composite(kid, (kx, int(GROUND - GROUND * sc)))
    o = outlined(layer)
    im.paste(o, (0, 0), o)
    # yükselen kalpler ve ışık tozları
    if come >= 1:
        for i in range(3):
            y = 128 - ((ts * 9 + i * 16) % 44)
            x = 92 + 9 * math.sin(ts * 2 + i * 2)
            d.polygon([(x, y + 3), (x - 3, y), (x - 2, y - 2), (x, y - 1), (x + 2, y - 2), (x + 3, y)], fill=(232, 84, 104))
    for i in range(10):
        x = (i * 37 + ts * 4) % 60 + 62
        y = GROUND - ((i * 23 + ts * 6) % 70)
        d.point((x, y), fill=(255, 240, 200))
    return im


SCENES = {"02-babalar": [sc_kitchen, sc_door, sc_factory, "QUOTE", sc_hug]}

# ------------------------------------------------------------------ tarzlar
NES = [(0, 0, 0), (252, 252, 252), (188, 188, 188), (124, 124, 124), (168, 16, 0), (248, 56, 0),
       (252, 160, 68), (248, 184, 0), (0, 168, 0), (88, 216, 84), (0, 120, 248), (104, 136, 252),
       (60, 188, 252), (148, 0, 132), (216, 0, 204), (248, 120, 88), (252, 224, 168), (172, 124, 0),
       (0, 64, 88), (32, 32, 72), (80, 48, 0), (228, 92, 16), (164, 228, 252), (60, 60, 60)]
GB = np.array([(15, 56, 15), (48, 98, 48), (139, 172, 15), (155, 188, 15)], np.float32)


CW, CH = 120, 213  # kamera penceresi (9x büyütülür)
CAM = {"sc_kitchen": 0, "sc_door": 32, "sc_factory": 24, "sc_hug": 30}
CY = 75


def shot(f, t, ts):
    """Sahneyi çiz, kameraya yakınlaştır (karakterler büyük görünsün)."""
    x0 = CAM[f.__name__] + int(2 * math.sin(ts * 0.6))
    return f(t, ts).crop((x0, CY, x0 + CW, CY + CH))


def _k(small):
    return 1080 // small.width


def nes(small):
    a = np.asarray(small, np.float32)
    pal = np.asarray(NES, np.float32)
    q = pal[((a[:, :, None] - pal[None, None]) ** 2).sum(-1).argmin(-1)]
    return Image.fromarray(q.astype(np.uint8)).resize((1080, 1920), Image.NEAREST)


def lcd(small):
    lum = np.asarray(small.convert("L"), np.float32)
    q = GB[np.digitize(lum, [55, 105, 165])]
    k = _k(small)
    big = np.repeat(np.repeat(q, k, 0), k, 1)
    big[::k] *= 0.86; big[:, ::k] *= 0.86
    return Image.fromarray(np.clip(big, 0, 255).astype(np.uint8)).resize((1080, 1920), Image.NEAREST)


def hd2d(small, ts):
    big = small.resize((1080, 1920), Image.NEAREST)
    a = np.asarray(big, np.float32)
    # ışık: parlak alanlardan bloom
    bright = Image.fromarray(np.clip((a - 150) * 2, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))
    a = a * 0.92 + np.asarray(bright, np.float32) * 0.45
    # alan derinliği (üst ve alt bulanık)
    blur = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8)), np.float32)
    yy = np.arange(PH * S)[:, None, None] / (PH * S)
    m = np.clip(np.maximum((0.2 - yy) / 0.12, (yy - 0.74) / 0.12), 0, 1)
    a = a * (1 - m) + blur * m
    # toz zerreleri
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for i in range(18):
        x = (i * 397 + ts * 25 * (1 + i % 3)) % 1080
        y = (i * 613 - ts * 12 * (1 + i % 2)) % 1100 + 150
        r = 3 + i % 3
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 236, 190))
    a = np.asarray(im, np.float32)
    h, w = a.shape[:2]
    yv, xv = np.mgrid[0:h, 0:w]
    rr = np.sqrt(((xv - w / 2) / (w / 2)) ** 2 + ((yv - h / 2) / (h / 2)) ** 2)
    a = a * (1 - 0.55 * np.clip(rr - 0.45, 0, 1))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def portrait_small(path):
    im = Image.open(path).convert("RGB")
    side = min(im.size)
    im = im.crop(((im.width - side) // 2, 0, (im.width - side) // 2 + side, side))
    return im.resize((76, 76), Image.BOX)
