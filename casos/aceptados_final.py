"""Last three reviewed drafts that had no page (25 Dec 2026). All undatable. Places and documents by a second reader, checked by Claude Opus."""
import json, pathlib, urllib.parse
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[1]
def save(i, src, img, **k):
    im = Image.open(R / src).convert("RGB"); im.thumbnail((1280, 1280)); im.save(R / f"datos/img/casos/{i}.jpg", quality=88)
    if img.get("commons_file"): img["page"] = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(img["commons_file"].replace(" ", "_"))
    c = dict(id=i, page_url=img["page"], image=dict(local=f"datos/img/casos/{i}.jpg", **img), category="undatable", view={}, clues=[], weak_points=[], sources=[], already_dated=None); c.update(k)
    c["site"]["sources"] = [dict(url=img["page"], what_it_supports="Title and place")]
    (R / f"casos/fichas/{i}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); print(i)
save("sartorio-sacile-soldiers-1917", "datos/img/1280/46/Q135222646.jpg", dict(commons_file="Sacile. Soldiers resting at night (1917), by Giulio Aristide Sartorio.jpg", licence="Public domain", credit="Farnesina collection, via Wikimedia Commons"),
  title="Sacile, Soldiers Resting at Night", artist="Giulio Aristide Sartorio", artist_dates="1860-1932", year_text="31 October 1917, written on the canvas", museum="Farnesina collection, Rome",
  summary="Italian soldiers sleep in a field during the retreat from Caporetto. The painter wrote the place and the day on the canvas: Sacile, 31 October 1917. Four stars hang over the mountains, and we tried to find them in the real sky of that night. They match no better than four dots placed at random, so the stars can neither confirm the date nor give the hour. That night the Moon was almost full and up from early evening, which would explain how he could see so much.",
  sky=dict(body="stars", phase=None, why_phase="The Moon is outside the picture"), site=dict(place="Sacile, Italy", country="Italy", certainty="sure"), window=dict(start="1917-10-31", end="1917-10-31", why="Written on the canvas"), researched_by="Claude Sonnet (place and documents), checked by Claude Opus", source_batch="S05-varios")
save("renoir-sunset-douarnenez-1883", "datos/img/1280/62/Q115902262.jpg", dict(commons_file="Pierre-Auguste Renoir - Coucher de soleil à Douarnenez (c.1883).jpg", licence="Public domain", credit="Albertina, Vienna (loan), via Wikimedia Commons"),
  title="Sunset at Douarnenez", artist="Pierre-Auguste Renoir", artist_dates="1841-1919", year_text="c. 1883", museum="Albertina, Vienna (loan)",
  summary="The Sun is about to set beside a low headland, and its light runs across the water into a rocky cove. The place where the Sun sets would tell us the time of year, but only if we knew which cove this is. We could not find it, and without it there is no direction to measure.",
  sky=dict(body="sun", phase=None), site=dict(place="Near Douarnenez, France, according to the title", country="France", certainty="weak"), window=dict(start=None, end=None, why="About 1883, date in the catalogue"), researched_by="Gemini Neon (place and documents), checked by Claude Opus", source_batch="R02-monet-costa")
save("seurat-courbevoie-factories-moonlight", "datos/img/r/met339760.jpg", dict(page="https://www.metmuseum.org/art/collection/search/339760", licence="CC0", credit="The Metropolitan Museum of Art"),
  title="Courbevoie: Factories by Moonlight", artist="Georges Seurat", artist_dates="1859-1891", year_text="1882-83", museum="The Metropolitan Museum of Art, New York",
  summary="A chimney, a dark wall and a full Moon, all in black crayon. Courbevoie had many factories, and nothing here says which one this is or which way Seurat was looking. The Moon is also drawn many times larger than the real one.",
  sky=dict(body="moon", phase="full"), site=dict(place="Courbevoie, near Paris, France", country="France", certainty="sure"), window=dict(start=None, end=None, why="1882-83, according to the museum"), researched_by="Gemini Neon (place and documents), checked by Claude Opus", source_batch="R05-paris-sur")
