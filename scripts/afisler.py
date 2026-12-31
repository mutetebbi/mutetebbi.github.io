"""index.html icindeki film listesini okur, TMDB'den afis ve sure bulur, afisler.json yazar.

Anahtar yalnizca TMDB_API_KEY ortam degiskeninden okunur; dosyalara veya kayda yazilmaz.
"""
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

API = os.environ.get("TMDB_API_URL", "https://api.themoviedb.org/3")
KEY = os.environ.get("TMDB_API_KEY", "").strip()


def get(path, **params):
    headers = {"Accept": "application/json"}
    if KEY.startswith("ey"):
        headers["Authorization"] = "Bearer " + KEY
    else:
        params["api_key"] = KEY
    url = f"{API}{path}?{urllib.parse.urlencode(params)}"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as err:
            if err.code == 401:
                sys.exit("TMDB anahtari kabul edilmedi. TMDB_API_KEY degerini kontrol edin.")
            if err.code != 429 and err.code < 500:
                return {}
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(2 ** attempt)
    sys.exit("TMDB'ye ulasilamadi, daha sonra yeniden deneyin.")


def norm(text):
    text = unicodedata.normalize("NFD", text.lower().replace("ø", "o").replace("ł", "l"))
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in text if not unicodedata.combining(c))).strip()


def director_ok(wanted, credits):
    """Soyadlarindan biri eslesirse yonetmeni dogru say."""
    crew = " ".join(norm(c["name"]) for c in credits.get("crew", []) if c.get("job") == "Director").split()
    return any(word in crew for word in norm(wanted).split() if len(word) > 2)


def find(title, year, director):
    seen = set()
    for params in ({"primary_release_year": year}, {"year": year}, {}):
        for hit in get("/search/movie", query=title, include_adult="false", **params).get("results", [])[:6]:
            if hit["id"] in seen:
                continue
            seen.add(hit["id"])
            released = (hit.get("release_date") or "")[:4]
            near = released.isdigit() and abs(int(released) - year) <= 2
            # Gec gosterime giren filmlerde yil tutmayabilir: ad birebir ayniysa yonetmene bak.
            if not near and norm(title) not in (norm(hit.get("title", "")), norm(hit.get("original_title", ""))):
                continue
            film = get(f"/movie/{hit['id']}", append_to_response="credits")
            if director_ok(director, film.get("credits", {})):
                return film
    return None


def main():
    if not KEY:
        sys.exit("TMDB_API_KEY bulunamadi. Settings > Secrets and variables > Actions altina ekleyin.")
    page = open("index.html", encoding="utf-8").read()
    films = json.loads(re.search(r"const F=(\[.*?\]),DM=", page, re.S)[1])
    try:
        known = json.load(open("afisler.json", encoding="utf-8"))
    except FileNotFoundError:
        known = {}
    out, missing = {}, []
    for film in films:
        title, year, director, slug = film[0], film[1], film[2], film[10]
        if known.get(slug, {}).get("p"):
            out[slug] = known[slug]
            continue
        hit = find(title, year, director)
        if hit and hit.get("poster_path"):
            out[slug] = {"p": hit["poster_path"], "m": hit.get("runtime") or 0}
        else:
            missing.append(f"{title} ({year})")
    with open("afisler.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=0, sort_keys=True)
    print(f"{len(out)}/{len(films)} afis bulundu.")
    if missing:
        print("Bulunamayanlar:", "; ".join(missing))


if __name__ == "__main__":
    main()
