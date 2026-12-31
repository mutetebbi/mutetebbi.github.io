"""Letterboxd'un herkese acik RSS akisindan yeni izlenen filmleri okur, son.json'a ekler.

Akista yalnizca son kayitlar bulundugu icin eskiler son.json'da birikir.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

FEED = os.environ.get("FEED_URL", "https://letterboxd.com/mutetebbi/rss/")
API = os.environ.get("TMDB_API_URL", "https://api.themoviedb.org/3")
KEY = os.environ.get("TMDB_API_KEY", "").strip()
LB, TM = "{https://letterboxd.com}", "{https://themoviedb.org}"


def fetch(url, headers=None):
    head = {"User-Agent": "mutetebbi-film-haritasi (+https://mutetebbi.github.io)", **(headers or {})}
    with urllib.request.urlopen(urllib.request.Request(url, headers=head), timeout=30) as r:
        return r.read()


def poster(movie_id):
    if not (KEY and movie_id):
        return ""
    query, headers = {}, {}
    if KEY.startswith("ey"):
        headers["Authorization"] = "Bearer " + KEY
    else:
        query["api_key"] = KEY
    try:
        return json.loads(fetch(f"{API}/movie/{movie_id}?{urllib.parse.urlencode(query)}", headers)).get("poster_path") or ""
    except (urllib.error.URLError, TimeoutError):
        return ""


def main():
    try:
        root = ET.fromstring(fetch(FEED))
    except urllib.error.HTTPError as err:
        sys.exit(f"Letterboxd akisi acilmadi (HTTP {err.code}).")
    try:
        with open("son.json", encoding="utf-8") as f:
            log = {x["g"]: x for x in json.load(f)}
    except FileNotFoundError:
        log = {}
    for item in root.iter("item"):
        title = item.findtext(LB + "filmTitle")
        if not title:
            continue  # liste ya da baska bir etkinlik
        guid, rating = item.findtext("guid"), item.findtext(LB + "memberRating")
        old = log.get(guid, {})
        log[guid] = {
            "g": guid,
            "n": title,
            "y": int(item.findtext(LB + "filmYear") or 0),
            "r": float(rating) if rating else None,
            "d": item.findtext(LB + "watchedDate") or "",
            "l": item.findtext(LB + "memberLike") == "Yes",
            "w": item.findtext(LB + "rewatch") == "Yes",
            "u": item.findtext("link") or "",
            "p": old.get("p") or poster(item.findtext(TM + "movieId")),
        }
    rows = sorted(log.values(), key=lambda x: (x["d"], x["g"]), reverse=True)
    with open("son.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=0)
    print(f"{len(rows)} kayit. En yeni: " + "; ".join(f"{x['n']} {x['r']} ({x['d']})" for x in rows[:3]))


if __name__ == "__main__":
    main()
