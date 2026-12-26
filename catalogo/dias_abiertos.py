"""Open catalogues of Washington (NGA), Cleveland and Chicago: works that name the sky AND carry a written day. Output datos/raw/dias_abiertos.json. Whole run under a minute."""
import csv, json, pathlib, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parents[1]; D = R / "datos/raw/abiertos"; UA = {"User-Agent": "art-history-research/1.0"}; csv.field_size_limit(10**9)
M = "jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|janv|fév|fev|avril|mai|juin|juil|août|aout|sept|déc|märz|okt|dez|genn|magg|giu|lug|ago|sett|ott|dic|mei|maart"
DAY = re.compile(rf"(?i)\b(?:\d{{1,2}}(?:st|nd|rd|th|er|\.)?\s*(?:of |de |di )?(?:{M})[a-zé]*\.?|(?:{M})[a-zé]*\.?\s*\d{{1,2}}(?:st|nd|rd|th)?\b(?!\d)|\d{{1,2}}\s*[./-]\s*(?:\d{{1,2}}|[ivx]{{1,4}})\s*[./-]\s*(?:\d{{4}}|\d{{2}})\b)")
SKY = re.compile(r"(?i)\bmoon|moonl|moonr|\blune\b|clair de lune|mond(?:schein|licht|nacht|aufgang)|vollmond|\bluna\b|maan(?:licht|schijn)|\bcomet|com[eè]te|komet|eclips|éclipse|finsternis|sunset|sun ?set|sunrise|sun ?rise|soleil|sonnen(?:unter|auf)gang|\bstars?\b|starlight|\bvenus\b.*(?:evening|morning)|night|nuit|\bnacht\b|twilight|\bdusk\b|\bdawn\b|aurora bor|evening|after ?glow|p\.? ?m\.|o.?clock|a\.m\.")
out = []
def keep(src, i, t, a, d, ins, cls, page, img, pd):
    s = " / ".join(x for x in (t, ins) if x)
    if SKY.search(s) and DAY.search(s): out.append(dict(src=src, id=str(i), title=t, artist=a, date=d, ins=(ins or "")[:400], cls=cls, page=page, img=img, pd=pd))
def nga():
    im = {}
    for r in csv.DictReader(open(D / "nga_images.csv")):
        if r.get("viewtype") == "primary": im[r["depictstmsobjectid"]] = (r["iiifurl"], r.get("openaccess"))
    n = 0
    for r in csv.DictReader(open(D / "nga_objects.csv")):
        n += 1
        if r["classification"] in ("Photograph", "Decorative Art", "Sculpture", "Medal"): continue
        u = im.get(r["objectid"]) or ("", "0"); keep("nga", r["objectid"], r["title"], r["attribution"], r["displaydate"], r["inscription"], r["classification"], "https://www.nga.gov/artworks/" + r["objectid"], u[0], u[1] == "1")
    print("nga", n, flush=True)
def get(u, data=None):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, data=data, headers={**UA, **({"Content-Type": "application/json"} if data else {})}), timeout=25))
def cma():
    n = 0
    for w in ("moon", "sunset", "sunrise", "night", "comet", "eclipse", "evening", "twilight", "mond", "lune"):
        for sk in (0, 500):
            try: L = get(f"https://openaccess-api.clevelandart.org/api/artworks/?q={w}&limit=500&skip={sk}&fields=id,title,creators,creation_date,inscriptions,type,url,images,share_license_status")["data"]
            except Exception as e: print("cma", w, e); break
            n += len(L)
            for r in L:
                if r.get("type") in ("Photograph", "Sculpture"): continue
                keep("cma", r["id"], r.get("title"), "; ".join(c.get("description") or "" for c in r.get("creators") or []), r.get("creation_date"), " / ".join(str(x.get("inscription") or "") for x in r.get("inscriptions") or []), r.get("type"), r.get("url"), ((r.get("images") or {}).get("web") or {}).get("url"), r.get("share_license_status") == "CC0")
            if len(L) < 500: break
            time.sleep(.5)
    print("cma", n, flush=True)
def aic():
    n = 0; F = "id,title,artist_display,date_display,inscriptions,artwork_type_title,image_id,is_public_domain"
    for w in ("moon moonlight", "sunset", "sunrise", "night", "comet", "eclipse", "evening twilight", "clair de lune", "mondschein mond"):
        for p in range(1, 6):
            try: L = get(f"https://api.artic.edu/api/v1/artworks/search?" + urllib.parse.urlencode({"fields": F, "limit": 100, "page": p}), json.dumps({"query": {"multi_match": {"query": w, "fields": ["title", "inscriptions"]}}}).encode())["data"]
            except Exception as e: print("aic", w, p, e); break
            n += len(L)
            for r in L:
                if r.get("artwork_type_title") in ("Photograph", "Sculpture"): continue
                keep("aic", r["id"], r.get("title"), r.get("artist_display"), r.get("date_display"), r.get("inscriptions"), r.get("artwork_type_title"), f"https://www.artic.edu/artworks/{r['id']}", r.get("image_id"), r.get("is_public_domain"))
            if len(L) < 100: break
            time.sleep(1)
    print("aic", n, flush=True)
if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex: [f.result() for f in [ex.submit(x) for x in (nga, cma, aic)]]
    U = {(x["src"], x["id"]): x for x in out}; L = sorted(U.values(), key=lambda x: (x["src"], x["artist"] or "")); (R / "datos/raw/dias_abiertos.json").write_text(json.dumps(L, indent=0, ensure_ascii=False)); print(len(L), {s: sum(x["src"] == s for x in L) for s in ("nga", "cma", "aic")}, "libres", sum(bool(x["pd"]) for x in L))
