"""Moon, night and sunset works in the open catalogue of the Slovak galleries (webumenia.sk). Its robots file asks for 5 seconds between requests."""
import json, pathlib, time, urllib.parse, urllib.request
R = pathlib.Path(__file__).resolve().parents[1]; O = R / "datos/raw/eslovaquia.json"; D = {}
Q = ["mesiac", "mesačný", "mesačná", "mesačnej", "svit mesiaca", "nokturno", "východ slnka", "západ slnka", "pri západe slnka", "svitanie", "hviezdy", "kométa", "zatmenie", "súmrak", "večerná nálada", "v noci", "nočná krajina", "polnoc"]
for q in Q:
    for p in range(1, 4):
        u = "https://www.webumenia.sk/api/v1/items?" + urllib.parse.urlencode({"q": q, "size": 100, "page": p})
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "art-history-research/1.0", "Accept": "application/json"}), timeout=30))
        except Exception as e: print(q, p, "error", e, flush=True); time.sleep(5); break
        L = d.get("data") or []; new = 0
        for x in L:
            c = x["content"]
            if c.get("is_free") and c.get("has_image") and (c.get("date_earliest") or 0) >= 1500 and (c.get("date_latest") or 9999) <= 1940 and x["id"] not in D:
                D[x["id"]] = dict(id=x["id"], title=c.get("title"), artist="; ".join(c.get("author") or []), y0=c.get("date_earliest"), y1=c.get("date_latest"), dating=c.get("dating"), type=c.get("work_type"), topic=c.get("topic"), place=c.get("place"), gallery=c.get("gallery"), q=q, iip=c.get("has_iip"), tag=c.get("tag")); new += 1
        print(q, p, len(L), "new", new, "total", d.get("total"), flush=True); O.write_text(json.dumps(list(D.values()), ensure_ascii=False)); time.sleep(5)
        if len(L) < 100: break
print("finished", len(D))
