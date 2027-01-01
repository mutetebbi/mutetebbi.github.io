"""Puan gecmisinden, izlenmemis bir filme verilecek puani tahmin eder (ek kutuphane gerekmez)."""
import collections
import json
import math

TUR = ["Drama", "Comedy", "Romance", "Crime", "Thriller", "War", "History", "Mystery", "Fantasy", "Animation", "Documentary", "Adventure", "Action", "Music", "Science Fiction", "Western", "Family", "Horror"]
ULKE = ["US", "GB", "FR", "DE", "IT", "ES", "IR", "JP", "RU", "FI", "SE", "DK"]


def ozellik(year, t):
    w = t["vc"] / (t["vc"] + 30)
    va = w * t["va"] + (1 - w) * 6.3
    c = {"RU" if x == "SU" else x for x in t["c"]}
    row = [1, va - 6.8, (va - 6.8) ** 2, math.log10(t["vc"] + 1) - 2.5, 1 - w, max(0, (1975 - year) / 20), (2000 - year) / 30,
           float(year >= 2015), float(c == {"TR"}), max(0, ((t["m"] or 105) - 115) / 40)]
    return row + [float(g in t["g"]) for g in TUR] + [float(x in c) for x in ULKE]


def coz(a, b):
    n = len(b)
    m = [r[:] + [v] for r, v in zip(a, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(m[k][i]))
        m[i], m[p] = m[p], m[i]
        for k in range(i + 1, n):
            f = m[k][i] / m[i][i]
            if f:
                m[k] = [x - f * y for x, y in zip(m[k], m[i])]
    out = [0.0] * n
    for i in reversed(range(n)):
        out[i] = (m[i][n] - sum(m[i][k] * out[k] for k in range(i + 1, n))) / m[i][i]
    return out


class Tahmin:
    def __init__(self, lam=8):
        with open("veri/puanlar.json", encoding="utf-8") as f:
            puan = json.load(f)
        with open("veri/tmdb.json", encoding="utf-8") as f:
            bilgi = json.load(f)
        rows = [(x[1], bilgi[x[4]], x[2]) for x in puan if x[2] and x[4] in bilgi and bilgi[x[4]].get("q") != 9]
        X = [ozellik(y, t) for y, t, _ in rows]
        n = len(X[0])
        A = [[sum(r[i] * r[j] for r in X) + (lam if i == j and i else 0) for j in range(n)] for i in range(n)]
        self.b = coz(A, [sum(r[i] * x[2] for r, x in zip(X, rows)) for i in range(n)])
        self.fark, self.yonetmen = collections.defaultdict(list), collections.defaultdict(list)
        for r, (_, t, puan_) in zip(X, rows):
            for d in t["d"][:2]:
                self.fark[d].append(puan_ - sum(a * b for a, b in zip(r, self.b)))
                self.yonetmen[d].append(puan_)

    def __call__(self, year, t):
        p = sum(a * b for a, b in zip(ozellik(year, t), self.b))
        d = [sum(self.fark[x]) / (len(self.fark[x]) + 1.5) for x in t["d"][:2] if x in self.fark]
        return round(min(5, max(.5, p + (max(d, key=abs) if d else 0))), 1)
