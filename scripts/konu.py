"""Puanlanan filmlerin TMDB'deki konu kelimelerini ve uyarlama bilgisini toplar (veri/konu.json).

Her kayit: {"id", "k": tur, "a": konu kelimeleri, "w": yazim gorevleri (Novel, Theatre Play...)}.
OZET=1 verilirse film ozetleri yalnizca is gunlugune yazilir, depoya girmez.
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from afisler import KEY, get
from analiz import load, veri

OUT = "veri/konu.json"


def bak(kind, film_id):
    d = get(f"/{kind}/{film_id}", append_to_response="keywords,credits")
    kw = d.get("keywords", {})
    return {"id": film_id, "k": kind, "a": sorted(x["name"] for x in kw.get("keywords") or kw.get("results") or []),
            "w": sorted({c["job"] for c in d.get("credits", {}).get("crew", []) if c.get("department") == "Writing"})}, d


def main():
    if not KEY:
        sys.exit("TMDB_API_KEY bulunamadi.")
    puan, bilgi, _, _ = veri()
    eski, ozet = load(OUT, {}), os.environ.get("OZET")
    is_ = [(k, bilgi[k]["k"], bilgi[k]["id"]) for k in puan if k in bilgi]
    yeni = {k: eski[k] for k, t, i in is_ if k in eski and [eski[k]["k"], eski[k]["id"]] == [t, i]}
    todo = [x for x in is_ if ozet or x[0] not in yeni]
    with ThreadPoolExecutor(8) as pool:
        for (k, *_), (x, d) in zip(todo, pool.map(lambda x: bak(*x[1:]), todo)):
            yeni[k] = x
            if ozet:
                print("OZET", json.dumps([k, d.get("overview", "")], ensure_ascii=False))
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(f"{json.dumps(k)}:{json.dumps(yeni[k], ensure_ascii=False, separators=(',', ':'))}" for k in sorted(yeni)) + "\n}\n")
    print(f"{OUT}: {len(yeni)}/{len(puan)} film, {len(todo)} yeni")


if __name__ == "__main__":
    main()
