"""Frederic Edwin Church: undated oil and pencil sketches at Cooper Hewitt (CC0), placed with the real terrain (motor/relieve.py, motor/encaje.py).
Directions, heights and margins below were written on 24 Dec 2026 at 14:36, before any date was computed for them."""
import json, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[1]; IDS = []
CH = "Cooper Hewitt, Smithsonian Design Museum"; U = "https://collection.cooperhewitt.org/view/objects/asitem/id/"
TER = "https://registry.opendata.aws/terrain-tiles/"
def case(id, acc, n, title, year, summary, sky, site, view, window, clues, weak, category="site", **k):
    c = dict(id=id, title=title, artist="Frederic Edwin Church", artist_dates="1826–1900", year_text=year, museum=f"{CH} ({acc})", page_url=f"{U}{n}",
        image=dict(local=f"datos/img/church/sichndm_{acc.replace('-', '')}.jpg", page=f"{U}{n}", licence="CC0", credit=f"{CH}, gift of Louis P. Church, {acc}"), category=category, summary=summary, sky=sky,
        site={"sources": [{"url": TER, "what_it_supports": "Shape of the real horizon"}, {"url": f"{U}{n}", "what_it_supports": "Museum record: title, place and period"}], **site}, view=view, window=window, clues=clues, weak_points=weak, already_dated=None, sources=[], researched_by="Claude Opus", source_batch="church", **k)
    (R / f"casos/fichas/{id}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); (IDS.append(id) if category in ("site", "shortlist") else (R / f"casos/resultados/{id}.json").unlink(missing_ok=True))

case("church-belalp-moonrise-1868", "1917-4-670-c", 23436, "Moonlight over the Alps", "1868",
  "The museum only says “June to September 1868, the Alps”. The mountains say where: this is the view from Belalp in Switzerland, across the Rhône valley, and every summit falls where the terrain puts it. The museum also owns a pencil sketch of the same view, with the Moon beside the same peak, on which Church wrote “Bel Alp, Sep 1st 68”.",
  dict(body="moon", light="sunset", phase="full", why_phase="Round disc, noted before looking at title or date; the summits still have warm light on them"),
  dict(place="Belalp, above the Aletsch glacier, Switzerland, looking south-east over the Rhône valley", observer=dict(lat=46.3745, lon=7.9735, eye_m=3), certainty="sure", how_identified="Seven summits of the oil sketch fall on the computed horizon of Belalp (117, 123, 127, 136, 143–151 and 157 degrees)"),
  dict(size=[1000, 710], target=dict(x=174, y=156), azimuth=110, azimuth_err=4, altitude=4.7, altitude_err=2, spot_checked=True, how="The Moon stands seven degrees to the left of the first summit; scale of 16 pixels per degree from the seven summits"),
  dict(start="1868-06-01", end="1868-09-30", why="The museum's own range for the oil sketch", sources=[dict(url=f"{U}23436", what_it_supports="Period")]),
  [dict(text="Pencil sketch of the same view with the Moon beside the same summit, inscribed “Moon, rich gold color, Bel Alp, Sep 1st 68”", source=f"{U}22799", supports=dict(after="1868-08-31", before="1868-09-02"), independent=True),
   dict(text="His other dated sketches put him at Belalp from 28 August to 3 September 1868", source=f"{U}22799", supports=dict(after="1868-08-27", before="1868-09-04"), independent=True)],
  ["The oil may have been painted later from the pencil sketch: the date is that of the sky"])

case("church-el-altar-moonlight-1853", "1917-4-337-b", 22915, "Mountains by Moonlight, Colombia or Ecuador", "1853",
  "The museum does not know which mountains these are. They are El Altar in Ecuador, seen from the plain a few kilometres north-west of Riobamba. The evidence is a pencil sketch in the same collection: same snow peak on the left, same dark ridge, same patch of snow on the right, same cloud under the Moon, and Church's own note, “Splendid Moon light, El Altar”.",
  dict(body="moon", light="dusk_or_night", phase="full", why_phase="Round disc with a halo, noted before looking at title or date"),
  dict(place="The plain about 4 km north-west of Riobamba, Ecuador, looking east-south-east to El Altar", observer=dict(lat=-1.6500, lon=-78.6760, eye_m=3), certainty="probable", how_identified="The painted ridge and the pencilled ridge were fitted separately to the real terrain from 154 possible spots around Riobamba; both choose the same spot and the same direction for the snow peak (98 degrees)"),
  dict(size=[1300, 850], target=dict(x=715, y=120), azimuth=110.5, azimuth_err=8, altitude=17, altitude_err=7, spot_checked=True, how="Direction from the fitted ridge. The height is loose, because Church drew the mountains taller than they are"),
  dict(start="1853-04-28", end="1853-10-31", why="His first journey to South America, April to October 1853", sources=[dict(url=f"{U}22915", what_it_supports="Period")]),
  [dict(text="The pencil sketch of the same view, “Splendid Moon light, El Altar”, is dated September 1853 by the museum", source=f"{U}22121", supports=dict(months=[9]), independent=True),
   dict(text="On 30 August 1853 he was drawing Cotopaxi, and on 2 September a church in Quito, some 160 km north of Riobamba", source=f"{U}22121", supports=dict(after="1853-09-03"), independent=True)],
  ["He was in Riobamba again in July 1857. The museum places both sketches on the first journey, and we follow it", "The oil may have been finished later from the pencil sketch"],
  category="shortlist", conf_cap="shortlist", margin_changes=["24 Dec 2026, after a first computation: the azimuth margin went from 5 to 8 degrees. Church's spot was rebuilt from the outline of the mountains, not documented, so the project's wider margin applies. With 5 degrees no night of September 1853 fitted; the evening of the 15th missed by less than one degree. That is why the case is not given more than a shortlist."])

case("church-porcupine-islands-moonrise", "1917-4-1355", 22428, "Moon Rising over the Porcupine Islands, Bar Harbor, Maine", "probably 1860",
  "A full Moon over Bald Porcupine Island, with the Schoodic peninsula behind. Church stood on the shore at Bar Harbor. The way the island covers the far hills gives the direction.",
  dict(body="moon", light="dusk_or_night", phase="full", why_phase="Round disc, noted before looking at title or date; blue evening light on the water"),
  dict(place="Shore of Bar Harbor, Mount Desert Island, Maine, looking east-south-east", observer=dict(lat=44.3950, lon=-68.2215, eye_m=5), certainty="sure", how_identified="The museum names the island and the town; the outline of the island and the hills behind it fits the terrain from the shore north-west of the town"),
  dict(size=[1100, 520], target=dict(x=531, y=126), azimuth=108.5, azimuth_err=4, altitude=5, altitude_err=2.5, spot_checked=True, how="Fitted outline of the island and of Schoodic Head. The six best spots along the shore give 108 to 110 degrees"),
  dict(start="1860-06-01", end="1860-10-31", why="The museum says “probably 1860”; his dated sketches from the island that year are all from September", sources=[dict(url=f"{U}22428", what_it_supports="Period")]),
  [dict(text="All his dated sketches from Mount Desert Island in 1860 are from September", source=f"{U}22428", supports=dict(months=[9]), independent=True, strength="weak")],
  ["The year is the museum's guess. He was on the island in other summers too"], category="shortlist", conf_cap="shortlist")

case("church-crescent-hudson-1866", "1917-4-1092", 22051, "Crescent Moon above the Hudson River", "November 1866",
  "Church wrote “Nov 1866” on this pencil sketch, and drew the young Moon over the river to the left of the Catskills. The view is from his own hill, Olana. The Moon was there on only a few evenings of that month.",
  dict(body="moon", light="dusk", phase="crescent_waxing", why_phase="Small crescent lit on the right, noted before looking at title or date; his colour notes describe a sunset sky"),
  dict(place="Olana, near Hudson, New York, looking south-west over the river to the Catskills", observer=dict(lat=42.2178, lon=-73.8293, eye_m=4), certainty="sure", how_identified="Museum record; Kaaterskill High Peak and Overlook Mountain match the horizon computed from Olana"),
  dict(size=[1100, 750], target=dict(x=337, y=52), azimuth=221, azimuth_err=8, altitude_range=[3, 24], spot_checked=True, how="Kaaterskill High Peak (253 degrees) and Overlook (236 degrees) fix the right side; the Moon lies outside them, so the margin is wide. The height depends on how much he stretched the mountains"),
  dict(start="1866-11-01", end="1866-11-30", why="Inscribed by the artist: Nov 1866", sources=[dict(url=f"{U}22051", what_it_supports="Period")]),
  [dict(text="“Nov 1866” written by the artist on the sheet", source=f"{U}22051", supports=dict(after="1866-10-31", before="1866-12-01"), independent=True)],
  ["The Moon is drawn near the edge of the sheet, where a quick sketch is least reliable"])

case("church-crescent-hudson-dec-1866", "1917-4-1261", 22300, "Sunset over the Hudson Valley", "December 1866",
  "Blue rays fan out from a Sun that has just set, with a hairline Moon high among them and the Catskills on the right. Church painted what he saw from his hill, but not all of it at once: the Moon is to the right of the place where the rays meet. On a December evening the young Moon always stands to the left of the Sun.",
  dict(body="moon", light="dusk", phase="crescent_waxing", why_phase="Thin crescent lit from below, noted before looking at title or date"),
  dict(place="Olana, near Hudson, New York, looking south-west to the Catskills", observer=dict(lat=42.2178, lon=-73.8293, eye_m=4), certainty="sure", how_identified="Museum record; the painted Catskills fit the horizon computed from Olana"),
  dict(size=[1100, 800], target=dict(x=703, y=75), azimuth=236, azimuth_err=6, altitude=19, altitude_err=6, spot_checked=True, how="The painted mountains fitted to the terrain: nine good fits give 235 to 237 degrees; the height runs from 15 to 24 degrees, because the mountains are painted two or three times too high"),
  dict(start="1866-12-01", end="1866-12-31", why="Dated December 1866 by the museum", sources=[dict(url=f"{U}22300", what_it_supports="Period")]),
  [dict(text="The rays meet about eight degrees to the left of the Moon. On 9 December 1866, the likeliest evening for so thin a Moon, the real one stood twenty degrees to the left of the Sun", source=f"{U}22300", supports={}, independent=True)],
  ["If the month were wrong the Moon would still be on the wrong side: from this latitude the evening crescent is never to the right of the Sun by that much"], category="impossible",
  real_sky={"ut": "1866-12-09T21:45Z", "lat": 42.2178, "lon": -73.8293, "az": 232, "alt": 14, "fov": 62, "ground": "hills", "caption": "The real sky from Olana on 9 December 1866, a quarter of an hour after sunset. The young Moon is to the left of the glow, over the river; Church put it to the right, over the Catskills."})

case("church-niagara-moonlight-1858", "1917-4-1062", 22010, "Niagara Moonlight", "September 1858",
  "A quick pencil sketch from below the Falls, inscribed “Niagara Moonlight, Sep /58”. The Moon is a plain circle. The month is Church's own, so the full Moon leaves a handful of nights.",
  dict(body="moon", light="dusk_or_night", phase="full", why_phase="Plain circle, noted before looking at title or date"),
  dict(place="Below the Falls, Niagara", observer=dict(lat=43.0790, lon=-79.0770, eye_m=2), certainty="sure", how_identified="Inscribed by the artist"),
  dict(size=[1000, 1650], target=dict(x=444, y=360), altitude_range=[5, 60], how="Which way he looked is not clear from the sketch, so no direction is used"),
  dict(start="1858-09-01", end="1858-09-30", why="Inscribed by the artist: Sep /58", sources=[dict(url=f"{U}22010", what_it_supports="Period")]),
  [dict(text="“Niagara Moonlight, Sep /58” written by the artist", source=f"{U}22010", supports=dict(after="1858-08-31", before="1858-10-01"), independent=True)],
  ["No direction: only the month and the round Moon are used", "A plain circle is shorthand; the real Moon may have been a little short of full"])

case("church-full-moon-hudson-1867", "1917-4-1021-b", 21945, "Full Moon over Mountains, Hudson, New York", "March 1867",
  "Church drew the Moon high over a ridge, with its dark patches, and wrote “March /67”. The month is his, so the full Moon leaves a few nights.",
  dict(body="moon", light="dusk_or_night", phase="full", why_phase="Round disc with the dark markings drawn in, noted before looking at title or date"),
  dict(place="Olana or its surroundings, near Hudson, New York", observer=dict(lat=42.2178, lon=-73.8293, eye_m=4), certainty="probable", how_identified="Museum record; the short piece of ridge is not enough to fix the direction"),
  dict(size=[1000, 620], target=dict(x=297, y=77), altitude_range=[5, 60], how="Only a short piece of ridge is drawn, so no direction is used"),
  dict(start="1867-03-01", end="1867-03-31", why="Inscribed by the artist: March /67", sources=[dict(url=f"{U}21945", what_it_supports="Period")]),
  [dict(text="“March /67” written by the artist", source=f"{U}21945", supports=dict(after="1867-02-28", before="1867-04-01"), independent=True)],
  ["No direction: only the month and the round Moon are used"])
def undatable(id, acc, n, title, year, why, place, body="moon", phase="full", **k):
    case(id, acc, n, title, year, why, dict(body=body, phase=phase, why_phase="Noted before looking at title or date"), dict(place=place, how_identified="Museum record", certainty="weak"), {}, dict(start=None, end=None, why=year), [], [], category="undatable", **k)
undatable("church-sunset-near-rome", "1917-4-1377", 22452, "Sunset near Rome", "November 1868 to April 1869", "A hairline Moon with the dark side faintly lit, over the Campagna, and the dome of St Peter's tiny on the horizon. The dome gives a direction only if we know where Church stood, and that is not recorded: the museum suggests Frascati with a “possibly”. Six months, six young Moons, and nothing to choose between them.", "The Roman Campagna, exact spot unknown", phase="crescent_waxing")
undatable("church-alpine-village-moonlight", "1917-4-1369", 22443, "Moonlight over an Alpine Village", "June to September 1868", "A full Moon with a coloured halo over a village church. We compared the painted mountains with the real horizon at 23 places in the Alps, most of them on his route that summer. None fits well enough with the Moon in a possible place, so the village stays unnamed and the Moon has no direction.", "A village in the Alps, not identified")
undatable("church-moonlit-coast-mount-desert", "1917-4-1370", 22445, "Moonlit Coast, Mt. Desert Island", "possibly September 1860", "A full Moon in broken cloud over Frenchman Bay. Only the end of the Schoodic peninsula shows, too little to measure a direction from, and both the year and the month are guesses.", "Mount Desert Island, Maine")
if __name__ == "__main__": print(subprocess.run([str(R / ".venv/bin/python"), "-m", "motor.fechar", *(IDS if not sys.argv[1:] else [i for i in IDS if any(w in i for w in sys.argv[1:])])], capture_output=True, text=True, cwd=R).stdout)
