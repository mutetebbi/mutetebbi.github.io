"""Ana sayfanin ust bolumu icin aday film karelerini (yazisiz arka plan goruntuleri) listeler."""
import json

from afisler import get

FILMLER = {"aile": [108, 265169, 334541], "inanc": [490, 797, 614], "emek": [5156, 13384, 54580]}
out = {}
for tema, ids in FILMLER.items():
    for i in ids:
        b = [x for x in get(f"/movie/{i}/images", include_image_language="null").get("backdrops", []) if not x.get("iso_639_1")]
        out[f"{tema}-{i}"] = [x["file_path"] for x in sorted(b, key=lambda x: -x.get("vote_count", 0))[:16]]
with open("veri/kareler.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=0)
print({k: len(v) for k, v in out.items()})
