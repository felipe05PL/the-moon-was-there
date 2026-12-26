"""Case files: three more pictures of the total eclipse of 8 July 1842 over Vienna, found in the Wien Museum's own online collection (26 Dec 2026), and undatable works checked the same day.
Numbers: the ephemeris calls below."""
import json, pathlib
import astronomy as A
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[1]; O = A.Observer(48.2115, 16.3805, 190)
def totals(y0, y1):
    e = A.SearchLocalSolarEclipse(A.Time.Make(y0, 1, 1, 0, 0, 0), O); T = []
    while e.peak.time.Utc().year <= y1:
        if e.kind == A.EclipseKind.Total and e.peak.altitude > 0: T.append(str(e.peak.time)[:10])
        e = A.NextLocalSolarEclipse(e.peak.time, O)
    return T
ONLY = totals(1779, 1852); print("total eclipses in Vienna 1779-1852:", ONLY); assert ONLY == ["1842-07-08"]
W, LR = "https://sammlung.wienmuseum.at/en/object/", "Our computation"
def save(c): (R / f"casos/fichas/{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); print("ok", c["id"])
SKY = dict(ut="1842-07-08T05:44Z", lat=48.2115, lon=16.3805, az=82, alt=14, fov=60, ground="town", caption="The real sky over Vienna at the middle of totality: ten to seven in the morning, local mean time. The black Sun stood 24 degrees up, a little north of east.")
event = dict(category="event", date="1842-07-08", sky=dict(body="sun", phase="-", light="total eclipse", other_bodies=[]), researched_by="AI", clues_title="What fixes the day", museum="Wien Museum, Vienna", year_text="1842")
one = dict(text="Between 1779 and 1852, the lives of both painters, the Sun was totally eclipsed in Vienna only once: on 8 July 1842.", source=LR)
real = dict(text="Vienna was dark from 6:49 to 6:51 local mean time. The Sun was 24 degrees up, a little north of east.", source=LR)
P = W + "166545-sonnenfinsternis-am-8-juli-1842/"
save(dict(event, id="agricola-eclipse-vienna-1842", conf_fixed="confirmed", title="Solar Eclipse on 8 July 1842", artist="Karl Joseph Aloys Agricola", artist_dates="1779-1852", inventory="97738", page_url=P,
  image=dict(local="datos/img/casos/agricola-eclipse-vienna-1842.jpg", page=P, licence="CC BY 4.0", credit="Karl Agricola, Wien Museum inv. 97738. Photo: Wien Museum, cropped"),
  headline="The black Sun over a back yard", real_sky=SKY,
  summary="No crowd and no famous view, only the roofs of a Viennese courtyard, a violet sky and the hidden Sun. Agricola signed the sheet and wrote the day: 8 July 1842. Pink tongues stand out around the disc. They look like prominences, the glowing gas at the edge of the Sun, which Francis Baily watched from Italy that same morning. The sky agrees with the date, and it could have given it alone: this was the only total eclipse over Vienna in the painter's whole life.",
  site=dict(place="A courtyard in Vienna", country="Austria", observer=dict(lat=48.2085, lon=16.3731), certainty="probable", how_identified="Agricola lived in Vienna, and the city lay in the path of the shadow. We have not found the courtyard; the map marks the centre of the city.", sources=[dict(url=P, what_it_supports="Title, inscription", seen="page")]),
  view=dict(size=[728, 922], target=dict(x=443, y=208), how="Direction and scale not measured, because we do not know the courtyard."),
  clues=[dict(text="Inscription: \"C. Agricola p. d. 8t. Juli 1842\".", source=P), one, real, dict(text="Francis Baily observed the corona and the prominences of this eclipse from Italy.", source="https://en.wikipedia.org/wiki/Solar_eclipse_of_July_8,_1842")],
  weak_points=["Without the courtyard we cannot check the direction or the height of the Sun.", "Agricola may have worked it up later from memory. The pink tongues are much too large."],
  sources=[dict(url=P, what_it_supports="Title, inscription, collection, image", seen="page")]))
Q = W + "558586-die-totale-sonnenfinsterniss-vom-8-july-1842-um-655-m-frueh-in-wien-auf-der-biberbastey-von-c-otts-caffehaus/"
save(dict(event, id="schoeller-eclipse-biberbastei-1842", conf_fixed="confirmed", title="The Total Solar Eclipse of 8 July 1842, from C. Ott's Coffee House on the Biberbastei", artist="Johann Christian Schoeller", artist_dates="1782-1851", inventory="75716", page_url=Q,
  image=dict(local="datos/img/casos/schoeller-eclipse-biberbastei-1842.jpg", page=Q, licence="CC0", credit="Wien Museum, cropped"),
  headline="Five minutes to seven, by the coffee-house clock", real_sky=SKY,
  summary="Half of Vienna seems to have gone up to the bastion. A boy crouches on the grass, a dog barks, and nearly everyone else points at the sky. Schoeller wrote the day, the hour and the spot under the picture: 8 July 1842, 6:55 in the morning, the Biberbastei, from C. Ott's coffee house. By our computation the dark lasted from 6:49 to 6:51. His clock was about five minutes fast, or he rounded.",
  site=dict(place="Biberbastei, Vienna", country="Austria", observer=dict(lat=48.2115, lon=16.3805), certainty="sure", how_identified="Written by the painter under the picture. The bastion is gone; we used the middle of the street that keeps its name.", sources=[dict(url=Q, what_it_supports="Title, inscription", seen="page")]),
  view=dict(size=[754, 600], target=dict(x=377, y=132), how="Direction not measured. We have not identified the church or the chimneys on the horizon."),
  clues=[dict(text="Inscription: \"Die totale Sonnenfinsterniss vom 8 July 1842 um 6.55 M. früh in Wien auf der Biberbastey von C. Ott's Cafféhaus\".", source=Q), real, one],
  weak_points=["The hour is four to six minutes later than the real one in local mean time, and nine to eleven later in sundial time.", "We could not check the direction. The Sun hangs in the centre, over a church tower, where a painter would like to have it."],
  sources=[dict(url=Q, what_it_supports="Title, inscription, collection, image", seen="page")]))
S = W + "418541-sonnenfinsternis-8-juli-1842/"
save(dict(event, id="schoeller-eclipse-crowd-1842", conf_fixed="reported", title="Solar Eclipse, 8 July 1842", artist="Johann Christian Schoeller", artist_dates="1782-1851", inventory="65303", page_url=S, already_dated=dict(by="The Wien Museum", result="8 July 1842, in the title", source=S),
  image=dict(local="datos/img/casos/schoeller-eclipse-crowd-1842.jpg", page=S, licence="CC0", credit="Wien Museum, cropped"),
  headline="The same crowd, without the caption", real_sky=SKY,
  summary="Schoeller painted the eclipse at least twice. This version has the same chimneys, the same church tower and the same pointing crowd as the one he labelled \"Biberbastey\", so it must be the same bastion. The museum's date is right, and there is no other choice: Vienna had only one total eclipse in his lifetime.",
  site=dict(place="Biberbastei, Vienna", country="Austria", observer=dict(lat=48.2115, lon=16.3805), certainty="probable", how_identified="Same skyline as his labelled version in the same museum.", sources=[dict(url=Q, what_it_supports="The labelled version", seen="page")]),
  view=dict(size=[676, 487], target=dict(x=335, y=60), how="Direction not measured."),
  clues=[one, real, dict(text="The labelled version gives the place and the hour.", source=Q)],
  weak_points=["The Sun is higher here than in the other version, so at least one of them is not to scale."],
  sources=[dict(url=S, what_it_supports="Title, collection, image", seen="page")]))
def no(i, src, page, lic, credit, **k):
    im = Image.open(R / src).convert("RGB"); im.thumbnail((1280, 1280)); im.save(R / f"datos/img/casos/{i}.jpg", quality=88)
    c = dict(id=i, page_url=page, image=dict(local=f"datos/img/casos/{i}.jpg", page=page, licence=lic, credit=credit), category="undatable", view={}, clues=[], weak_points=[], sources=[dict(url=page, what_it_supports="Title, date, collection", seen="page")], already_dated=None, researched_by="AI", source_batch="Y"); c.update(k)
    c["site"]["sources"] = [dict(url=page, what_it_supports="Title and place")]; save(c)
I = {}
for b in ("Y1-holanda", "Y3-viajeros"):
    o = {x["id"]: x for x in json.load(open(R / f"agentes/neon/{b}.out.json"))}
    for x in json.load(open(R / f"agentes/neon/{b}.in.json")): I[x["id"]] = dict(x, out=o.get(x["id"], {}))
V, RI = "© Victoria and Albert Museum, London", "Rijksmuseum, Amsterdam"; VA = "https://collections.vam.ac.uk/item/"; RK = "https://www.rijksmuseum.nl/nl/collectie/"
def go(k, i, page, lic, credit, **a): no(i, I[k]["image"], page, lic, credit, **a)
go("rp200298054", "veth-mill-laren-moonlight-1886", RK + "RP-P-1926-600", "CC0", RI, title="Mill at Laren by Moonlight", artist="Jan Veth", artist_dates="1864-1925", year_text="1886", museum="Rijksmuseum, Amsterdam",
  summary="A windmill, almost lost in the dark, and a full Moon beside it. Laren is on the map, but a mill turns to face the wind, and there is nothing else in the etching to tell us which way Veth was looking. Every full Moon of 1886 would do.",
  sky=dict(body="moon", phase="full"), site=dict(place="Laren, North Holland", country="Netherlands", certainty="sure"), window=dict(start="1886-01-01", end="1886-12-31", why="Date given by the museum"))
go("eu90402SK_A_2270", "jongkind-rotterdam-moonlight-1881", RK + "SK-A-2270", "CC0", RI, title="Rotterdam by Moonlight", artist="Johan Barthold Jongkind", artist_dates="1819-1891", year_text="1881", museum="Rijksmuseum, Amsterdam",
  summary="Jongkind signed this in 1881, in France, twelve years after his last trip to the Netherlands. He painted the harbour from memory and old sketches. The clouds and the Moon are marvellous, but they belong to no night in particular.",
  sky=dict(body="moon", phase="full"), site=dict(place="Rotterdam", country="Netherlands", certainty="sure"), window=dict(start=None, end=None, why="Painted from memory"))
go("rp20010466", "jelgerhuis-westerdok-moonlight", RK + "KOG-AA-2-2-81", "CC0", RI, title="View of the Westerdok by Moonlight", artist="Johannes Jelgerhuis", artist_dates="1770-1836", year_text="undated", museum="Rijksmuseum, Amsterdam (Royal Antiquarian Society)",
  summary="A quay in Amsterdam, a wooden barrier across the harbour and a high full Moon. If Jelgerhuis was looking out over the open water of the IJ, he was looking north, and the full Moon never stands there. But we are not sure of the quay, and the drawing has no date, so we leave it here and not among the impossible Moons.",
  sky=dict(body="moon", phase="full"), site=dict(place="Westerdok, Amsterdam", country="Netherlands", certainty="weak"), window=dict(start=None, end="1836-12-31", why="The artist died in 1836"))
go("vamO1190280", "marshall-marken-moonlight-1898", VA + "O1190280", V, V, title="Moonlight over Marken", artist="Herbert Menzies Marshall", artist_dates="1841-1913", year_text="1898", museum="Victoria and Albert Museum, London",
  summary="A pale Moon in a pink sky, flat water and a steeple among trees. The title says Marken, but the island had no church tower like that one in 1898. Until someone recognises the steeple, the Moon has no direction.",
  sky=dict(body="moon", phase="full"), site=dict(place="Marken or the coast near it", country="Netherlands", certainty="weak"), window=dict(start="1898-01-01", end="1898-12-31", why="Dated by the artist"))
go("vamO1363773", "newton-propylaea-moonlight-1883", VA + "O1363773", V, V, title="The Propylaea on the Acropolis, Moonlight", artist="Alfred Pizzey Newton", artist_dates="1830-1883", year_text="1883", museum="Victoria and Albert Museum, London",
  summary="We know exactly where Newton stood: on the steps of the Propylaea in Athens, looking towards the hills in the north-west. The Moon lights the marble from outside the picture, and a handful of stars hang over the plain. They form no pattern we can name, and he finished the watercolour in 1883, from sketches made the autumn before.",
  sky=dict(body="stars", phase=None, why_phase="The Moon is outside the picture"), site=dict(place="Propylaea, Acropolis of Athens", country="Greece", certainty="sure"), window=dict(start="1882-09-01", end="1882-11-30", why="His visit to Athens, in autumn 1882"))
go("vamO113498", "poynter-salute-moonlight-1868", VA + "O113498", V, V, title="Santa Maria della Salute, Venice: Moonlight", artist="Edward John Poynter", artist_dates="1836-1919", year_text="1868", museum="Victoria and Albert Museum, London",
  summary="Venice in blue, seen from the waterfront near St Mark's. The Moon is somewhere outside the sheet. All that is left in the sky is a bright dot and a fainter one, and any of a dozen stars or planets could be either.",
  sky=dict(body="stars", phase=None, why_phase="The Moon is outside the picture"), site=dict(place="Waterfront by the Giardini Reali, Venice", country="Italy", certainty="probable"), window=dict(start="1868-01-01", end="1868-12-31", why="Dated by the artist"))
