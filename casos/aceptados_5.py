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
if __name__ == "__main__": run()
