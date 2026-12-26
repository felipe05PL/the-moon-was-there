"""Night and low-Sun pictures of the museums in museum-digital (Germany, Austria, Hungary, Switzerland and others), through its public JSON pages. One request per second.
Usage: .venv/bin/python catalogo/museum_digital.py  -> datos/raw/museum_digital.json"""
import json, pathlib, time, urllib.parse, urllib.request
R = pathlib.Path(__file__).resolve().parents[1]; F = R / "datos/raw/museum_digital.json"; UA = {"User-Agent": "Mozilla/5.0 (compatible; art-history-research/1.0)"}
T = "Mondschein,Mondnacht,Mondaufgang,Mondlicht,Mondsichel,Vollmond,Komet,Sonnenfinsternis,Mondfinsternis,Sternenhimmel,Nordlicht,Sonnenuntergang,Sonnenaufgang,Abendstimmung,Abenddämmerung,Nachtstück,Abendlandschaft,Mondbeleuchtung,Polarlicht,Holdfény,Holdvilág,Üstökös,Napfogyatkozás,Naplemente,Holdkelte,moonlight,moonrise,eclipse,comet,sunset".split(",")
def get(u):
    for k in range(3):
        time.sleep(1)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40))
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 429): raise SystemExit(f"refused {e.code}: stop")
        except Exception: time.sleep(4)
    return None
def main():
    D = json.loads(F.read_text()) if F.exists() else {"terms": {}, "obj": {}}
    for t in T:
        if t in D["terms"]: continue
        n = 0; ids = []
        while n < 480:
            r = get(f"https://global.museum-digital.org/json/objects?s={urllib.parse.quote(t)}&startwert={n}")
            if not r: break
            ids += [(x["objekt_id"], x["objekt_name"], x["institution_name"]) for x in r]; n += 24
            if n >= int(r[0].get("total", 0)): break
        D["terms"][t] = ids; F.write_text(json.dumps(D, ensure_ascii=False)); print(t, len(ids), flush=True)
    todo = {i: n for v in D["terms"].values() for i, n, m in v}
    print("objects", len(todo), flush=True)
    for k, i in enumerate(todo):
        if str(i) in D["obj"]: continue
        o = get(f"https://global.museum-digital.org/json/object/{i}")
        if not o: continue
        D["obj"][str(i)] = {a: o.get(a) for a in ("object_id", "object_inventory_number", "object_type", "object_name", "object_description", "object_material_technique", "object_dimensions", "object_institution", "md_subset", "object_images", "object_events", "object_relation_places")}
        if k % 50 == 0: F.write_text(json.dumps(D, ensure_ascii=False)); print(k, flush=True)
    F.write_text(json.dumps(D, ensure_ascii=False)); print("done", len(D["obj"]), flush=True)
if __name__ == "__main__": main()
