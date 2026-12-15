#!/usr/bin/env python3
"""
controls.py - validity check of the sound panel BEFORE trusting it.

A panel that passes everything is worthless. This feeds it sounds that are
deliberately bad (and one deliberately good) and requires it to fail the bad
ones. If any bad control reaches 80/100, the panel is broken and no pass it
gives means anything.
"""
import numpy as np
import sound as S

SPEC = S.KIT["cay_bardagi"]


def bad_shrill():
    t = S.t_axis(0.6)
    x = np.sin(2 * np.pi * 4300 * t) * np.exp(-t / 0.2) + 0.5 * np.sin(2 * np.pi * 3700 * t) * np.exp(-t / 0.25)
    return S.finish(x, fade_ms=20)


def bad_clipped():
    x = S.tea_glass(S.KIT["cay_bardagi"]["p"]) * 9.0
    return np.clip(x, -1, 1)


def bad_buzz():
    t = S.t_axis(1.0)
    x = np.sin(2 * np.pi * 900 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 70 * t)) * np.exp(-t / 0.6)
    return S.finish(x, fade_ms=40)


def bad_click_end():
    x = S.tea_glass(S.KIT["cay_bardagi"]["p"])
    x = x[: int(len(x) * 0.4)].copy()          # cut off while still ringing
    return x


def bad_too_short():
    return S.finish(S.tea_glass(dict(S.KIT["cay_bardagi"]["p"], decay=0.004, room=0.01, mix=0.0))[: int(0.05 * S.SR)])


def bad_noise():
    rng = np.random.default_rng(3)
    t = S.t_axis(1.0)
    return S.finish(rng.standard_normal(len(t)) * np.exp(-t / 0.4), fade_ms=40)


CONTROLS = {"tiz (4,3 kHz sinüs)": bad_shrill, "kırpılmış": bad_clipped, "vızıltı (70 Hz titreşim)": bad_buzz,
            "ortadan kesilmiş": bad_click_end, "50 ms tık": bad_too_short, "beyaz gürültü": bad_noise}

if __name__ == "__main__":
    broken = False
    for name, fn in CONTROLS.items():
        n, m, parts, fails = S.panel(fn(), SPEC)
        flag = "BEKLENEN: KALIR" if n < S.PASS_AT else "PANEL BOZUK: geçti"
        broken |= n >= S.PASS_AT
        print(f"  kötü kontrol  {name:<26} {n:>3}/100  {flag}")
    n, *_ = S.panel(S.tea_glass(SPEC["p"]), SPEC)
    print(f"  aday (çay bardağı, ilk tasarım) {n:>3}/100")
    raise SystemExit(1 if broken else 0)
