"""Çöp adam çizim kütüphanesi (PIL). Tüm koordinatlar 1080x1920 dikey kare için."""
import math
from PIL import ImageFont

W, H = 1080, 1920
PAPER = (244, 238, 226)
INK = (35, 35, 42)
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fonts = {}


def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT_B, size)
    return _fonts[size]


def mix(a, b, k):
    k = max(0.0, min(1.0, k))
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def fade(c, k):  # k=1 tam renk, k=0 kağıt
    return mix(PAPER, c, k)


def dv(a):
    r = math.radians(a)
    return math.sin(r), math.cos(r)


def seg(d, p, q, col=INK, w=10):
    d.line([p, q], fill=col, width=int(w))
    r = w / 2
    for x, y in (p, q):
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- çöp adam
def stick(d, x, hy, s=1.0, lean=0, arms=((-25, -15), (25, 15)), legs=((-10, -10), (10, 10)),
          face=0, mood=0, col=INK, hair=None, tear=None, eyes=True, tilt=0):
    """hy = kalça yüksekliği. Açılar: 0 aşağı, 90 sağ, -90 sol, 180 yukarı."""
    w = 10 * s
    T, L, A, R = 130 * s, 66 * s, 56 * s, 36 * s
    lx, ly = dv(180 + lean)
    hip = (x, hy)
    sh = (x + lx * T, hy + ly * T)
    hx, hy2 = sh[0] + lx * (R + 10 * s) + tilt * s, sh[1] + ly * (R + 10 * s)
    for a1, a2 in legs:
        k = (hip[0] + L * dv(a1)[0], hip[1] + L * dv(a1)[1])
        seg(d, hip, k, col, w)
        seg(d, k, (k[0] + L * dv(a2)[0], k[1] + L * dv(a2)[1]), col, w)
    seg(d, hip, sh, col, w)
    a0 = (sh[0] - lx * 12 * s, sh[1] - ly * 12 * s)
    for a1, a2 in arms:
        e = (a0[0] + A * dv(a1)[0], a0[1] + A * dv(a1)[1])
        seg(d, a0, e, col, w)
        seg(d, e, (e[0] + A * dv(a2)[0], e[1] + A * dv(a2)[1]), col, w)
    if hair == "bun":
        d.ellipse([hx - 18 * s, hy2 - R - 22 * s, hx + 18 * s, hy2 - R + 10 * s], fill=col)
    d.ellipse([hx - R, hy2 - R, hx + R, hy2 + R], fill=PAPER, outline=col, width=int(w))
    if hair == "helmet":
        d.chord([hx - R - 8 * s, hy2 - R - 8 * s, hx + R + 8 * s, hy2 + R], 180, 360, fill=col)
    if eyes:
        ex = face * 12 * s
        for o in ((-13, 13) if face == 0 else (-6, 12)):
            cx, cy = hx + ex + o * s, hy2 - 4 * s
            d.ellipse([cx - 4 * s, cy - 4 * s, cx + 4 * s, cy + 4 * s], fill=col)
        mx, my = hx + ex, hy2 + 14 * s
        if mood > 0:
            d.arc([mx - 12 * s, my - 10 * s, mx + 12 * s, my + 6 * s], 20, 160, fill=col, width=int(4 * s))
        elif mood < 0:
            d.arc([mx - 12 * s, my - 2 * s, mx + 12 * s, my + 14 * s], 200, 340, fill=col, width=int(4 * s))
        else:
            d.line([mx - 9 * s, my + 2 * s, mx + 9 * s, my + 2 * s], fill=col, width=int(4 * s))
    if tear is not None:
        tx, ty = hx + face * 12 * s + 13 * s, hy2 + 4 * s + tear * 70 * s
        d.ellipse([tx - 6 * s, ty - 6 * s, tx + 6 * s, ty + 8 * s], fill=(80, 140, 220))
    return (hx, hy2)


def stand_hy(ground, s=1.0):
    return ground - 128 * s


def walk_legs(ph, amp=28):
    a = math.sin(ph) * amp
    return ((a, a - 8), (-a, -a - 8))


def walk_arms(ph, amp=25):
    a = math.sin(ph) * amp
    return ((-a - 10, -a - 5), (a + 10, a + 5))


SIT_R = ((80, 0), (95, 0))      # sağa bakarak oturma bacakları
SIT_L = ((-80, 0), (-95, 0))

# ---------------------------------------------------------------- dekor


def ground(d, y=1250, col=INK):
    d.line([60, y, W - 60, y], fill=col, width=6)


def glow(d, x, y, r, col, k=0.35, n=7):
    for i in range(n):
        rr = r * (1 - i / n)
        c = fade(col, k * (i + 1) / n)
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=c)


def chair(d, x, y, s=1.0, face=1, col=INK):
    w = 9 * s
    seat = y - 80 * s
    seg(d, (x - 45 * s, seat), (x + 45 * s, seat), col, w)
    seg(d, (x - 40 * s, seat), (x - 40 * s, y), col, w)
    seg(d, (x + 40 * s, seat), (x + 40 * s, y), col, w)
    bx = x - face * 45 * s
    seg(d, (bx, seat), (bx, seat - 150 * s), col, w)


def armchair(d, x, y, s=1.0, col=INK, fill=None):
    fill = fill or fade(col, 0.25)
    d.rounded_rectangle([x - 110 * s, y - 300 * s, x + 110 * s, y - 40 * s], 40 * s, fill=fill, outline=col, width=int(9 * s))
    d.rounded_rectangle([x - 140 * s, y - 170 * s, x - 80 * s, y - 40 * s], 25 * s, fill=fill, outline=col, width=int(9 * s))
    d.rounded_rectangle([x + 80 * s, y - 170 * s, x + 140 * s, y - 40 * s], 25 * s, fill=fill, outline=col, width=int(9 * s))
    seg(d, (x - 100 * s, y - 40 * s), (x - 100 * s, y), col, 9 * s)
    seg(d, (x + 100 * s, y - 40 * s), (x + 100 * s, y), col, 9 * s)


def table(d, x, y, w=320, h=150, col=INK):
    seg(d, (x - w / 2, y - h), (x + w / 2, y - h), col, 12)
    seg(d, (x - w / 2 + 25, y - h), (x - w / 2 + 25, y), col, 9)
    seg(d, (x + w / 2 - 25, y - h), (x + w / 2 - 25, y), col, 9)


def window(d, x0, y0, x1, y1, sky, bars=True):
    d.rectangle([x0, y0, x1, y1], fill=sky, outline=INK, width=10)
    if bars:
        d.line([(x0 + x1) / 2, y0, (x0 + x1) / 2, y1], fill=INK, width=8)
        d.line([x0, (y0 + y1) / 2, x1, (y0 + y1) / 2], fill=INK, width=8)


def fire(d, x, y, ts, s=1.0):
    for dx, ph in ((-40, 0), (40, 1.3)):
        seg(d, (x + dx * s - 50 * s, y), (x + dx * s + 50 * s, y - 20 * s), (110, 70, 40), 14 * s)
    for col, sc, ph in (((235, 110, 40), 1.0, 0), ((250, 190, 60), 0.6, 1.7)):
        pts = []
        for i in range(7):
            a = i / 6
            hgt = (130 + 40 * math.sin(ts * 9 + i * 1.7 + ph)) * sc * s * (1 - abs(a - 0.5) * 1.4)
            pts.append((x - 70 * sc * s + 140 * sc * s * a, y - 10 * s - max(hgt, 10)))
        d.polygon([(x - 75 * sc * s, y - 5 * s)] + pts + [(x + 75 * sc * s, y - 5 * s)], fill=col)


def heart(d, x, y, r, col, outline=None):
    pts = []
    for i in range(40):
        t = 2 * math.pi * i / 40
        hx = 16 * math.sin(t) ** 3
        hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x + hx * r / 16, y - hy * r / 16))
    d.polygon(pts, fill=col, outline=outline)


def sun(d, x, y, r, col, ts=0):
    for i in range(12):
        a = i * 30 + ts * 10
        seg(d, (x + (r + 20) * math.cos(math.radians(a)), y + (r + 20) * math.sin(math.radians(a))),
            (x + (r + 55) * math.cos(math.radians(a)), y + (r + 55) * math.sin(math.radians(a))), col, 8)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def moon(d, x, y, r, col=(250, 235, 180), sky=None):
    d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    if sky:
        d.ellipse([x - r + r * 0.5, y - r - r * 0.2, x + r + r * 0.5, y + r - r * 0.2], fill=sky)


def stars(d, x0, y0, x1, y1, ts, n=25, col=(250, 240, 200)):
    for i in range(n):
        x = x0 + (i * 397 % 1000) / 1000 * (x1 - x0)
        y = y0 + (i * 613 % 1000) / 1000 * (y1 - y0)
        r = 3 + 2 * (0.5 + 0.5 * math.sin(ts * 3 + i))
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)


def phone(d, x, y, s=1.0, scr=(120, 190, 255)):
    d.rounded_rectangle([x - 32 * s, y - 55 * s, x + 32 * s, y + 55 * s], 10 * s, fill=INK)
    d.rounded_rectangle([x - 25 * s, y - 45 * s, x + 25 * s, y + 42 * s], 6 * s, fill=scr)


def rain(d, x0, x1, y0, y1, ts, col=(110, 130, 160), n=40):
    for i in range(n):
        x = x0 + (i * 271 % 1000) / 1000 * (x1 - x0)
        y = y0 + ((i * 577 % 1000) / 1000 + ts * 0.9) % 1 * (y1 - y0)
        d.line([x, y, x - 6, y + 30], fill=col, width=4)


def snow(d, x0, x1, y0, y1, ts, n=60, col=(170, 180, 200)):
    for i in range(n):
        x = x0 + ((i * 271 % 1000) / 1000 + 0.02 * math.sin(ts * 2 + i)) * (x1 - x0)
        y = y0 + ((i * 577 % 1000) / 1000 + ts * 0.15) % 1 * (y1 - y0)
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=col)


def brain(d, x, y, r, col=INK, fill=PAPER):
    pts = []
    for i in range(90):
        a = 2 * math.pi * i / 90
        rr = r * (1 + 0.05 * math.sin(9 * a))
        pts.append((x + rr * 1.25 * math.cos(a), y + rr * 0.9 * math.sin(a)))
    d.polygon(pts, fill=fill, outline=col, width=10)
    d.line([(x + 15 * math.sin(i), y - r * 0.85 + i * r * 0.19) for i in range(10)], fill=col, width=8)
    for k in (-1, 1):
        d.arc([x + k * r * 0.55 - 60, y - 70, x + k * r * 0.55 + 60, y + 20], 200, 340, fill=col, width=7)
        d.arc([x + k * r * 0.6 - 60, y + 10, x + k * r * 0.6 + 60, y + 90], 20, 160, fill=col, width=7)


def bubble(d, x, y, w, h, tail, col=INK):
    d.polygon([(x - 20, y + h / 2 - 10), (x + 20, y + h / 2 - 10), tail], fill=PAPER, outline=col)
    d.ellipse([x - w / 2, y - h / 2, x + w / 2, y + h / 2], fill=PAPER, outline=col, width=8)


def jag(d, x, y, r, ts, col):
    pts = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        rr = r * (1.0 if i % 2 else 0.68) * (1 + 0.06 * math.sin(ts * 20 + i))
        pts.append((x + rr * 1.3 * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=col, outline=INK, width=8)


def text(d, s, x, y, size, col=INK):
    f = font(size)
    w = d.textlength(s, font=f)
    d.text((x - w / 2, y - size / 2), s, font=f, fill=col)


def bed(d, x, y, w=520):
    d.rectangle([x - w / 2, y - 120, x + w / 2, y - 60], fill=(220, 225, 235), outline=INK, width=9)
    seg(d, (x - w / 2, y - 60), (x - w / 2, y), INK, 9)
    seg(d, (x + w / 2, y - 60), (x + w / 2, y), INK, 9)
    seg(d, (x - w / 2, y - 120), (x - w / 2, y - 230), INK, 12)


def door(d, x, y, light):
    d.rectangle([x - 130, y - 520, x + 130, y], fill=(190, 160, 130), outline=INK, width=10)
    d.ellipse([x + 80, y - 280, x + 100, y - 260], fill=INK)
    d.rectangle([x - 125, y - 10, x + 125, y], fill=light)


def gear(d, x, y, r, ang, col=INK):
    pts = []
    for i in range(32):
        a = math.radians(ang + i * 360 / 32)
        rr = r if (i // 2) % 2 else r * 0.8
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    d.polygon(pts, fill=fade(col, 0.3), outline=col, width=6)
    d.ellipse([x - r * 0.25, y - r * 0.25, x + r * 0.25, y + r * 0.25], fill=PAPER, outline=col, width=6)


def plant(d, x, y, k, col=(70, 150, 80)):
    h = 380 * ease(k)
    pts = [(x + 40 * math.sin(i / 8), y - h * i / 20) for i in range(21)]
    d.line(pts, fill=col, width=10)
    for i in range(1, 7):
        if k * 7 > i:
            px, py = pts[min(20, i * 3)]
            sgn = 1 if i % 2 else -1
            lk = min(1, k * 7 - i)
            d.ellipse([px + (0 if sgn > 0 else -70 * lk), py - 20 * lk, px + (70 * lk if sgn > 0 else 0), py + 20 * lk], fill=col)
