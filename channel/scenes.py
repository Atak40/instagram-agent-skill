"""Her videonun 6 sahnesi. f(d, t, ts, A): t=0..1 sahne ilerlemesi, ts=saniye, A=vurgu rengi."""
import math
from draw import *

G = 1250            # zemin çizgisi (altyazıya yer kalsın)
SH = stand_hy(G)
NIGHT = (40, 50, 80)
BLUE = (80, 140, 220)


def sc(f):
    return f


# ------------------------------------------------------------------ 01 özlem
def o1(d, t, ts, A):
    d.rounded_rectangle([110, 330, 970, 1150], 60, fill=NIGHT, outline=INK, width=14)
    for i in range(8):
        x = 970 - ((ts * 260 + i * 150) % 900)
        d.ellipse([x, 760 + (i % 3) * 40, x + 18, 778 + (i % 3) * 40], fill=(250, 220, 140))
    stick(d, 420, 1000, 1.0, lean=-12, arms=((40, 120), (30, 110)), legs=SIT_R, face=-1, mood=-1, tilt=-6)
    stick(d, 760, 1000, 1.0, lean=12, arms=((-40, -120), (-30, -110)), legs=SIT_L, face=1, mood=0,
          col=(90, 100, 140), eyes=False, tilt=6)
    d.rectangle([110, 1150, 970, 1180], fill=INK)


def o2(d, t, ts, A):
    glow(d, 540, 760, 430, (250, 200, 110), 0.55)
    for i, x in enumerate((420, 660)):
        up = math.sin(ts * 6 + i * 2)
        stick(d, x, SH - 200, 1.0, arms=((-140 - 20 * up, -170), (140 + 20 * up, 170)),
              face=1 if i == 0 else -1, mood=1)
    for i in range(4):
        y = 500 - ((ts * 60 + i * 90) % 300)
        heart(d, 320 + i * 140, y, 22, fade(A, 0.8))
    ground(d, G - 200, fade(INK, 0.4))


def o3(d, t, ts, A):
    k = 1 - 0.8 * ease(t)
    d.rectangle([250, 400, 830, 1140], fill=(252, 250, 245), outline=INK, width=10)
    d.rectangle([290, 440, 790, 960], fill=fade((250, 200, 140), k))
    for x, f in ((450, 1), (630, -1)):
        stick(d, x, 830, 0.8, face=f, mood=1, col=fade(INK, k), arms=((-30, -20), (40, 120)))
    seg(d, (230, 1180), (380, 1100), INK, 30)


def o4(d, t, ts, A):
    off = -(ts * 120) % 300
    d.rectangle([0, 620, W, 1020], fill=INK)
    for i in range(6):
        x = off + i * 300 - 150
        warm = i % 2 == 0
        d.rectangle([x + 20, 660, x + 280, 980], fill=fade((250, 190, 110) if warm else (140, 170, 210), 0.9))
        for j in range(5):
            d.rectangle([x + 40 + j * 50, 632, x + 60 + j * 50, 648], fill=PAPER)
    cut = math.sin(ts * 5) * 20
    for sgn in (1, -1):
        seg(d, (540, 820), (540 + 220 * math.cos(math.radians(90 + sgn * (15 + cut))),
                            820 - 220 * math.sin(math.radians(90 + sgn * (15 + cut)))), (150, 150, 160), 22)
        d.ellipse([540 + sgn * 80 - 55, 1060, 540 + sgn * 80 + 55, 1170], outline=A, width=18)
        seg(d, (540, 820), (540 + sgn * 70, 1070), A, 18)


def o5(d, t, ts, A):
    door(d, 650, G, fade((250, 200, 100), 0.6 + 0.4 * math.sin(ts * 2)))
    glow(d, 650, G - 5, 160, (250, 200, 100), 0.3)
    r = ease(t * 2) - ease(t * 2 - 1)
    stick(d, 360, SH, 1.1, arms=((-20, -15), (20 + 70 * r, 20 + 85 * r)), face=1, mood=-1)
    ground(d)


def o6(d, t, ts, A):
    d.rectangle([60, 300, W - 60, G], fill=(250, 215, 200))
    sun(d, 760, 1000 - 280 * ease(t), 90, (245, 150, 120), ts)
    d.rectangle([60, 1060, W - 60, G], fill=PAPER)
    x = 200 + 380 * t
    stick(d, x, SH, 1.0, arms=walk_arms(ts * 5), legs=walk_legs(ts * 5), face=1, mood=1)
    ground(d)


# ------------------------------------------------------------------ 02 babalar
def b1(d, t, ts, A):
    window(d, 700, 380, 940, 620, NIGHT)
    moon(d, 860, 450, 40, sky=NIGHT)
    d.line([430, 300, 430, 560], fill=INK, width=6)
    d.polygon([(380, 620), (480, 620), (450, 560), (410, 560)], fill=INK)
    d.polygon([(380, 620), (480, 620), (640, 1110), (220, 1110)], fill=fade((250, 210, 120), 0.35))
    table(d, 430, G, 420, 140)
    chair(d, 260, G, 1.0, face=1)
    stick(d, 260, G - 85, 1.0, lean=25 + 3 * math.sin(ts), arms=((60, 140), (70, 150)), legs=SIT_R, face=1, mood=-1)
    ground(d)


def b2(d, t, ts, A):
    door(d, 870, G, PAPER)
    hand = min(1, t * 2)
    stick(d, 330, SH, 1.1, arms=((-20, -10), (60 + 30 * hand, 85)), face=1, mood=0)
    stick(d, 640, SH, 1.0, arms=((-60 - 30 * hand, -85), (20, 10)), face=-1, mood=0)
    kx = 500
    d.ellipse([kx - 18, 980, kx + 18, 1016], outline=(200, 160, 40), width=8)
    seg(d, (kx + 16, 998), (kx + 60, 998), (200, 160, 40), 8)
    bubble(d, 300, 560, 320, 170, (330, 680))
    text(d, "...", 300, 545, 80)
    ground(d)


def b3(d, t, ts, A):
    d.rectangle([780, 860, 990, 1040], fill=(130, 110, 90), outline=INK, width=8)
    d.rectangle([805, 885, 935, 1015], fill=(170, 190, 170))
    seg(d, (850, 1040), (820, 1080), INK, 6)
    seg(d, (920, 1040), (950, 1080), INK, 6)
    stick(d, 300, stand_hy(G, 0.6), 0.6, arms=((-150, -170), (150, 170)), face=0, mood=-1,
          tear=(ts * 0.8) % 1)
    stick(d, 600 + 40 * t, SH, 1.15, arms=walk_arms(ts * 3, 10), legs=walk_legs(ts * 3, 15), face=1, mood=0)
    ground(d)


def b4(d, t, ts, A):
    d.rectangle([60, 300, W - 60, G], fill=(205, 200, 195))
    gear(d, 740, 640, 150, ts * 40)
    gear(d, 930, 820, 100, -ts * 60)
    d.rectangle([600, 900, 1000, G], fill=(150, 150, 160), outline=INK, width=8)
    hit = abs(math.sin(ts * 4))
    stick(d, 380, SH, 1.1, lean=8, arms=((110 + 50 * hit, 150 + 40 * hit), (100, 120)), face=1, mood=-1)
    for i in range(3):
        y = 560 + ((ts * 120 + i * 40) % 120)
        d.ellipse([300 + i * 50, y, 312 + i * 50, y + 18], fill=BLUE)
    ground(d)


def b5(d, t, ts, A):
    d.rounded_rectangle([320, 330, 760, G], 30, fill=(235, 235, 240), outline=INK, width=10)
    d.line([320, 640, 760, 640], fill=INK, width=8)
    seg(d, (700, 420), (700, 560), INK, 12)
    seg(d, (700, 700), (700, 860), INK, 12)
    d.polygon([(420, 720), (650, 700), (665, 1000), (430, 1020)], fill=(255, 250, 200), outline=INK)
    d.ellipse([525, 705, 555, 735], fill=(200, 50, 50))
    heart(d, 545, 860, 75 + 10 * math.sin(ts * 5), A)


def b6(d, t, ts, A):
    glow(d, 540, 820, 380 * ease(t * 1.5), A, 0.3)
    stick(d, 600, SH, 1.15, arms=((-20, -10), (20, 10)), face=0, mood=-1, tear=(ts * 0.6) % 1)
    stick(d, 470, SH, 1.05, arms=((70, 90), (100, 80)), face=1, mood=1)
    heart(d, 560, 520 - 60 * t, 50, A)
    ground(d)


# ------------------------------------------------------------------ 03 kabile
def k1(d, t, ts, A):
    d.rectangle([60, 300, W - 60, G], fill=NIGHT)
    stars(d, 80, 320, W - 80, 700, ts)
    glow(d, 380, 1130, 200, (250, 170, 80), 0.5)
    fire(d, 380, G - 20, ts, 0.8)
    for x, f in ((200, 1), (560, -1)):
        stick(d, x, G - 60, 0.9, legs=SIT_R if f > 0 else SIT_L, face=f, mood=1,
              arms=((40 * f, 90 * f), (60 * f, 100 * f)))
    stick(d, 900, stand_hy(G, 0.75), 0.75, col=(150, 160, 190), face=-1, mood=-1)
    d.rectangle([60, G, W - 60, G + 8], fill=INK)


def k2(d, t, ts, A):
    d.rectangle([60, 300, W - 60, G], fill=(225, 232, 240))
    snow(d, 60, W - 60, 300, G, ts)
    for i in range(3):
        stick(d, 120 + i * 50, stand_hy(G, 0.4), 0.4, col=(120, 120, 130), eyes=False)
    x = 450 + 300 * t
    stick(d, x, SH, 1.0, lean=8, arms=walk_arms(ts * 4, 15), legs=walk_legs(ts * 4), face=1, mood=-1)
    ground(d)


def k3(d, t, ts, A):
    brain(d, 540, 800, 330)
    p = 0.5 + 0.5 * math.sin(ts * 7)
    glow(d, 540, 800, 120 + 70 * p, (230, 50, 50), 0.6 + 0.3 * p)
    text(d, "!", 540, 790, 140, PAPER)


def k4(d, t, ts, A):
    glow(d, 520, 640, 200, (120, 180, 255), 0.35)
    stick(d, 420, SH, 1.15, lean=-5, arms=((150, 230), (20, 10)), face=1, mood=-1)
    phone(d, 555, 640, 1.0)
    crack = ease(t * 1.5)
    heart(d, 760, 470, 90, (210, 60, 70))
    pts = [(760, 400), (740, 440), (780, 480), (745, 520), (770, 560)]
    d.line(pts[:2 + int(crack * 3)], fill=PAPER, width=10)
    ground(d)


def k5(d, t, ts, A):
    for i in range(4):
        r = 150 + ((ts * 80 + i * 90) % 360)
        d.ellipse([540 - r * 1.3, 800 - r, 540 + r * 1.3, 800 + r], outline=fade(A, 0.4), width=4)
    brain(d, 540, 800, 300)
    for i, (x, y) in enumerate(((430, 720), (640, 760), (520, 900))):
        glow(d, x, y, 70 + 15 * math.sin(ts * 4 + i), A, 0.8)


def k6(d, t, ts, A):
    glow(d, 540, 1050, 480, (250, 180, 90), 0.45)
    fire(d, 540, G - 10, ts, 1.0)
    xs = (170, 330, 750, 910)
    for i, x in enumerate(xs):
        up = math.sin(ts * 4 + i)
        stick(d, x, SH, 0.95, arms=((-150 - 15 * up, -170), (150 + 15 * up, 170)),
              face=1 if x < 540 else -1, mood=1)
    ground(d)


# ------------------------------------------------------------------ 04 gelecek
def g1(d, t, ts, A):
    text(d, "2080", 540, 400, 150, A)
    armchair(d, 340, G, 1.0)
    stick(d, 340, G - 110, 1.0, lean=5, arms=((50, 80), (60, 90)), legs=SIT_R, face=1, mood=0, hair="bun")
    fl = 0.5 + 0.4 * math.sin(ts * 9) * math.sin(ts * 2.3)
    glow(d, 760, 900, 260, A, 0.25)
    stick(d, 760, SH, 1.0, col=fade(A, fl), face=-1, mood=1,
          arms=((-60 + 10 * math.sin(ts * 3), -90), (20, 10)))
    ground(d)


def g2(d, t, ts, A):
    stick(d, 300, SH, 1.0, face=1, mood=1, hair="bun", arms=((-20, -10), (30, 20)))
    glow(d, 700, 860, 300, A, 0.3)
    d.rectangle([540, 880, 860, 1040], outline=A, width=10)
    d.rectangle([590, 780, 810, 880], outline=A, width=10)
    for i in range(3):
        x = 630 + i * 70
        seg(d, (x, 780), (x, 720), A, 8)
        fl = 10 * math.sin(ts * 10 + i)
        d.ellipse([x - 14, 670 + fl, x + 14, 710], fill=(255, 210, 120))
    ground(d)


def g3(d, t, ts, A):
    window(d, 150, 330, 930, 1120, (25, 30, 60), bars=False)
    for i in range(9):
        x = 170 + i * 85
        h = 220 + (i * 137 % 300)
        d.rectangle([x, 1120 - h, x + 70, 1120], fill=(45, 50, 90))
        for j in range(int(h // 60)):
            on = (math.sin(ts * 2 + i * 3 + j * 5) > 0.3)
            d.rectangle([x + 20, 1120 - h + 20 + j * 60, x + 45, 1120 - h + 45 + j * 60],
                        fill=(255, 220, 120) if on else (60, 70, 110))
    stick(d, 540, SH, 1.15, face=0, eyes=False, hair="bun", arms=((-10, -5), (10, 5)))
    ground(d)


def g4(d, t, ts, A):
    d.ellipse([190, 380, 890, 1080], fill=PAPER, outline=INK, width=16)
    d.ellipse([440, 310, 640, 470], fill=INK)
    for x in (390, 690):
        d.ellipse([x - 60, 640, x + 60, 760], fill=(250, 250, 250), outline=INK, width=8)
        d.ellipse([x - 28, 672, x + 28, 728], fill=INK)
        d.ellipse([x - 5, 680, x + 15, 700], fill=A)
    d.arc([440, 860, 640, 960], 200, 340, fill=INK, width=12)
    ty = 770 + 220 * ((ts / 2.5) % 1)
    d.ellipse([400, ty, 430, ty + 42], fill=BLUE)


def g5(d, t, ts, A):
    table(d, 540, G, 600, 260)
    d.rectangle([300, 760, 480, 960], fill=(200, 210, 220), outline=INK, width=9)
    d.rectangle([330, 810, 450, 860], fill=(40, 50, 70))
    for x in (360, 420):
        d.ellipse([x - 12, 822, x + 12, 846], fill=A)
    seg(d, (390, 760), (390, 700), INK, 6)
    d.ellipse([375, 680, 405, 710], fill=A if math.sin(ts * 4) > 0 else (200, 200, 200))
    d.rectangle([340, 960, 440, 990], fill=INK)
    d.ellipse([590, 920, 770, 990], fill=(255, 255, 255), outline=INK, width=8)
    d.chord([610, 870, 750, 990], 0, 180, fill=(250, 250, 250), outline=INK, width=8)
    d.arc([740, 900, 800, 960], 270, 90, fill=INK, width=8)


def g6(d, t, ts, A):
    table(d, 540, G, 640, 260)
    shake = 6 * math.sin(ts * 60) if (ts % 1.2) < 0.6 else 0
    for i in range(3):
        r = ((ts * 160 + i * 110) % 330)
        d.ellipse([540 - r, 850 - r * 0.6, 540 + r, 850 + r * 0.6], outline=fade(A, 1 - r / 330), width=8)
    d.rounded_rectangle([480 + shake, 690, 600 + shake, 970], 20, fill=INK)
    d.rounded_rectangle([495 + shake, 715, 585 + shake, 945], 10, fill=fade(A, 0.6))
    heart(d, 540 + shake, 820, 32, (220, 60, 80))


# ------------------------------------------------------------------ 05 kıyas
def c1(d, t, ts, A):
    d.rounded_rectangle([150, 960, 650, G - 40], 30, fill=fade(A, 0.35), outline=INK, width=9)
    d.rounded_rectangle([150, 830, 250, G - 40], 30, fill=fade(A, 0.35), outline=INK, width=9)
    stick(d, 380, G - 150, 1.0, lean=-5, arms=((130, 210), (110, 190)), legs=SIT_R, face=1, mood=-1)
    phone(d, 540, 900, 0.8)
    for i in range(4):
        y = 860 - ((ts * 140 + i * 130) % 520)
        x = 680 + (i % 2) * 140
        d.rounded_rectangle([x, y - 60, x + 120, y + 60], 12, fill=PAPER, outline=INK, width=6)
        (sun if i % 2 else heart)(d, x + 60, y, 26, (240, 170, 60) if i % 2 else (230, 80, 120))
    ground(d)


def c2(d, t, ts, A):
    d.rectangle([60, 300, 540, G], fill=(190, 225, 245))
    sun(d, 300, 480, 60, (245, 190, 60), ts)
    d.polygon([(110, 1050), (500, 1050), (450, 1150), (160, 1150)], fill=PAPER, outline=INK, width=8)
    for i, x in enumerate((220, 380)):
        up = math.sin(ts * 6 + i * 2)
        stick(d, x, 920, 0.7, arms=((-150 - 15 * up, -170), (150 + 15 * up, 170)), face=0, mood=1)
    d.rectangle([540, 300, W - 60, G], fill=(170, 172, 180))
    rain(d, 560, W - 70, 300, G, ts * 2)
    table(d, 810, G, 300, 140)
    stick(d, 760, G - 85, 0.8, lean=20, arms=((60, 120), (70, 130)), legs=SIT_R, face=1, mood=-1)
    d.line([540, 300, 540, G], fill=INK, width=10)
    ground(d)


def c3(d, t, ts, A):
    stick(d, 260, SH, 1.1, face=1, mood=0, arms=((-20, -10), (60, 30)))
    k = ease(t * 1.3)
    pts = [(300 + 600 * i / 40, 850 - 300 * math.sin(i / 40 * 3) * (1 - i / 60)) for i in range(int(40 * k) + 1)]
    for i in range(0, len(pts) - 1, 2):
        d.line([pts[i], pts[i + 1]], fill=A, width=10)
    glow(d, 290, 860, 60, A, 0.7)
    if k > 0.95:
        x, y = pts[-1]
        seg(d, (x - 40, y - 40), (x + 40, y + 40), (210, 50, 50), 14)
        seg(d, (x - 40, y + 40), (x + 40, y - 40), (210, 50, 50), 14)
    ground(d)


def c4(d, t, ts, A):
    d.ellipse([620, 380, 960, G - 20], fill=(215, 230, 240), outline=INK, width=12)
    stick(d, 380, SH, 1.1, face=1, mood=0, arms=((-20, -10), (30, 20)))
    stick(d, 790, SH - 40, 0.9, face=-1, mood=0, col=(110, 130, 150), arms=((-30, -20), (20, 10)))
    a = ease(t * 2)
    text(d, "?", 790, 560 - 30 * a, int(40 + 120 * a), fade(A, a))
    ground(d)


def c5(d, t, ts, A):
    d.polygon([(180, 760), (720, 720), (760, 1180), (200, 1210)], fill=(252, 250, 240), outline=INK, width=10)
    for i in range(5):
        y = 800 + i * 80
        d.line([240, y + 30, 690, y], fill=fade(BLUE, 0.4), width=4)
    k = ease(t * 1.5)
    text(d, "?", 460, 950, int(200 * k) + 1, A)
    d.rounded_rectangle([780, 960, 940, 1140], 20, fill=PAPER, outline=INK, width=10)
    d.arc([910, 1000, 990, 1080], 270, 90, fill=INK, width=10)
    for i in range(3):
        x = 820 + i * 40
        d.line([(x + 12 * math.sin(j / 3 + ts * 3), 930 - j * 12) for j in range(15)], fill=(150, 150, 150), width=6)


def c6(d, t, ts, A):
    d.rectangle([60, 300, W - 60, 900], fill=(252, 225, 190))
    sun(d, 540, 860 - 120 * ease(t), 110, (250, 170, 80), ts)
    d.rectangle([60, 900, W - 60, G], fill=PAPER)
    d.polygon([(480, 900), (600, 900), (900, G), (180, G)], fill=(225, 215, 195))
    d.rectangle([80, 1080, 250, 1100], fill=INK)
    seg(d, (100, 1100), (100, 1170), INK, 8)
    seg(d, (230, 1100), (230, 1170), INK, 8)
    phone(d, 170, 1060, 0.4)
    s = 1.0 - 0.55 * t
    stick(d, 540, 1200 - 300 * t - 128 * s, s, arms=walk_arms(ts * 5), legs=walk_legs(ts * 5), face=0, eyes=False)


# ------------------------------------------------------------------ 06 iç çocuk
def i1(d, t, ts, A):
    jag(d, 800, 560, 150, ts, (240, 120, 90))
    text(d, "!!", 800, 555, 100, INK)
    stick(d, 830, SH, 1.15, arms=((-90, -120), (20, 10)), face=-1, mood=-1)
    stick(d, 260, stand_hy(G, 0.65), 0.65, col=(190, 185, 180), eyes=False)
    sh = 6 * math.sin(ts * 40)
    stick(d, 380 + sh, SH, 1.05, lean=-10, arms=((160, 230), (150, 220)), face=1, mood=-1)
    ground(d)


def i2(d, t, ts, A):
    stick(d, 540, SH, 1.9 * 0.7, arms=((-45, -45), (45, 45)), legs=((-15, -15), (15, 15)), face=0, mood=0)
    for i in range(10):
        k = (ts * 0.4 + i / 10) % 1
        y = 1250 - k * 650
        x = 540 + math.sin(i * 2.1) * 70 * (1 - k)
        glow(d, x, y, 34, A, 0.9)


def i3(d, t, ts, A):
    p = 1 + 0.06 * math.sin(ts * 5)
    heart(d, 540, 780, 260 * p, (220, 90, 100), outline=INK)
    pts = [(540, 560), (500, 640), (570, 720), (510, 800), (560, 880), (540, 960)]
    d.line(pts, fill=INK, width=12)
    for x, y in pts[1:-1]:
        seg(d, (x - 30, y - 10), (x + 30, y + 10), INK, 8)
    if math.sin(ts * 6) > 0:
        jag(d, 840, 480, 60, ts, (250, 210, 80))


def i4(d, t, ts, A):
    window(d, 720, 380, 960, 640, (200, 215, 235))
    bed(d, 520, G, 640)
    stick(d, 380, G - 125, 1.05, lean=15, arms=((40, 70), (50, 80)), legs=((80, 0), (95, 0)), face=1, mood=-1)
    stick(d, 640, G - 120, 0.6, lean=15, arms=((40, 70), (50, 80)), legs=((70, 0), (90, 0)), face=1, mood=-1)
    ground(d)


def i5(d, t, ts, A):
    glow(d, 540, 950, 160 + 250 * ease(t), (250, 200, 120), 0.4)
    stick(d, 420, SH, 1.1, arms=((-20, -10), (50, 40)), face=1, mood=1)
    stick(d, 650, stand_hy(G, 0.6), 0.6, arms=((-60, -40), (20, 10)), face=-1, mood=1)
    heart(d, 560, 600 + 15 * math.sin(ts * 3), 45, A)
    ground(d)


def i6(d, t, ts, A):
    window(d, 620, 360, 960, 760, (255, 235, 190), bars=False)
    for i in range(6):
        a = math.radians(200 + i * 12)
        d.line([790, 560, 790 + 600 * math.cos(a), 560 - 600 * math.sin(a)], fill=fade((250, 220, 140), 0.5), width=24)
    k = 1 - ease(t * 1.2)
    glow(d, 690, 1080, 140, (250, 220, 140), 0.6)
    stick(d, 690, stand_hy(G, 0.6), 0.6, col=fade(INK, k), eyes=k > 0.3, mood=1, face=-1)
    stick(d, 380, SH, 1.1, face=1, mood=1, arms=((-20, -10), (40, 30)))
    ground(d)


# ------------------------------------------------------------------ 07 sandalye
def s1(d, t, ts, A):
    text(d, "1916", 540, 400, 150, A)
    d.polygon([(60, 1000)] + [(60 + i * 40, 980 + 25 * math.sin(i)) for i in range(25)] + [(W - 60, G), (60, G)],
              fill=(150, 125, 95))
    stick(d, 380, G - 100, 1.0, lean=20, arms=((60, 120), (80, 130)), legs=SIT_R, face=1, mood=-1, hair="helmet")
    d.polygon([(470, 1110), (590, 1100), (600, 1150), (480, 1160)], fill=(250, 245, 225), outline=INK)
    d.rectangle([700, 1060, 730, 1160], fill=(250, 245, 225), outline=INK, width=4)
    glow(d, 715, 1040, 70, (250, 200, 80), 0.6)
    d.ellipse([705, 1015 + 4 * math.sin(ts * 12), 725, 1055], fill=(250, 170, 50))
    ground(d)


def s2(d, t, ts, A):
    d.rectangle([560, 640, 980, G], fill=(170, 100, 80), outline=INK, width=10)
    d.rectangle([520, 600, 1020, 650], fill=(140, 80, 60), outline=INK, width=8)
    d.rectangle([640, 860, 900, G], fill=(50, 40, 40))
    glow(d, 770, 1100, 200, (250, 170, 80), 0.35)
    fire(d, 770, G - 10, ts, 0.85)
    armchair(d, 300, G, 1.15, fill=fade(A, 0.5))
    ground(d)


def s3(d, t, ts, A):
    sky = [(200, 230, 200), (250, 230, 170), (230, 170, 110), (210, 220, 235)][int(ts * 1.2) % 4]
    window(d, 620, 360, 960, 700, sky)
    for i in range(4):
        y = 400 + ((ts * 100 + i * 80) % 280)
        d.ellipse([660 + i * 70, y, 690 + i * 70, y + 18], fill=(200, 120, 60))
    armchair(d, 360, G, 1.0, fill=fade(A, 0.5))
    wipe = math.sin(ts * 5) * 25
    stick(d, 620, SH, 1.0, lean=-15, arms=((-90 + wipe, -110 + wipe), (20, 10)), face=-1, mood=-1, hair="bun")
    ground(d)


def s4(d, t, ts, A):
    d.polygon([(160, 400), (920, 400), (920, G), (160, G)], outline=INK, width=8)
    d.line([160, 400, 60, 300], fill=INK, width=8)
    d.line([920, 400, 1020, 300], fill=INK, width=8)
    x = 280 + 520 * t
    y = 760 + 80 * math.sin(ts * 2)
    glow(d, x, y, 150, A, 0.4)
    heart(d, x, y, 60, A)


def s5(d, t, ts, A):
    d.ellipse([360, 1080, 720, G + 20], fill=(150, 150, 155), outline=INK, width=10)
    plant(d, 460, G - 40, ease(t * 1.1))
    plant(d, 640, G - 30, ease(t * 1.1 - 0.15), (90, 170, 90))
    ground(d)


def s6(d, t, ts, A):
    table(d, 540, G, 700, 170)
    d.rectangle([520, 960, 560, 1080], fill=(250, 245, 225), outline=INK, width=4)
    glow(d, 540, 940, 90, (250, 200, 80), 0.6)
    d.ellipse([530, 915 + 4 * math.sin(ts * 10), 550, 955], fill=(250, 170, 50))
    chair(d, 180, G, 1.0, face=1)
    stick(d, 180, G - 85, 1.0, legs=SIT_R, face=1, mood=0, arms=((50, 90), (60, 100)))
    chair(d, 900, G, 1.0, face=-1)
    stick(d, 900, G - 85, 1.0, legs=SIT_L, face=-1, mood=0, arms=((-50, -90), (-60, -100)), hair="bun")
    chair(d, 540, G, 1.35, face=1)
    heart(d, 540, 560 + 10 * math.sin(ts * 2), 40, fade(A, 0.7))
    ground(d)


SCENES = {
    "01-ozlem": ([o1, o2, o4, "QUOTE", o6], (200, 70, 100)),
    "02-babalar": ([b1, b2, b4, "QUOTE", b6], (215, 140, 40)),
    "03-kabile": ([k1, k2, k3, k4, k5, k6], (230, 110, 40)),
    "04-gelecek": ([g1, g2, g3, g4, g5, g6], (30, 165, 200)),
    "05-kiyaslama": ([c1, c2, c3, c4, c5, c6], (140, 80, 200)),
    "06-ic-cocuk": ([i1, i2, i3, i4, i5, i6], (40, 150, 130)),
    "07-bos-sandalye": ([s1, s2, s3, s4, s5, s6], (180, 90, 50)),
}
