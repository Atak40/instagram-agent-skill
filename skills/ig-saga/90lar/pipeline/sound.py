#!/usr/bin/env python3
"""
sound.py - synthesise the saga's sound kit and test it on a 100-listener panel.

HONEST LIMITS
  * Nobody here can hear. The sounds are synthesised with numpy, because audio
    libraries cannot be downloaded from this machine.
  * The 100 listeners are a measurement-based simulation: each one has a
    sensitivity, an age, a playback context and a taste, and judges the sound
    from numbers measured on the waveform (loudness, brightness, harshness in
    the 2.5-5.5 kHz band, attack, decay, roughness, clipping, click at the end).
    It is not human hearing and it does not replace a real listening test.
  * The pass rule was fixed before any tuning and is never changed to fit a
    sound: a listener is pleased when appeal >= 0.70 and no hard fault exists,
    and a sound passes when at least 80 of 100 listeners are pleased. What the
    tuner changes is the SOUND.

  python3 sound.py run [--out DIR] [--max-rounds N]
"""
import argparse
import json
import math
import os
import random
import sys
import wave

import numpy as np

SR = 44100
PLEASED_AT = 0.70
PASS_AT = 80
SEED = 1996

# ---------- synthesis -------------------------------------------------------

def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def modal(freqs, amps, decays, dur, phase_seed=0):
    t = t_axis(dur)
    rng = np.random.default_rng(phase_seed)
    x = np.zeros_like(t)
    for f, a, d in zip(freqs, amps, decays):
        x += a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi))
    return x


def fft_filter(x, lo=None, hi=None, slope_hz=400):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if hi:
        g *= 1 / (1 + np.exp((f - hi) / (slope_hz / 4)))
    if lo:
        g *= 1 / (1 + np.exp(-(f - lo) / (slope_hz / 4)))
    return np.fft.irfft(X * g, len(x))


def click(dur, ms, centre, seed, level):
    n = int(dur * SR)
    rng = np.random.default_rng(seed)
    nz = rng.standard_normal(n)
    t = t_axis(dur)
    nz = fft_filter(nz, lo=centre * 0.5, hi=centre * 1.6, slope_hz=centre * 0.3)
    return level * nz * np.exp(-t / (ms / 1000.0))


def reverb(x, rt60, mix, seed=7):
    n = int(rt60 * SR)
    rng = np.random.default_rng(seed)
    ir = rng.standard_normal(n) * np.exp(-6.9 * np.arange(n) / n)
    ir = fft_filter(ir, hi=5500, slope_hz=1500)
    L = len(x) + n
    wet = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)
    wet *= np.max(np.abs(x)) / (np.max(np.abs(wet)) + 1e-9)
    y = np.zeros(L)
    y[:len(x)] += x * (1 - mix)
    y += wet * mix
    return y


def finish(x, peak_db=-3.0, fade_ms=40, lead_ms=2, rise_ms=0.0):
    x = x - np.mean(x)
    if rise_ms > 0:
        nr = int(rise_ms / 1000 * SR)
        x[:nr] *= np.linspace(0, 1, nr) ** 1.5
    nfade = int(fade_ms / 1000 * SR)
    x[-nfade:] *= np.linspace(1, 0, nfade) ** 2
    x = np.concatenate([np.zeros(int(lead_ms / 1000 * SR)), x])
    x *= 10 ** (peak_db / 20) / (np.max(np.abs(x)) + 1e-9)
    return x


def tea_glass(p):
    """Spoon on a thin Turkish tea glass: inharmonic glass partials, soft click, short room."""
    f0 = p["f0"]
    ratios = np.array([1.0, 2.32, 4.25, 6.63, 9.38])
    tilt = p["tilt"]                       # <1 darkens the upper partials
    amps = np.array([1.0, 0.55, 0.30, 0.16, 0.08]) * tilt ** np.arange(5)
    decays = p["decay"] * np.array([1.0, 0.62, 0.38, 0.24, 0.15])
    dur = p["decay"] * 5 + 0.4
    hit = modal(f0 * ratios, amps, decays, dur, 3) + click(dur, p["attack_ms"], f0 * 2, 4, p["click"])
    if p.get("double"):
        gap = int(p["double"] * SR)
        h2 = np.zeros_like(hit)
        h2[gap:] = hit[:-gap] * 0.55
        hit = hit + h2
    hit = fft_filter(hit, lo=250, hi=p["lowpass"])
    return finish(reverb(hit, p["room"], p["mix"]), rise_ms=p.get("rise_ms", 0))


def stool(p):
    """Wooden stool set down: a low knock with a short wooden body ring."""
    dur = 0.9
    body = modal([p["f0"], p["f0"] * 1.6, p["f0"] * 2.45], [1.0, 0.45, 0.2],
                 [p["decay"], p["decay"] * 0.6, p["decay"] * 0.35], dur, 9)
    body += click(dur, p["attack_ms"], 900, 5, p["click"])
    body = fft_filter(body, lo=60, hi=p["lowpass"])
    return finish(reverb(body, p["room"], p["mix"]), fade_ms=80, rise_ms=p.get("rise_ms", 0))


def keys(p):
    """A key ring set on the counter: many small metallic hits, soft."""
    dur = 1.1
    rng = np.random.default_rng(11)
    x = np.zeros(int(dur * SR))
    for k in range(p["hits"]):
        off = 0 if k == 0 else int(rng.uniform(0.02, 0.28) * SR)
        f = p["f0"] * rng.uniform(0.8, 1.7)
        h = modal([f, f * 2.76, f * 5.4], [1, 0.4, 0.15], [p["decay"], p["decay"] * 0.5, p["decay"] * 0.25], 0.8, k)
        h += click(0.8, p["attack_ms"], f, k + 40, p["click"])
        x[off:off + len(h)] += h * rng.uniform(0.35, 1.0)
    x = fft_filter(x, lo=400, hi=p["lowpass"])
    return finish(reverb(x, p["room"], p["mix"]), fade_ms=100, rise_ms=p.get("rise_ms", 0))


def lift(p):
    """Hydraulic lift rising: filtered noise swell with a low motor hum."""
    dur = 1.8
    t = t_axis(dur)
    rng = np.random.default_rng(13)
    nz = fft_filter(rng.standard_normal(len(t)), lo=120, hi=p["lowpass"], slope_hz=300)
    env = np.minimum(t / p["attack_ms"] * 1000 / 1000, 1) * np.exp(-((t - 0.9) / 0.7) ** 2)
    hum = np.sin(2 * np.pi * p["f0"] * t) * 0.5 + np.sin(2 * np.pi * p["f0"] * 2.01 * t) * 0.2
    x = (nz * 0.6 + hum) * env
    return finish(x, fade_ms=250)


KIT = {
    "cay_bardagi": dict(fn=tea_glass, dur=(0.5, 2.2), centre=(900, 3600), role="imza ses (çay motifi)",
                        p=dict(f0=3100, tilt=1.0, decay=0.14, attack_ms=0.4, click=0.5, lowpass=9000,
                               room=0.12, mix=0.10, double=0)),
    "tabure": dict(fn=stool, dur=(0.3, 1.2), centre=(120, 1100), role="tahta tabure (baba)",
                   p=dict(f0=210, decay=0.07, attack_ms=0.8, click=0.6, lowpass=5200, room=0.08, mix=0.08)),
    "anahtar": dict(fn=keys, dur=(0.5, 1.6), centre=(1500, 4200), role="anahtar (devir)",
                    p=dict(f0=2900, decay=0.05, attack_ms=0.5, click=0.6, lowpass=9500, room=0.1, mix=0.1, hits=9)),
    "lift": dict(fn=lift, dur=(1.0, 2.6), centre=(150, 1600), role="lift (dükkân)",
                 impulsive=False, attack_ok=(200, 1100), tonal=False,
                 p=dict(f0=65, attack_ms=900, lowpass=3800)),
}

# ---------- measurement -----------------------------------------------------

def a_weight(f):
    f = np.maximum(f, 1.0)
    f2 = f ** 2
    ra = (12194.0 ** 2 * f2 ** 2) / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194.0 ** 2))
    return 20 * np.log10(ra + 1e-12) + 2.0


def smooth(x, ms):
    n = max(1, int(ms / 1000 * SR))
    return np.convolve(np.abs(x), np.ones(n) / n, mode="same")


def measure(x, impulsive=True):
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    w = 10 ** (a_weight(f) / 10)
    sw = spec * w
    centre = float(np.sum(f * sw) / (np.sum(sw) + 1e-12))
    hi_w = 1 / (1 + np.exp(-(f - 2000.0) / 300.0))        # smooth step: everything above ~2 kHz counts
    harsh_db = float(10 * math.log10((np.sum(sw * hi_w) + 1e-12) / (np.sum(sw) + 1e-12)))
    fb = (f >= 100) & (f <= 10000)
    flat_db = float(10 * math.log10(np.exp(np.mean(np.log(spec[fb] + 1e-18))) / (np.mean(spec[fb]) + 1e-18)))
    low = (f >= 80) & (f <= 500)
    warm = float(np.sum(spec[low]) / (np.sum(spec) + 1e-12))
    env = smooth(x, 3)
    pk = env.max()
    onset = int(np.argmax(env >= 0.05 * pk))
    win = env[onset:onset + (int(0.025 * SR) if impulsive else len(env))]
    wpk = win.max()
    peak_i = int(np.argmax(win))
    pre = win[:peak_i + 1]
    t10 = int(np.argmax(pre >= 0.1 * wpk))
    t90 = int(np.argmax(pre >= 0.9 * wpk))
    attack_ms = max((t90 - t10) / SR * 1000, 0.0)
    lead_ms = onset / SR * 1000
    above = np.where(env >= pk * 0.01)[0]                 # -40 dB
    dur = float((above[-1] - above[0]) / SR) if len(above) else 0.0
    active = env > pk * 0.05
    rms_a = float(20 * math.log10(math.sqrt(np.mean((x[active]) ** 2)) + 1e-9))
    e2 = np.convolve(np.abs(x), np.ones(int(0.002 * SR)) / int(0.002 * SR), mode="same")[active]
    em = np.abs(np.fft.rfft(e2 - e2.mean())) ** 2
    ef = np.fft.rfftfreq(len(e2), 1 / SR)
    rough = float(np.sum(em[(ef >= 30) & (ef <= 150)]) / (np.sum(em[(ef > 0) & (ef <= 500)]) + 1e-12))
    return dict(peak_db=float(20 * math.log10(np.max(np.abs(x)) + 1e-12)),
                clip=float(np.mean(np.abs(x) >= 0.999)),
                dc=float(abs(np.mean(x))),
                end=float(abs(x[-1])),
                lead=float(lead_ms),
                centre=centre, harsh_db=harsh_db, warm=warm, attack_ms=attack_ms, dur=dur,
                rms_db=rms_a, rough=rough, flat_db=flat_db)


# ---------- listeners -------------------------------------------------------

def listeners():
    rng = random.Random(SEED)
    out = []
    for i in range(100):
        out.append(dict(
            id=i + 1,
            age=rng.randint(18, 70),
            sens=min(1.5, max(0.6, rng.gauss(1.0, 0.22))),
            bass=rng.random(),
            ctx=rng.choice(["telefon hoparlörü", "kulaklık", "dükkân/araba (gürültülü)", "kulaklık", "telefon hoparlörü"]),
            vol=rng.choice(["kısık", "orta", "orta", "yüksek"]),
            taste=rng.gauss(0, 0.06),
        ))
    return out


def ramp(v, ok_lo, ok_hi, soft):
    """1 inside [ok_lo, ok_hi], falling linearly to 0 over `soft` outside."""
    if v < ok_lo:
        return max(0.0, 1 - (ok_lo - v) / soft)
    if v > ok_hi:
        return max(0.0, 1 - (v - ok_hi) / soft)
    return 1.0


def judge(m, L, spec):
    faults = []
    if m["clip"] > 0:
        faults.append("kırpılma")
    if m["end"] > 0.002:
        faults.append("sonda tık")
    if m["dc"] > 0.005:
        faults.append("DC kayması")
    if spec.get("impulsive", True) and m["lead"] > 25:
        faults.append("başta sessizlik")
    age_relief = 0.7 if L["age"] >= 55 else 1.0           # older ears: less fatigued by highs
    harsh_pen = ramp(-m["harsh_db"] / (L["sens"] * age_relief) , 4.5, 99, 5.0)   # more of 2.5-5.5k = worse
    lo, hi = spec["centre"]
    sharp = ramp(m["centre"], lo, hi * (1.15 - 0.3 * (L["sens"] - 1)), 900 * L["sens"])
    a_lo, a_hi = spec.get("attack_ok", (0.0, 6.0))
    atk = ramp(m["attack_ms"], a_lo, a_hi / L["sens"], max(8.0, a_hi))
    dlo, dhi = spec["dur"]
    dur = ramp(m["dur"], dlo, dhi, 0.6)
    rough = ramp(m["rough"], 0.0, 0.25 * (2 - L["sens"]), 0.25)
    loud_target = {"kısık": -24, "orta": -20, "yüksek": -17}[L["vol"]]
    if L["ctx"].startswith("dükkân"):
        loud_target += 4
    loud = ramp(m["rms_db"], loud_target - 5, loud_target + 6, 8.0)
    warmth = 0.5 + 0.5 * ramp(m["warm"], 0.04 * L["bass"], 0.45, 0.2)
    if L["ctx"].startswith("telefon") and m["warm"] > 0.8:
        warmth *= 0.5                                     # a phone speaker loses the bass: thin
    tone = ramp(m["flat_db"], -99.0, spec.get("flat_max", -22.0), 12.0) if spec.get("tonal", True) else 1.0
    parts = [(harsh_pen, 2.0), (sharp, 1.5), (atk, 1.0), (dur, 1.5), (rough, 1.0), (loud, 1.0), (warmth, 0.5), (tone, 1.0)]
    appeal = sum(v * w for v, w in parts) / sum(w for _, w in parts) + L["taste"]
    # A single glaring flaw annoys a listener whatever else is right (found by controls.py).
    glare = min(harsh_pen, sharp, atk, dur, rough, tone)
    if glare < 0.35:
        faults.append("göze batan kusur")
    return appeal, faults, dict(harsh=harsh_pen, sharp=sharp, atk=atk, dur=dur, rough=rough, loud=loud, warmth=warmth, tone=tone)


def panel(x, spec):
    m = measure(x, spec.get("impulsive", True))
    pleased, fails = 0, {}
    parts_mean = {}
    for L in listeners():
        a, faults, parts = judge(m, L, spec)
        ok = a >= PLEASED_AT and not faults
        pleased += ok
        for k, v in parts.items():
            parts_mean[k] = parts_mean.get(k, 0) + v / 100
        for f in faults:
            fails[f] = fails.get(f, 0) + 1
    return pleased, m, parts_mean, fails


# ---------- tuner -----------------------------------------------------------

def retune(name, p, parts):
    """Change the SOUND according to which component dragged the panel down."""
    p = dict(p)
    worst = min(parts, key=parts.get)
    note = f"zayıf halka: {worst} ({parts[worst]:.2f})"
    if worst == "harsh":
        if "f0" in p and name in ("cay_bardagi", "anahtar"):
            p["f0"] *= 0.93
        p["lowpass"] = max(2500, p["lowpass"] * 0.88)
        if "tilt" in p:
            p["tilt"] *= 0.9
    elif worst == "sharp":
        p["lowpass"] = max(2500, p["lowpass"] * 0.9)
        if "f0" in p:
            p["f0"] *= 0.95
    elif worst == "atk":
        p["rise_ms"] = min(6.0, p.get("rise_ms", 0) * 1.5 + 0.6)
        p["click"] = p.get("click", 0.3) * 0.7
    elif worst == "dur":
        if "decay" in p:
            p["decay"] *= 1.25
        if "room" in p:
            p["room"] *= 1.15
    elif worst == "rough":
        if "double" in p:
            p["double"] = 0
        if "hits" in p:
            p["hits"] = max(3, p["hits"] - 2)
        p["lowpass"] = max(2500, p["lowpass"] * 0.93)
    elif worst == "loud":
        if "click" in p:
            p["click"] *= 1.2
        p["mix"] = min(0.3, p.get("mix", 0.1) * 1.3)
    elif worst == "tone":
        if "tilt" in p:
            p["tilt"] *= 0.9
        p["click"] = p.get("click", 0.3) * 0.6
    elif worst == "warmth":
        if "f0" in p:
            p["f0"] *= 0.9
    floors = dict(cay_bardagi=1100, anahtar=1200, tabure=120, lift=40)
    if "f0" in p:
        p["f0"] = max(floors[name], p["f0"])
    p["lowpass"] = max({"cay_bardagi": 3500, "anahtar": 3500, "tabure": 2500, "lift": 1800}[name], p["lowpass"])
    if "decay" in p:
        p["decay"] = min(0.45, p["decay"])
    return p, note


def write_wav(path, x):
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run"])
    ap.add_argument("--out", default="../ses")
    ap.add_argument("--max-rounds", type=int, default=14)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    log, final = [], {}
    for name, spec in KIT.items():
        p = dict(spec["p"])
        for rnd in range(0, a.max_rounds + 1):
            x = spec["fn"](p)
            pleased, m, parts, fails = panel(x, spec)
            row = dict(sound=name, round=rnd, pleased=pleased, params={k: round(v, 4) if isinstance(v, float) else v for k, v in p.items()},
                       measures={k: round(v, 4) for k, v in m.items()}, parts={k: round(v, 3) for k, v in parts.items()}, faults=fails)
            log.append(row)
            status = "GEÇTİ" if pleased >= PASS_AT else "KALDI"
            print(f"{name:<12} tur {rnd:>2}  {pleased:>3}/100  {status}   {('faults ' + str(fails)) if fails else ''}", flush=True)
            if pleased >= PASS_AT:
                write_wav(os.path.join(a.out, f"{name}.wav"), x)
                final[name] = row
                break
            p, note = retune(name, p, parts)
            print(f"             -> {note}; ses değiştirildi")
        else:
            final[name] = None
            print(f"{name}: {a.max_rounds} turda geçmedi, DURDUM ve raporluyorum.")
    json.dump(log, open(os.path.join(a.out, "ses_panel_log.json"), "w"), ensure_ascii=False, indent=1)
    ok = all(final.values())
    print("\nÖZET")
    for k, v in final.items():
        print(f"  {k:<12} {('tur %d, %d/100 hoş' % (v['round'], v['pleased'])) if v else 'GEÇMEDİ'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
