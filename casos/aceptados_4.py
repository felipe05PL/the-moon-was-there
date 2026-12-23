"""Batches S01-S07 (23 Dec 2026): new landscapes found in the extended catalogue. Reviewed one by one. Run: .venv/bin/python casos/aceptados_4.py"""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from agentes.aceptar import ok, run
U = lambda d, why, **k: ok(d, category="undatable", why_undatable=why, **k)
BAADE = dict(artist_dates="1808-1879")
# S01
U("baade-dresden-at-sunset", "Three towers fix the direction of the glow: south-west, where the Sun sets in December and early January. But the trees are in full leaf. The sky and the season do not belong to the same day.", title="Dresden at Sunset", **BAADE)
U("baade-hestmanden", "Baade sailed past this mountain on the Arctic Circle in 1834. We could not find out from which side he drew it, so the Sun has no direction.", title="Hestmanden", **BAADE)
U("baade-winter-evening-in-dresden", "The thin crescent is lit on its left side, as it is only before dawn, but the title says evening. We could not find the spot, or the building that shines behind the trees.", title="Winter Evening in Dresden", **BAADE)
U("dahl-dresden-by-night", "The year, 1845, is on the picture, but not the month, and the bank he stood on is a guess. Twenty-one nights of that year fit.", title="Dresden by Night", artist_dates="1788-1857")
U("sohlberg-night-rros-church", "The church and the smelter chimney give the direction of the low, pale Moon, but the picture took two years and 39 nights fit. An oil sketch of 1903 shows the same view with no Moon at all.", title="Night (Røros Church)", artist_dates="1869-1935")
# S03
ok("kryer-badende-drenge", id="kroyer-badende-drenge-1908", category="shortlist", title="Bathing Boys (Badende drenge)", artist="Peder Severin Krøyer", artist_dates="1851-1909", headline="Four August evenings at Skagen",
   summary="An orange Moon has just come out of the sea while two boys bathe. Krøyer wrote \"SK. Aug. 1908\" in the corner: Skagen, August 1908. The month had one full Moon, and on four evenings, from 10 to 13 August, it came up over the sea around sunset, as he painted it.",
   add_weak=["\"August 1908\" may be the month he finished the canvas. He had painted the same subject before."])
U("ancher-a-fisherman-and-his-wife-on-the-beach", "Dated 1919, but the composition repeats one of 1899, so the Moon may be twenty years older than the canvas. In 1919 alone, 35 evenings fit.", title="A Fisherman and His Wife on the Beach", artist_dates="1849-1927")
U("ancher-sunset-at-skagen-beach", "The Sun, the sea and nothing else. Without a landmark there is no direction, and 1906 has 365 sunsets.", title="Sunset at Skagen Beach", artist_dates="1849-1927")
U("ancher-a-evening-scene-with-a-view-over-the-o", "Only sea and Sun, and no reliable year for the picture.", title="Evening View over the Sea", artist_dates="1849-1927")
U("kryer-evening-at-skagen", "Heather in flower means August or September of 1893, but nothing on the skyline could be identified, so the Sun has no direction.", title="Evening at Skagen", artist="Peder Severin Krøyer", artist_dates="1851-1909")
U("locher-at-sunset-skagen-beach", "The crescent is faint and we found no source for the year. Hundreds of evenings fit.", title="At Sunset, Skagen Beach", artist_dates="1851-1915")
U("mller-summer-evening-ryomgaard", "A single point of light over the roof of the manor house. One star or planet, with no other to compare it with, cannot be named.", title="Summer Evening, Ryomgaard", artist_dates="1864-1937")
# S04
U("grimshaw-view-of-southwark-bridge-at-night", "We could not tell which bank he stood on. One reading points the full Moon east-south-east, the other west-north-west.", title="View of Southwark Bridge at Night", artist_dates="1836-1893")
U("schikaneder-early-evening-at-hradcany", "The statue and the dome do not line up as they do from any spot we tried in Prague: the view seems to be put together in the studio.", title="Early Evening at Hradčany", artist_dates="1855-1924")
U("daubigny-my-nurse-s-cottage-the-house-of-mother", "The cottage at Valmondois could not be placed on a map, so the Moon has no direction.", title="My Nurse's Cottage, the House of Mother Bazot", artist_dates="1817-1878")
U("jongkind-night-scene-rotterdam", "Neither the canal nor the windmill could be identified. Jongkind was in Rotterdam in the late summers of 1866, 1867 and 1868.", title="Night Scene, Rotterdam", artist_dates="1819-1891")
U("jongkind-etretat-harbor", "This is not Étretat: the museum names the place as Saint-Valery-en-Caux. The Sun goes down where it does from May to August, but Jongkind was on this coast in 1850 and in 1851, and painted the canvas afterwards in Paris.", title="Saint-Valery-en-Caux, Sunset", artist_dates="1819-1891")
U("jongkind-sunset-near-overschie", "Even the museum has changed its mind between sunrise and sunset. One church tower is not enough to fix the direction.", title="Sunset near Overschie", artist_dates="1819-1891")
U("rottmann-the-hofe-goll-at-sunset", "Rottmann repeated this mountain in the studio for years, after a trip whose date we did not find.", title="The Hoher Göll at Sunset", artist_dates="1797-1850")
# S05
U("thaulow-midnight-in-amiens", "The bridge could not be identified, and it is not clear if the light in the sky is the Moon.", title="Midnight in Amiens", artist_dates="1847-1906")
U("gifford-sunset-over-new-york-bay", "Open water and no landmark.", title="Sunset over New York Bay", artist_dates="1823-1880")
U("hildebrandt-sunset-over-pedra-da-gavea-rio-de-jane", "Painted about 1860, long after the journey to Rio, from memory and old sketches.", title="Sunset over Pedra da Gávea, Rio de Janeiro", artist_dates="1817-1868")
U("achenbach-view-of-amsterdam-at-night", "A studio composition: the buildings do not form a real view.", title="View of Amsterdam at Night", artist_dates="1815-1910")
U("cullen-dawn-on-the-ouse-trench", "Four bright points close together at dawn. They may be stars or flares. We could not find the trench on a map.", title="Dawn on the Ouse Trench", artist_dates="1866-1934")
# S06
P = dict(artist_dates="1800-1880", artist="Henry Pether")
ok("pether-westminster-from-the-horse-ferry-quay", id="pether-westminster-horse-ferry-1852", category="impossible", headline="A full Moon where none can be", title="Westminster from the Horse-Ferry Quay by Moonlight", **P,
   summary="The Victoria Tower still has its crane, and the lamps are lit on the old Westminster Bridge. Tower and bridge show that Pether was looking due north, with a full Moon over the bridge, in the north-north-east. No full Moon has ever stood there. In the three years up to 1852, the date on the canvas, the nearest one came up 27 degrees further to the right.",
   real_sky={"ut": "1852-12-26T16:45Z", "lat": 51.4949, "lon": -0.1249, "az": 24, "alt": 13, "fov": 80, "ground": "water", "caption": "The real sky on 26 December 1852, looking north as Pether did. It was one of the evenings when the full Moon rose furthest north, and it was still out of the picture, to the right."})
SIX = "The sky is possible: a full Moon can stand there. But Pether used the same low Moon over water in picture after picture, "
U("pether-lambeth-palace-by-moonlight", SIX + "and 85 nights fit.", title="Lambeth Palace by Moonlight", **P)
U("pether-the-thames-and-greenwich-hospital-by-m", SIX + "and 89 winter nights fit.", title="The Thames and Greenwich Hospital by Moonlight", **P)
U("pether-twickenham-middlesex-by-moonlight", SIX + "and here only one landmark is certain, the church tower.", title="Twickenham, Middlesex, by Moonlight", **P)
U("pether-cheyne-walk-in-chelsea-london-by-moonl", SIX + "and he sold another version of this one, dated 1859.", title="Cheyne Walk in Chelsea, London, by Moonlight", **P)
U("pether-york-water-gate-and-the-adelphi-from-t", SIX + "and here the skyline and the foreground do not share one scale.", title="York Water Gate and the Adelphi from the River by Moonlight", **P)
U("pether-god-s-house-tower-by-moonlight", "Two men are looking at the sky with a telescope, by candlelight. But it is not certain which way the view faces, and at least 197 nights fit.", title="God's House Tower by Moonlight, Southampton", artist="Abraham Pether", artist_dates="1756-1812")
U("caffi-venice-festival-on-via-eugenia-today-v", "Another of Caffi's versions of the same festival. If it is the feast of Saint Peter, on 29 June, the real Moon only came close in 1839, and even then it was much lower than the one he painted.", title="Festival on Via Eugenia, Venice, at Night", artist_dates="1809-1866")
# S07
ok("lindholm-november-evening-at-hisingsvassen-goth", id="lindholm-hisingsvassen-1876", category="shortlist", image={"licence": "CC BY 4.0", "credit": "Gothenburg Museum of Art, via Wikimedia Commons"}, title="November Evening at Hisingsvassen, Gothenburg", artist_dates="1841-1914", headline="Five afternoons at the end of November 1876",
   summary="Snow on the reeds, open water, and the last sunlight on the hills while the Moon is already high. The title gives the month and the canvas the year, 1876. In the Novembers of 1875 and 1876 there were five afternoons when a bright Moon stood that high as the Sun went down, all of them from 25 to 29 November 1876.",
   add_weak=["The sharp edge of the painted Moon is on the left. On those afternoons its bright side faced right, towards the Sun. It may be a thin cloud, or a slip."])
U("gierymski-villa-borghese", "Both gatehouses still stand in Rome, so the Moon has a direction, but Gierymski lived there from late 1899 to his death in March 1901, and 21 evenings fit.", title="Villa Borghese", artist_dates="1850-1901")
U("gauguin-vaugirard-church-by-night", "One bright star beside the spire of the parish church. Seen from that street, Sirius stands at that height every winter, and one star alone cannot say which year or night.", title="Vaugirard Church by Night", artist_dates="1848-1903")
U("pratt-st-peter-s-church-derby-by-moonlight", "The street is real and the Moon is possible, but the picture is only dated to around 1860, and 140 nights fit.", title="St Peter's Church, Derby, by Moonlight")
U("gianni-view-of-the-grand-harbour-moonlight", "It looks like one of the harbour views that Gianni repeated in the studio for years, and 560 nights fit.", title="View of the Grand Harbour, Valletta, by Moonlight")
U("hofland-windsor-and-eton-from-clewer-meadows-b", "Nothing ties the picture to a year, and 200 autumn and summer nights fit.", title="Windsor and Eton from Clewer Meadows by Moonlight", artist_dates="1777-1843")
U("lepine-the-canal-saint-denis-by-moonlight", "The Moon is hidden and the stretch of the canal could not be identified.", title="The Canal Saint-Denis by Moonlight", artist_dates="1835-1892")
U("boudin-moonlit-village-scene-le-faou-brittany", "We found neither the spot in Le Faou nor a year for the picture.", title="Moonlit Village Scene, Le Faou, Brittany", artist_dates="1824-1898")
if __name__ == "__main__": run()
