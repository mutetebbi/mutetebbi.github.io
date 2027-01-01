"""Puanlanan butun filmlerden arsiv.html sayfasini uretir (_arsiv/sablon.html). Ag baglantisi ve anahtar gerekmez.

Tema ve etiketler: analizi olan filmde _analiz/filmler/*.md, digerlerinde elle hazirlanan _arsiv/konular.json
({anahtar: [temalar, etiketler]}). Orada olmayan yeni filmin temasi bos kalir, etiketleri veri/konu.json kelimelerinden gelir.
Istatistikler de ayni listeyi kullanir.
"""
import collections
import glob
import json

from analiz import e, load, norm, oku, veri

ULKE = {"US": "ABD", "TR": "Türkiye", "FR": "Fransa", "GB": "Britanya", "DE": "Almanya", "IT": "İtalya", "ES": "İspanya", "BE": "Belçika", "SE": "İsveç", "JP": "Japonya",
        "CA": "Kanada", "GR": "Yunanistan", "IR": "İran", "DK": "Danimarka", "PL": "Polonya", "CH": "İsviçre", "FI": "Finlandiya", "AR": "Arjantin", "NL": "Hollanda", "IN": "Hindistan",
        "RU": "Rusya ve SSCB", "IE": "İrlanda", "AT": "Avusturya", "MX": "Meksika", "BR": "Brezilya", "AU": "Avustralya", "YU": "Yugoslavya", "NO": "Norveç", "IL": "İsrail",
        "HU": "Macaristan", "CZ": "Çekya", "XC": "Çekoslovakya", "SK": "Slovakya", "KR": "Güney Kore", "RO": "Romanya", "BG": "Bulgaristan", "MK": "Kuzey Makedonya", "IS": "İzlanda", "HK": "Hong Kong",
        "LU": "Lüksemburg", "BA": "Bosna-Hersek", "RS": "Sırbistan", "CS": "Sırbistan-Karadağ", "ME": "Karadağ", "NZ": "Yeni Zelanda", "GE": "Gürcistan", "CL": "Şili", "CU": "Küba", "CN": "Çin",
        "LB": "Lübnan", "UA": "Ukrayna", "BY": "Belarus", "HR": "Hırvatistan", "QA": "Katar", "KZ": "Kazakistan", "PT": "Portekiz", "TN": "Tunus", "GH": "Gana", "ZA": "Güney Afrika",
        "AM": "Ermenistan", "AE": "Birleşik Arap Emirlikleri", "SG": "Singapur", "CO": "Kolombiya", "KH": "Kamboçya", "UY": "Uruguay", "TH": "Tayland", "PR": "Porto Riko", "MZ": "Mozambik",
        "SI": "Slovenya", "DZ": "Cezayir", "TW": "Tayvan", "EG": "Mısır", "EE": "Estonya", "JO": "Ürdün", "CM": "Kamerun", "VE": "Venezuela", "MW": "Malavi", "CR": "Kosta Rika", "ID": "Endonezya",
        "LV": "Letonya", "LT": "Litvanya", "MA": "Fas", "MT": "Malta", "VN": "Vietnam", "PS": "Filistin", "SY": "Suriye", "IQ": "Irak", "AF": "Afganistan", "AZ": "Azerbaycan", "PE": "Peru",
        "BO": "Bolivya", "CY": "Kıbrıs", "AL": "Arnavutluk", "XK": "Kosova", "SN": "Senegal", "ML": "Mali", "NG": "Nijerya", "KE": "Kenya", "PH": "Filipinler", "MN": "Moğolistan", "SA": "Suudi Arabistan", "XG": "Doğu Almanya", "PK": "Pakistan", "BD": "Bangladeş", "LK": "Sri Lanka", "NI": "Nikaragua", "EC": "Ekvador", "PY": "Paraguay", "DO": "Dominik Cumhuriyeti", "SD": "Sudan", "ET": "Etiyopya", "UZ": "Özbekistan", "KG": "Kırgızistan", "MD": "Moldova", "MY": "Malezya", "NP": "Nepal", "BT": "Butan"}
# Letterboxd'da adas bir kayda puan verilmis diziler (site sahibi dogruladi): yil ve baglanti dizinin kendisinden.
ADAS = {"g9rm": (2011, "https://www.themoviedb.org/tv/42009"), "xMgQ": (2020, "https://www.themoviedb.org/tv/100897")}
AD_DUZELT = {"Üç maymun": "Üç Maymun"}
# Analizlerdeki etiketlerden butun arsivde guvenle bilinenler, sonra arsive ozgu olanlar
ETIKET = ["edebiyat uyarlaması", "tiyatro uyarlaması", "televizyon uyarlaması", "çizgi roman uyarlaması", "anı uyarlaması", "gerçek olay", "çocuk gözünden", "yol filmi", "tek mekân",
          "savaş", "hapishane filmi", "mahkeme filmi", "kara film", "komedi", "romantik komedi", "animasyon", "belgesel", "siyah beyaz"]
TUR = {"Comedy": "komedi", "Animation": "animasyon", "Documentary": "belgesel"}
KELIME = {"based on novel or book": "edebiyat uyarlaması", "based on short story": "edebiyat uyarlaması", "based on play or musical": "tiyatro uyarlaması", "based on tv series": "televizyon uyarlaması",
          "based on comic": "çizgi roman uyarlaması", "based on manga": "çizgi roman uyarlaması", "based on memoir or autobiography": "anı uyarlaması", "based on true story": "gerçek olay",
          "biography": "gerçek olay", "road movie": "yol filmi", "road trip": "yol filmi", "courtroom drama": "mahkeme filmi", "film noir": "kara film", "neo-noir": "kara film", "black and white": "siyah beyaz"}
SIRA = {c: i for i, c in enumerate("abcçdefgğhıijklmnoöpqrsştuüvwxyz")}


def ulkeler(t, dil):
    """Filmin sayildigi ulkeler. Turkce cekilmis ortak yapim yalnizca Turkiye'de sayilir, digerleri her ulkede."""
    c = list(dict.fromkeys("RU" if u == "SU" else u for u in t.get("c", [])))
    return ["TR"] if "TR" in c and dil == "tr" else c


def konular(puan, bilgi):
    """Her filmin tema ve etiketleri: anahtar -> (temalar, etiketler), sira listelerdeki gibi. Ikinci deger tema adlari, ucuncusu bakilmamis filmler."""
    sozluk, elle, konu = load("_analiz/temalar.json", {}), load("_arsiv/konular.json", {}), load("veri/konu.json", {})
    tema, md = list(sozluk["temalar"]), {}
    yanlis = {n for t, et in elle.values() for n in [*(set(t) - set(tema)), *(set(et) - set(ETIKET))]}
    assert not yanlis, f"_arsiv/konular.json içinde listede olmayan ad: {yanlis}"
    for path in glob.glob("_analiz/filmler/*.md"):
        d, _ = oku(path, puan, bilgi, sozluk["temalar"], sozluk["etiketler"])
        if d:
            md[d["s"]] = ([tema[i] for i in d["g"]], d["etiket"])
    out = {}
    for k in puan:
        if k in md:
            t, et = md[k]
        elif k in elle:
            t, et = elle[k]
        else:
            t, et = [], [KELIME[a] for a in konu.get(k, {}).get("a", []) if a in KELIME]
        et = {*et, *(TUR[g] for g in bilgi.get(k, {}).get("g", []) if g in TUR and (k, g) != ("hpbw", "Documentary"))}
        if "belgesel" in et:
            et.discard("gerçek olay")
        out[k] = [[n for n in liste if n in var] for liste, var in ((tema, t), (ETIKET, et))]
    return out, tema, [k for k in puan if k not in md and k not in elle]


def main():
    puan, bilgi, _, link = veri()
    konu, tema, _ = konular(puan, bilgi)
    sayi = lambda liste, var: " ".join(str(liste.index(n)) for n in var)
    adlar, analiz = load("veri/adlar.json", {}), {(a, y): i for a, y, i in load("veri/analizler.json", [])}
    rows, ulke, donem, eksik = [], collections.Counter(), set(), set()
    for k, x in puan.items():
        t = bilgi.get(k, {})
        yil, adres = ADAS.get(k, (x[1], link[k]))
        c = ulkeler(t, (adlar.get(k) or ["", "", ""])[2])
        eksik |= {u for u in c if u not in ULKE}
        c = [u for u in c if u in ULKE]
        ulke.update(c)
        donem.add(yil // 10 * 10)
        o, tr, dil = (adlar.get(k) or ["", "", ""])[:3] if t else ("", "", "")
        o, tr = AD_DUZELT.get(o, o), AD_DUZELT.get(tr, tr)
        o = tr if "TR" in c and norm(o) == norm(x[0]) else o
        yerli = o if "TR" in c and (dil == "tr" or c == ["TR"]) and norm(o) and norm(o) != norm(x[0]) else ""
        oteki = " ".join(dict.fromkeys(a for a in (o, tr) if a and a not in (x[0], yerli)))
        yon = ", ".join(t.get("d", [])[:3]) if t.get("k") != "tv" else "Dizi"
        rows.append([x[0], yil, x[2], adres, yon, " ".join(c), t.get("p", ""), analiz.get((x[0], x[1]), ""), yerli, oteki, sayi(tema, konu[k][0]), sayi(ETIKET, konu[k][1])])
    if eksik:
        print("UYARI, adı bilinmeyen ülke kodu:", ", ".join(sorted(eksik)))
    rows.sort(key=lambda r: (-r[2], r[0]))
    opt = lambda v, t: f'<option value="{v}">{e(t)}</option>'
    page = open("_arsiv/sablon.html", encoding="utf-8").read()
    son = lambda d: "'" + {0: "lar", 1: "ler"}[(d % 100) in (20, 50, 70, 80) or d == 2000]
    for mark, text in (("<!--PUANLAR-->", "".join(opt(f"{i / 2:g}", f"{i / 2:.1f}".replace(".", ",")) for i in range(10, -1, -1))),
                       ("<!--DONEMLER-->", "".join(opt(d, f"{d}{son(d)}") for d in sorted(donem, reverse=True))),
                       ("<!--ULKELER-->", "".join(opt(u, ULKE[u]) for u in sorted(ulke, key=lambda u: [SIRA.get(h, -1) for h in ULKE[u].replace("I", "ı").replace("İ", "i").lower()]))),
                       ("<!--TEMALAR-->", "".join(opt(i, t) for i, t in enumerate(tema))),
                       ("<!--ETIKETLER-->", "".join(opt(i, ("İ" if t[0] == "i" else t[0].upper()) + t[1:]) for i, t in enumerate(ETIKET))),
                       ("/*VERI*/[]", json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))):
        assert page.count(mark) == 1, mark
        page = page.replace(mark, text)
    with open("arsiv.html", "w", encoding="utf-8") as f:
        f.write(page)
    print(f"arsiv.html: {len(rows)} film, {len(ulke)} ülke, temasız {sum(not r[10] for r in rows)}")


if __name__ == "__main__":
    main()
