"""veri/puanlar.json'daki filmler icin TMDB'den tur, ulke, sure, yonetmen ve genel puan toplar."""
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
from afisler import KEY, director_ok, get, norm

OUT = "veri/tmdb.json"
DUZELT = "veri/duzelt.json"  # elle dogrulanmis eslesmeler: anahtar -> [tur, TMDB numarasi, istege bagli ulkeler]
AD = {
    "Andrei Zvyagintsev": "Andrey Zvyagintsev",
    "Grigoriy Chukhray": "Grigori Chukhray",
    "Fatih Akin": "Fatih Akın",
    "Inan Temelkuran": "İnan Temelkuran",
    "Ipek Sorak": "İpek Sorak",
    "Orhan Eskikoy": "Orhan Eskiköy",
    "Ozgur Dogan": "Özgür Doğan",
    "Sedat Yilmaz": "Sedat Yılmaz",
    "Tufan Tastan": "Tufan Taştan",
    "Mustafa Kenan Aybasti": "Mustafa Kenan Aybastı",
    "Tunç Sahin": "Tunç Şahin",
    "Çagla Zencirci": "Çağla Zencirci",
    "Michael Onder": "Michael Önder"
}  # TMDB yazimi -> sitedeki tek yazim


def candidates(title, year, kind, loose=False):
    seen, date = set(), "release_date" if kind == "movie" else "first_air_date"
    exact = {"primary_release_year": year} if kind == "movie" else {"first_air_date_year": year}
    for params in (exact, {}):
        for hit in get(f"/search/{kind}", query=title, include_adult="false", **params).get("results", [])[:10]:
            released = (hit.get(date) or "")[:4]
            if hit["id"] in seen or not released.isdigit():
                continue
            seen.add(hit["id"])
            gap = abs(int(released) - year)
            names = {norm(hit.get(k) or "") for k in ("title", "original_title", "name", "original_name")}
            same = norm(title) in names
            if gap > (2 if same else 1) and not (loose and same):
                continue
            yield (0 if same else 1, gap, -hit.get("vote_count", 0)), hit["id"]


def detail(kind, film_id):
    d = get(f"/{kind}/{film_id}", append_to_response="credits")
    crew = [c["name"] for c in d.get("credits", {}).get("crew", []) if c.get("job") == "Director"]
    runtime = d.get("runtime") or 0
    return {
        "id": film_id, "k": kind, "t": d.get("title") or d.get("name"),
        "y": int((d.get("release_date") or d.get("first_air_date") or "0")[:4] or 0),
        "g": [g["name"] for g in d.get("genres", [])],
        "c": d.get("origin_country") or [c["iso_3166_1"] for c in d.get("production_countries", [])],
        "pc": [c["iso_3166_1"] for c in d.get("production_countries", [])],
        "m": runtime, "d": [AD.get(n, n) for n in crew or [c["name"] for c in d.get("created_by", [])]],
        "va": d.get("vote_average") or 0, "vc": d.get("vote_count") or 0, "p": d.get("poster_path") or "",
    }, d.get("credits", {})


def look(film):
    title, year, _, _, slug, director = film
    best = None
    for kind in ("movie", "tv"):
        ranked = sorted(candidates(title, year, kind, bool(director)))
        for score, film_id in ranked[:5]:
            info, credits = detail(kind, film_id)
            if director and kind == "movie":
                if director_ok(director, credits):
                    return slug, {**info, "q": 0}
            elif score[0] == 0:
                return slug, {**info, "q": score[1]}
            if best is None:
                best = {**info, "q": 9}
    return slug, best


def collect(films, out):
    try:
        with open(out, encoding="utf-8") as f:
            known = json.load(f)
    except FileNotFoundError:
        known = {}
    with open(DUZELT, encoding="utf-8") as f:
        fix = json.load(f)
    todo = [f for f in films if f[4] not in known and f[4] not in fix]
    for f in films:
        want = fix.get(f[4])
        if want and ([known.get(f[4], {}).get(k) for k in ("k", "id")] != want[:2] or known[f[4]]["q"]
                     or len(want) > 2 and known[f[4]]["c"] != want[2]):
            known[f[4]] = {**detail(*want[:2])[0], **({"c": want[2]} if len(want) > 2 else {}), "q": 0}
    with ThreadPoolExecutor(8) as pool:
        for slug, info in pool.map(look, todo):
            if info:
                known[slug] = info
    with open(out, "w", encoding="utf-8") as f:
        json.dump(known, f, ensure_ascii=False, indent=0, sort_keys=True)
    missing = [f"{f[0]} ({f[1]})" for f in films if f[4] not in known]
    print(f"{out}: {len(films) - len(missing)}/{len(films)} yapim. Bulunamayan: " + "; ".join(missing))


def main():
    if not KEY:
        sys.exit("TMDB_API_KEY bulunamadi.")
    with open("veri/puanlar.json", encoding="utf-8") as f:
        collect(json.load(f), OUT)
    with open("veri/izleme.js", encoding="utf-8") as f:
        watch = json.loads(re.search(r"const F=(\[.*\]);", f.read(), re.S)[1])
    collect([[x[0], x[1], None, 0, x[10], x[2]] for x in watch], "veri/liste.json")


if __name__ == "__main__":
    main()
