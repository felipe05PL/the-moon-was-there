"""Asks Commons for the licence of every published picture (50 names per request)."""
import json, glob, time, pathlib, urllib.request, urllib.parse as U, re
D = {pathlib.Path(f).stem for f in glob.glob("web/dist/img/*.jpg")}; F = {}
for f in glob.glob("casos/fichas/*.json"):
    g = f.replace("fichas", "ajustes"); c = json.load(open(g if pathlib.Path(g).exists() else f)); i = c.get("image") or {}
    if c["id"] in D: F[c["id"]] = i.get("commons_file") or (U.unquote(i["page"].split("File:")[1]) if "File:" in str(i.get("page")) else None)
for n, L in (("oath", "casos/fechados_resultado.json"), ("events", "casos/sucesos_resultado.json"), ("eph", "casos/efemerides.json")):
    J = json.load(open(L)); J = J if isinstance(J, list) else J.get("items", list(J.values())[0])
    for r in J:
        m = re.search(r"File:([^\"\s]+)", json.dumps(r, ensure_ascii=False))
        if m: F[f"{n}:{r.get('id')}"] = U.unquote(m.group(1))
N = sorted({v.replace("_", " ") for v in F.values() if v}); R = {}
for k in range(0, len(N), 50):
    q = U.urlencode(dict(action="query", prop="imageinfo", iiprop="extmetadata", iiextmetadatafilter="LicenseShortName|Restrictions", format="json", titles="|".join("File:" + x for x in N[k:k + 50])))
    r = urllib.request.Request("https://commons.wikimedia.org/w/api.php", data=q.encode(), headers={"User-Agent": "paintings-sky-research/0.1"}); g = json.load(urllib.request.urlopen(r, timeout=30))
    if "error" in g: raise SystemExit(g["error"]["code"])
    for x in g["query"]["pages"].values(): R[x["title"][5:]] = (x.get("imageinfo") or [{}])[0].get("extmetadata", {}).get("LicenseShortName", {}).get("value", "MISSING")
    time.sleep(3)
from collections import Counter
print(len(F), "works,", len(N), "files", Counter(R.values()))
for i, v in sorted(F.items()):
    l = R.get(v.replace("_", " ")) if v else "no Commons file"
    if l != "Public domain": print(i, "|", l, "|", v)
json.dump(R, open("casos/licencias.json", "w"), indent=1, ensure_ascii=False)
