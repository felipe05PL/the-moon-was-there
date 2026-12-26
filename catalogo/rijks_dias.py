"""Rijksmuseum open data: every object whose title or description names the Moon, a comet, an eclipse, a low Sun or the stars; keeps title, date, texts and inscriptions.
-> datos/raw/rijks_cielo.json"""
import json, pathlib, time, urllib.request, urllib.parse, concurrent.futures as f
R = pathlib.Path(__file__).resolve().parents[1]; UA = {"User-Agent": "Mozilla/5.0 (compatible; art-history-research/1.0)", "Accept": "application/ld+json"}
Q = [("description", w) for w in ("maan", "maanlicht", "maneschijn", "maansikkel", "volle maan", "wassende maan", "komeet", "staartster", "zonsverduistering", "eclips", "maansverduistering", "zonsondergang", "ondergaande zon", "zonsopgang", "opkomende zon", "sterrenhemel", "noorderlicht", "nachtgezicht")] + [("title", w) for w in ("maan", "maanlicht", "maneschijn", "moonlight", "komeet", "zonsondergang", "nacht", "avond")]
def J(u):
    for k in range(3):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except Exception: time.sleep(2 * k + 1)
    return {}
def ids(q):
    u, o = f"https://data.rijksmuseum.nl/search/collection?{q[0]}={urllib.parse.quote(q[1])}", []
    while u: d = J(u); o += [x["id"] for x in d.get("orderedItems", [])]; u = (d.get("next") or {}).get("id")
    return o
def one(i):
    d = J(i); n = d.get("identified_by", []); s = d.get("produced_by", {}); T = s.get("timespan", {}); T = T[0] if isinstance(T, list) else T
    who = [y.get("content") for p in s.get("part", []) for z in p.get("referred_to_by", []) for y in [z] if isinstance(y.get("content"), str)]
    return dict(id=i, t=[x["content"] for x in n if x.get("type") == "Name"], inv=[x["content"] for x in n if x.get("type") == "Identifier"], date=[x.get("content") for x in T.get("identified_by", [])] if isinstance(T, dict) else [], who=who[:3], tx=[x["content"] for x in d.get("referred_to_by", []) if isinstance(x.get("content"), str)])
if __name__ == "__main__":
    with f.ThreadPoolExecutor(4) as ex: L = list(dict.fromkeys(i for o in ex.map(ids, Q) for i in o)); print(len(L), flush=True); O = list(ex.map(one, L))
    (R / "datos/raw/rijks_cielo.json").write_text(json.dumps(O, ensure_ascii=False)); print("done", len(O), flush=True)
