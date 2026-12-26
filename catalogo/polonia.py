"""Moon, night and sunset works in the open catalogues of the National Museums in Krakow and Warsaw (public API of their own sites; Warsaw asks programs to wait 20 s)."""
import json, sys, time, pathlib, urllib.parse, urllib.request
R = pathlib.Path(__file__).resolve().parents[1]
M = {"mnk": ("https://api-zbiory.mnk.pl/", 2), "mnw": ("https://cyfrowe-api.mnw.art.pl/", 20)}
Q = ["księżyc", "księżycowa", "księżycu", "nokturn", "kometa", "zaćmienie", "zachód słońca", "wschód słońca", "gwiaździsta", "noc"]
def main(k):
    base, wait = M[k]; f = R / f"datos/raw/polonia_{k}.json"; D = json.loads(f.read_text()) if f.exists() else {}
    for q in Q:
        n = 1
        while True:
            u = f"{base}api/search/Object/page/{n}?maxPerPage=100&filter[phrase]={urllib.parse.quote(q)}"
            try: r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "art-history-research/1.0"}), timeout=60))["data"]
            except Exception as e: print(k, q, n, "error", str(e)[:80], flush=True); time.sleep(wait); break
            for o in r["items"]:
                D.setdefault(str(o["id"]), dict(id=o["id"], title=o["title"], artist="; ".join(a["name"] for a in o["authors"] or [] if a.get("role") not in ("wydawca", "rytownik")), date="; ".join(c["name"] or "" for c in o["createDates"] or []), places="; ".join(p["name"] or "" for p in o["createPlaces"] or []), types="; ".join(t["name"] or "" for t in o["types"] or []), inv=o.get("inventoryNumber"), img=(o.get("image") or {}).get("filePath"), ext=(o.get("image") or {}).get("extension"), desc=o.get("description"), q=[])); D[str(o["id"])]["q"].append(q)
            f.write_text(json.dumps(D, ensure_ascii=False, indent=0)); p = r["paginatorDetails"]; print(k, q, n, p["totalPagesCount"], p["totalItemsCount"], len(D), flush=True); time.sleep(wait)
            if n >= min(p["totalPagesCount"], 6): break
            n += 1
    print(k, "FIN", len(D), flush=True)
main(sys.argv[1])
