#!/usr/bin/env python3
"""
lint.py - hard anachronism gate for the 1996 version of the garage saga.
Runs before the panel. A script with a hit here never reaches the panel.

  python3 lint.py senaryo.md
"""
import re
import sys

# term -> why it does not belong in 1996 (setting: Turkey, mid-1990s)
BANNED = {
    r"\bSGK\b": "SGK 2006'da kuruldu. 1996'da SSK (işçi) ve Bağ-Kur (esnaf).",
    r"cep telefonu|telefon(?:u)? cebinde|titre": "1996'da cep telefonu nadir. Sabit telefon, çağrı cihazı (bip) ya da hiç.",
    r"\btablet\b|\bwhatsapp\b|\binstagram\b|\byoutube\b|\binternet(?:te)?\b|\be-?posta\b|\bsosyal medya\b": "dijital araç yok.",
    r"yıldızlı|\byorum\b.*\bsiteler?|google|haritalar": "çevrimiçi yorum/harita yok.",
    r"\bOBD\b|arıza tespit cihazı": "'arıza tespit cihazı' 90'larda 'motor test cihazı' / 'avometre'. OBD-II tanı bağlantısı Türkiye'de yaygın değil.",
    r"\bQR\b|\bkart(?:la)? ?öde|\bPOS\b|havale|\bIBAN\b|\bEFT\b": "kasada nakit ya da çek/senet.",
    r"\bA\.?TR\b.*\b199[0-5]\b|\b199[0-4]\b.*\bA\.?TR\b": "A.TR 1996 Gümrük Birliği ile başladı. 1995 ve önce yok.",
    r"\b20[0-2]\d\b": "2000 sonrası bir yıl geçiyor.",
    r"\bKDV iade|e-?fatura|e-?arşiv|\bvergi levhası\b.*\be-": "e-belge yok.",
    r"\babone ol|\bbeğen(?:meyi)?\b|\bkanal\b|\byorumlara\b": "video platformu dili 1996'ya ait değil.",
    r"\blift\b(?!i|ler|in|e)\b.*\bkumanda": "",
}
REQUIRED = [
    (r"1996|doksan altı|96", "yıl net söylenmeli (ya da dönemi açık gösteren bir işaret)"),
    (r"hikâye kurgu|hikaye kurgu|HİKÂYE KURGU|kurgu", "kurgu uyarısı yok"),
    (r"hayali|kurgu rakam|rakamlar (?:hayali|kurgu)|dönem verisi değildir", "rakamların kurgu olduğu yazılmamış"),
]


def main(path):
    text = open(path, encoding="utf-8").read()
    bad = []
    for pat, why in BANNED.items():
        if not why:
            continue
        for m in re.finditer(pat, text, re.IGNORECASE):
            line = text.count("\n", 0, m.start()) + 1
            bad.append(f"  satır {line}: '{m.group(0)}': {why}")
    for pat, msg in REQUIRED:
        if not re.search(pat, text, re.IGNORECASE):
            bad.append(f"  eksik: {msg}")
    print("LINT:", "TEMİZ" if not bad else f"{len(bad)} sorun")
    for b in bad:
        print(b)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1])
