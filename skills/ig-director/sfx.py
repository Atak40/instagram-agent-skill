#!/usr/bin/env python3
"""
sfx.py - synthesise a small, royalty-free sound kit for one shot.

Writes four mono 48 kHz WAV files: bed.wav (a quiet low drone for the whole
shot), whoosh.wav (0.6s), thud.wav (0.5s) and chime.wav (1.8s). Standard
library only, no samples, and the same arguments always give the same files.

Usage
  python3 sfx.py sounds/ --length 8
"""

import argparse
import array
import math
import os
import random
import sys
import wave

RATE = 48000
TAU = 2 * math.pi


def write(path, samples, peak):
    top = max(abs(s) for s in samples) or 1.0
    data = array.array("h", (int(s / top * peak * 32767) for s in samples))
    if sys.byteorder == "big":
        data.byteswap()
    with wave.open(path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data.tobytes())


def bed(length):
    n = int(length * RATE)
    fade = min(0.6, length / 4)
    out = []
    for i in range(n):
        t = i / RATE
        env = min(1.0, t / fade, (length - t) / fade)
        swell = 0.8 + 0.2 * math.sin(TAU * t / 5)
        out.append(env * swell * (
            math.sin(TAU * 110 * t) + 0.6 * math.sin(TAU * 165.3 * t)
            + 0.3 * math.sin(TAU * 220.7 * t)))
    return out


def whoosh():
    rng, n = random.Random(1), int(0.6 * RATE)
    low, out = 0.0, []
    for i in range(n):
        shape = math.sin(math.pi * i / n) ** 2
        low += (0.02 + 0.2 * shape) * (rng.uniform(-1, 1) - low)
        out.append(low * shape)
    return out


def thud():
    out, phase = [], 0.0
    for i in range(int(0.5 * RATE)):
        t = i / RATE
        phase += TAU * (55 + 90 * math.exp(-t * 30)) / RATE
        out.append(math.sin(phase) * math.exp(-t * 11) * min(1.0, t / 0.002))
    return out


def chime():
    partials = ((880, 1.0, 2.5), (1320, 0.5, 3.5), (2217, 0.25, 6))
    return [min(1.0, i / RATE / 0.004) * sum(
        a * math.sin(TAU * f * i / RATE) * math.exp(-d * i / RATE)
        for f, a, d in partials) for i in range(int(1.8 * RATE))]


def main():
    ap = argparse.ArgumentParser(description="Synthesise a sound kit for one shot.")
    ap.add_argument("folder")
    ap.add_argument("--length", type=float, default=8.0, help="bed length in seconds")
    args = ap.parse_args()
    if not 1 <= args.length <= 180:
        ap.error("--length must be between 1 and 180 seconds")
    os.makedirs(args.folder, exist_ok=True)
    kit = (("bed", bed(args.length), 0.16), ("whoosh", whoosh(), 0.5),
           ("thud", thud(), 0.8), ("chime", chime(), 0.4))
    for name, samples, peak in kit:
        path = os.path.join(args.folder, name + ".wav")
        write(path, samples, peak)
        print(f"  {path}  {len(samples) / RATE:.1f}s")


if __name__ == "__main__":
    main()
