#!/usr/bin/env python3
"""insan / tara.py

Bir metni Wikipedia'nın "Signs of AI writing" listesinden ve Türkçe
karşılıklarından türetilmiş kalıplara göre tarar. Hiçbir şeyi değiştirmez;
yakaladığı satırları ve nedenini yazar. Bağımlılık yok, ağa çıkmaz.

Kullanım:
    python3 tara.py taslak.txt
    python3 tara.py taslak.txt --json
    cat taslak.txt | python3 tara.py -
"""
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def tr_lower(s):
    # Türkçe büyük harfleri doğru küçült: İ -> i, I -> ı (İngilizce kelimeler
    # için I'yı ayrıca i olarak da deneriz, aşağıya bak).
    return s.replace("İ", "i").replace("I", "ı").lower()


def load_patterns():
    with open(os.path.join(HERE, "kaliplar.json"), encoding="utf-8") as f:
        data = json.load(f)
    out = []
    for p in data["kaliplar"]:
        out.append((p, re.compile(p["desen"], re.IGNORECASE | re.MULTILINE)))
    return out


def scan(text, patterns):
    hits = []
    for no, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        variants = {line, tr_lower(line), line.lower()}
        seen = set()
        for meta, rx in patterns:
            for v in variants:
                m = rx.search(v)
                if m:
                    key = (meta["kategori"], m.group(0).lower())
                    if key not in seen:
                        seen.add(key)
                        hits.append({
                            "satir": no,
                            "kategori": meta["kategori"],
                            "seviye": meta["seviye"],
                            "eslesme": m.group(0),
                            "not": meta["not"],
                            "metin": line.strip(),
                        })
                    break
    return hits


def rhythm(text):
    """Cümle boyu ve noktalama çeşitliliği: 2026 sonrası modellerin izi
    8-20 kelimelik tekdüze cümleler ve sadece nokta/virgül kullanımı."""
    sents = [s for s in re.split(r"(?<=[.!?])\s+|\n+", text) if len(s.split()) >= 2]
    notes = []
    if len(sents) >= 5:
        lens = [len(s.split()) for s in sents]
        sd = statistics.pstdev(lens)
        mean = statistics.mean(lens)
        in_band = sum(1 for n in lens if 8 <= n <= 20) / len(lens)
        notes.append(f"{len(sents)} cümle, ortalama {mean:.1f} kelime, sapma {sd:.1f}")
        if sd < 4:
            notes.append("Cümle boyları çok benzer. Birkaç kısa cümle ve bir uzun cümle ekle.")
        if in_band > 0.85:
            notes.append("Cümlelerin neredeyse hepsi 8-20 kelime arasında. Bu da bir iz.")
    marks = {c for c in ":;()?!" if c in text}
    if len(text.split()) > 120 and not marks:
        notes.append("Sadece nokta ve virgül var. Yerinde bir iki nokta, parantez ya da soru ekle.")
    return notes


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    if not args:
        print(__doc__)
        sys.exit(2)
    src = args[0]
    text = sys.stdin.read() if src == "-" else open(src, encoding="utf-8").read()

    hits = scan(text, load_patterns())
    notes = rhythm(text)

    if as_json:
        print(json.dumps({"bulgular": hits, "ritim": notes}, ensure_ascii=False, indent=1))
        return

    strong = [h for h in hits if h["seviye"] == "guclu"]
    weak = [h for h in hits if h["seviye"] != "guclu"]
    words = max(len(text.split()), 1)

    print(f"INSAN TARAMASI  ·  {words} kelime  ·  {len(strong)} güçlü, {len(weak)} zayıf bulgu")
    print("=" * 72)
    last = None
    for h in sorted(hits, key=lambda h: (h["satir"], h["seviye"] != "guclu")):
        if h["satir"] != last:
            print(f"\n  satır {h['satir']}: {h['metin'][:90]}{'...' if len(h['metin']) > 90 else ''}")
            last = h["satir"]
        mark = "!!" if h["seviye"] == "guclu" else " ?"
        print(f"    {mark} [{h['kategori']}] \"{h['eslesme']}\"  {h['not']}")
    if notes:
        print("\n  RİTİM")
        for n in notes:
            print(f"    - {n}")
    print("-" * 72)
    if not strong:
        print("  Güçlü bulgu yok. '?' işaretlileri gözden geçir, gerekiyorsa bırak.")
    else:
        print("  '!!' satırlarını anlamı koruyarak elle yeniden yaz, sonra tekrar çalıştır.")
    sys.exit(1 if strong else 0)


if __name__ == "__main__":
    main()
