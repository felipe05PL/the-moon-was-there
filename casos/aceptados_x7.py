"""Batch X7 (25 Dec 2026): Dahl's Kronborg and Balke's Fredriksten. Places and documents by Claude Sonnet, checked by Claude Opus. Both undatable."""
import json, pathlib, shutil, urllib.parse
R = pathlib.Path(__file__).resolve().parents[1]
OSM = dict(url="https://www.openstreetmap.org/", what_it_supports="Positions of the buildings (OpenStreetMap contributors, ODbL)")
def save(i, q, f, credit, **k):
    pg = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(f.replace(" ", "_")); shutil.copy(R / f"datos/img/500/{q}.jpg", R / f"datos/img/casos/{i}.jpg")
    c = dict(id=i, page_url=pg, image=dict(local=f"datos/img/casos/{i}.jpg", page=pg, commons_file=f, licence="Public domain", credit=credit), category="undatable", view={}, clues=[], already_dated=None, source_batch="X7",
             researched_by="Claude Sonnet (place and documents), checked by Claude Opus"); c.update(k)
    (R / f"casos/fichas/{i}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); print(i)
NM = "https://www.nasjonalmuseet.no/en/collection/object/NG.M.00208"; GH = "https://galerieheim.com/en/stock/kronborg-castle-by-moonlight/"
save("dahl-kronborg-moonlight-1849", "75/Q55423275", "Johan Christian Dahl - Kronborg Castle in Moonlight - NG.M.00208 - National Museum of Art, Architecture and Design.jpg", "Nasjonalmuseet, Oslo, via Wikimedia Commons",
  title="Kronborg Castle in Moonlight", artist="Johan Christian Dahl", artist_dates="1788-1857", year_text="probably 1849", museum="Nasjonalmuseet, Oslo (NG.M.00208)",
  summary="Dahl painted Kronborg, the castle of Hamlet, by moonlight several times over some fifteen years, and this version was probably made in 1849. We could not settle where he stood. The order of the towers suggests a boat to the south of the castle. Then the Moon would be due north, where it can never be. But the church tower on the left suggests a boat to the east, and from there a full Moon could be setting before dawn. With two answers so far apart, and a scene he repeated in the studio, no night can be chosen.",
  sky=dict(body="moon", phase="full"), site=dict(place="Kronborg, Helsingør, Denmark", country="Denmark", certainty="sure", sources=[OSM]),
  window=dict(start=None, end=None, why="Probably 1849, according to the museum"), weak_points=["The positions of some towers were read from the outline of the castle on the map."],
  sources=[dict(url=NM, what_it_supports="Title and date"), dict(url=GH, what_it_supports="Other versions of the same scene")])
save("balke-fredriksten-moonlight-1852", "05/Q110835705", "Peder Balke - View of Fredriksten Fortress in Moonlight (c. 1852).jpg", "Via Wikimedia Commons",
  title="View of Fredriksten Fortress in Moonlight", artist="Peder Balke", artist_dates="1804-1887", year_text="c. 1852", museum="Private collection or unknown",
  summary="A pale full Moon hangs low behind a sail in the harbour of Halden, to the left of Fredriksten fortress. It would be somewhere in the north-east or east, where full Moons do rise. But Balke made the rock far steeper than it is, and we found no record of when he was there. Without a year or a season, hundreds of nights fit.",
  sky=dict(body="moon", phase="full"), site=dict(place="Halden, Norway", country="Norway", certainty="sure", sources=[OSM]),
  window=dict(start=None, end=None, why="About 1852, from the title on Wikimedia Commons; no visit is documented"), weak_points=["The exact quay is not known."], sources=[])
