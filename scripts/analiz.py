"""_analiz/filmler/*.md dosyalarindan analiz.html sayfasini uretir. Ag baglantisi ve anahtar gerekmez.

  python3 scripts/analiz.py             sayfayi yeniler
  python3 scripts/analiz.py --bekleyen  4,5 ve ustu puan almis, analizi olmayan filmleri yazar

Yazim kurallari: _analiz/KURALLAR.md
"""
import glob
import html
import json
import re
import sys
import unicodedata

from kontrol import onayli

e = html.escape
ESIK = 4.5
ZORUNLU = ("film", "tema", "etiket", "ozet")
ALANLAR = ZORUNLU + ("ad", "kaynak", "replik", "bitis", "hazirlik", "duzen", "kaynakca", "puan")
BOLUMLER = ("Anlatım", "Film analizi", "Hatırla")


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def norm(text):
    text = unicodedata.normalize("NFD", text.lower().replace("ı", "i"))
    return re.sub(r"\W+", " ", "".join(c for c in text if not unicodedata.combining(c))).strip()


def veri():
    """puanlar.json ile gunluk akisi birlestirir: puanlar, film bilgileri, izleme listesi, baglantilar."""
    puan = {x[4]: x for x in load("veri/puanlar.json", [])}
    bilgi = load("veri/tmdb.json", {})
    yeni = load("veri/yeni.json", {})
    link = {k: f"https://boxd.it/{k}" for k in puan}
    by_id = {(v["k"], v["id"]): k for k, v in bilgi.items() if v.get("q") != 9 and k in puan}
    by_name = {}
    for k, x in puan.items():
        by_name.setdefault(norm(x[0]), []).append(k)
    for x in sorted(load("son.json", []), key=lambda x: (x["d"], x["g"])):
        if not x["r"]:
            continue
        kind, film_id = x.get("k", "movie"), x.get("i")
        key = by_id.get((kind, film_id))
        if not key or abs(puan[key][1] - x["y"]) > 2:
            key = next((k for k in by_name.get(norm(x["n"]), []) if abs(puan[k][1] - x["y"]) <= 1), None)
        if key:
            puan[key] = [*puan[key][:2], x["r"], *puan[key][3:]]
        elif film_id:
            key, info = f"tmdb-{film_id}", yeni.get(f"{kind}-{film_id}")
            if not info:
                continue
            puan[key] = [x["n"], x["y"], x["r"], int(x["l"]), key, ", ".join(info["d"][:2])]
            bilgi[key], link[key], by_id[(kind, film_id)] = info, x["u"], key
    liste = {k: dict(v, u=f"https://boxd.it/{k}") for k, v in load("veri/liste.json", {}).items()}
    ek = load("veri/eklenen.json", {"ekle": [], "cikar": []})
    for x in ek["ekle"]:
        liste[x["f"][10]] = {"y": x["f"][1], "t": x["f"][0], "d": x["d"], "u": x["f"][14]}
    for k in ek["cikar"]:
        liste.pop(k, None)
    seen = {norm(x[0]) + str(x[1]) for x in puan.values()}
    liste = {k: v for k, v in liste.items() if norm(v["t"]) + str(v["y"]) not in seen}
    return puan, bilgi, liste, link


def oku(path, puan, bilgi, tema, etiket):
    head, _, body = open(path, encoding="utf-8").read().strip().partition("\n\n")
    d, err = {}, []
    for line in head.split("\n"):
        k, sep, v = line.partition(":")
        if not sep or k.strip() not in ALANLAR:
            err.append(f"tanınmayan satır: {line[:60]}")
        else:
            d[k.strip()] = v.strip()
    err += [f"eksik alan: {k}" for k in ZORUNLU if not d.get(k)]
    if err:
        return None, err
    d["s"] = d["film"].split("|")[0].strip()
    d["tema"] = [k.strip() for k in d["tema"].split(",") if k.strip()]
    d["etiket"] = [k.strip() for k in d["etiket"].split(",") if k.strip()]
    d["g"] = [i for i, words in enumerate(tema.values()) if set(d["tema"]) & set(words)]
    if d["s"] not in puan or d["s"] not in bilgi:
        err.append(f"film kaydı bulunamadı: {d['s']}")
    if not d["g"]:
        err.append("temalardan en az biri temalar.json içindeki kelimelerden olmalı")
    if set(d["etiket"]) - set(etiket):
        err.append(f"listede olmayan etiket: {', '.join(set(d['etiket']) - set(etiket))}")
    if d.get("replik"):
        d["replik"] = [x.strip() for x in d["replik"].split("|")]
        if len(d["replik"]) != 3 or not d["replik"][2] or not (d["replik"][0] or d["replik"][1]):
            err.append("replik biçimi: özgün | çeviri | söyleyen")
        elif not d["replik"][0] and "TR" not in bilgi.get(d["s"], {}).get("c", []):
            err.append("repliğin özgün dildeki cümlesi yok")
        elif d["replik"][0] and not d["replik"][1]:
            err.append("repliğin Türkçesi yok")
        elif max(len(x.split()) for x in d["replik"][:2]) > 18:
            err.append("replik çok uzun, tek kısa cümle olmalı")
    out, liste = [], False
    for line in filter(None, (x.strip() for x in body.split("\n"))):
        tag = next((t for p, t in (("### ", "h4"), ("## ", "h3"), ("- ", "li"), ("> ", "p")) if line.startswith(p)), None)
        if not tag:
            err.append(f"madde ya da başlık olmayan satır: {line[:60]}")
            continue
        if (tag == "li") != liste:
            out.append("<ul>" if tag == "li" else "</ul>")
            liste = tag == "li"
        out.append(f"<{tag}>{e(line.split(' ', 1)[1])}</{tag}>")
    d["govde"] = "".join(out) + ("</ul>" if liste else "")
    if d.get("duzen") == "yeni" and re.search(r"<li>[^:<]*</li>", d["govde"].partition("<h3>Hatırla</h3>")[2]):
        err.append("Hatırla maddeleri 'anahtar: bilgi' biçiminde olmalı")
    if d.get("duzen") == "yeni" and not err:
        kart = re.search(r"<li>Yönetmen: (.*?)</li>", d["govde"])
        if not kart:
            err.append("Hatırla kartı 'Yönetmen' satırıyla başlamalı")
        else:
            kunye = html.unescape(kart[1])
            for who in bilgi[d["s"]]["d"][:2]:
                if norm(who).split()[-1] not in norm(kunye):
                    err.append(f"yönetmen TMDB kaydıyla uyuşmuyor: {who}")
            yil = re.search(r"(?:19|20)\d\d", kunye)
            if not yil or abs(int(yil[0]) - puan[d["s"]][1]) > 1:
                err.append(f"yapım yılı uyuşmuyor, beklenen {puan[d['s']][1]}")
        if not d.get("kaynakca"):
            err.append("kaynakca alanı eksik")
    err += [f"eksik bölüm: {b}" for b in BOLUMLER if f"<h3>{b}</h3>" not in d["govde"]]
    return d, err


def slug(name):
    s = unicodedata.normalize("NFD", name.replace("'", "").replace("ı", "i")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"^(?=\d)", "film-", re.sub(r"[^a-z0-9]+", "-", s).strip("-")) or "film"


def bekleyen(puan, var):
    return sorted((x for k, x in puan.items() if x[2] >= ESIK and k not in var), key=lambda x: x[0])


def main():
    puan, bilgi, liste, link = veri()
    sozluk = load("_analiz/temalar.json", {})
    tema, etiket = sozluk["temalar"], sozluk["etiketler"]
    an, hata = {}, []
    for path in sorted(glob.glob("_analiz/filmler/*.md")):
        d, err = oku(path, puan, bilgi, tema, etiket)
        if d and not err and d.get("duzen") == "yeni" and not onayli(path):
            err = ["kontrol onayı yok ya da metin onaydan sonra değişmiş (_analiz/KONTROL.md)"]
        hata += [f"{path}: {x}" for x in err]
        if d and not err:
            if puan[d["s"]][2] >= ESIK:
                an[d["s"]] = d
                if puan[d["s"]][2] == 5:
                    d["etiket"].append("5 yıldız")
    bekle = bekleyen(puan, an)
    if "--bekleyen" in sys.argv:
        for x in bekle:
            t = bilgi.get(x[4], {})
            print(f"{x[4]} | {x[0]} | {x[1]} | puan {x[2]} | {', '.join(t.get('d', [])[:2])} | {link[x[4]]}")
        print(f"{len(bekle)} film analiz bekliyor." if bekle else "Bekleyen analiz yok.")
        if not hata:
            return
    if hata:
        sys.exit("HATA\n" + "\n".join(hata))

    order = sorted(an, key=lambda s: (puan[s][1], puan[s][0]))
    ids, used = {}, set()
    for s in order:
        i = slug(puan[s][0])
        ids[s] = i if i not in used else f"{i}-{puan[s][1]}"
        used.add(ids[s])
    img = lambda s: f'<img class="po" loading="lazy" alt="{e(puan[s][0])} afişi" src="https://image.tmdb.org/t/p/w342{bilgi[s]["p"]}">'
    sub = lambda s: f'{", ".join(bilgi[s]["d"][:2])}, {puan[s][1]}'
    card = lambda s: f'<a href="#{ids[s]}">{img(s)}<b>{e(puan[s][0])}</b><small>{e(sub(s))}</small></a>'
    items = lambda L: "".join(f"<li>{x}</li>" for x in L)

    def benzer(s):
        a, g = set(an[s]["tema"]), set(an[s]["g"])
        return sorted((x for x in order if x != s), key=lambda x: (-3 * len(a & set(an[x]["tema"])) - len(g & set(an[x]["g"])) + 2 * (puan[x][5] == puan[s][5]), abs(puan[x][1] - puan[s][1])))[:3]

    def replik(d):
        if not d.get("replik"):
            return ""
        o, t, w = d["replik"]
        m = re.match(r"\[([a-z]{2})\] (.+)", o)  # ozgun cumle Ingilizce degilse basinda dil kodu olur: [fr] Tu n'as rien vu
        dil, o = m.groups() if m else ("en", o)
        return (f'<figure class="rq"><blockquote>{e(t)}</blockquote><figcaption>' + (f'<i lang="{dil}">{e(o)}</i>' if o and o != t else "")
                + f'<b>{e(w)}</b></figcaption></figure>')

    def yonetmen(s):
        who = set(bilgi[s]["d"][:2])
        seen = sorted((x for x in puan.values() if x[4] != s and who & set(bilgi.get(x[4], {}).get("d", [])[:2])), key=lambda x: (-x[2], x[1]))
        wait = sorted((v["y"], v["t"], k) for k, v in liste.items() if who & set(v["d"][:2]) and k not in puan)
        if not seen and not wait:
            return ""
        a = lambda k, n: f'<a href="#{ids[k]}">{e(n)}</a>' if k in ids else f'<a href="{e(link.get(k) or liste[k]["u"])}">{e(n)}</a>'
        out = f'<div class="oy"><h3>{e(" ve ".join(bilgi[s]["d"][:2]))} filmleri</h3>'
        if seen:
            out += "<p>Mütetebbi'nin puanladıkları: " + ", ".join(f"{a(x[4], x[0])} ({f'{x[2]:g}'.replace('.', ',')})" for x in seen) + ".</p>"
        if wait:
            out += "<p>İzleme listesinde: " + ", ".join(a(k, n) for _, n, k in wait) + ".</p>"
        return out + "</div>"

    def metin(s, d, end, src):
        alt = f'<p class="src">{src} <a href="{e(link[s])}">Letterboxd sayfası</a></p></div>'
        if d.get("duzen") != "yeni":
            return replik(d) + f'<div class="ft">{d["govde"]}<h3>Özet</h3><p>{e(d["ozet"])}</p>{end}{alt}'
        sonra = ids[s] in sozluk.get('replik_uyaridan_sonra', [])  # sonu acik eden replik uyarinin altina iner
        # Hatirla: "anahtar: bilgi" maddeleri iki sutunlu karta donusur
        once, _, kart = d["govde"].partition("<h3>Hatırla</h3><ul>")
        govde = once + '<h3>Hatırla</h3><dl class="hatir">' + re.sub(r"<li>([^:<]+): (.*?)</li>", r"<div><dt>\1</dt><dd>\2</dd></div>", kart).replace("</ul>", "</dl>", 1)
        # yeni duzen: once ozet, sonu acik eden bolumler uyaridan sonra
        kay = [x.split(" | ") for x in d.get("kaynakca", "").split(" ; ") if x]
        kaynak = '<p class="src">Yararlanılan kaynaklar: ' + ", ".join(f'<a href="{e(u.strip())}">{e(t.strip())}</a>' for t, u in kay) + ".</p>" if kay else ""
        puan_ = f'<div class="np"><h3>Neden {puan[s][2]:g} yıldız?</h3><p>{e(d["puan"])}</p></div>'.replace("4.5", "4,5") if d.get("puan") else ""
        return (f'<div class="ft gi"><p>{e(d["ozet"])}</p></div>' + ("" if sonra else replik(d)) + puan_
                + f'<div class="ft uz"><p class="sp"><b>Buradan sonrası filmin sonunu açık eder.</b></p>' + (replik(d) if sonra else "") + f'{govde}{end}{kaynak}{alt}')

    def makale(i, s):
        d, p, n = an[s], order[i - 1], order[(i + 1) % len(order)]
        ad = e(puan[s][0]) + (f' <span lang="tr">({e(d["ad"])})</span>' if d.get("ad") and d["ad"] != puan[s][0] else "")
        end = ""
        if d.get("bitis"):
            t, w = (x.strip() for x in d["bitis"].split("|"))
            end = f'<p class="pk">“{e(t)}” <span>{e(w)}</span></p>'
        src = d.get("hazirlik") or "Bu analiz Claude yardımıyla hazırlandı."
        return (f'<article class="fa" id="{ids[s]}" tabindex="-1"><header class="fh">{img(s)}<div><h2>{ad}</h2><p>{e(sub(s))}</p>'
                + '<ul class="kw" aria-label="Tema kelimeleri">' + items(f'<button type="button" data-k="{e(k)}">{e(k)}</button>' for k in d["tema"])
                + '</ul><ul class="kw et" aria-label="Etiketler">' + items(f'<button type="button" data-e="{etiket.index(t)}">{e(t)}</button>' for t in d["etiket"]) + "</ul>"
                + (f'<p class="ks">Kaynak: {e(d["kaynak"])}</p>' if d.get("kaynak") else "") + "</div></header>" + metin(s, d, end, src) + yonetmen(s)
                + '<div class="rl"><h3>Benzer temalı filmler</h3><div>' + "".join(card(x) for x in benzer(s))
                + f'</div></div><nav class="pn2" aria-label="Diğer analizler"><a href="#{ids[p]}">Önceki: {e(puan[p][0])}</a><a href="#liste">Tüm filmler</a><a href="#{ids[n]}">Sonraki: {e(puan[n][0])}</a></nav></article>')

    def satir(s):
        d = an[s]
        ara = " ".join([puan[s][0], d.get("ad", ""), sub(s), ", ".join(d["tema"]), ", ".join(d["etiket"]), d.get("kaynak", "")])
        return f'<li data-g="{" ".join(map(str, d["g"]))}" data-s="{e(ara)}" data-e="{" ".join(str(etiket.index(t)) for t in d["etiket"])}">{card(s)}</li>'

    buyuk = lambda t: ("İ" if t[0] == "i" else t[0].upper()) + t[1:]
    page = open("_analiz/sablon.html", encoding="utf-8").read()
    for mark, text in (("LISTE", "".join(map(satir, order))), ("TEMALAR", "".join(f'<option value="{i}">{t}</option>' for i, t in enumerate(tema))),
                       ("ETIKETLER", "".join(f'<option value="{i}">{buyuk(t)}</option>' for i, t in enumerate(etiket))),
                       ("ANALIZLER", "".join(makale(i, s) for i, s in enumerate(order)))):
        page = page.replace(f"<!--{mark}-->", text)
    with open("analiz.html", "w", encoding="utf-8") as f:
        f.write(page)
    with open("veri/analizler.json", "w", encoding="utf-8") as f:
        json.dump([[puan[s][0], puan[s][1], ids[s]] for s in order], f, ensure_ascii=False, separators=(",", ":"))
    print(f"analiz.html: {len(an)} film. Bekleyen: " + (", ".join(x[0] for x in bekle) or "yok"))


if __name__ == "__main__":
    main()
