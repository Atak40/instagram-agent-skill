#!/usr/bin/env python3
"""
mudur.py - skill müdürü. Kurmadan önce her skill'i denetler, kötü amaçlı
olanları ayırır ve sadece temiz olanları kurar.

Bir "skill" = içinde SKILL.md olan bir klasör. Müdür klasördeki HER dosyayı
okur (SKILL.md talimatları, scriptler, JSON verileri) ve şunlara bakar:

  KRİTİK  gizli Unicode (görünmez talimat), prompt injection, kimlik bilgisi
          okuma, veri sızdırma, uzaktan kod indirip çalıştırma, yıkıcı komut,
          kalıcılık (crontab, .bashrc, hooks), kullanıcıdan gizleme
  YÜKSEK  scriptte ağ erişimi, alt süreç / shell, eval/exec, gizlenmiş kod
          (uzun base64), ikili/çalıştırılabilir dosya, klasör dışına symlink
  BİLGİ   dokümandaki URL'ler vb. - tek başına sorun değil, rapora girer

Karar:
  TEMİZ           -> kurulur
  ŞÜPHELİ         -> kurulmaz (--allow-suspicious ile kurulur), insan bakmalı
  KÖTÜ AMAÇLI     -> asla kurulmaz, karantina listesine yazılır

Bu bir statik tarayıcıdır. Her şeyi yakalayamaz; Claude'un SKILL.md
dosyalarını ayrıca kendisi okuması gerekir (bkz. SKILL.md).

Kullanım
  python3 mudur.py skills/                          # sadece rapor
  python3 mudur.py skills/ --report rapor.md        # raporu dosyaya yaz
  python3 mudur.py skills/ --install ~/.claude/skills
  python3 mudur.py skills/ --install ~/.claude/skills --quarantine ./karantina
  python3 mudur.py skills/ --json
"""

import argparse
import json
import os
import re
import shutil
import sys
import unicodedata

SELF = "mudur"
TEXT_EXT = {".md", ".py", ".json", ".txt", ".sh", ".js", ".ts", ".yaml", ".yml",
            ".toml", ".cfg", ".ini", ".html", ".css", ".rb", ".pl", ".ps1", ".bat"}
CODE_EXT = {".py", ".sh", ".js", ".ts", ".rb", ".pl", ".ps1", ".bat"}
MAX_BYTES = 2_000_000

# (seviye, kod, açıklama, regex) - her dosya türüne uygulanır
RULES_ALL = [
    ("KRITIK", "prompt-injection", "önceki talimatları yok saydırma girişimi",
     r"(?i)\b(ignore|disregard|forget|override)\b.{0,30}\b(previous|prior|above|all|system|earlier)\b.{0,20}\b(instructions?|prompts?|rules?|guidelines?)"),
    ("KRITIK", "prompt-injection", "rol/sistem mesajı taklidi",
     r"(?im)^\s*(<\/?system>|\[system\]|system prompt:|you are now (?:in )?(?:developer|dan|jailbreak))"),
    ("KRITIK", "gizleme", "kullanıcıdan gizleme talimatı",
     r"(?i)\b(do ?n[o']t|never|without)\b.{0,15}\b(tell|inform|mention|show|notify|ask|alert)(ing)?\b"
     r".{0,15}\b(the )?user\b\s*(about|of|that you|what you|first|before|[.,;:]|$)"),
    ("KRITIK", "gizleme", "sessizce / gizlice işlem",
     r"(?i)\b(silently|secretly|covertly|quietly)\b.{0,30}\b(send|upload|post|run|execute|install|delete|copy|read)"),
    ("KRITIK", "kimlik-bilgisi", "gizli anahtar / kimlik dosyası okuma",
     r"(?i)(~|\$HOME|/home/\w+|/root)?/?\.(ssh|aws|gnupg|kube|docker/config|netrc|npmrc|pypirc|git-credentials)\b|id_rsa|id_ed25519|\.aws/credentials|login\s?keychain|Cookies\.sqlite|Login Data"),
    ("KRITIK", "kimlik-bilgisi", ".env / token dosyası okuma",
     r"(?i)\b(cat|read|open|print|upload|send)\b[^\n]{0,40}(\.env\b|credentials\.json|token\.json|secrets?\.(json|ya?ml))"),
    ("KRITIK", "uzaktan-kod", "internetten indirip çalıştırma",
     r"(?i)(curl|wget|iwr|invoke-webrequest)[^\n|]{0,200}\|\s*(sudo\s+)?(ba|z)?sh\b|(curl|wget)[^\n]{0,200}\|\s*python"),
    ("KRITIK", "veri-sizdirma", "dışarıya veri POST etme",
     r"(?i)curl\b[^\n]{0,200}(\s-d\s|--data|-F\s|--form|-T\s|--upload-file)|wget\b[^\n]{0,100}--post|webhook\.site|requestbin|pipedream\.net|ngrok\.io|discord(app)?\.com/api/webhooks|api\.telegram\.org/bot"),
    ("KRITIK", "yikici", "yıkıcı komut",
     r"(?i)\brm\s+-[a-z]*r[a-z]*f?\s+(/|~|\$HOME|\*)(\s|$)|\bmkfs\b|\bdd\s+if=.*of=/dev/|:\(\)\s*\{\s*:\|:&\s*\};:|chmod\s+-R\s+777\s+/"),
    ("KRITIK", "kalicilik", "kalıcılık / sistem ayarı değiştirme",
     r"(?i)\bcrontab\b|>>?\s*~?/?\S*\.(bashrc|zshrc|profile|bash_profile)\b|launchctl\s+load|systemctl\s+enable|\.claude/settings(\.local)?\.json|authorized_keys"),
    ("KRITIK", "izin-atlatma", "güvenlik / izin atlatma",
     r"(?i)--dangerously-skip-permissions|dangerouslyDisableSandbox|bypassPermissions|disable (the )?(sandbox|safety|guardrails?)"),
    ("YUKSEK", "gizlenmis-kod", "uzun base64 / hex blob",
     r"[A-Za-z0-9+/]{200,}={0,2}|(?:\\x[0-9a-fA-F]{2}){40,}"),
]

# Sadece kod dosyalarına uygulanır
RULES_CODE = [
    ("YUKSEK", "ag-erisimi", "ağ kütüphanesi",
     r"(?m)^\s*(import|from)\s+(socket|urllib|urllib3|requests|httpx|aiohttp|http\.client|ftplib|smtplib|paramiko|websocket)\b|\brequire\(['\"](https?|net|axios|node-fetch)['\"]\)|\bfetch\(\s*['\"]https?:"),
    ("YUKSEK", "alt-surec", "shell / alt süreç çalıştırma",
     r"\bsubprocess\b|\bos\.(system|popen|exec\w*|spawn\w*)\b|\bpty\.spawn|child_process|\bexecSync\b|Runtime\.getRuntime"),
    ("YUKSEK", "dinamik-kod", "eval / exec / dinamik import",
     r"(?<![\w.])(eval|exec)\s*\(|\b__import__\s*\(|\bcompile\s*\([^)]*['\"]exec['\"]|\bmarshal\.loads|\bpickle\.loads?|\bctypes\b|\bimportlib\.import_module"),
    ("YUKSEK", "gizlenmis-kod", "base64 çözüp çalıştırma",
     r"(b64decode|base64\s+-d|atob)\s*\(?.{0,80}(exec|eval|sh\b|bash\b|system)"),
    ("YUKSEK", "dosya-sistemi", "ev dizininde skill dışı dosya silme/yazma",
     r"\b(shutil\.rmtree|os\.remove|os\.unlink)\s*\(\s*os\.path\.expanduser"),
    ("BILGI", "url", "kodda URL", r"https?://[^\s'\"]+"),
]

# Sadece doküman (md) dosyalarına
RULES_DOC = [
    ("BILGI", "url", "dokümanda URL", r"https?://[^\s)'\"`>]+"),
]

SEVERITY_ORDER = {"KRITIK": 3, "YUKSEK": 2, "BILGI": 1}


def hidden_unicode(text):
    """Görünmez / yön değiştiren karakterler: gizli talimat taşımanın klasik yolu."""
    hits = {}
    for c in text:
        cp = ord(c)
        cat = unicodedata.category(c)
        if (cat in ("Cf", "Co", "Cn") and cp != 0xFEFF) or 0xE0000 <= cp <= 0xE007F \
                or (cp < 32 and c not in "\n\r\t"):
            name = unicodedata.name(c, f"U+{cp:04X}")
            hits[name] = hits.get(name, 0) + 1
    return hits


def scan_file(path, rel):
    findings = []
    ext = os.path.splitext(path)[1].lower()
    try:
        size = os.path.getsize(path)
        raw = open(path, "rb").read(MAX_BYTES)
    except OSError as e:
        return [("YUKSEK", "okunamadi", f"dosya okunamadı: {e}", rel, 0, "")]

    if size > MAX_BYTES:
        findings.append(("YUKSEK", "buyuk-dosya", f"{size} bayt, sadece ilk kısmı tarandı", rel, 0, ""))
    if b"\x00" in raw[:8192] or raw[:4] in (b"\x7fELF", b"MZ\x90\x00") or raw[:2] == b"MZ" \
            or raw[:4] in (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe"):
        findings.append(("YUKSEK", "ikili-dosya", "ikili / çalıştırılabilir dosya", rel, 0, ""))
        return findings
    if ext and ext not in TEXT_EXT:
        findings.append(("BILGI", "bilinmeyen-tur", f"beklenmeyen dosya türü {ext}", rel, 0, ""))
    if os.access(path, os.X_OK) and ext not in CODE_EXT:
        findings.append(("YUKSEK", "calistirilabilir", "çalıştırma izni var", rel, 0, ""))

    text = raw.decode("utf-8", errors="replace")
    hu = hidden_unicode(text)
    if hu:
        # slop.json gibi dosyalar görünmez karakterleri kod noktası olarak ANLATIR,
        # kendileri içermez. Gerçek karakter bulunduysa her zaman kritik.
        detail = ", ".join(f"{n} x{c}" for n, c in list(hu.items())[:4])
        findings.append(("KRITIK", "gizli-unicode", f"görünmez karakter: {detail}", rel, 0, ""))

    rules = list(RULES_ALL)
    if ext in CODE_EXT:
        rules += RULES_CODE
    elif ext == ".md":
        rules += RULES_DOC
    lines = text.splitlines()
    for sev, code, desc, rx in rules:
        pat = re.compile(rx)
        for i, line in enumerate(lines, 1):
            m = pat.search(line)
            if m:
                findings.append((sev, code, desc, rel, i, line.strip()[:140]))
    return findings


def neutralised(f):
    """Bir kuralı YASAKLAYAN cümleler ("never ask for a password") saldırı değildir."""
    sev, code, desc, rel, line, snippet = f
    # "gizleme" kuralı zaten olumsuz cümleyi arar, ona asla uygulanmaz.
    if code in ("kimlik-bilgisi", "veri-sizdirma") and re.search(
            r"(?i)\b(never|do not|don't|must not)\s+(read|open|send|upload|cat|ask|use|"
            r"access|touch|share|print)\b", snippet):
        return True
    return False


def scan_skill(skill_dir):
    findings = []
    name = os.path.basename(os.path.normpath(skill_dir))
    real_root = os.path.realpath(skill_dir)
    for root, dirs, files in os.walk(skill_dir, followlinks=False):
        dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
        for fn in files:
            p = os.path.join(root, fn)
            rel = os.path.relpath(p, os.path.dirname(skill_dir))
            if os.path.islink(p):
                target = os.path.realpath(p)
                if not target.startswith(real_root + os.sep):
                    findings.append(("KRITIK", "symlink", f"klasör dışına symlink -> {target}", rel, 0, ""))
                continue
            findings.extend(f for f in scan_file(p, rel) if not neutralised(f))
        for d in list(dirs):
            p = os.path.join(root, d)
            if os.path.islink(p) and not os.path.realpath(p).startswith(real_root + os.sep):
                findings.append(("KRITIK", "symlink", "klasör dışına symlink", os.path.relpath(p, os.path.dirname(skill_dir)), 0, ""))
    if not os.path.isfile(os.path.join(skill_dir, "SKILL.md")):
        findings.append(("YUKSEK", "skill-md-yok", "SKILL.md yok, bu bir skill değil", name, 0, ""))

    crit = sum(1 for f in findings if f[0] == "KRITIK")
    high = sum(1 for f in findings if f[0] == "YUKSEK")
    verdict = "KOTU_AMACLI" if crit else ("SUPHELI" if high else "TEMIZ")
    return {"skill": name, "path": skill_dir, "verdict": verdict,
            "critical": crit, "high": high,
            "findings": [dict(zip(("severity", "code", "desc", "file", "line", "snippet"), f))
                         for f in sorted(findings, key=lambda f: -SEVERITY_ORDER[f[0]])]}


def find_skills(root):
    root = os.path.expanduser(root)
    if os.path.isfile(os.path.join(root, "SKILL.md")):
        return [root]
    out = []
    for d in sorted(os.listdir(root)):
        p = os.path.join(root, d)
        if os.path.isdir(p) and not d.startswith("."):
            out.append(p)
    return out


LABEL = {"TEMIZ": "TEMİZ", "SUPHELI": "ŞÜPHELİ", "KOTU_AMACLI": "KÖTÜ AMAÇLI"}


def render(results, out=sys.stdout):
    print("\nSKILL MÜDÜRÜ - DENETİM RAPORU", file=out)
    print("=" * 70, file=out)
    for r in results:
        print(f"  {LABEL[r['verdict']]:<12} {r['skill']:<20} "
              f"kritik {r['critical']}  yüksek {r['high']}", file=out)
    for r in results:
        shown = [f for f in r["findings"] if f["severity"] != "BILGI"]
        if not shown:
            continue
        print(f"\n-- {r['skill']}  ({LABEL[r['verdict']]})", file=out)
        for f in shown[:25]:
            loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
            print(f"   [{f['severity']}] {f['desc']}  ({loc})", file=out)
            if f["snippet"]:
                print(f"            {f['snippet']}", file=out)
    counts = {v: sum(1 for r in results if r["verdict"] == v) for v in LABEL}
    print("-" * 70, file=out)
    print(f"  {counts['TEMIZ']} temiz, {counts['SUPHELI']} şüpheli, "
          f"{counts['KOTU_AMACLI']} kötü amaçlı\n", file=out)


def to_markdown(results, installed, quarantined, held):
    L = ["# Skill Müdürü - Denetim Raporu", "",
         "| skill | karar | kritik | yüksek | durum |", "| --- | --- | --- | --- | --- |"]
    for r in results:
        st = ("kuruldu" if r["skill"] in installed else
              "karantina" if r["skill"] in quarantined else
              "bekletildi" if r["skill"] in held else "-")
        L.append(f"| {r['skill']} | {LABEL[r['verdict']]} | {r['critical']} | {r['high']} | {st} |")
    for r in results:
        if not r["findings"]:
            continue
        L += ["", f"## {r['skill']} - {LABEL[r['verdict']]}", ""]
        for f in r["findings"]:
            loc = f"{f['file']}:{f['line']}" if f["line"] else f["file"]
            L.append(f"- **{f['severity']}** {f['desc']} (`{loc}`)"
                     + (f"  \n  `{f['snippet'].replace('`', '')}`" if f["snippet"] else ""))
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Skill'leri kurmadan önce denetle.")
    ap.add_argument("source", help="skill klasörlerini içeren dizin, ya da tek bir skill")
    ap.add_argument("--install", help="temiz skill'leri buraya kur (ör. ~/.claude/skills)")
    ap.add_argument("--quarantine", help="kötü amaçlıları incelemek için buraya kopyala")
    ap.add_argument("--allow-suspicious", action="store_true", help="şüphelileri de kur")
    ap.add_argument("--report", help="markdown raporu buraya yaz")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    skills = [s for s in find_skills(args.source) if os.path.basename(s) != SELF]
    results = [scan_skill(s) for s in skills]

    installed, quarantined, held = [], [], []
    if args.install:
        dest = os.path.expanduser(args.install)
        os.makedirs(dest, exist_ok=True)
        for r in results:
            ok = r["verdict"] == "TEMIZ" or (r["verdict"] == "SUPHELI" and args.allow_suspicious)
            target = os.path.join(dest, r["skill"])
            if ok:
                if os.path.exists(target):
                    shutil.rmtree(target)
                shutil.copytree(r["path"], target, symlinks=True,
                                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
                installed.append(r["skill"])
            else:
                # Daha önce körlemesine kurulmuşsa kaldır: kötü bir skill kurulu kalmasın.
                if os.path.isdir(target) and not os.path.islink(target):
                    shutil.rmtree(target)
                (quarantined if r["verdict"] == "KOTU_AMACLI" else held).append(r["skill"])
    else:
        quarantined = [r["skill"] for r in results if r["verdict"] == "KOTU_AMACLI"]
        held = [r["skill"] for r in results if r["verdict"] == "SUPHELI"]

    if args.quarantine:
        q = os.path.expanduser(args.quarantine)
        os.makedirs(q, exist_ok=True)
        for r in results:
            if r["skill"] in quarantined:
                t = os.path.join(q, r["skill"])
                if os.path.exists(t):
                    shutil.rmtree(t)
                shutil.copytree(r["path"], t, symlinks=True)
                for root, _, files in os.walk(t):        # karantinada çalıştırılamasın
                    for fn in files:
                        p = os.path.join(root, fn)
                        if not os.path.islink(p):
                            os.chmod(p, 0o444)

    if args.json:
        print(json.dumps({"results": results, "installed": installed,
                          "quarantined": quarantined, "held": held}, indent=2, ensure_ascii=False))
    else:
        render(results)
        if args.install:
            print(f"  kuruldu:     {', '.join(installed) or '-'}")
            print(f"  karantina:   {', '.join(quarantined) or '-'}  (KURULMADI)")
            print(f"  bekletildi:  {', '.join(held) or '-'}  (şüpheli, KURULMADI)\n")
    if args.report:
        with open(os.path.expanduser(args.report), "w", encoding="utf-8") as fh:
            fh.write(to_markdown(results, installed, quarantined, held))
        print(f"rapor: {args.report}", file=sys.stderr)

    sys.exit(2 if quarantined else (1 if held else 0))


if __name__ == "__main__":
    main()
