"""Batches R12, R08 and S02 (23 Dec 2026, late). Reviewed one by one. Run: .venv/bin/python casos/aceptados_5.py [word]"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from agentes.aceptar import ok, run
U = lambda d, why, **k: ok(d, category="undatable", why_undatable=why, **k)
D = dict(artist_dates="1788-1857"); F = dict(artist_dates="1802-1842")
# R12
U("dahl-view-from-vaekero-near-christiania", "Dahl drew this shore on 25 June 1826 and painted it in Dresden the next January. The Moon is not the one of that day: it hangs over the fjord to the south, while the real one rose at about eleven at night, in the east. He may have seen it on another evening, or made it up.", title="View from Vækerø near Christiania", **D)
U("dahl-larvik-by-moonlight", "Painted in 1839 from sketches made in 1834. Dated drawings put Dahl in Larvik on 17 June and 3 October of that year. In June the Moon was up, but higher and further to the right than here, and in October it had almost gone. Clouds hide its shape, so no other night can be tested.", title="Larvik by Moonlight", **D)
U("dahl-view-of-stege-in-moonlight", "Dahl visited the island of Møn in July 1814 and dated the canvas 1815. The church, the bridge and the windmill do not line up as they do from any one spot, so the full Moon has no reliable direction.", title="View of Stege in Moonlight", **D)
U("dahl-vesuvius-in-eruption-moonlight", "The Moon is behind the sail. The eruption gives the winter of 1820-21, but the shore he stood on is a guess, and 17 nights fit.", title="Vesuvius in Eruption, Moonlight", **D)
U("dahl-holmestrand", "We could not decide whether the disc is the Sun or the Moon, and the title gives only the town.", title="Holmestrand", **D)
U("fearnley-a-terrace-in-amalfi-in-moonlight", "The Moon is hidden behind the awning. Fearnley painted another terrace in Amalfi on 28 July 1833, but the museum places this one, with a \"presumably\", in 1834. Twenty-one summer nights fit.", title="A Terrace in Amalfi in Moonlight", **F)
U("fearnley-the-bridge-of-hauge-outside-arendal", "Fearnley drew the bridge on 4 September 1828 and painted it in Dresden the next year. On the evening of the drawing there was no Moon: a thin crescent rose after midnight. The moonlight was added in the studio.", title="The Bridge of Hauge outside Arendal", **F)
U("fahlcrantz-view-of-uppsala-landscape-by-moonlight", "The cathedral gives the direction of the full Moon, but nothing gives the month. Fahlcrantz painted the same view several times, and 12 nights of 1820 fit.", title="View of Uppsala, Landscape by Moonlight", artist_dates="1774-1861")
U("sinding-mellom-dag-og-natt-lofoten", "The mountain could not be identified, so the full Moon has no direction, and the picture has no sure year.", title="Between Day and Night, Lofoten", artist_dates="1842-1902")
# S02
ok("peterssen-summer-night-at-sand", id="peterssen-sando-1884", category="shortlist", artist_dates="1852-1928", drop_clues=(0,), headline="Around the full Moon of July or August 1884",
   summary="A round Moon hangs low over the fields of a small Norwegian island, in the last light of the evening. The canvas says SANDØ, and a letter Peterssen wrote there on 24 July 1884 places him on the island from late June.",
   site={"place": "Sandø, a small island off Hvasser, Norway"},
   view={"azimuth": None, "azimuth_err": 0, "how": "We could not find the field, so there is no direction. Only the shape of the Moon, its height and the twilight count."},
   add_weak=["Nothing tells us when he left the island. We allowed until 15 September."])
U("munthe-evening-in-eggedal", "Munthe spent the summer of 1888 in Eggedal. A crescent lit on the right belongs in the west after sunset, but the view seems to look south, down the valley. We could not confirm which hill is in the centre, so the direction may be wrong.", title="Evening in Eggedal", artist_dates="1849-1929")
U("astrup-spring-night-in-the-garden", "Astrup painted this garden, this apple tree and this full Moon again and again from 1903 on. It is a remembered evening, not one night.", title="Spring Night in the Garden", artist_dates="1880-1928")
U("astrup-night-in-spring", "The same garden and the same full Moon as in Astrup's other Spring Night. He repeated the scene for years.", title="Night in Spring", artist_dates="1880-1928")
U("jansson-sunrise-over-the-rooftops-motif-from-s", "A winter sunrise, dated 1903 on the canvas. No roof or tower is certain, and the low Sun fits some 200 mornings of two winters.", title="Sunrise over the Rooftops, Stockholm", artist_dates="1862-1915")
U("eugen-sunset-from-the-blue-villa", "Prince Eugen wrote \"Florens 1898\" on it. We could not find where his rented blue villa stood, so the Sun has no direction.", title="Sunset from the Blue Villa", artist="Prince Eugen of Sweden", artist_dates="1865-1947")
# R08
ok("levitan-twilight-castle", id="levitan-twilight-castle-1898", category="site", conf_cap="shortlist", title="Twilight. Castle", artist_dates="1860-1900", headline="Four evenings in May 1898",
   summary="A very thin Moon hangs in a green dusk beside a dark mock-Gothic castle. It is the house of the Morozov estate at Uspenskoye, near Moscow, where Levitan is said to have painted it in the summer of 1898. The house stands at an angle to the compass, and that is what narrows the date: from the lawn, a crescent that high and that far left of the spire was there only from 22 to 25 May.",
   weak_points=["A crescent this thin, this high and at this point of the sky fits late May. If the picture really shows high summer, he moved the Moon or added it in the studio.", "One building gives the direction and the scale, so both are approximate."],
   site={"observer": {"lat": 55.7153, "lon": 37.0628}, "place": "The lawn south-east of the manor house at Uspenskoye, near Moscow"},
   view={"azimuth": 289, "azimuth_err": 15, "how": "OpenStreetMap shows the long axis of the house running at 36 degrees, so its two long fronts face south-east and north-west. A thin evening crescent belongs in the west, so Levitan was looking north-west, at about 306 degrees. The Moon is some 17 degrees left of the spire."},
   window={"start": "1898-05-01", "end": "1898-09-30", "why": "The MacDougall sale catalogue of 2009, on a study for this picture, says it was painted in the summer of 1898 at Uspenskoye. May is included because the trees are already in leaf.", "sources": [{"url": "https://macdougallauction.com/en/catalogue/view?id=3598", "what_it_supports": "Summer of 1898, Uspenskoye"}]},
   drop_clues=(0,), add_weak=["Levitan had already stayed on the estate in 1897. In that year the best evenings are 3 to 6 May and 3 to 5 June."],
   margin_changes=["The first reading took the front of the house to face due east and put the Moon at 253 degrees. The map showed the house is turned, so the direction was corrected to 289. The margins did not change."])
U("surikov-view-of-monument-to-peter-i-on-the-sen", "The Bronze Horseman and the cathedral give a sure direction, but the full Moon stood there on 37 nights of the two snowy seasons that Surikov could have used.", title="View of the Monument to Peter I on Senate Square, Saint Petersburg", artist_dates="1848-1916")
U("beggrov-view-of-the-neva-and-the-admiralty-emb", "The spire, the dome and the column fix the direction to a few degrees. But they meet at a point out on the river, so the view was put together in the studio, and 20 nights between 1879 and 1882 fit.", title="View of the Neva and the Admiralty Embankment on a Moonlit Night", artist_dates="1841-1914")
U("korovin-harbour-at-sevastopol", "Korovin painted it in 1916, probably from a hotel balcony. The full Moon fits 23 nights of that year.", title="Harbour at Sevastopol", artist_dates="1861-1939")
U("aivazovsky-kerch", "The Sun goes down in the south-west, as it does in late October, while people wade in the water as in summer. Aivazovsky composed his skies in the studio.", title="Kerch", artist_dates="1817-1900")
U("savrasov-night-on-the-sparrow-hills", "The Moon is behind the clouds, and nothing on the skyline tells which way he was looking.", title="Night on the Sparrow Hills", artist_dates="1830-1897")
U("repin-sunrise-over-the-western-dvina", "Repin had just bought a house by this river, near Vitebsk, in 1892. The far bank is only trees, so the Sun has no direction, and 139 mornings fit.", title="Sunrise over the Western Dvina", artist_dates="1844-1930")
U("yuon-the-sunset-on-volga-nizhny-novgorod", "We know the terrace and the year, 1911, but the Sun sets in that direction on 110 evenings from May to August.", title="Sunset on the Volga, Nizhny Novgorod", artist_dates="1875-1958")
# R09
M = dict(artist_dates="1863-1944")
U("munch-the-voice", "A summer night in the woods near Åsgårdstrand. The Moon and its reflection are one single golden shape, and there is no landmark across the fjord.", title="The Voice", **M)
U("munch-moon-light", "He looked east over the Oslo fjord, but nothing on the far shore fixes the direction, and 15 nights of 1895 fit.", title="Moonlight", **M)
U("munch-summer-night-by-the-beach", "The same shore and the same Moon as in his other pictures of Åsgårdstrand, with no landmark and two possible summers.", title="Summer Night by the Beach", **M)
U("munch-canal-at-sunset", "Painted at Warnemünde in 1908. We could not find the canal bank, and 153 evenings fit.", title="Canal at Sunset", **M)
U("munch-starry-night", "We know the very steps he stood on, at his house in Oslo. But the stars are halos that follow no constellation, and there is no Moon.", title="Starry Night", **M)
U("munch-house-in-the-summer-night", "His garden in Åsgårdstrand, under a scatter of dots. No constellation can be recognised.", title="House in the Summer Night", **M)
U("munch-evening", "A small full Moon over a field that nobody has identified.", title="Evening", image={"commons_file": None, "page": None, "licence": "not published: the file on Commons is CC BY-SA"}, **M)
U("kallela-view-over-a-lake-at-sunset", "One bright star in the sunset, probably Venus. Neither the lake nor the year is certain.", title="View over a Lake at Sunset", artist="Akseli Gallen-Kallela", artist_dates="1865-1931")
if __name__ == "__main__": run()
