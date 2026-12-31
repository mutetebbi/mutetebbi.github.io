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
    """4 ve ustu verilen filmlerin TMDB onerilerinden, izlenmemis ve listede olmayanlar."""
    seen = {info[f[4]]["id"] for f in rated if f[4] in info} | {x["id"] for x in watch.values()}
    loved = [(info[f[4]]["id"], f[0], f[2]) for f in rated if f[2] >= 4 and info.get(f[4], {}).get("k") == "movie"]
    score, why = collections.Counter(), collections.defaultdict(list)
    with ThreadPoolExecutor(8) as pool:
        pages = pool.map(lambda x: (x, get(f"/movie/{x[0]}/recommendations").get("results", [])), loved)
        for (_, name, rating), hits in pages:
            for h in hits:
                if h["id"] in seen or h.get("vote_count", 0) < 100:
                    continue
                score[h["id"]] += 2 if rating >= 4.5 else 1
                why[h["id"]].append([rating, name])
        top = [i for i, _ in score.most_common(260)]
        details = list(pool.map(lambda i: detail("movie", i)[0], top))
    save("veri/oneri.json", [{**d, "s": score[d["id"]], "w": sorted(why[d["id"]], reverse=True)[:3]} for d in details])
    print("oneri:", len(details))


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
