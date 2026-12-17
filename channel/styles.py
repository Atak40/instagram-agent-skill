"""9 çizim tarzı: aynı çöp adam karesini farklı görünüme çevirir (numpy + PIL)."""
import numpy as np
from PIL import Image, ImageFilter, ImageOps, ImageDraw, ImageEnhance

W, H = 1080, 1920
PAPER = np.array([244, 238, 226], np.float32)
RNG = np.random.default_rng(7)
GRAIN = RNG.normal(0, 1, (H // 2, W // 2)).astype(np.float32)


def arr(im):
    return np.asarray(im, np.float32)


def img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def thicken(im, n):  # koyu çizgileri kalınlaştır (küçültünce kaybolmasın)
    return im.filter(ImageFilter.MinFilter(n))


def quantize(a, pal):
    pal = np.asarray(pal, np.float32)
    d = ((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1)
    return pal[d.argmin(-1)]


def ink_mask(im):  # kağıttan farklı olan her şey
    a = arr(im)
    return (np.abs(a - PAPER).sum(-1) > 40).astype(np.float32)


def vignette(a, k=0.55):
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return a * (1 - k * np.clip(r - 0.4, 0, 1))[..., None]


_VIG = None


def vig(a, k=0.55):
    global _VIG
    if _VIG is None:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _VIG = np.clip(r - 0.4, 0, 1)[..., None].astype(np.float32)
    return a * (1 - k * _VIG)


# ------------------------------------------------------------------ 1 HD-2D
def hd2d(im, t):
    small = thicken(im, 7).resize((180, 320), Image.BOX).quantize(40).convert("RGB")
    px = small.resize((W, H), Image.NEAREST)
    blur = px.filter(ImageFilter.GaussianBlur(9))
    m = np.zeros((H, 1), np.float32)
    yy = np.arange(H)[:, None] / H
    m = np.clip(np.maximum((0.22 - yy) / 0.15, (yy - 0.70) / 0.15), 0, 1)[..., None]
    a = arr(px) * (1 - m) + arr(blur) * m
    bright = img(np.clip(a - 225, 0, 255) * 3).filter(ImageFilter.GaussianBlur(25))
    a = a * 0.9 + arr(bright) * 0.35
    a = (a - 128) * 1.15 + 125
    a = a * np.array([1.04, 1.0, 0.92])
    return img(vig(a, 0.6))


# ------------------------------------------------------------------ 2 Cel-shaded 3D
def cel(im, t):
    base = ImageOps.posterize(im, 3)
    m = ink_mask(im)
    lines = (arr(im).mean(-1) < 90).astype(np.uint8) * 255
    lines = Image.fromarray(lines).filter(ImageFilter.MaxFilter(7))
    shadow = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    sh = np.zeros((H, W), np.float32)
    s = arr(shadow) / 255
    sh[18:, 18:] = s[:-18, :-18]
    a = arr(base)
    a = a * (1 - 0.35 * (sh * (1 - m))[..., None])
    yy = np.linspace(1.08, 0.88, H)[:, None, None]
    a = a * yy
    L = arr(lines)[..., None] / 255
    a = a * (1 - L) + np.array([15, 15, 25]) * L
    return img(a)


# ------------------------------------------------------------------ 3 Next-gen realistic (sinematik)
def realistic(im, t):
    a = arr(im.filter(ImageFilter.GaussianBlur(1.2)))
    lum = a.mean(-1, keepdims=True) / 255
    teal, orange = np.array([20, 60, 80]), np.array([255, 170, 110])
    a = a * 0.75 + (teal * (1 - lum) + orange * lum) * 0.25
    a = (a - 128) * 1.15 + 120
    bright = img(np.clip(a - 180, 0, 255) * 2).filter(ImageFilter.GaussianBlur(40))
    a = a + arr(bright) * 0.6
    g = np.kron(np.roll(GRAIN, int(t * 997) % 400, axis=1), np.ones((2, 2)))[..., None] * 9
    return img(vig(a + g, 0.75))


# ------------------------------------------------------------------ 4 Claymation
def clay(im, t):
    thick = thicken(im, 13).filter(ImageFilter.GaussianBlur(4))
    a = arr(ImageEnhance.Color(thick).enhance(1.6))
    h = 255 - arr(thick).mean(-1)
    h = arr(img(h).filter(ImageFilter.GaussianBlur(6)))
    gy, gx = np.gradient(h)
    shade = np.clip(1 + (-gx - gy) * 0.035, 0.55, 1.5)[..., None]
    a = a * shade
    ink = (h > 40)[..., None]
    a = np.where(ink, a * 0.6 + np.array([110, 80, 70]) * 0.4 * shade, a)
    tex = np.kron(GRAIN[:H // 2, :W // 2], np.ones((2, 2)))[..., None] * 5
    return img(vig(a + tex, 0.35))


# ------------------------------------------------------------------ 5 Voxel
_BEVEL = None


def voxel(im, t, cell=20):
    global _BEVEL
    gw, gh = W // cell, H // cell
    small = thicken(im, 9).resize((gw, gh), Image.BOX)
    a = arr(small)
    m = (np.abs(a - PAPER).sum(-1) > 60).astype(np.float32)
    up = np.repeat(np.repeat(a, cell, 0), cell, 1)
    mu = np.repeat(np.repeat(m, cell, 0), cell, 1)
    if _BEVEL is None:
        b = np.ones((cell, cell), np.float32)
        b[:4, :] = 1.25; b[:, :4] = 1.15; b[-4:, :] = 0.7; b[:, -4:] = 0.78
        _BEVEL = np.tile(b, (gh, gw))[..., None]
    bev = 1 + (_BEVEL - 1) * (0.25 + 0.75 * mu[..., None])  # arka planda hafif, nesnelerde belirgin
    out = up * bev
    sh = np.zeros_like(mu)
    sh[10:, 10:] = mu[:-10, :-10]
    ground = (1 - mu)[..., None]
    out = out * (1 - 0.35 * (sh[..., None] * ground))
    return img(out * 0.95 + 8)


# ------------------------------------------------------------------ 6 Arcade vector
def vector(im, t):
    m = Image.fromarray((ink_mask(im) * 255).astype(np.uint8))
    e = arr(m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))) / 255
    col = arr(ImageEnhance.Color(im).enhance(3))
    dark = (col.mean(-1, keepdims=True) < 100)
    col = np.where(dark, np.array([60, 255, 240], np.float32), col)
    line = col * e[..., None]
    glow = arr(img(line).filter(ImageFilter.GaussianBlur(10))) * 1.6
    a = line + glow + np.array([4, 2, 14])
    a[::4] *= 0.75
    return img(a)


# ------------------------------------------------------------------ 7 8-bit konsol
NES = [(0, 0, 0), (252, 252, 252), (188, 188, 188), (124, 124, 124), (168, 16, 0), (248, 56, 0),
       (252, 160, 68), (248, 184, 0), (0, 168, 0), (88, 216, 84), (0, 120, 248), (104, 136, 252),
       (60, 188, 252), (148, 0, 132), (216, 0, 204), (248, 120, 88), (252, 224, 168), (172, 124, 0),
       (0, 64, 88), (32, 32, 72)]


def bit8(im, t):
    small = arr(thicken(im, 9).resize((135, 240), Image.BOX))
    q = quantize(small, NES)
    out = np.repeat(np.repeat(q, 8, 0), 8, 1)
    out[::8] *= 0.85
    return img(out)


# ------------------------------------------------------------------ 8 90'lar low-poly
_TRI = None


def lowpoly(im, t, step=36):
    global _TRI
    if _TRI is None:
        r = np.random.default_rng(3)
        xs, ys = np.arange(0, W + step, step), np.arange(0, H + step, step)
        P = np.array([[[x + (r.uniform(-.35, .35) * step if 0 < x < W else 0),
                        y + (r.uniform(-.35, .35) * step if 0 < y < H else 0)] for x in xs] for y in ys])
        tris = []
        for j in range(len(ys) - 1):
            for i in range(len(xs) - 1):
                a, b, c, d = P[j, i], P[j, i + 1], P[j + 1, i], P[j + 1, i + 1]
                tris += [(a, b, c), (b, d, c)] if (i + j) % 2 else [(a, b, d), (a, d, c)]
        _TRI = tris
    src = arr(thicken(im, 11).filter(ImageFilter.GaussianBlur(3)))
    out = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(out)
    for tri in _TRI:
        cx = int(min(W - 1, max(0, sum(p[0] for p in tri) / 3)))
        cy = int(min(H - 1, max(0, sum(p[1] for p in tri) / 3)))
        c = src[cy, cx]
        n = (tri[1][0] - tri[0][0]) * 0.002 + 0.95
        d.polygon([tuple(p) for p in tri], fill=tuple(int(min(255, v * n)) for v in c))
    return out


# ------------------------------------------------------------------ 9 Yeşil LCD
GB = [(15, 56, 15), (48, 98, 48), (139, 172, 15), (155, 188, 15)]


def lcd(im, t):
    small = arr(thicken(im, 9).resize((160, 284), Image.BOX))
    lum = small.mean(-1)
    idx = np.digitize(lum, [70, 140, 205])
    q = np.asarray(GB, np.float32)[idx]
    out = np.repeat(np.repeat(q, 7, 0), 7, 1)[:H, :W]
    out = np.pad(out, ((0, max(0, H - out.shape[0])), (0, max(0, W - out.shape[1])), (0, 0)), mode="edge")
    out[::7] *= 0.88
    out[:, ::7] *= 0.88
    return img(out)


STYLES = [("1-hd2d", "HD-2D", hd2d), ("2-cel-3d", "Cel-Shaded 3D", cel), ("3-sinematik", "Next-Gen Realistic", realistic),
          ("4-claymation", "Claymation", clay), ("5-voxel", "Voxel World", voxel), ("6-arcade-vector", "Arcade Vector", vector),
          ("7-8bit", "8-Bit Console", bit8), ("8-lowpoly", "90s Low-Poly", lowpoly), ("9-yesil-lcd", "Green LCD", lcd)]
