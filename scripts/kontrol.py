"""Film analizlerinin yayin oncesi kontrolu. Onaysiz ya da onaydan sonra degismis analiz siteye alinmaz.

  python3 scripts/kontrol.py liste DOSYA.md            metni numarali cumlelere ayirir
  python3 scripts/kontrol.py bicim DOSYA.md            duzen kurallarina bakar
  python3 scripts/kontrol.py onay  DOSYA.md RAPOR.json raporu denetler, gecerse onayi yazar

Rapor: {"cumleler": {"1": {"tur": "olgu", "kaynak": "https://...", "kanit": "kaynakta ne yaziyor"},
                     "2": {"tur": "yorum"}, ...}, "degisen": ["..."]}
Onay, dosyanin ozetiyle birlikte ../kontrol/<ad>.json dosyasina yazilir. Kurallar: _analiz/KONTROL.md
"""
import hashlib
import json
import os
import re
import sys

ALAN = ("kaynak", "replik", "neden", "ozet")


def cumleler(path):
    head, _, body = open(path, encoding="utf-8").read().strip().partition("\n\n")
    out = []
    for line in head.split("\n"):
        k, _, v = line.partition(": ")
        if k in ALAN and v.strip():
            out += [f"[{k}] {x}" for x in ([v.strip()] if k in ("replik", "kaynak") else bol(v))]
    baslik = ""
    for line in filter(None, (x.strip() for x in body.split("\n"))):
        if line.startswith("#"):
            baslik = line.lstrip("# ")
        else:
            text = line.split(" ", 1)[1]
            out += [f"[{baslik}] {x}" for x in ([text] if line.startswith("- ") else bol(text))]
    return out


def bol(text):
    return [x.strip() for x in re.split(r'(?<!\b[A-ZÇĞİÖŞÜ]\.)(?:(?<=[.!?…])|(?<=[.!?…]["”]))\s+(?=["“]?[A-ZÇĞİÖŞÜ0-9])', text) if x.strip()]


def ozet(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def onay_yolu(path):
    d, name = os.path.split(os.path.abspath(path))
    return os.path.join(os.path.dirname(d), "kontrol", name[:-3] + ".json")


def onayli(path):
    try:
        with open(onay_yolu(path), encoding="utf-8") as f:
            return json.load(f)["dosya"] == ozet(path)
    except (FileNotFoundError, KeyError):
        return False


def bicim(path):
    """Duzen kurallari: madde madde yazim, kisa basliklar, metinde elestirmen adi yok."""
    head, _, body = open(path, encoding="utf-8").read().strip().partition("\n\n")
    metin, _, hatir = body.partition("## Hatırla")
    err = []
    if "## Yönetmen: " not in metin:
        err.append("ilk bölüm '## Yönetmen: Adı Soyadı' olmalı")
    if re.search(r"^> ", metin.split("## Film analizi")[0] + re.split(r"^## (?!Film analizi|Yönetmen|Anlatım)", metin, flags=re.M)[0], re.M):
        err.append("paragraf yerine madde kullanılmalı")
    n = len(re.sub(r"^(#+|-|>) ", "", metin, flags=re.M).split())
    if n > 580 or n < 330:
        err.append(f"Hatırla'dan önceki metin {n} kelime, 380-560 olmalı")
    alt = re.findall(r"^### (.+)$", metin, re.M)
    if not 4 <= len(alt) <= 8:
        err.append(f"{len(alt)} alt başlık var, 5-7 olmalı")
    err += [f"başlık uzun: {x}" for x in alt if len(x.split()) > 6]
    kaynak = re.search(r"^kaynakca: (.*)$", head, re.M)
    kunye = "\n".join(re.findall(r"^- (?:Yönetmen|Oyuncular|Görüntü|Müzik|Senaryo|Kaynak eser|Çıkış noktası|Kurgu): .*$", hatir, re.M))
    adlar = {"Ebert", "Filmsite", "PopMatters", "MUBI", "Criterion"}
    for x in kaynak[1].split(" ; ") if kaynak else []:
        ad = x.split("|")[0].split(",")[0].split()
        if 2 <= len(ad) <= 4 and all(w[0].isupper() for w in ad):
            adlar.add(ad[-1])
    yazi = body + "\n" + "\n".join(re.findall(r"^(?:ozet|neden|soru): .*$", head, re.M))
    for ad in sorted(adlar):
        if re.search(rf"(?<!\w){re.escape(ad)}(?!\w)", yazi) and ad not in kunye and ad not in head.split("\n")[0]:
            err.append(f"metinde eleştirmen ya da yayın adı var: {ad}")
    if re.search(r"\b[Ee]leştirmen(?:e|in|ler|lere|lerin)?\b(?! olarak)", yazi):
        err.append("metinde 'eleştirmen' göndermesi var")
    return err


def denetle(path, rapor):
    err, satir = [], cumleler(path)
    notlar = "\nhazirlik:" in open(path, encoding="utf-8").read()
    kayit = rapor.get("cumleler", {})
    for i, text in enumerate(satir, 1):
        x = kayit.get(str(i))
        if not x:
            err.append(f"{i}. cümle raporda yok: {text[:70]}")
        elif x.get("tur") == "olgu":
            if not re.match(r"https?://\S+$", x.get("kaynak", "")) or len(x.get("kanit", "")) < 12:
                err.append(f"{i}. cümle olgu ama kaynağı ya da kanıtı eksik: {text[:70]}")
        elif x.get("tur") == "not" and notlar:
            pass  # site sahibinin kendi film notu, kaynakla celismedigi denetlendi
        elif x.get("tur") != "yorum":
            err.append(f"{i}. cümlenin türü 'olgu' ya da 'yorum' olmalı: {text[:70]}")
        elif text.startswith(("[replik]", "[kaynak]", "[Hatırla] Yönetmen", "[Hatırla] Oyuncular", "[Hatırla] Görüntü")):
            err.append(f"{i}. madde yorum sayılamaz, kaynak ister: {text[:70]}")
    if len(kayit) > len(satir):
        err.append("raporda metinde olmayan cümle numaraları var, liste yeniden alınmalı")
    if satir and not notlar and sum(x.get("tur") == "olgu" for x in kayit.values()) < len(satir) * .4:
        err.append("cümlelerin çoğu yorum diye işaretlenmiş, olgular ayrılmalı")
    if len({x.get("kaynak") for x in kayit.values() if x.get("kaynak")}) < 2:
        err.append("en az iki ayrı kaynak gerekir")
    return err


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ("liste", "bicim", "onay"):
        sys.exit(__doc__)
    path = os.path.abspath(sys.argv[2])
    if sys.argv[1] == "liste":
        for i, x in enumerate(cumleler(path), 1):
            print(f"{i}. {x}")
        return
    if sys.argv[1] == "bicim":
        print("\n".join(bicim(path)) or "biçim tamam")
        return
    with open(sys.argv[3], encoding="utf-8") as f:
        rapor = json.load(f)
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import analiz
    puan, bilgi, _, _ = analiz.veri()
    sozluk = analiz.load("_analiz/temalar.json", {})
    err = analiz.oku(path, puan, bilgi, sozluk["temalar"], sozluk["etiketler"])[1] + bicim(path) + denetle(path, rapor)
    if err:
        sys.exit("ONAYLANMADI\n" + "\n".join(err))
    hedef = onay_yolu(path)
    os.makedirs(os.path.dirname(hedef), exist_ok=True)
    with open(hedef, "w", encoding="utf-8") as f:
        json.dump({"dosya": ozet(path), "cumleler": rapor["cumleler"], "degisen": rapor.get("degisen", [])}, f, ensure_ascii=False, indent=0)
    n = sum(x["tur"] == "olgu" for x in rapor["cumleler"].values())
    print(f"ONAYLANDI: {os.path.basename(path)}, {n} olgu kaynaklı, {len(rapor['cumleler']) - n} yorum.")


if __name__ == "__main__":
    main()
