#!/usr/bin/env python3
"""
panel.py - the 100-person synthetic panel for the 90s saga script.

THIS IS NOT 100 REAL PEOPLE. It is 100 invented personas, generated from a fixed
seed, whom a reviewing agent plays one by one and who each give four scores. It
is a rehearsal that catches boring openings, anachronisms and unconvincing
scenes before real viewers see them. It cannot replace real viewers.

  python3 panel.py gen  > personas.json     the 100 personas (deterministic)
  python3 panel.py score ratings.json       aggregate and decide pass or fail

A persona SUCCEEDS when its four scores average at least 4.0 and none is 2 or
below. The script PASSES when at least 70 of 100 personas succeed. Anything
lower goes back to the screenwriter with the failure reasons grouped by segment.
"""
import json
import random
import sys
from collections import Counter, defaultdict

SEED = 1996
PASS_AT = 70  # kullanıcı isteğiyle 80 -> 70 (v14 sonrası)
CRITERIA = ["devam", "inandirici", "duygu", "anlasilir"]   # 1-5 each

CITIES = ["İstanbul (Perpa/Kağıthane sanayi)", "Ankara (İvedik)", "İzmir (Kemalpaşa)",
          "Bursa", "Konya", "Gaziantep", "Kayseri", "Adana", "Samsun", "Eskişehir",
          "Diyarbakır", "Trabzon", "Denizli", "Malatya", "küçük bir Anadolu kasabası"]
JOBS = (
    [("oto tamirci / usta", "sanayi")] * 8 + [("kalfa", "sanayi")] * 4 + [("çırak", "sanayi")] * 3 +
    [("yedek parça satıcısı", "sanayi")] * 5 + [("oto ekspertiz / servis danışmanı", "sanayi")] * 3 +
    [("taksici / şoför", "esnaf")] * 5 + [("bakkal / esnaf", "esnaf")] * 5 +
    [("öğrenci", "genç")] * 12 + [("emekli", "emekli")] * 10 + [("öğretmen", "maaşlı")] * 5 +
    [("mühendis", "maaşlı")] * 5 + [("muhasebeci / mali müşavir", "maaşlı")] * 3 +
    [("ev hanımı / ev hanımı olmayan evde çalışan", "ev")] * 5 + [("sağlık çalışanı", "maaşlı")] * 4 +
    [("içerik üreticisi / sosyal medya", "dijital")] * 6 + [("serbest meslek", "esnaf")] * 5 +
    [("işsiz / iş arayan", "diğer")] * 4 + [("çiftçi", "diğer")] * 4 + [("banka / ofis çalışanı", "maaşlı")] * 4
)
HABITS = ["Instagram Reels'i günde 2 saat izler", "YouTube'da 10+ dakikalık videoları izler",
          "çoğunlukla TV dizisi izler", "kısa videoyu geçer, uzunu izler", "sadece WhatsApp kullanır",
          "TikTok'u sessizde izler", "podcast dinler, ekran az", "haberleri izler, hikâye sevmez"]
PATIENCE = ["3 saniyede karar verir", "10 saniye bekler", "ilgisini çekerse sonuna kadar izler"]


def era_memory(age):
    born = 2026 - age
    if born <= 1978:
        return "90'larda yetişkindi, o dönemi doğrudan yaşadı"
    if born <= 1990:
        return "90'larda çocuktu, hatıraları var"
    return "90'ları yaşamadı, sadece anlatılanlarla bilir"


def gen():
    rng = random.Random(SEED)
    ages = ([rng.randint(18, 24) for _ in range(15)] + [rng.randint(25, 34) for _ in range(25)] +
            [rng.randint(35, 44) for _ in range(20)] + [rng.randint(45, 54) for _ in range(20)] +
            [rng.randint(55, 70) for _ in range(20)])
    rng.shuffle(ages)
    jobs = JOBS[:]
    rng.shuffle(jobs)
    out = []
    for i in range(100):
        age = ages[i]
        job, seg = jobs[i]
        if job == "emekli" and age < 50:
            age = rng.randint(55, 70)
        if job == "öğrenci" and age > 28:
            age = rng.randint(18, 24)
        if job == "çırak" and age > 24:
            age = rng.randint(15 + 3, 24)
        out.append({"id": i + 1, "yas": age, "sehir": rng.choice(CITIES), "meslek": job, "segment": seg,
                    "donem": era_memory(age), "aliskanlik": rng.choice(HABITS),
                    "sabir": rng.choice(PATIENCE),
                    "araba": rng.choice(["arabası var, kendisi bakmaz", "kendi arabasına kendi bakar",
                                          "ailede usta var", "arabası yok", "iş için araba kullanır"])})
    return out


def score(ratings):
    ppl = {p["id"]: p for p in gen()}
    got = {r["id"]: r for r in ratings}
    missing = sorted(set(ppl) - set(got))
    if missing:
        print(f"EKSİK: {len(missing)} persona puan vermemiş: {missing[:10]}", file=sys.stderr)
        sys.exit(2)
    ok, by_seg, reasons, avg = 0, defaultdict(lambda: [0, 0]), defaultdict(list), {c: 0 for c in CRITERIA}
    all_scores = []
    for pid, p in ppl.items():
        r = got[pid]
        vals = [int(r[c]) for c in CRITERIA]
        all_scores += vals
        for c, v in zip(CRITERIA, vals):
            avg[c] += v / 100
        success = sum(vals) / 4 >= 4.0 and min(vals) > 2
        ok += success
        by_seg[p["segment"]][1] += 1
        by_seg[p["segment"]][0] += success
        if not success:
            reasons[p["segment"]].append(f"#{pid} {p['meslek']}, {p['yas']}: {r.get('neden', '')}")
    spread = len(set(all_scores))
    print(f"PANEL  ·  {ok}/100 başarılı  ·  eşik {PASS_AT}  ·  "
          f"{'GEÇTİ' if ok >= PASS_AT else 'KALDI'}")
    print("  ortalama: " + "  ".join(f"{c} {avg[c]:.2f}" for c in CRITERIA))
    for seg, (a, b) in sorted(by_seg.items()):
        print(f"  {seg:<8} {a}/{b}")
    anach = [r.get("anakronizm") for r in ratings if r.get("anakronizm")]
    if anach:
        print("  anakronizm uyarıları:")
        for a, n in Counter(anach).most_common(8):
            print(f"    {n}x {a}")
    if spread <= 2:
        print("  UYARI: puanlar neredeyse hep aynı. Panel kayırıyor olabilir, turu tekrarla.")
    if ok < PASS_AT:
        print("  BAŞARISIZ PERSONALARIN GEREKÇELERİ")
        for seg, lst in reasons.items():
            for line in lst[:6]:
                print(f"    [{seg}] {line}")
    sys.exit(0 if ok >= PASS_AT else 1)


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "gen":
        print(json.dumps(gen(), ensure_ascii=False, indent=1))
    elif len(sys.argv) >= 3 and sys.argv[1] == "score":
        score(json.load(open(sys.argv[2], encoding="utf-8")))
    else:
        print(__doc__)
