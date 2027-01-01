"""Puanlanan filmlerin ozgun ve Turkce adlarini TMDB'den toplar (puan arsivinde arama icin): veri/adlar.json

anahtar -> [ozgun ad, Turkce ad, ozgun dil, tur, TMDB numarasi]
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from afisler import KEY, get
from analiz import load, veri

OUT = "veri/adlar.json"


def ad(item):
    key, kind, film_id = item
    d = get(f"/{kind}/{film_id}", language="tr-TR")
    if not d.get("id"):
        return key, None
    return key, [d.get("original_title") or d.get("original_name") or "", d.get("title") or d.get("name") or "", d.get("original_language") or "", kind, film_id]


def main():
    if not KEY:
        sys.exit("TMDB_API_KEY bulunamadi.")
    puan, bilgi, _, _ = veri()
    known = load(OUT, {})
    todo = [(k, bilgi[k]["k"], bilgi[k]["id"]) for k in puan if k in bilgi and known.get(k, [])[3:] != [bilgi[k]["k"], bilgi[k]["id"]]]
    with ThreadPoolExecutor(8) as pool:
        known.update({k: v for k, v in pool.map(ad, todo) if v})
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(known, f, ensure_ascii=False, indent=0, sort_keys=True)
    print(f"{OUT}: {len(known)} ad, yeni {len(todo)}")


if __name__ == "__main__":
    main()
