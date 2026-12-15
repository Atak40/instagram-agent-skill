"""Videoları üretir: İngilizce ses (Piper, ücretsiz) + çöp adam animasyonu + müzik.
Çıktı: videolar/<slug>/youtube.mp4 (temiz) ve instagram.mp4 (Türkçe altyazı gömülü).
Kullanım: python3 render.py [slug ...]   (ses modeli: PIPER_MODEL ortam değişkeni)"""
import os, sys, subprocess, wave, textwrap, math
import numpy as np
from PIL import Image, ImageDraw
from draw import W, H, PAPER, INK, font, text, heart
from scenes import SCENES
from videos import VIDEOS

FPS, SLOT, DUR, SR = 24, 4.5, 28.0, 22050
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.environ.get("PIPER_MODEL", "en_US-ryan-high.onnx")


def tts(line, path):
    subprocess.run([sys.executable, "-m", "piper", "-m", MODEL, "--length-scale", "1.08", "-f", path],
                   input=line.encode(), check=True, capture_output=True)
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return a, w.getframerate()


def music(n, sr):
    t = np.arange(n) / sr
    out = np.zeros(n, np.float32)
    chords = [(220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7), (164.8, 207.7, 246.9)]
    for i, ch in enumerate(chords * 2):
        s0, s1 = int(i * 3.5 * sr), int((i * 3.5 + 4.5) * sr)
        tt = t[s0:min(s1, n)] - i * 3.5
        env = np.sin(np.pi * np.clip(tt / 4.5, 0, 1)) ** 2
        for f in ch:
            out[s0:s0 + len(tt)] += (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * env
    out *= 0.035 / max(1e-6, np.abs(out).max()) * 1
    fade = np.minimum(1, np.minimum(t / 1.5, (DUR - t) / 1.5))
    return out * fade * 1.0


def audio(v, tmp):
    n = int(DUR * SR)
    mix = music(n, SR)
    for i, line in enumerate(v["lines"]["en"]):
        a, sr = tts(line, os.path.join(tmp, f"l{i}.wav"))
        assert sr == SR, sr
        if len(a) > (SLOT - 0.3) * SR:
            print(f"  ! satır {i+1} uzun: {len(a)/SR:.2f} sn")
        s = int((i * SLOT + 0.25) * SR)
        e = min(n, s + len(a))
        mix[s:e] += a[: e - s] * 0.9
    mix = np.clip(mix, -1, 1)
    out = os.path.join(tmp, "audio.wav")
    with wave.open(out, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out


def subtitle(d, line):
    f = font(54)
    rows = textwrap.wrap(line, 30)
    y = 1330
    for r in rows:
        w = d.textlength(r, font=f)
        d.rounded_rectangle([(W - w) / 2 - 22, y - 10, (W + w) / 2 + 22, y + 66], 14, fill=(25, 25, 30))
        d.text(((W - w) / 2, y), r, font=f, fill=(255, 255, 255))
        y += 84


def enc(path, wav):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-c:a", "aac",
                             "-b:a", "128k", "-shortest", "-movflags", "+faststart", path], stdin=subprocess.PIPE)


def frame(fs, A, sec):
    i = min(5, int(sec // SLOT))
    ts = sec - i * SLOT
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    fs[i](d, ts / SLOT, ts, A)
    # küçük marka
    text(d, "INNER ECHO", W / 2, 1830, 34, (170, 160, 150))
    # sahne geçişi: kağıda yumuşak geçiş
    edge = min(ts, (SLOT if i < 5 else DUR - 5 * SLOT) - ts)
    if edge < 0.25:
        img = Image.blend(Image.new("RGB", (W, H), PAPER), img, max(0, edge / 0.25))
    return img, i


def render(v):
    fs, A = SCENES[v["slug"]]
    d0 = os.path.join(HERE, "videolar", v["slug"])
    tmp = os.path.join(d0, ".tmp"); os.makedirs(tmp, exist_ok=True)
    wav = audio(v, tmp)
    yt, ig = enc(os.path.join(d0, "youtube.mp4"), wav), enc(os.path.join(d0, "instagram.mp4"), wav)
    tr = v["lines"]["tr"]
    for n in range(int(DUR * FPS)):
        sec = n / FPS
        img, i = frame(fs, A, sec)
        yt.stdin.write(img.tobytes())
        if sec >= i * SLOT + 0.1 and (sec <= (i + 1) * SLOT - 0.1 or i == 5 and sec < 27):
            subtitle(ImageDraw.Draw(img), tr[i])
        ig.stdin.write(img.tobytes())
        if n == int(1.3 * FPS):  # kapak arka planı: 1. sahne
            frame(fs, A, 1.3)[0].save(os.path.join(d0, "bg.png"))
    for p in (yt, ig):
        p.stdin.close(); p.wait()
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print("✓", v["slug"])


if __name__ == "__main__":
    want = set(sys.argv[1:])
    for v in VIDEOS:
        if not want or v["slug"] in want:
            render(v)
