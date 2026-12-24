"""Case file of Augustus Egg's Past and Present, No. 3. The numbers come from motor/egg.py."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[1]
W = "https://en.wikipedia.org/wiki/Past_and_Present_(paintings)"; F = "https://catalog.folger.edu/record/26527"; T = "https://www.tate.org.uk/art/artworks/egg-past-and-present-no-3-n03280"; B = "https://victorianweb.org/painting/egg/paintings/barnes2.html"; C = "https://commons.wikimedia.org/wiki/File:Past_and_Present_Number_Three.jpg"
c = dict(id="egg-past-and-present-1857", title="Past and Present, No. 3", artist="Augustus Leopold Egg", artist_dates="1816-1863", year_text="1858", museum="Tate, London", inventory="N03280", wikidata="Q28533841", page_url=T,
  image=dict(local="datos/img/casos/egg-past-and-present-1857.jpg", commons_file="Past and Present Number Three.jpg", page=C, licence="Public domain", credit="Tate, via Wikimedia Commons"),
  category="event", conf_fixed="shortlist", date="1857-07-31", headline="The night in the story: 31 July 1857",
  summary="Egg told the ruin of a family in three pictures. In two of them the same Moon shines at the same moment: over the orphaned daughters, and over their mother under the Adelphi arches by the Thames. He showed them in May 1858 with a page from an invented diary. It is dated \"August the 4th\" and says the mother was seen \"on Friday last near the Strand\". A theatre bill on the wall advertises Victims, a play that opened on 8 July 1857. So the diary can only mean 1857, and that Friday was 31 July. We looked up the sky. After sunset a Moon 77% lit stood low in the south, about ten degrees up. The Moon Egg painted is 69 to 82% lit, and low over the river.",
  real_sky=dict(ut="1857-07-31T21:20Z", lat=51.5085, lon=-.1225, az=178, alt=4, fov=60, ground="water", caption="The real sky over the Thames on Friday 31 July 1857, an hour and a half after sunset. The view is turned to the Moon, so compare its height and its shape, not the side."),
  sky=dict(body="moon", phase="gibbous", light="dusk", lit_side="right", why_phase="Measured on both pictures: 69 to 82% lit, with the round edge at the lower right, 122 to 126 degrees clockwise from the top.", other_bodies=[]),
  site=dict(place="The Adelphi arches, by the Thames, London", country="United Kingdom", observer=dict(lat=51.5085, lon=-.1225), certainty="probable", how_identified="The diary names the Strand, and writers on the picture name the Adelphi arches just below it.", sources=[dict(url=W, what_it_supports="The arches and the text of the diary", seen="page")]),
  view=dict(size=[1536, 1264], target=dict(x=1291, y=433), horizon_y=745, how="Direction not measured: the far bank was not identified."),
  clues_title="How well it fits",
  clues=[dict(text="The diary, printed in the exhibition catalogue: \"August the 4th. Have just heard that B— has been dead more than a fortnight\". The mother \"was seen on Friday last near the Strand\".", source=W),
    dict(text="The bill on the wall reads Victims. Tom Taylor's comedy of that name was first performed at the Haymarket Theatre on 8 July 1857.", source=F),
    dict(text="4 August 1857 was a Tuesday, so \"Friday last\" was 31 July. The Moon was 77% lit and growing, due south at eight and 9 degrees high an hour later.", source="Our computation"),
    dict(text="Only about one night in 23 has a growing Moon of that shape that low before midnight.", source="Our computation")],
  already_dated=[],
  weak_points=["The diary does not say that the pictures show that Friday. We assume it, because it is the only night it mentions.",
    "The tilt is off. At ten in the evening the round edge of the real Moon pointed at 103 degrees, and Egg painted it at about 124. That is more than the 15 degrees we had allowed.",
    "The arches face roughly south-east and the real Moon was in the south, so it would have stood farther to the right, perhaps out of sight.",
    "This is the night of the story, not the night of the painting. Egg worked in a studio. He could have copied a Moon from another evening: that of 28 September 1857, for example, fits the tilt as well.",
    "It may be luck. We knew the phase of that night before measuring the pictures with our program, though not the tilt."],
  sources=[dict(url=T, what_it_supports="Title, year, collection", seen="page"), dict(url=W, what_it_supports="Text of the diary, theatre bills, the same Moon in both pictures", seen="page"), dict(url=B, what_it_supports="The same Moon in both pictures; the date in the diary", seen="page"), dict(url=F, what_it_supports="First performance of Victims, 8 July 1857", seen="search result"), dict(url=C, what_it_supports="Image", seen="page")],
  researched_by="Claude")
(R / f"casos/fichas/{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); print("ok", c["id"])
G = "https://commons.wikimedia.org/wiki/File:G%C3%89R%C3%94ME_Jean-L%C3%A9on_Le_Forum,_la_nuit_Huile_sur_bois.jpg"; M = "https://musees-reims.fr/oeuvre/le-forum-la-nuit"
g = dict(id="gerome-forum-night", title="Le Forum, la nuit", artist="Jean-Léon Gérôme", artist_dates="1824-1904", year_text="1842", museum="Musée des Beaux-Arts, Reims", wikidata="Q115740881", page_url=M,
  image=dict(local="datos/img/casos/gerome-forum-night.jpg", commons_file="GÉRÔME Jean-Léon Le Forum, la nuit Huile sur bois.jpg", page=G, licence="Public domain", credit="Via Wikimedia Commons"),
  category="undatable", summary="The Column of Phocas and the Temple of Saturn stand under a sky full of stars, dozens of them, large and small, as if copied from life.",
  why_undatable="We measured the 40 brightest stars and compared them with the real sky over Rome at every hour of the year. The best match was hardly better than for the same sky seen in a mirror, or for dots thrown at random. The stars are decoration, or too loosely placed to read.",
  sky=dict(body="stars", phase="-", light="night", other_bodies=[]), site=dict(place="Roman Forum, by the Column of Phocas", country="Italy", observer=dict(lat=41.8925, lon=12.4849), certainty="sure", how_identified="The column and the Temple of Saturn still stand.", sources=[dict(url=M, what_it_supports="Title and collection", seen="record")]),
  clues=[], weak_points=["We assumed a level view, a scale between 20 and 48 pixels per degree and a direction between west-north-west and south-south-west."], sources=[dict(url=M, what_it_supports="Title and collection", seen="record"), dict(url=G, what_it_supports="Image", seen="page")], researched_by="Claude")
(R / f"casos/fichas/{g['id']}.json").write_text(json.dumps(g, indent=1, ensure_ascii=False)); print("ok", g["id"])
