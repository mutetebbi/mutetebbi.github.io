"""Aylik ek veriler: donemlerin populerleri, benzer film onerileri ve genel puan gecmisi."""
import collections
import datetime
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))
from afisler import KEY, get
from zengin import detail


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))


def popular():
    """Her on yilin TMDB'de en cok oy almis 100 filmi."""
    jobs = [(d, p) for d in range(1930, 2030, 10) for p in range(1, 6)]

    def page(job):
        decade, number = job
        return decade, number, get(
            "/discover/movie", sort_by="vote_count.desc", page=number, include_adult="false",
            **{"primary_release_date.gte": f"{decade}-01-01", "primary_release_date.lte": f"{decade + 9}-12-31"},
        ).get("results", [])

    out = collections.defaultdict(list)
    with ThreadPoolExecutor(6) as pool:
        for decade, _, hits in sorted(pool.map(page, jobs), key=lambda x: x[:2]):
            for h in hits:
                out[decade].append([h["id"], h["title"], int(h["release_date"][:4]), h.get("poster_path") or "", h["genre_ids"]])
    save("veri/populer.json", out)
    print("populer:", {k: len(v) for k, v in out.items()})


def suggest(rated, info, watch):
    """Izlenmemis ve listede olmayan adaylar: sevilen yonetmenlerin filmleri ve yuksek puanli filmler."""
    seen = {info[f[4]]["id"] for f in rated if f[4] in info} | {x["id"] for x in watch.values()}
    by = collections.defaultdict(list)
    for f in rated:
        for name in info.get(f[4], {}).get("d", [])[:1]:
            by[name].append((f[2], info[f[4]]["id"]))
    pool_ids = set()
    loved = [(n, v) for n, v in by.items() if (len(v) > 1 and sum(r for r, _ in v) / len(v) >= 3.8) or max(v)[0] >= 4.5]

    def filmography(item):
        name, films = item
        crew = get(f"/movie/{max(films)[1]}/credits").get("crew", [])
        person = next((c["id"] for c in crew if c.get("job") == "Director" and c["name"] == name), None)
        if not person:
            return []
        return [c["id"] for c in get(f"/person/{person}/movie_credits").get("crew", [])
                if c.get("job") == "Director" and c.get("vote_count", 0) >= 40]

    def acclaimed(job):
        start, end, page = job
        return [h["id"] for h in get(
            "/discover/movie", sort_by="vote_average.desc", page=page, include_adult="false",
            **{"vote_count.gte": 150, "primary_release_date.gte": f"{start}-01-01", "primary_release_date.lte": f"{end}-12-31"},
        ).get("results", [])]

    def essential(film):
        """Film akimlarinin temel filmleri (veri/akim_ek.json: [ad, yil, yonetmen])."""
        title, year, director = film
        for h in get("/search/movie", query=title, primary_release_year=year).get("results", [])[:5]:
            crew = get(f"/movie/{h['id']}/credits").get("crew", [])
            if any(c.get("job") == "Director" and c["name"].split()[-1] == director.split()[-1] for c in crew):
                return [h["id"]]
        print("akim filmi bulunamadi:", title, year)
        return []

    eras = [(1920, 1949), (1950, 1959), (1960, 1969), (1970, 1979), (1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2020, 2029)]
    with ThreadPoolExecutor(8) as pool:
        for ids in pool.map(filmography, loved):
            pool_ids.update(ids)
        for ids in pool.map(acclaimed, [(a, b, p) for a, b in eras for p in range(1, 6)]):
            pool_ids.update(ids)
        for found in pool.map(essential, load("veri/akim_ek.json", [])):
            pool_ids.update(found)
        details = list(pool.map(lambda i: detail("movie", i)[0], sorted(pool_ids - seen)))
    details = [d for d in details if d["m"] >= 60]
    save("veri/oneri.json", details)
    print("oneri:", len(loved), "yonetmen,", len(details), "aday")


def history(info, watch):
    """Genel puanin aylik kaydi (en az 100 oy almis filmler)."""
    log = load("veri/gecmis.json", {"t": [], "v": {}})
    today = datetime.date.today().isoformat()
    if log["t"] and log["t"][-1][:7] == today[:7]:
        print("gecmis: bu ay zaten kaydedildi")
        return
    ids = sorted({x["id"] for x in [*info.values(), *watch.values()] if x["k"] == "movie" and x["vc"] >= 100})
    with ThreadPoolExecutor(8) as pool:
        rows = list(pool.map(lambda i: (i, get(f"/movie/{i}").get("vote_average")), ids))
    for film_id, value in rows:
        past = log["v"].setdefault(str(film_id), [None] * len(log["t"]))
        past.append(value)
    log["t"].append(today)
    for past in log["v"].values():
        past.extend([None] * (len(log["t"]) - len(past)))
    save("veri/gecmis.json", log)
    print("gecmis:", today, len(rows))


def main():
    if not KEY:
        sys.exit("TMDB_API_KEY bulunamadi.")
    rated, info, watch = load("veri/puanlar.json", []), load("veri/tmdb.json", {}), load("veri/liste.json", {})
    popular()
    suggest(rated, info, watch)
    history(info, watch)


if __name__ == "__main__":
    main()
