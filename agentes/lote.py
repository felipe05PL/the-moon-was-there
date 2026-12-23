"""Builds a research batch: agentes/neon/<name>.in.json from Wikidata ids of the catalogue. Usage: python -m agentes.lote <name> Q1 Q2 ..."""
import json, sys, glob, pathlib, pandas as pd
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[1]
def main(name, ids):
    c = ["p", "file", "y0", "y1", "title", "title_alt", "artist", "museum", "inv", "url", "place"]
    a = pd.concat([pd.read_parquet(R / f"datos/{f}.parquet")[c] for f in ("ampliacion", "universo", "catalogo")]).drop_duplicates("p").set_index("p"); E = {}
    for f in glob.glob(str(R / "criba/etiquetas/*.jsonl")):
        for l in open(f):
            if '"id"' in l: o = json.loads(l); E[o["id"]] = o
    out = []
    for q in ids:
        r = a.loc[q]; f = R / f"datos/img/1280/{q[-2:]}/{q}.jpg"; f = next(p for p in (f, R / f"datos/img/500/{q[-2:]}/{q}.jpg", R / f"datos/img/330/{q[-2:]}/{q}.jpg") if p.exists()); y = f"{int(r.y0)}" if r.y0 == r.y1 else f"{int(r.y0)}-{int(r.y1)}"
        out.append({"id": q, "title": r.title or r.title_alt, "title_alt": r.title_alt, "artist": r.artist, "date": y, "first_look": E.get(q, {}).get("why", ""), "wikidata": q, "museum": r.museum, "inventory": r.inv, "museum_urls": r.url, "place": r.place, "commons_file": r.file, "image": str(f.relative_to(R)), "image_size": list(Image.open(f).size)})
    json.dump(out, open(R / f"agentes/neon/{name}.in.json", "w"), indent=1, ensure_ascii=False); print(name, len(out), [o["image"].split("/")[2] for o in out])
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
