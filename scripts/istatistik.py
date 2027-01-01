"""Istatistikleri guncel puanlarla yeniler. Ag baglantisi ve anahtar gerekmez.

  istatistik.html   _istatistik/sablon.html sablonundan butunuyle uretilir, elle degistirilmez
  index.html        yalnizca "istatistik" kartlari ve "yil" bolumu yenilenir
  veri/biten.json   izleme listelerinden izlenip biten filmler (listeden silinse de sayilsin diye birikir)
  veri/gozden.json  elle bakilmasi gerekenler: temasi atanmamis yeni filmler ve artik dogru olmayan yorumlar

Yorum cumleleri bir kosula baglidir: kosul bozulursa cumle sayfadan kendiliginden duser ve gozden.json dosyasina yazilir.
"""
import collections
import datetime
import json
import os
import re

from analiz import e, load, norm, veri
from arsiv import ADAS, ULKE, ulkeler

AY = "Ocak Şubat Mart Nisan Mayıs Haziran Temmuz Ağustos Eylül Ekim Kasım Aralık".split()
TAM = {3: "üç", 4: "dört", 5: "beş", 6: "altı"}
DE = {"7": "'de", "8": "'de", "9": "'da", "0": "'da", "1": "'de", "2": "'de", "3": "'te", "4": "'te", "5": "'te", "6": "'da"}
IN = {"6": "'nın", "7": "'nin", "8": "'in", "9": "'un", "0": "'un", "1": "'in", "2": "'nin", "3": "'ün", "4": "'ün", "5": "'in"}
ort = lambda v: sum(x["r"] for x in v) / len(v)
iki = lambda v: f"{v + 1e-9:.2f}".replace(".", ",")
bir = lambda v: f"{v:.1f}".replace(".", ",")
kisa = lambda v: f"{v:g}".replace(".", ",")
tarih = lambda d: f"{int(d[8:])} {AY[int(d[5:7]) - 1]} {d[:4]}"
onyil = lambda d: f"{d}'" + ("ler" if d == 2000 or d % 100 in (20, 50, 70, 80) else "lar")
afis = lambda x, w=342: f'<img class="po" loading="lazy" alt="{e(x["n"])} afişi" src="https://image.tmdb.org/t/p/w{w}{x["t"]["p"]}">' if x["t"].get("p") else '<span class="po"></span>'


def ve(adlar):
    adlar = list(adlar)
    return adlar[0] if len(adlar) == 1 else ", ".join(adlar[:-1]) + " ve " + adlar[-1]


class Veri:
    def __init__(self, bugun=None):
        puan, bilgi, _, link = veri()
        self.bos = {"d": [], "c": [], "g": [], "m": 0, "va": 0, "vc": 0, "p": "", "k": "?", "id": 0}
        self.R = [{"s": k, "n": x[0], "y": x[1], "r": x[2], "u": ADAS[k][1] if k in ADAS else link[k], "t": bilgi.get(k, self.bos)} for k, x in puan.items()]
        self.by = {x["s"]: x for x in self.R}
        self.analiz = {(a, y): i for a, y, i in load("veri/analizler.json", [])}
        self.OM = ort(self.R)
        self.yorum = []  # kosulu bozulan yorumlar
        self.gunluk(bugun)
        self.ulke, self.tur, self.yon, self.donem = (collections.defaultdict(list) for _ in range(4))
        adlar = load("veri/adlar.json", {})
        for x in self.R:
            for c in ulkeler(x["t"], (adlar.get(x["s"]) or ["", "", ""])[2]):
                self.ulke[c].append(x)
            for g in x["t"]["g"]:
                self.tur[g].append(x)
            if x["t"]["k"] == "movie":
                for d in x["t"]["d"][:2]:
                    self.yon[d].append(x)
            self.donem[x["y"] // 10 * 10].append(x)

    def gunluk(self, bugun):
        """Izleme gunlugu: 2026 sonuna kadar dosyadan, sonrasi akistan."""
        ad = collections.defaultdict(list)
        for x in self.R:
            ad[norm(x["n"])].append(x)
        self.G, var = [], set()
        for d, k, n, y, r in load("_istatistik/gunluk.json", []):
            var.add((norm(n), d))
            self.G.append({"d": d, "n": n, "y": y, "r": r, "x": self.by.get(k)})
        for x in load("son.json", []):
            if x["d"] and (norm(x["n"]), x["d"]) not in var:
                hit = next((z for z in ad.get(norm(x["n"]), []) if abs(z["y"] - x["y"]) <= 1), None)
                self.G.append({"d": x["d"], "n": x["n"], "y": x["y"], "r": x["r"], "x": hit, "g": x["g"]})
        self.G.sort(key=lambda g: g["d"])
        self.son = self.G[-1]["d"]
        self.yil = max((bugun or datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=3))).date()).year, int(self.son[:4]))

    def eger(self, kosul, ad, metin, yedek=""):
        if kosul:
            return metin
        self.yorum.append(ad)
        return yedek

    def bag(self, x):
        i = self.analiz.get((x["n"], x["y"]))
        return f"analiz.html#{i}" if i else x["u"]


def cubuk(V, L):
    return (f'<div class="rk" style="--o:{20 * V.OM:.1f}%">' + "".join(
        f'<div><span><b>{e(n)}</b><small>{len(v)} film</small></span><i><u{" class=r" if ort(v) < V.OM else ""} style="width:{20 * ort(v):.1f}%"></u></i><b>{iki(ort(v))}</b></div>' for n, v in L) + "</div>")


def puanlama(V):
    n, H = len(V.R), collections.Counter(x["r"] for x in V.R)
    sik, mx = max(H, key=H.get), max(H.values())
    ust = lambda k: round(100 * sum(x["r"] >= k for x in V.R) / n)
    kac, bes = round(n / H[sik]), sorted((x for x in V.R if x["r"] == 5), key=lambda x: (x["y"], x["n"]))
    hist = "".join(f'<div class="{"g" if k / 2 == sik else "r" if k == 10 else ""}"><b>{H[k / 2]}</b><i style="height:{216 * H[k / 2] / mx:.0f}px"></i>{bir(k / 2)}</div>' for k in range(0, 11))
    orta = " 3,5 ise ortanın hemen üstü: en iyi %{}.".format(ust(3.5)) if 45 <= ust(3.5) <= 50 else " 3,5 için %{}.".format(ust(3.5))
    V.sik = sik
    sakla = V.eger(len(bes) / n < .02, "puanlama: tam puanı saklıyor", ", 5'i saklıyor")
    a = f'''<section id="puanlama" class="w"><div class="hd"><h2>Puanlama: {kisa(sik)} veriyor{sakla}</h2><p>Her {TAM.get(kac, kac)} filmden biri {kisa(sik)} alıyor. Tam puan ise {round(n / len(bes))} filmde bir geliyor.</p></div>
<div class="two"><div><h3>Puan dağılımı ve yüzdelik dilim</h3><div class="hist" style="grid-template-columns:repeat(11,minmax(0,1fr))">{hist}</div><p>4 alan bir film, izlediklerinin en iyi <b>%{ust(4)}</b> dilimine giriyor. 4,5 için bu oran <b>%{ust(4.5)}</b>, 5 için <b>%{ust(5)}</b>.{orta}</p></div>
<div><h3>Tam puan alan {len(bes)} film</h3><ul class="tam">{"".join(f'<li><a href="{e(V.bag(x))}">{e(x["n"])}</a><span>{x["y"]}</span></li>' for x in bes)}</ul></div></div></section>'''
    # aykiri: genel puandan beklenen puana gore en buyuk farklar
    W = [x for x in V.R if x["t"]["k"] == "movie" and x["t"]["vc"] >= 100]
    ma, mb = sum(x["t"]["va"] for x in W) / len(W), ort(W)
    egim = sum((x["t"]["va"] - ma) * (x["r"] - mb) for x in W) / sum((x["t"]["va"] - ma) ** 2 for x in W)
    z = lambda x: x["r"] - mb - egim * (x["t"]["va"] - ma)
    sira = lambda L: '<ul class="pg6">' + "".join(f'<li><a href="{e(x["u"])}">{afis(x)}<b>{e(x["n"])}</b><small><b>{bir(x["r"])}</b>, TMDB {iki(x["t"]["va"] / 2)}</small></a></li>' for x in L) + "</ul>"
    fark = ma / 2 - mb
    sert = "yarım puan daha sert" if .35 <= fark <= .65 else f"{bir(fark)} puan daha sert" if fark > 0 else f"{bir(-fark)} puan daha cömert"
    b = f'''<section id="aykiri" class="w tint"><div class="hd"><h2>Aykırı puanlar: genel beğeniyle arası</h2><p>Genel izleyiciden {sert}, ama çoğunlukla aynı yöne bakıyorlar. Aşağıda yolların en çok ayrıldığı filmler var.</p></div>
<h3>Herkes sevdi, o sevmedi</h3>{sira(sorted((x for x in W if x["t"]["vc"] >= 300), key=z)[:6])}
<h3>Onda karşılığı çok daha büyük</h3>{sira(sorted(W, key=lambda x: -z(x))[:6])}
<small>Genel puan TMDB'den, 5 üzerinden gösteriliyor.</small></section>'''
    return a + b


def donemler(V):
    D = {d: V.donem[d] for d in range(min(V.donem), max(V.donem) + 10, 10) if V.donem.get(d)}
    az, cok = [d for d in D if len(D[d]) < 10], [d for d in D if len(D[d]) >= 10]
    eski = [ort(D[d]) for d in cok]
    artan = all(a > b - .15 for a, b in zip(eski, eski[1:])) and eski[0] - eski[-1] > .5
    V.artan = V.eger(artan, "dönem: film eskidikçe beğenisi artıyor", True, False)
    dug = "".join(f'<button data-d="{d}" aria-label="{onyil(d)}: {len(v)} film, ortalama {iki(ort(v))}"><b>{onyil(d)}</b><i><u{" class=r" if ort(v) < V.OM else ""} style="width:{20 * ort(v):.1f}%"></u></i><b>{iki(ort(v))}</b><small>{len(v)} film</small></button>' for d, v in D.items())
    ek = (f" {onyil(az[0])}dan yalnızca {len(D[az[0]])} film var, o ortalama yanıltıcı olabilir." if len(az) == 1 and onyil(az[0]).endswith("lar") else f" {onyil(az[0])}den yalnızca {len(D[az[0]])} film var, o ortalama yanıltıcı olabilir." if len(az) == 1
          else f" {ve(onyil(d) for d in az)} için film sayısı az, o ortalamalar yanıltıcı olabilir." if az else "")
    V.J = {}
    for d, v in D.items():
        yy = [[x["r"] for x in v if x["y"] == y] for y in range(d, d + 10)]
        V.J[d] = [len(v), round(ort(v), 2), [[len(q), round(sum(q) / len(q), 2) if q else 0] for q in yy], [[x["n"], x["r"], x["t"]["p"], x["u"]] for x in sorted(v, key=lambda x: (-x["r"], -x["t"]["vc"]))[:6]]]
    a = f'''<section id="donemler" class="w"><span id="yillar"></span><span id="yilyil"></span><div class="hd"><h2>Dönemler{": film eskidikçe beğenisi artıyor" if V.artan else ""}</h2><p>Her döneme verdiği ortalama puan ve o dönemden izlediği film sayısı. Ayrıntı için bir döneme dokunun.</p></div>
<div class="rk dk" style="--o:{20 * V.OM:.1f}%" role="group" aria-label="Dönem seçin">{dug}</div><small>{V.NOT}{ek}</small>
<div class="pn" aria-live="polite"><div class="hd"><h3 id="dh"></h3><p id="dp"></p></div><div class="two"><div><h4>Yıllara göre film sayısı</h4><div class="kl yy2" id="dy" style="--k:10"></div></div><div><h4>En sevdikleri</h4><ul class="dt" id="dt"></ul></div></div></div></section>'''
    # degisim: gunlukteki izleme yillari
    Y = collections.defaultdict(list)
    for g in V.G:
        Y[int(g["d"][:4])].append(g)
    don = [(2017, 2020), (2021, 2023), (2024, 2026)]
    if sum(len(Y[y]) for y in range(2027, V.yil + 1)) >= 50:
        don.append((2027, V.yil))
    P = []
    for p, q in don:
        v = [g for y in range(p, q + 1) for g in Y[y]]
        rr = [g["r"] for g in v if g["r"] is not None]
        P.append((f"{p}–{q}" if p != q else str(p), len(rr), 100 * sum(r >= 4 for r in rr) / len(rr), 100 * sum(g["y"] < 1980 for g in v) / len(v)))
    oran = [round(p[2]) for p in P]
    yuk = V.eger(oran == sorted(oran), "değişim: film seçme isabeti artıyor", True, False)
    V.isabet = yuk
    giris = "İzlediği filmler içinde 4 ve üstü verdiklerinin payı" + (" dönemden döneme yükseldi." if yuk else ", yıl yıl.")
    if round(P[-1][3]) >= round(P[0][3]) + 5:
        giris += f" 1980 öncesi filmlere de daha fazla yer veriyor: payları {P[0][0]} döneminde %{round(P[0][3])}, {P[-1][0]} döneminde %{round(P[-1][3])}."
    yy = [y for y in range(2017, V.yil + 1) if Y[y]]
    mx = max(len(Y[y]) for y in yy)
    bar = "".join(f'<div><b>{len(Y[y])}</b><i style="height:{153 * len(Y[y]) / mx:.0f}px"><u style="height:{100 * sum(g["y"] < 1980 for g in Y[y]) / len(Y[y]):.0f}%"></u></i>{y % 100}</div>' for y in yy)
    V.Y, V.yogun = Y, max((y for y in yy if y < V.yil), key=lambda y: len(Y[y]))
    son = max(y for y in yy if y < V.yil or len(yy) == 1)
    b = f'''<section id="degisim" class="w tint"><div class="hd"><h2>Değişim{": film seçme isabeti artıyor" if yuk else ": izleme alışkanlığı"}</h2><p>{giris}</p></div>
<div class="per" style="grid-template-columns:repeat({len(P)},minmax(0,1fr))">{"".join(f"<div><small>{p}</small><b>%{round(o)}</b><small>Puanladığı {n} filmden 4 ve üstü alanlar</small></div>" for p, n, o, _ in P)}</div>
<div class="two"><div><h3>Yılda izlediği film sayısı</h3><div class="yr" style="grid-template-columns:repeat({len(yy)},minmax(0,1fr))">{bar}</div><small>Canlı mavi bölüm 1980 öncesi filmler. 2016 dışarıda, çünkü o yıl 568 film tek günde topluca girilmiş.</small></div>
<div><h3>{son}{IN[str(son)[-1]]} öne çıkanları</h3><p>{yil_ozeti(V, son, True)}</p></div></div></section>'''
    return a + b


def enler(V, y, esik):
    """O yil izlenen, esik ve ustu puanli filmler (her film bir kez)."""
    out = {}
    for g in V.Y[y]:
        if g["r"] and g["r"] >= esik and g["x"]:
            out[g["x"]["s"]] = {**g["x"], "r": g["r"]}
    return sorted(out.values(), key=lambda x: (-x["r"], x["n"]))


def yil_ozeti(V, y, adlar):
    n, bes = len(V.Y[y]), enler(V, y, 5)
    dort = [x for x in enler(V, y, 4.5) if x["r"] == 4.5]
    t = f"{n} filmle en yoğun yılı." if y == max(V.Y, key=lambda k: (k >= 2017) * len(V.Y[k])) else f"{n} film izledi."
    if bes:
        t += f" Yılın tek tam puanı <b>{e(bes[0]['n'])}</b>." if len(bes) == 1 else f" Tam puan verdikleri: {ve('<b>' + e(x['n']) + '</b>' for x in bes)}."
    if dort and adlar:
        t += f" {'Hemen arkasında 4,5 alan' if bes else '4,5 alan'} {ve(e(x['n']) for x in dort)} var."
    return t


def isimler(V):
    top = sorted(((k, v) for k, v in V.yon.items() if len(v) >= 5), key=lambda a: (-round(ort(a[1]), 4), -len(a[1]), a[0]))
    esit = [k for k, v in top[10:] if round(ort(v), 2) == round(ort(top[9][1]), 2)]
    top = top[:10]
    soy = lambda k: k.split()[-1]
    V.iki_yon = f"{soy(top[0][0])} ve {soy(top[1][0])}"
    az = sorted(((k, v) for k, v in V.yon.items() if 2 <= len(v) <= 3 and ort(v) >= 4.5), key=lambda a: (-ort(a[1]), -max(x["r"] for x in a[1]), a[0]))
    gor, tek = set(), []
    for k, v in az:  # ayni filmleri birlikte yoneten ikinci kisi tekrar yazilmaz
        f = frozenset(x["s"] for x in v)
        if f not in gor:
            tek.append(k)
        gor.add(f)
    cok = sorted(((k, v) for k, v in V.yon.items() if len(v) >= 9 and ort(v) < V.OM + .1), key=lambda a: -len(a[1]))[:4]
    kutu = []
    if tek:
        kutu.append(f'<div><h3>Az film, çok yüksek puan</h3><p>{ve(tek[:5])}. {'İkişer' if all(len(V.yon[k]) == 2 for k in tek[:5]) else 'İki üç'} film izledi, devamı en güvenli tercih.</p></div>')
    if cok:
        kutu.append(f'<div><h3>Çok film, orta puan</h3><p>{ve(k for k, _ in cok)}. İzlemeyi sürdürüyor ama puanları genel ortalamasını pek geçmiyor.</p></div>')
    a = f'''<section id="yonetmenler" class="w"><div class="hd"><h2>Yönetmenler: {V.iki_yon} zirvede</h2><p>En az beş filmini puanladığı yönetmenler arasında ortalaması en yüksek on isim.</p></div>
{cubuk(V, top)}
<div class="two">{"".join(kutu)}</div>
<small>Çubuk uzunluğu 5 üzerinden ortalama puan. Kesik çizgi genel ortalaması: {iki(V.OM)}.{f" {ve(esit)} de {iki(ort(top[9][1]))} ile onuncu sırayı paylaşıyor." if esit else ""}</small></section>'''
    ul = sorted(((ULKE.get(k, k), v) for k, v in V.ulke.items() if len(v) >= 10), key=lambda a: -ort(a[1]))
    V.uc = [n.split(" ve ")[0] for n, _ in ul[:3]]
    fi, ir, tr = V.ulke["FI"], V.ulke["IR"], V.ulke["TR"]
    enfi, enir = max(fi, key=lambda x: (x["r"], x["t"]["vc"])), {x["n"] for x in ir if x["r"] == max(z["r"] for z in ir)}
    yerli = sorted((x for x in tr if x["r"] >= 4.5), key=lambda x: (-x["r"], -x["t"]["vc"]))[:6]
    sol = V.eger(all("Aki Kaurismäki" in x["t"]["d"] for x in fi), "ülke: Finlandiya demek Kaurismäki demek", f'<h3>Finlandiya demek Kaurismäki demek</h3><p>İzlediği Finlandiya yapımlarının hepsi onun. En sevdiği {e(enfi["n"])}.</p>')
    sol += V.eger({"The Color of Paradise", "Where Is the Friend's House?"} == enir, "ülke: İran'da çocuk gözü", "<h3>İran'da çocuk gözü</h3><p>Zirvede The Color of Paradise ve Where Is the Friend's House? var.</p>")
    b = f'''<section id="cografya" class="w tint"><div class="hd"><h2>Ülkeler: {ve(V.uc)} önde</h2><p>En az on filmini izlediği ülkelere verdiği ortalama puan.</p></div>
{cubuk(V, ul)}
<div class="two"><div>{sol}</div><div><h3>Yerli sinemada zirve</h3><p>{"Ortalaması düşük, ama " if ort(tr) < V.OM else ""}{ve(e(x["n"]) for x in yerli)} en sevdiği filmler arasında.</p></div></div>
<small>{V.NOT} Türkçe ortak yapımlar yalnızca Türkiye'de, diğer ortak yapımlar her ülkede ayrı sayılır.</small></section>'''
    return a, b


def temalar(V):
    S = load("_istatistik/temalar.json", {"temalar": {}, "bakilan": []})
    T = {k: [V.by[s] for s in v if s in V.by] for k, v in S["temalar"].items()}
    up = sorted(((k, T[k]) for k in ("İnanç ve varoluş", "Emek ve yoksulluk", "Aile ve kayıp", "Savaş ve yıkım", "Çocukluk ve büyüme")), key=lambda a: -ort(a[1]))
    dn = sorted((("Romantik komedi", T["Romantik komedi"]), ("Komedi", V.tur["Comedy"]), ("Aksiyon", V.tur["Action"]), ("Bilimkurgu", V.tur["Science Fiction"])), key=lambda a: ort(a[1]))
    for L, iyi in ((up, True), (dn, False)):
        for k, v in list(L):
            if (ort(v) > V.OM) != iyi:
                V.yorum.append(f"tema: {k} artık bu sütuna uymuyor")
                L.remove((k, v))
    V.up, V.uctema = up, ve(k.split(" ")[0] for k, _ in up[:3])
    V.uctema = V.uctema[0] + V.uctema[1:].replace("Emek", "emek").replace("Aile", "aile").replace("İnanç", "inanç").replace("Savaş", "savaş").replace("Çocukluk", "çocukluk")
    kucuk = {"İ": "i", "E": "e", "A": "a", "S": "s", "Ç": "ç"}[V.uctema[0]] + V.uctema[1:]
    an, kara = V.tur["Animation"], T["Suç ve kara film"]
    don = {d: ort(v) for d, v in V.donem.items()}
    p1 = V.eger(min(x["r"] for x in an) >= 2.5 and len(an) < 40, "tema: animasyon güçlü yan", "<p><b>Animasyon beklenmedik bir güçlü yan.</b> Az izliyor ama hiçbirini kötü bulmamış. Miyazaki ve Takahata başı çekiyor.</p>")
    p2 = V.eger(abs(sum(x["r"] - don[x["y"] // 10 * 10] for x in kara) / len(kara)) < .12 and ort(kara) > V.OM + .1, "tema: kara film sevgisi dönem sevgisi", "<p><b>Kara film sevgisi aslında dönem sevgisi.</b> Ortalaması yüksek, ama aynı yılların diğer filmlerinden farkı yok.</p>")
    # 31 Aralik 2026 sonrasinda puanlanan ve temasina henuz bakilmamis filmler
    eski = {x[4] for x in load("veri/puanlar.json", []) if x[2]} | set(S["bakilan"])
    V.temasiz = [[x["s"], x["n"], x["y"], ", ".join(x["t"]["d"][:2])] for x in V.R if x["s"] not in eski]
    return f'''<section id="temalar" class="w"><div class="hd"><h2>Temalar: {kucuk}</h2><p>Bu konudaki filmlere verdiği ortalama puan.</p></div>
<div class="two"><div><h3>Daha çok seviyor</h3>{cubuk(V, up)}</div><div><h3>Daha az seviyor</h3>{cubuk(V, dn)}</div></div>
<div class="two">{p1}{p2}</div>
<small>{V.NOT} Bir film birden çok temada yer alabilir. Temalar elle atandı, türler TMDB'den.</small></section>'''


def sure(V):
    F = [x for x in V.R if x["t"]["k"] == "movie"]
    V.SB = [(n, [x for x in F if a <= x["t"]["m"] < b]) for n, a, b in (("90 dk altı", 40, 90), ("90–104 dk", 90, 105), ("105–119 dk", 105, 120), ("120–149 dk", 120, 150), ("150 dk üstü", 150, 999))]
    uzun = sorted((x for x in V.SB[4][1] if x["r"] >= 4.5), key=lambda x: (-x["r"], -x["t"]["vc"]))[:8]
    V.sabir = V.eger(ort(V.SB[4][1]) == max(ort(v) for _, v in V.SB) and ort(V.SB[3][1]) > ort(V.SB[2][1]), "süre: uzun filme sabrı var", True, False)
    gun = int(sum(x["t"]["m"] for x in F) / 1440)
    return f'''<section id="sure" class="w"><div class="hd"><h2>Süre{": uzun filme sabrı var" if V.sabir else ""}</h2><p>Film uzunluğuna göre verdiği ortalama puan. Ekran başında geçirdiği süre en az {gun} tam gün.</p></div>
{cubuk(V, V.SB)}
<p><b>150 dakikayı aşan favorileri:</b> {ve(e(x["n"]) for x in uzun)}.</p>
<small>{V.NOT}</small></section>'''


def sayfa(V):
    V.NOT = f"Çubuk uzunluğu 5 üzerinden ortalama puan. Kesik çizgi genel ortalaması: {iki(V.OM)}. Kırmızı çubuklar bunun altında."
    bas = lambda i, n, q: f'<div class="grp w" id="{i}"><h2>{n}</h2><p>{q}</p></div>'
    puan, don = puanlama(V), donemler(V)
    (yon, cog), tema, sur = isimler(V), temalar(V), sure(V)
    govde = f'''<header class="w" style="grid-template-columns:minmax(0,1fr);padding-block:32px;border-bottom:8px solid #cf2527"><div style="gap:10px"><div class="by"><a href="./">← Film haritası</a> · Son kayıt: {tarih(V.son)}</div><h1>İstatistikler</h1><p>Neyi, ne kadar ve hangi dönemden seviyor? Beş başlıkta ayrıntılı döküm.</p></div></header>
<nav class="w" aria-label="Bölümler"><a href="./">Ana sayfa</a><a href="#puan">Puanlama</a><a href="#donem">Dönem</a><a href="#isimler">Yönetmenler ve ülkeler</a><a href="#turler">Temalar ve türler</a><a href="#aliskanlik">Süre</a></nav>''' + (
        bas("puan", "Puanlama", "Ne kadar sert, genel beğeniden nerede ayrılıyor?") + puan
        + bas("donem", "Dönem", "Hangi yılların filmlerini seviyor, izleme alışkanlığı nasıl değişti?") + don
        + bas("isimler", "Yönetmenler ve ülkeler", "Kimleri ve nereleri takip ediyor?") + yon + cog
        + bas("turler", "Temalar ve türler", "Hangi hikâyeleri daha çok, hangilerini daha az seviyor?") + tema
        + bas("aliskanlik", "Süre", "Uzun film mi, kısa film mi?") + sur)
    t = open("_istatistik/sablon.html", encoding="utf-8").read()
    for mark, text in (("<!--GOVDE-->", govde), ("/*DONEM*/", json.dumps(V.J, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))):
        assert t.count(mark) == 1, mark
        t = t.replace(mark, text)
    return t


def kartlar(V):
    H = collections.Counter(x["r"] for x in V.R)
    dik = lambda L, mx, hi=None: '<div class="mk">' + "".join(f'<i{" class=p" if hi and j not in hi else ""} style="height:{max(3, 100 * v / mx):.0f}%"></i>' for j, v in enumerate(L)) + "</div>"
    yat = lambda L: '<div class="mb">' + "".join(f'<span>{n}</span><i><u{" class=r" if ort(v) < V.OM else ""} style="width:{20 * ort(v):.0f}%"></u></i>' for n, v in L) + "</div>"
    uc = lambda a, b: f'<div class="yx"><span>{a}</span><span>{b}</span></div>'
    don = [d for d in sorted(V.donem) if len(V.donem[d]) >= 10]
    ul = [k for k in sorted(V.ulke, key=lambda k: -ort(V.ulke[k])) if len(V.ulke[k]) >= 10][:2]
    O = "Çubuklar: ortalama puan"
    K = [("puan", "Puanlama", f"En sık {kisa(V.sik)} veriyor, tam puanı saklıyor.", dik([H[k / 2] for k in range(0, 11)], max(H.values()), [int(V.sik * 2)]) + uc("0", "5"), "Hangi puanı kaç kez verdi"),
         ("donem", "Dönem", "Film eskidikçe beğenisi artıyor." if V.artan else "Her döneme verdiği ortalama puan.", dik([ort(V.donem[d]) for d in don], 4) + uc(onyil(don[0]), onyil(don[-1])), O),
         ("isimler", "Yönetmenler ve ülkeler", f"{V.iki_yon} zirvede, {V.uc[0]} ve {V.uc[1]} önde.", yat([(ULKE[k], V.ulke[k]) for k in dict.fromkeys([*ul, "US", "TR"])]), O),
         ("turler", "Temalar ve türler", f"{V.uctema} hikâyeleri onu daha çok etkiliyor.", yat([(k.split(" ")[0], v) for k, v in V.up[:3]] + [("Aksiyon", V.tur["Action"])]), O),
         ("aliskanlik", "Süre", "İki saati aşan filmleri daha çok seviyor." if V.sabir else "Film uzunluğuna göre ortalama puanı.", dik([ort(v) for _, v in V.SB], 4, [3, 4]) + uc("Kısa", "Uzun"), O)]
    return ('<section id="istatistik" class="w tint"><div class="hd"><h2>İstatistikler: bir bakışta</h2><p>Her başlığın tek cümlelik özeti. Ayrıntı için karta dokunun.</p></div><div class="cards">'
            + "".join(f'<a href="istatistik.html#{i}"><h3>{h}</h3><p>{p}</p><div class="mc" aria-hidden="true">{g}</div><small>{s}</small></a>' for i, h, p, g, s in K)
            + '</div><div class="act"><a class="all" href="istatistik.html">Tüm istatistikleri aç</a><a href="arsiv.html">Puanladığı bütün filmler</a></div></section>')


def bitenler(V, page):
    """Izleme listelerindeki filmlerden izlenenler: gunluk kaydi -> [ad, tarih]"""
    F = [(x[0], x[1]) for x in json.loads(re.search(r"const F=(\[.*?\]),DM=", page, re.S)[1])] + [(x["f"][0], x["f"][1]) for x in load("veri/eklenen.json", {"ekle": []})["ekle"]]
    B = load("veri/biten.json", {})
    for g in V.G:
        if g.get("g") and g["d"] > "2026-12-31" and g["g"] not in B and any(norm(n) == norm(g["n"]) and abs(y - g["y"]) <= 1 for n, y in F):
            B[g["g"]] = [g["n"], g["d"]]
    var = {g.get("g") for g in V.G}
    return {k: v for k, v in B.items() if k in var}


def yil(V, B):
    y, once = V.yil, V.yil - 1
    film = lambda x: f'<li><a href="{e(V.bag(x))}">{afis(x)}<b>{e(x["n"])}</b><small><b>{bir(x["r"])}</b></small></a></li>'
    n = len(V.Y[y])
    if not n:
        ust = "<p>Yılın ilk filmi henüz günlüğe girmedi. Girdiğinde bu bölüm kendiliğinden dolacak.</p></div>"
    else:
        r = [g["r"] for g in V.Y[y] if g["r"] is not None]
        b = [x[0] for x in sorted(B.values(), key=lambda x: x[1]) if x[1][:4] == str(y)]
        b = list(dict.fromkeys(b))
        t = f"{n} film izledi" + (f", ortalama puanı {iki(sum(r) / len(r))}." if len(r) > 1 else ".")
        if b:
            t += f" İzleme listelerinden {len(b)} film bitirdi: {ve(map(e, b))}." if len(b) <= 6 else f" İzleme listelerinden {len(b)} film bitirdi, son üçü {ve(map(e, b[-3:]))}."
        en = enler(V, y, 3.5)[:6]
        ust = f"<p>{t}</p></div>" + (f'<h3>{"Yılın en iyileri" if n >= 10 else "Şimdilik en iyileri"}</h3><ul class="pg6">{"".join(map(film, en))}</ul>' if en else "")
    en = enler(V, once, 4.5)[:9]
    dort = sum(x["r"] == 4.5 for x in enler(V, once, 4.5))
    SAYI = dict(enumerate("sıfır bir iki üç dört beş altı yedi sekiz dokuz on".split()))
    alt = yil_ozeti(V, once, False) + (f" 4,5 alan {SAYI.get(dort, dort)} film daha var." if dort and enler(V, once, 5) else "")
    return (f'<section id="yil" class="w"><div class="hd"><h2>{y}{DE[str(y)[-1]]} izledikleri</h2>{ust}'
            + (f'<div class="hd"><h3>{once}{IN[str(once)[-1]]} en iyileri</h3><p>{alt}</p></div><ul class="pg6 pg9">{"".join(map(film, en))}</ul>' if en else "") + "</section>")


def degistir(page, kalip, yeni):
    page, n = re.subn(kalip, lambda _: yeni, page, count=1, flags=re.S)
    assert n == 1, kalip
    return page


def yaz(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    bugun = os.environ.get("BUGUN")
    V = Veri(datetime.date.fromisoformat(bugun) if bugun else None)
    stat = sayfa(V)
    page = open("index.html", encoding="utf-8").read()
    B = bitenler(V, page)
    page = degistir(page, r'<section id="istatistik" .*?</section>', kartlar(V))
    page = degistir(page, r'<section id="yil" .*?</section>', yil(V, B))
    page = degistir(page, r'<a href="#yil">\d+</a>', f'<a href="#yil">{V.yil}</a>')
    yaz("istatistik.html", stat)
    yaz("index.html", page)
    yaz("veri/biten.json", json.dumps(B, ensure_ascii=False, indent=0))
    yaz("veri/gozden.json", json.dumps({"temasiz": V.temasiz, "yorum": V.yorum}, ensure_ascii=False, indent=0))
    print(f"istatistik: {len(V.R)} puan, ortalama {iki(V.OM)}, {V.yil} yılında {len(V.Y[V.yil])} film. Temasız: {len(V.temasiz)}. Düşen yorum: " + ("; ".join(V.yorum) or "yok"))


if __name__ == "__main__":
    main()
