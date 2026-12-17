"""Videoları üretir: İngilizce ses (Piper, ücretsiz) + çöp adam animasyonu + müzik.
Çıktı: videolar/<slug>/youtube.mp4 (temiz) ve instagram.mp4 (Türkçe altyazı gömülü).
Kullanım: python3 render.py [slug ...]   (ses modeli: PIPER_MODEL ortam değişkeni)"""
import os, sys, subprocess, wave, textwrap, math
import numpy as np
from PIL import Image, ImageDraw
from draw import W, H, PAPER, INK, font, text, heart
from scenes import SCENES
from videos import VIDEOS
from timeline import timeline, tts_lines, intro, duration
from build import portrait_circle, fit, centered, SERIF, REG, RED, BLACK

FPS, SLOT, DUR, SR = 24, 4.5, 28.0, 22050
HERE = os.path.dirname(os.path.abspath(__file__))
VOICES = {  # dil: (model, ek ayarlar)
    "en": (os.environ.get("PIPER_MODEL", os.path.join(HERE, ".voices", "en_GB-cori-high.onnx")), ["--length-scale", "1.08"]),
    "tr": (os.environ.get("PIPER_MODEL_TR", os.path.join(HERE, ".voices", "tr_eren.onnx")),
           ["--length-scale", "1.1", "--noise-scale", "0.4", "--noise-w-scale", "0.3"]),
}


GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts", "gemini-2.5-flash-preview-tts",
                 "gemini-3.1-flash-tts-preview", "gemini-2.5-pro-preview-tts"]  # günlük kota dolunca sıradaki
GEMINI_VOICE = "Aoede"



def tts_gemini(line, path, lang):
    """Gemini Aoede sesi. Satırlar önbelleğe alınır (videolar/<slug>/.ses)."""
    import json, base64, time, urllib.request
    body = json.dumps({"contents": [{"parts": [{"text": line}]}],
                       "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {
                           "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": GEMINI_VOICE}}}}}).encode()
    data = None
    for model in list(GEMINI_MODELS):
      url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
      for attempt in range(4):
        req = urllib.request.Request(url, body, {"Content-Type": "application/json", "x-goog-api-key": GEMINI_KEY})
        try:
            data = json.load(urllib.request.urlopen(req, timeout=120))
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="ignore")
            if e.code == 429 and "PerDay" in msg:
                GEMINI_MODELS.remove(model)
                print(f"  {model}: günlük kota doldu, sıradaki model")
                break
            if e.code in (429, 500, 503) and attempt < 3:
                time.sleep(20 * (attempt + 1)); continue
            raise SystemExit(f"Gemini hatası {e.code}: {msg[:300]}")
      if data:
        break
    if not data:
        raise SystemExit("Tüm ses modellerinin günlük ücretsiz kotası doldu. Yarın tekrar çalıştır.")
    pcm = base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
    part = data["candidates"][0]["content"]["parts"][0]["inlineData"]
    inp = [] if part.get("mimeType", "").startswith("audio/wav") else ["-f", "s16le", "-ar", "24000", "-ac", "1"]
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", *inp, "-i", "-", "-ac", "1",
                          "-ar", str(SR), "-f", "s16le", "-"], input=pcm, capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    idx = np.where(np.abs(a) > 0.01)[0]  # baştaki/sondaki sessizliği kırp
    if len(idx):
        a = a[max(0, idx[0] - 600): idx[-1] + 2000]
    f = int(0.015 * SR)
    a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    np.save(path, a)
    return a


def tts(line, path, lang="en"):
    if GEMINI_KEY:
        cache = path + ".npy"
        if os.path.exists(cache + ".txt") and open(cache + ".txt").read() == lang + line and os.path.exists(cache):
            return np.load(cache), SR
        a = tts_gemini(line, path, lang)
        open(cache + ".txt", "w").write(lang + line)
        return a, SR
    model, extra = VOICES[lang]
    subprocess.run([sys.executable, "-m", "piper", "-m", model, "-c", model + ".json", *extra, "-f", path],
                   input=line.encode(), check=True, capture_output=True)
    with wave.open(path) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        return a, w.getframerate()


def music(n, sr, DUR):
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


def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def split_voice(path, n):
    """Kendi kaydın (ör. AI Studio Aoede): sessizliklerden n parçaya böl."""
    a = load(path)
    hop = int(0.02 * SR)
    rms = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a) - hop, hop)])
    thr = max(0.01, 0.08 * np.percentile(rms, 95))
    loud = rms > thr
    gaps, i = [], 0
    while i < len(loud):
        if not loud[i]:
            j = i
            while j < len(loud) and not loud[j]:
                j += 1
            if i > 0 and j < len(loud):
                gaps.append((j - i, i, j))
            i = j
        else:
            i += 1
    cuts = sorted(sorted(gaps, reverse=True)[: n - 1], key=lambda g: g[1])
    if len(cuts) < n - 1:
        raise SystemExit(f"{path}: {n} parça bekleniyordu, {len(cuts)+1} bulundu. Satırlar arasında daha uzun durak bırak.")
    bounds = [0] + [((g[1] + g[2]) // 2) * hop for g in cuts] + [len(a)]
    segs = []
    for k in range(n):
        seg = a[bounds[k]:bounds[k + 1]]
        idx = np.where(np.abs(seg) > thr)[0]
        segs.append(seg[max(0, idx[0] - 800): idx[-1] + 2400] if len(idx) else seg)
    return segs


def own_voice(v, lang):
    d0 = os.path.join(HERE, "videolar", v["slug"])
    for ext in ("wav", "mp3", "m4a"):
        p = os.path.join(d0, f"ses_{lang}.{ext}")
        if os.path.exists(p):
            return split_voice(p, len(timeline(v)))
    return None


def audio(v, tmp, lang="en"):
    DUR = duration(v)
    n = int(DUR * SR)
    mix = music(n, SR, DUR)
    mine = own_voice(v, lang)
    if mine:
        print(f"  {lang}: kendi ses dosyan kullanılıyor")
    for i, ((st, en), line) in enumerate(zip(timeline(v), tts_lines(v, lang))):
        if mine:
            a = mine[i] / max(1e-6, np.abs(mine[i]).max()) * 0.8
        else:
            a, sr = tts(line.replace("Kirkegor", "Kierkegaard") if GEMINI_KEY else line, os.path.join(os.path.dirname(tmp), ".ses", f"{lang}{i}.wav"), lang)
            assert sr == SR, sr
        room = (en - st - 0.3) * SR
        if len(a) > room:  # hafifçe hızlandırıp sığdır (en fazla %15)
            k = min(1.15, len(a) / room)
            pcm = (np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()
            out = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                                  "-af", f"atempo={k:.3f}", "-f", "s16le", "-"], input=pcm, capture_output=True, check=True).stdout
            a = np.frombuffer(out, np.int16).astype(np.float32) / 32768
            print(f"  {lang} satır {i+1}: %{(k-1)*100:.0f} hızlandırıldı")
            if len(a) > room:
                print(f"  ! {lang} satır {i+1} hâlâ uzun: {len(a)/SR:.2f} sn")
        s = int((st + 0.25) * SR)
        e = min(n, s + len(a))
        mix[s:e] += a[: e - s] * 0.9
    peak = np.abs(mix).max()
    if peak > 0.95:
        mix *= 0.95 / peak  # kırpma yerine ses kısma
    out = os.path.join(tmp, f"audio_{lang}.wav")
    with wave.open(out, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())
    return out


def subtitle(d, line):
    f = font(54)
    n = math.ceil(len(line) / 30)
    rows = textwrap.wrap(line, math.ceil(len(line) / n) + 4)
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


def quote_scene(img, v, lang, ts, A):
    d = ImageDraw.Draw(img)
    q = v["quote"]
    r = 230
    cy = 560
    k = min(1, ts / 0.8)
    d.ellipse([540 - r - 14, cy - r - 14, 540 + r + 14, cy + r + 14], fill=RED)
    im, mask = portrait_circle(q["portrait"], r)
    z = 1 + 0.06 * ts / 9  # yavaş yakınlaşma
    zi = im.resize((int(2 * r * z), int(2 * r * z)))
    o = (zi.width - 2 * r) // 2
    img.paste(zi.crop((o, o, o + 2 * r, o + 2 * r)), (540 - r, cy - r), mask)
    centered(d, [q.get("name_" + lang, q["name"])], font_reg(52), cy + r + 35, BLACK)
    centered(d, [q["years"]], font_reg(36), cy + r + 100, (120, 115, 110))
    full = "“" + q[lang] + "”"
    fq, rows = fit(d, full, SERIF, 64, 940, 26)
    # sözcük sözcük beliren alıntı
    words = full.split()
    shown = int(len(words) * min(1, max(0, ts - 0.6) / 5.0)) if ts < 6 else len(words)
    y = cy + r + 170
    count = 0
    for row in rows:
        rw = row.split()
        vis = " ".join(rw[: max(0, shown - count)])
        count += len(rw)
        w = d.textlength(row, font=fq)
        d.text(((W - w) / 2, y), vis, font=fq, fill=BLACK)
        y += fq.size * 1.3


_reg = {}


def font_reg(n):
    from PIL import ImageFont
    if n not in _reg:
        _reg[n] = ImageFont.truetype(REG, n)
    return _reg[n]


_cov = {}


def cover_frame(v, sec, lang):
    key = (v["slug"], lang)
    if key not in _cov:
        p = os.path.join(HERE, "videolar", v["slug"], "kapak_instagram.png" if lang == "tr" else "kapak_youtube.png")
        _cov[key] = Image.open(p).convert("RGB")
    im = _cov[key]
    z = 1 + 0.04 * sec / intro(v)  # hafif yakınlaşma
    zw, zh = int(W * z), int(H * z)
    im = im.resize((zw, zh)).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    left = intro(v) - sec
    if left < 0.25:
        im = Image.blend(Image.new("RGB", (W, H), PAPER), im, max(0, left / 0.25))
    return im


def frame(v, fs, A, sec, lang):
    if sec < intro(v):
        return cover_frame(v, sec, lang), -1
    tl = timeline(v)
    i = next(j for j, (a, b) in enumerate(tl) if sec < b or j == len(tl) - 1)
    st, en = tl[i]
    ts = sec - st
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    if fs[i] == "QUOTE":
        quote_scene(img, v, lang, ts, A)
    else:
        fs[i](d, ts / 4.5, ts, A)
    text(d, "INNER ECHO", W / 2, 1830, 34, (170, 160, 150))
    edge = min(ts, en - ts)
    if edge < 0.25:
        img = Image.blend(Image.new("RGB", (W, H), PAPER), img, max(0, edge / 0.25))
    return img, i


def render(v):
    fs, A = SCENES[v["slug"]]
    d0 = os.path.join(HERE, "videolar", v["slug"])
    tmp = os.path.join(d0, ".tmp"); os.makedirs(tmp, exist_ok=True)
    cache_dir = os.path.join(d0, ".ses"); os.makedirs(cache_dir, exist_ok=True)
    yt = enc(os.path.join(d0, "youtube.mp4"), audio(v, tmp, "en"))
    ig = enc(os.path.join(d0, "instagram.mp4"), audio(v, tmp, "tr" if "quote" in v else "en"))
    tl = timeline(v)
    has_q = "QUOTE" in fs
    DUR = duration(v)
    for n in range(int(DUR * FPS)):
        sec = n / FPS
        img, i = frame(v, fs, A, sec, "en")
        yt.stdin.write(img.tobytes())
        if i < 0 or fs[i] == "QUOTE":
            img, _ = frame(v, fs, A, sec, "tr")
        else:
            st, en = tl[i]
            line = v["lines"]["tr"][i]
            if st + 0.1 <= sec <= min(en, DUR - 1.0) - 0.1:
                subtitle(ImageDraw.Draw(img), line)
        ig.stdin.write(img.tobytes())
        if n == int((intro(v) + 1.3) * FPS):
            frame(v, fs, A, intro(v) + 1.3, "en")[0].save(os.path.join(d0, "bg.png"))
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
