"""Zaman çizelgesi: alıntılı videolarda 3 satır + 9 sn alıntı + kapanış; eski videolarda 6 x 4.5 sn."""
DUR = 28.0
INTRO = 1.5  # ilk 1.5 sn kapak görseli
TL_QUOTE = [(a + INTRO, b + INTRO) for a, b in [(0, 4.5), (4.5, 9), (9, 13.5), (13.5, 22.5), (22.5, 28)]]
TL_OLD = [(i * 4.5, (i + 1) * 4.5 if i < 5 else 28) for i in range(6)]


def intro(v):
    return INTRO if "quote" in v else 0.0


def duration(v):
    return DUR + intro(v)


def timeline(v):
    return TL_QUOTE if "quote" in v else TL_OLD


def cues(v, lang):
    out = []
    for (s, e), line in zip(timeline(v), v["lines"][lang]):
        e = min(e, duration(v) - 1.0)
        if isinstance(line, list):
            m = (s + e) / 2
            out += [(s + 0.1, m, line[0]), (m, e - 0.1, line[1])]
        else:
            out.append((s + 0.1, e - 0.1, line))
    return out


def tts_lines(v, lang="en"):
    res = []
    for line in v["lines"][lang]:
        if isinstance(line, list):
            res.append(v["quote"]["tts" if lang == "en" else "tts_" + lang])
        else:
            res.append(line.replace("'", "").replace("“", "").replace("”", ""))
    return res
