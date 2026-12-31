"""Letterboxd'un herkese acik RSS akisini okur. Yalnizca bu akis kullanilir, site sayfalari taranmaz.

son.json            izlenen filmler (akista yalnizca son kayitlar bulundugu icin burada birikir)
veri/yeni.json      izlenen yeni filmlerin TMDB bilgileri
veri/listeler.json  mrt_wl ile baslayan listelerin son bilinen durumu
veri/eklenen.json   izleme listelerine sonradan eklenen ve cikarilan filmler, sitenin okudugu bicimde

Akista her listenin yalnizca ilk 10 filmi ve toplam sayisi vardir. Daha asagiya eklenen film gorulemez,
bu durumda "gorunmeyen" sayisi artar. Letterboxd'dan indirilen liste dosyasi _gelen/ klasorune konursa
liste bastan sona esitlenir.
"""
import csv
import glob
import html
import json
import os
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from afisler import KEY, get, norm
from tahmin import Tahmin
from zengin import candidates, detail

FEED = os.environ.get("FEED_URL", "https://letterboxd.com/mutetebbi/rss/")
LB, TM = "{https://letterboxd.com}", "{https://themoviedb.org}"
LISTE = re.compile(r"mrt_wl", re.I)
ETIKET = {"Family": "aile", "Romance": "aşk", "Comedy": "komedi", "Crime": "suç", "Thriller": "gerilim", "History": "tarih", "War": "savaş", "Music": "sanat", "Western": "western"}
BOLGE = {"US": 0, "FR": 1, "BE": 1, "IT": 2, "DE": 3, "AT": 3, "CH": 3, "SE": 4, "NO": 4, "DK": 4, "FI": 4, "IS": 4, "ES": 5, "PT": 5, "AR": 5, "BR": 5, "MX": 5, "CL": 5, "CO": 5, "PE": 5, "CU": 5, "UY": 5,
         "SU": 6, "RU": 6, "GE": 6, "UA": 6, "AM": 6, "KZ": 6, "PL": 7, "CZ": 7, "XC": 7, "SK": 7, "HU": 7, "RO": 7, "BG": 7, "YU": 7, "RS": 7, "BA": 7, "HR": 7, "SI": 7, "MK": 7, "GR": 7, "AL": 7, "EE": 7, "LV": 7, "LT": 7,
         "IR": 8, "JP": 9, "KR": 9, "CN": 9, "TW": 9, "HK": 9, "GB": 10, "IE": 10}


def fetch(url):
    head = {"User-Agent": "mutetebbi-film-haritasi (+https://mutetebbi.github.io)"}
    with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=30) as r:
        return r.read()


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=0)


def izlenen(root):
    """Gunluk kayitlarini son.json'a, yeni filmlerin bilgilerini veri/yeni.json'a ekler."""
    log = {x["g"]: x for x in load("son.json", [])}
    yeni = load("veri/yeni.json", {})
    bilinen = {f"{v['k']}-{v['id']}" for v in load("veri/tmdb.json", {}).values() if v.get("q") != 9}
    for item in root.iter("item"):
        title = item.findtext(LB + "filmTitle")
        if not title:
            continue
        guid, rating = item.findtext("guid"), item.findtext(LB + "memberRating")
        kind = "movie" if item.findtext(TM + "movieId") else "tv"
        film_id = int(item.findtext(TM + "movieId") or item.findtext(TM + "tvId") or 0)
        key = f"{kind}-{film_id}"
        if film_id and KEY and key not in bilinen and key not in yeni:
            info = detail(kind, film_id)[0]
            if info.get("t"):
                yeni[key] = info
        afis = log.get(guid, {}).get("p") or yeni.get(key, {}).get("p", "")
        if not afis and film_id and KEY:
            afis = get(f"/{kind}/{film_id}").get("poster_path") or ""
        log[guid] = {
            "g": guid, "n": title, "y": int(item.findtext(LB + "filmYear") or 0), "r": float(rating) if rating else None,
            "d": item.findtext(LB + "watchedDate") or "", "l": item.findtext(LB + "memberLike") == "Yes", "w": item.findtext(LB + "rewatch") == "Yes",
            "u": item.findtext("link") or "", "p": afis, "i": film_id, "k": kind,
        }
    rows = sorted(log.values(), key=lambda x: (x["d"], x["g"]), reverse=True)
    save("son.json", rows)
    save("veri/yeni.json", yeni)
    print(f"{len(rows)} izleme kaydi. En yeni: " + "; ".join(f"{x['n']} {x['r']} ({x['d']})" for x in rows[:3]))


def film_bul(title, year, slug):
    """Yil biliniyorsa yila, bilinmiyorsa adin tek anlama gelmesine bakar. Emin degilse None dondurur."""
    m = re.search(r"-((?:19|20)\d\d)$", slug)
    year = year or (int(m[1]) if m and not title.endswith(m[1]) else None)
    if year:
        found = sorted(candidates(title, year, "movie"))
        found = [x for x in found if x[0][0] == 0] or found[:1]
        return detail("movie", found[0][1])[0] if found else None
    hits = [h for h in get("/search/movie", query=title, include_adult="false").get("results", [])
            if norm(title) in (norm(h.get("title") or ""), norm(h.get("original_title") or "")) and h.get("release_date")]
    hits.sort(key=lambda h: -h.get("vote_count", 0))
    if not hits or (len(hits) > 1 and hits[0]["vote_count"] < max(50, 8 * hits[1]["vote_count"])):
        return None
    return detail("movie", hits[0]["id"])[0]


def satir(title, slug, url, no, t, tahmin):
    g, year = set(t["g"]), t["y"]
    own = [p for d in t["d"][:2] for p in tahmin.yonetmen.get(d, [])]
    kilo = "A" if "Drama" in g and "War" in g else "H" if "Comedy" in g and not g & {"Drama", "Crime", "Thriller", "War"} else "O"
    m = t["m"]
    f = [title, year, " ve ".join(t["d"][:2]), no, "" if not m else "S" if m < 100 else "M" if m < 140 else "L", [ETIKET[x] for x in t["g"] if x in ETIKET][:2],
         tahmin(year, t), len(own), round(sum(own) / len(own), 1) if own else 0, round(t["va"] / 2, 1), slug, next((BOLGE[c] for c in t["c"] if c in BOLGE), 11), kilo, 0, url]
    return {"f": f, "p": t["p"], "m": m, "d": t["d"], "i": t["id"]}


class Listeler:
    def __init__(self):
        page = open("index.html", encoding="utf-8").read()
        self.ana = json.loads(re.search(r"const F=(\[.*?\]),DM=", page, re.S)[1])
        self.durum = load("veri/listeler.json", {"adlar": ["Watchlist", "mrt_wl_01", "mrt_wl_02"], "listeler": {}, "belirsiz": []})
        self.ek = load("veri/eklenen.json", {"adlar": [], "ekle": [], "cikar": [], "tasi": {}})
        self.ortak = self.durum.setdefault("ortak", {})  # ad -> birden fazla listede olan filmler
        self.tahmin, self.haber = None, []

    def no(self, ad):
        if ad not in self.durum["adlar"]:
            self.durum["adlar"].append(ad)
        return self.durum["adlar"].index(ad)

    def filmler(self, no):
        """Listenin sitede bilinen filmleri: anahtar -> (ad, yil)"""
        ortak = self.ortak.get(self.durum["adlar"][no], [])
        return {f[10]: (f[0], f[1]) for f in self.hepsi() if f[10] not in self.ek["cikar"] and (self.ek["tasi"].get(f[10], f[3]) == no or f[10] in ortak)}

    def hepsi(self):
        return [*self.ana, *(x["f"] for x in self.ek["ekle"])]

    def var(self, ad, title, year, slug):
        """Film sitede baska bir listeyle zaten varsa bu listeye de yazar."""
        for f in self.hepsi():
            ayni = norm(f[0]) == norm(title)
            if f[10] == slug or ayni and (abs(f[1] - year) <= 1 if year else f[10] in self.ek["cikar"]):
                no = self.no(ad)
                if f[10] in self.ek["cikar"]:
                    self.ek["cikar"].remove(f[10])
                    self.ek["tasi"][f[10]] = no
                    self.haber.append(f"geri eklendi: {f[0]}, {ad}")
                elif self.ek["tasi"].get(f[10], f[3]) != no and f[10] not in self.ortak.setdefault(ad, []):
                    self.ortak[ad].append(f[10])
                return True
        return False

    def ekle(self, ad, title, year, slug, url):
        if self.var(ad, title, year, slug):
            return
        secim = next((b.get("i") for b in self.durum["belirsiz"] if b["u"] == url), None)
        t = None if not KEY else detail("movie", secim)[0] if secim else film_bul(title, year, slug)
        belirsiz = self.durum["belirsiz"]
        if not t or not t.get("t") or not t["d"]:
            if url not in [b["u"] for b in belirsiz]:
                belirsiz.append({"n": title, "u": url, "l": ad})
                self.haber.append(f"{title} ({ad}): hangi film oldugu kesinlesmedi")
            return
        self.durum["belirsiz"] = [b for b in belirsiz if b["u"] != url]
        if self.var(ad, title, t["y"], slug):
            return
        self.tahmin = self.tahmin or Tahmin()
        self.ek["ekle"].append(satir(title, slug, url, self.no(ad), t, self.tahmin))
        self.haber.append(f"eklendi: {title} ({t['y']}), {ad}")

    def cikar(self, ad, key):
        """Filmi bu listeden dusurur. Baska listede de varsa sitede kalir."""
        if key in self.ortak.get(ad, []):
            self.ortak[ad].remove(key)
            return
        diger = next((a for a, keys in self.ortak.items() if key in keys), None)
        if diger:
            self.ortak[diger].remove(key)
            self.ek["tasi"][key] = self.no(diger)
            return
        once = len(self.ek["ekle"])
        self.ek["ekle"] = [x for x in self.ek["ekle"] if x["f"][10] != key]
        if len(self.ek["ekle"]) == once:
            self.ek["cikar"].append(key)
        self.haber.append(f"cikarildi: {key}")

    def akis(self, ad, body):
        """Akistaki ilk 10 film ile bir onceki gorunumu karsilastirir."""
        ilk = [[html.unescape(t), s] for s, t in re.findall(r'<a href="https://letterboxd\.com/film/([\w-]+)/">(.*?)</a>', body)]
        kalan = re.search(r"plus ([\d,.]+) more", body)
        toplam = len(ilk) + (int(re.sub(r"\D", "", kalan[1])) if kalan else 0)
        no, eski = self.no(ad), self.durum["listeler"].get(ad)
        bilinen = self.filmler(no)
        adlar = {norm(n): k for k, (n, _) in bilinen.items()}
        if not eski:
            eski = {"toplam": len(bilinen), "ilk": [], "gorunmeyen": 0}
        gorulen = {s for _, s in eski["ilk"]}
        yeni = [(t, s) for t, s in ilk if s not in gorulen and s not in bilinen and norm(t) not in adlar]
        dusen = [[t, s] for t, s in eski["ilk"] if s not in {s for _, s in ilk}]
        bekleyen = [b for b in self.durum["belirsiz"] if b["l"] == ad]
        for t, s in [*yeni, *((b["n"], b["u"].rsplit("/", 1)[-1]) for b in bekleyen)]:
            self.ekle(ad, t, None, s, f"https://letterboxd.com/film/{s}")
        # Listeden cikan film: altindakiler hala gorunuyorsa ya da yeni film eklenmemisken sayi azaldiysa.
        # Yeni filmler yuzunden 10. siranin altina kayanlar cikarilmis sayilmaz.
        simdi = {s for _, s in ilk}
        son = max((i for i, (_, s) in enumerate(eski["ilk"]) if s in simdi), default=-1)
        cikan = dusen if not yeni else [x for x in dusen if eski["ilk"].index(x) < son]
        if cikan and eski["toplam"] + len(yeni) - toplam >= len(cikan):
            for t, s in cikan:
                self.durum["belirsiz"] = [b for b in self.durum["belirsiz"] if not (b["l"] == ad and b["u"].endswith("/" + s))]
                key = s if s in bilinen else adlar.get(norm(t))
                if key:
                    self.cikar(ad, key)
        belirsiz = sum(b["l"] == ad for b in self.durum["belirsiz"])
        self.durum["listeler"][ad] = {"toplam": toplam, "ilk": ilk, "gorunmeyen": toplam - len(self.filmler(no)) - belirsiz}

    def dosya(self, path):
        """Letterboxd'dan indirilen liste ya da watchlist dosyasi: tam esitleme."""
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
        i = next((i for i, r in enumerate(rows) if {"Name", "Year"} <= set(r)), None)
        if i is None:
            self.haber.append(f"{os.path.basename(path)} okunamadi, Letterboxd liste dosyasi degil")
            return
        h = rows[i]
        ust = next((dict(zip(rows[j], rows[j + 1])) for j in range(i - 1) if "Name" in rows[j]), None)
        ad = ust["Name"] if ust else "Watchlist"
        if "Rating" in h or not (ad == "Watchlist" or LISTE.match(ad)):
            self.haber.append(f"{os.path.basename(path)} izleme listesi degil, atlandi")
            return
        films = [dict(zip(h, r)) for r in rows[i + 1:] if len(r) == len(h) and r[h.index("Name")]]
        no, hedef = self.no(ad), set()
        for x in films:
            url = (x.get("URL") or x.get("Letterboxd URI") or "").rstrip("/")
            year = int(x["Year"] or 0) or None
            hedef.add((norm(x["Name"]), year))
            self.ekle(ad, x["Name"], year, url.rsplit("/", 1)[-1], url)
        for key, (n, y) in self.filmler(no).items():
            if not any(norm(n) == a and (b is None or abs(b - y) <= 1) for a, b in hedef):
                self.cikar(ad, key)
        eski = self.durum["listeler"].get(ad, {"ilk": []})
        self.durum["listeler"][ad] = {**eski, "toplam": len(films), "gorunmeyen": 0}
        self.haber.append(f"{ad} dosyadan esitlendi: {len(films)} film")
        os.remove(path)

    def kaydet(self):
        self.ek["adlar"] = self.durum["adlar"]
        save("veri/listeler.json", self.durum)
        save("veri/eklenen.json", self.ek)
        for ad, x in self.durum["listeler"].items():
            print(f"{ad}: {x['toplam']} film" + (f", {x['gorunmeyen']} tanesi akista gorunmuyor" if x["gorunmeyen"] > 0 else ""))
        print("Listeler: " + ("; ".join(self.haber) or "degisiklik yok"))


def main():
    try:
        root = ET.fromstring(fetch(FEED))
    except (urllib.error.URLError, TimeoutError, ET.ParseError) as err:
        sys.exit(f"Letterboxd akisi okunamadi: {err}")
    izlenen(root)
    L = Listeler()
    for path in sorted(glob.glob("_gelen/*.csv")):
        L.dosya(path)
    for item in root.iter("item"):
        ad = (item.findtext("title") or "").strip()
        if (item.findtext("guid") or "").startswith("letterboxd-list-") and LISTE.match(ad):
            L.akis(ad, item.findtext("description") or "")
    L.kaydet()


if __name__ == "__main__":
    main()
