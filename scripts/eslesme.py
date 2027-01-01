import json, sys, os
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from afisler import get, norm, director_ok
P = json.load(open("veri/puanlar.json")); T = json.load(open("veri/tmdb.json"))
def one(x):
    name, year, key, want = x[0], x[1], x[4], x[5]
    v = T[key]; cur = get(f"/{v['k']}/{v['id']}", language="tr-TR", append_to_response="external_ids")
    out = {"tr": cur.get("title") or cur.get("name"), "o": cur.get("original_title") or cur.get("original_name"), "l": cur.get("original_language"), "a": []}
    if want and v["q"] != 9 and director_ok(want, {"crew": [{"name": d, "job": "Director"} for d in v["d"]]}):
        return key, out
    seen = {}
    for kind in ("movie", "tv"):
        date, yk = ("release_date", "primary_release_year") if kind == "movie" else ("first_air_date", "first_air_date_year")
        for params in [{yk: year}, {yk: year - 1}, {yk: year + 1}, {}]:
            for h in get(f"/search/{kind}", query=name, include_adult="false", **params).get("results", [])[:20]:
                y = (h.get(date) or "")[:4]
                if not y.isdigit() or abs(int(y) - year) > 2 or (kind, h["id"]) in seen: continue
                names = [h.get(k) or "" for k in ("title", "original_title", "name", "original_name")]
                same = norm(name) in {norm(n) for n in names}
                if not same and abs(int(y) - year) > 1: continue
                seen[kind, h["id"]] = [kind, h["id"], h.get("title") or h.get("name"), h.get("original_title") or h.get("original_name"), int(y), h.get("vote_count", 0), h.get("original_language"), int(same)]
    others = sorted((a for a in seen.values() if a[1] != v["id"] and (a[7] or a[5] > 0)), key=lambda a: (-a[7], -a[5]))[:6]
    me = seen.get((v["k"], v["id"]))
    for a in others:
        c = get(f"/{a[0]}/{a[1]}", append_to_response="credits")
        a.append([q["name"] for q in c.get("credits", {}).get("crew", []) if q.get("job") == "Director"] or [q["name"] for q in c.get("created_by", [])]); a.append(c.get("origin_country"))
    out["a"] = others; out["me"] = me
    return key, out
with ThreadPoolExecutor(12) as pool: R = dict(pool.map(one, P))
json.dump(R, open("veri/eslesme.json", "w"), ensure_ascii=False, indent=0, sort_keys=True); print(len(R))
