"""Moon, night, sunset and comet works at the Minneapolis Institute of Art, from its open search service."""
import json, pathlib, time, urllib.parse, urllib.request
R = pathlib.Path(__file__).resolve().parents[1]; O = R / "datos/raw/minneapolis.json"; D = {}
for q in ("moonlight", "moon", "moonrise", "nocturne", "night", "sunset", "sunrise", "comet", "eclipse", "starry", "evening star", "twilight"):
    u = "https://search.artsmia.org/" + urllib.parse.quote(f"title:{q}") + "?size=300"
    try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "art-history-research/1.0"}), timeout=30))
    except Exception as e: print(q, "error", e); time.sleep(2); continue
    H = d.get("hits", {}).get("hits", []); n = 0
    for h in H:
        s = h["_source"]
        if s.get("id") not in D: D[s["id"]] = {k: s.get(k) for k in ("id", "title", "artist", "dated", "classification", "rights_type", "restricted", "image", "country", "medium", "accession_number", "life_date", "inscription", "text")}; n += 1
    print(q, len(H), "new", n, flush=True); time.sleep(2)
O.write_text(json.dumps(list(D.values()), ensure_ascii=False)); print("total", len(D))
