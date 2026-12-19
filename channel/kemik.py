"""Sahnelere çizgi film kemiği ekler (model kemiği ağza koyamıyor)."""
from PIL import Image, ImageDraw, ImageFilter
import sys


def bone(w, angle=0, flip_alpha=1.0):
    S = 4; W, H = int(w * S), int(w * 0.42 * S)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    r = H * 0.27; sh = (196, 178, 150, 255); base = (246, 238, 222, 255); hi = (255, 252, 244, 255)
    for col, off in ((sh, H * 0.05), (base, 0)):
        d.rounded_rectangle([r * 1.2, H / 2 - H * 0.17 + off, W - r * 1.2, H / 2 + H * 0.17 + off], radius=H * 0.12, fill=col)
        for cx in (r * 1.15, W - r * 1.15):
            for cy in (H / 2 - r * 0.85, H / 2 + r * 0.85):
                d.ellipse([cx - r, cy - r + off, cx + r, cy + r + off], fill=col)
    d.rounded_rectangle([r * 1.6, H / 2 - H * 0.12, W - r * 1.6, H / 2 - H * 0.06], radius=H * 0.03, fill=hi)
    im = im.resize((int(w), int(w * 0.42)), Image.LANCZOS).rotate(angle, expand=True, resample=Image.BICUBIC)
    if flip_alpha < 1:
        a = im.getchannel("A").point(lambda p: int(p * flip_alpha)); im.putalpha(a)
    return im


def paste(img, b, cx, cy, shadow=True):
    if shadow:
        s = Image.new("RGBA", b.size, (0, 0, 0, 0)); s.putalpha(b.getchannel("A").point(lambda p: int(p * 0.35)))
        s = s.filter(ImageFilter.GaussianBlur(6))
        img.alpha_composite(s, (int(cx - b.width / 2 + 4), int(cy - b.height / 2 + 10)))
    img.alpha_composite(b, (int(cx - b.width / 2), int(cy - b.height / 2)))


if __name__ == "__main__":
    src, out, *spec = sys.argv[1:]
    img = Image.open(src).convert("RGBA")
    for s in spec:  # w,angle,cx,cy[,alpha[,flipv]]
        p = [float(x) for x in s.split(",")]
        b = bone(p[0], p[1], p[4] if len(p) > 4 else 1.0)
        if len(p) > 5 and p[5]:
            b = b.transpose(Image.FLIP_TOP_BOTTOM)
        paste(img, b, p[2], p[3], shadow=len(p) <= 4)
    img.convert("RGB").save(out)
