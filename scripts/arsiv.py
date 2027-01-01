"""Puanlanan butun filmlerden arsiv.html sayfasini uretir (_arsiv/sablon.html). Ag baglantisi ve anahtar gerekmez."""
import collections
import json

from analiz import e, load, norm, veri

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
SIRA = {c: i for i, c in enumerate("abcçdefgğhıijklmnoöpqrsştuüvwxyz")}


def ulkeler(t, dil):
    """Filmin sayildigi ulkeler. Turkce cekilmis ortak yapim yalnizca Turkiye'de sayilir, digerleri her ulkede."""
    c = list(dict.fromkeys("RU" if u == "SU" else u for u in t.get("c", [])))
    return ["TR"] if "TR" in c and dil == "tr" else c


def main():
    puan, bilgi, _, link = veri()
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
        rows.append([x[0], yil, x[2], adres, yon, " ".join(c), t.get("p", ""), analiz.get((x[0], x[1]), ""), yerli, oteki])
    if eksik:
        print("UYARI, adı bilinmeyen ülke kodu:", ", ".join(sorted(eksik)))
    rows.sort(key=lambda r: (-r[2], r[0]))
    opt = lambda v, t: f'<option value="{v}">{e(t)}</option>'
    page = open("_arsiv/sablon.html", encoding="utf-8").read()
    son = lambda d: "'" + {0: "lar", 1: "ler"}[(d % 100) in (20, 50, 70, 80) or d == 2000]
    for mark, text in (("<!--PUANLAR-->", "".join(opt(f"{i / 2:g}", f"{i / 2:.1f}".replace(".", ",")) for i in range(10, -1, -1))),
                       ("<!--DONEMLER-->", "".join(opt(d, f"{d}{son(d)}") for d in sorted(donem, reverse=True))),
                       ("<!--ULKELER-->", "".join(opt(u, ULKE[u]) for u in sorted(ulke, key=lambda u: [SIRA.get(h, -1) for h in ULKE[u].replace("I", "ı").replace("İ", "i").lower()]))),
                       ("/*VERI*/[]", json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))):
        assert page.count(mark) == 1, mark
        page = page.replace(mark, text)
    with open("arsiv.html", "w", encoding="utf-8") as f:
        f.write(page)
    print(f"arsiv.html: {len(rows)} film, {len(ulke)} ülke")


if __name__ == "__main__":
    main()
