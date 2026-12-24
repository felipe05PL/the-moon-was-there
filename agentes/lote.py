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
    out = []; J = {r["id"]: r for f in glob.glob(str(R / "datos/museos/*.json")) for r in (lambda j: j if isinstance(j, list) else j.values())(json.load(open(f))) if isinstance(r, dict) and "id" in r}
    e = pd.read_parquet(R / "datos/etiquetas.parquet").set_index("id"); m = R / "datos/mejor_imagen.json"; M = json.load(open(m)) if m.exists() else {}
    def pic(i):
        for w in ("1280", "500", "330"):
            f = R / f"datos/img/{w}/{i[-2:]}/{i}.jpg"
            if f.exists(): return f
        f = R / f"datos/img/m/{i}.jpg"
        if f.exists(): return f
        f = R / f"datos/img/pal/{i}.jpg"
        if f.exists(): return f
        if i.startswith("wa"):  # small square thumbnail kept in the WikiArt table
            k, n = i[2:].split("_"); d = pd.read_parquet(R / f"datos/wikiart/{k}.parquet", columns=["image"]); f = R / f"datos/img/500/{i[-2:]}/{i}.jpg"
            f.parent.mkdir(parents=True, exist_ok=True); f.write_bytes(d.image.iloc[int(n)]["bytes"]); return f
        raise FileNotFoundError(i)
    for q in ids:
        k = M.get(q, {}); w = q if q[0] == "Q" else k.get("qid"); f = pic(q); o = {"id": q}
        if w and w in a.index:
            r = a.loc[w]; o.update(title=r.title or r.title_alt, title_alt=r.title_alt, artist=r.artist, date=f"{int(r.y0)}" if r.y0 == r.y1 else f"{int(r.y0)}-{int(r.y1)}", wikidata=w, museum=r.museum, inventory=r.inv, museum_urls=r.url, place=r.place, commons_file=r.file)
        else:
            j = J.get(q, {}); r = e.loc[q]; o.update(title=j.get("title") or r.title, artist=j.get("artist") or r.artist, date=str(j.get("date") or r.date), museum=j.get("museum", ""), museum_urls=j.get("url", ""), commons_file=k.get("commons_file", ""))
        o.update(first_look=E.get(q, {}).get("why", "") or (e.why.get(q) or ""), image=str(f.relative_to(R)), image_size=list(Image.open(f).size))
        if q.startswith("wa") and "/500/" in str(f): o["image_note"] = "WikiArt thumbnail squashed to a square: find a better picture on the web before measuring"
        out.append(o)
    json.dump(out, open(R / f"agentes/neon/{name}.in.json", "w"), indent=1, ensure_ascii=False); print(name, len(out), [o["image"].split("/")[2] for o in out])
if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
