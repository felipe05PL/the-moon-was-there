"""Looks up on Wikimedia Commons the licence of every Commons picture used in a case or a historical night and not yet in casos/licencias.json.
The site refuses to build with a file that is missing there. Slow on purpose: 25 titles per request, 7 s apart."""
import glob, json, pathlib, re, time, urllib.parse, urllib.request
R = pathlib.Path(__file__).resolve().parents[1]; F = R / "casos/licencias.json"; L = json.load(open(F)); N = lambda s: s.replace("_", " ")
want = {N(json.load(open(f)).get("image", {}).get("commons_file") or "") for f in glob.glob(str(R / "casos/fichas/*.json"))}
nights = R / "casos/noches/cuadros.json"
if nights.exists(): want |= {N(p["commons_file"]) for p in json.load(open(nights)) if p["event"] and p.get("commons_file")}
todo = sorted(want - set(L) - {""}); print("missing:", len(todo))
for i in range(0, len(todo), 25):
    if i: time.sleep(7)
    q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "extmetadata", "iiextmetadatafilter": "LicenseShortName|Artist|AttributionRequired", "titles": "|".join("File:" + t for t in todo[i:i + 25])})
    d = json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php", q.encode(), {"User-Agent": "paintings-sky-research/0.1 (non-commercial research script)"}), timeout=40))
    back = {n["to"]: n["from"] for n in d["query"].get("normalized", [])}
    for p in d["query"]["pages"].values():
        m = (p.get("imageinfo") or [{}])[0].get("extmetadata", {}); lic = m.get("LicenseShortName", {}).get("value"); t = p["title"][5:]
        if not lic: print("NO LICENCE", t); continue
        L[t] = lic
        if "ublic domain" not in lic and "CC0" not in lic: print("!!", lic, "|", t, "|", re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))[:80])
F.write_text(json.dumps(dict(sorted(L.items())), indent=1, ensure_ascii=False)); print("total:", len(L))
