"""Reports of the second AI reader -> case files. Usage: .venv/bin/python -m agentes.convertir R01-monet-londres [...]
Writes casos/borradores/<id>.json (drafts). A draft becomes a case only after it has been reviewed (agentes/aceptar.py)."""
import json, re, sys, pathlib, unicodedata
import numpy as np
from PIL import Image
from motor.medir import measure
R = pathlib.Path(__file__).resolve().parents[1]; O = R / "casos/borradores"; O.mkdir(exist_ok=True); Q = {}
A = json.load(open(R / "agentes/neon/archivos.json")); A = {(x.get("id") or x.get("q")): x for x in (A if isinstance(A, list) else A.values())}
slug = lambda s: re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())).strip("-")
LIGHT = {"sunset": "sunset", "sunrise": "sunset", "dusk": "dusk", "dawn": "dusk", "night": "night", "day": "day"}
def http(u): return isinstance(u, str) and u.startswith("http")
def phase(n, lat):
    p, s, l = n.get("phase"), n.get("lit_side"), n.get("light")
    if p == "full": return "full"
    if p not in ("gibbous", "half", "crescent"): return None
    if s in ("left", "right"): wax = (s == "right") == (lat >= 0)
    elif p == "crescent" and l in ("sunset", "dusk"): wax = True
    elif p == "crescent" and l in ("sunrise", "dawn"): wax = False
    else: return None
    return f"{p}_{'waxing' if wax else 'waning'}"
def convert(n, i):
    o = n.get("observer") or {}; d = n.get("direction") or {}; h = n.get("altitude") or {}; w = n.get("window") or {}; body = n.get("body"); lat = o.get("lat"); f = A.get(i["id"], {}).get("file") or i.get("commons_file"); q = i.get("wikidata") or A.get(i["id"], {}).get("q")
    big = R / f"datos/img/1280/{str(q)[-2:]}/{q}.jpg"; img = big if q and big.exists() else R / i["image"]; cid = f"{slug(i['artist'].split(',')[0]).split('-')[-1]}-{slug(i['title'] or n.get('title') or '')[:38].strip('-')}"
    if cid in Q: cid += "-" + str(i["id"])[-4:].lower()
    Q[cid] = 1; T = n.get("body_px"); size = i.get("image_size"); L = [m for m in n.get("landmarks") or [] if m.get("px") and m.get("lat") and m.get("lon")]
    same = None
    if img == big:   # is the Commons file really the canvas that was measured?
        z = lambda f: (lambda v: (v - v.mean()) / (v.std() + 1e-9))(np.asarray(Image.open(f).convert("L").resize((48, 48)), float)); same = round(float((z(big) * z(R / i["image"])).mean()), 2)
        if same < .7: img, f = R / i["image"], None
        else:
            W, H = Image.open(big).size; kx, ky = W / size[0], H / size[1]; sc = lambda q: [round(q[0] * kx, 1), None if len(q) < 2 or q[1] is None else round(q[1] * ky, 1)]
            T = sc(T) if T else None; size = [W, H]; n["horizon_px"] = round(n["horizon_px"] * ky, 1) if n.get("horizon_px") else None; L = [{**m, "px": sc(m["px"])} for m in L]
    c = {"id": cid, "wikidata": q if str(q).startswith("Q") else None, "title": i["title"] or n.get("title"), "artist": i["artist"], "year_text": str(n.get("year_text") or i.get("date") or ""), "museum": n.get("museum") or i.get("museum"), "page_url": n.get("page_url"), "image": {"local": str(img.relative_to(R)), "commons_file": f, "page": "https://commons.wikimedia.org/wiki/File:" + f.replace(" ", "_") if f else None, "licence": "Public domain" if f else None, "credit": f"{n.get('museum') or i.get('museum') or ''}, via Wikimedia Commons".strip(", ")},
         "category": "site", "summary": n.get("summary"), "sky": {"body": body, "light": LIGHT.get(n.get("light"), "dusk_or_night"), "why_phase": n.get("body_note")}, "neon": {k: n.get(k) for k in ("verdict", "phase", "lit_side", "light", "painted_from_nature", "direction", "altitude", "landmarks")}, "source_batch": sys.argv[1], "same_canvas": same,
         "site": {"place": o.get("place"), "observer": {"lat": lat, "lon": o.get("lon"), "eye_m": o.get("eye_m") or 2}, "certainty": o.get("certainty") or "weak", "how_identified": o.get("how"), "sources": [{"url": o["source_url"], "what_it_supports": "Where the painter stood"}] if http(o.get("source_url")) else []},
         "view": {"size": size, "target": {"x": T[0], "y": T[1]} if T else None, "horizon_y": n.get("horizon_px"), "azimuth": d.get("azimuth"), "azimuth_err": d.get("error_deg"), "how": d.get("how"), "altitude": h.get("deg"), "altitude_err": h.get("error_deg") or 0},
         "window": {"start": w.get("start"), "end": w.get("end"), "why": w.get("why"), "sources": [{"url": u, "what_it_supports": "Period"} for u in w.get("source_urls") or [] if http(u)]}, "clues": [], "weak_points": n.get("weak_points") or [], "already_dated": n.get("already_dated"), "sources": [{"url": s.get("url"), "what_it_supports": s.get("supports")} for s in n.get("sources") or [] if isinstance(s, dict) and http(s.get("url"))]}
    if body == "moon" and lat is not None: c["sky"]["phase"] = phase(n, lat)
    for k in n.get("clues") or []:
        s = {a: k[a] for a in ("months", "after", "before") if k.get(a)}; c["clues"].append({"text": k.get("text"), "source": k.get("source_url"), **({"supports": s} if s else {})})
    if h.get("deg") is None: c["view"].pop("altitude"); c["view"]["altitude_range"] = [0, 60]
    if len(L) >= 2 and T and lat is not None:
        lm = [{"name": m["name"], "x": m["px"][0], **({"y": m["px"][1], "height": m["height_m_above_sea"]} if m.get("height_m_above_sea") and len(m["px"]) > 1 and m["px"][1] is not None else {}), "lat": m["lat"], "lon": m["lon"], "source": m.get("source_url")} for m in L]
        try:
            m = measure((lat, o["lon"], o.get("eye_m") or 2), lm, T, size, n.get("horizon_px")); c["measured"] = m
            c["view"]["landmarks" if m["fit_rms_deg"] <= 4 and m["az_err"] <= 15 else "landmarks_used"] = lm
        except Exception as x: c["measured"] = f"fit failed: {x}"; c["view"]["landmarks_used"] = lm
    return c
if __name__ == "__main__":
    for b in sys.argv[1:]:
        I = {x["id"]: x for x in json.load(open(R / f"agentes/neon/{b}.in.json"))}
        for n in json.load(open(R / f"agentes/neon/{b}.out.json")):
            c = convert(n, I[n["id"]]); c["source_batch"] = b; (O / f"{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); v, m, o = c["view"], c.get("measured"), c["site"]["observer"]
            print(f"{c['id'][:52]:52s} {n.get('verdict'):11s} {str(n.get('body')):6s} {str(c['sky'].get('phase')):15s} {c['site']['certainty']:8s} az {v.get('azimuth')}±{v.get('azimuth_err')} alt {v.get('altitude')} | " + (f"fit {m['az']}±{m['az_err']} alt {m['alt']}±{m['alt_err']} rms {m['fit_rms_deg']} fov {m['field_of_view_deg']}" if isinstance(m, dict) else str(m or "")) + f" | {c['window']['start']}..{c['window']['end']}" + (" | YA FECHADO" if c.get("already_dated") else "") + (f" | OTRO LIENZO {c['same_canvas']}" if c["same_canvas"] is not None and c["same_canvas"] < .7 else "") + (" | sin Commons" if not c["image"]["commons_file"] else ""))
