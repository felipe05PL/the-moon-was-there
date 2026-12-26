"""Case file: Anders Ekman, Altenahr Castle by Moonlight (Finnish National Gallery, A II 985:178). The sheet has a day and no year; the Moon gives the year.
Rule written in the diary before computing: the "moonlight" rule of motor/fechados.py, on 7 September and 7 October of 1854 and 1855."""
import sys, json, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
import astronomy as A
from PIL import Image
from motor.fechados import judge, sky_text
LA, LO = 50.518, 6.987; LR = "Our computation"; K = "https://kokoelma.kansallisgalleria.fi/en/object/403199"; FI = "https://fi.wikipedia.org/wiki/Karl_Anders_Ekman"; DE = "https://de.wikipedia.org/wiki/Karl_Anders_Ekman"; SV = "https://sv.wikipedia.org/wiki/Anders_Ekman"
N = {d: judge("moonlight", None, (17, 31), d, LA, LO) for d in ("1854-09-07", "1854-10-07", "1855-09-07", "1855-10-07")}
for d, q in N.items(): print(d, q["ok"], sky_text(q, LA, LO, "not up"))
assert [q["ok"] for q in N.values()] == [True, True, False, False]
O = A.Observer(LA, LO, 200); t = A.Time.Make(1854, 10, 7, 19, 32, 0)
def at(b): e = A.Equator(b, t, O, True, True); h = A.Horizon(t, O, e.ra, e.dec, A.Refraction.Normal); return h.azimuth, h.altitude
m = at(A.Body.Moon); print("8 pm local: Moon", m, "Sun", at(A.Body.Sun))
i = "ekman-altenahr-moonlight-1854"; a = Image.open(R / "datos/img/m50/s05/fng-altenahr.jpg").convert("RGB"); a.thumbnail((1600, 1600)); a.save(R / f"datos/img/casos/{i}.jpg", quality=88); W = a.size
c = dict(id=i, title="Altenahr Castle by Moonlight", original_title="Burg von Altenahr bei Mondschein", artist="Anders Ekman", artist_dates="1833-1855", year_text="1854-1855 in the record", museum="Ateneum, Finnish National Gallery, Helsinki", inventory="A II 985:178", page_url=K,
  image=dict(local=f"datos/img/casos/{i}.jpg", page=K, licence="CC0", credit="Finnish National Gallery / Lauri Asanti"), category="event", conf_fixed="probable", date="1854-10-07", headline="He wrote the day. The Moon adds the year.",
  summary="In the corner of this small drawing Ekman wrote where he was and when: \"Altenahr Castle by moonlight, 7 Octob.\" He left out the year, and the museum can only say 1854 or 1855. The Moon settles it. On 7 October 1854 it rose just after dark, 97% lit, and stayed up until morning. On 7 October 1855 there was no Moon at all until almost three, and then only a thin sliver. So this is the autumn of 1854, when Ekman, aged 21, was a new student in Düsseldorf. He died of tuberculosis there little more than a year later.",
  real_sky=dict(ut="1854-10-07T19:32Z", lat=LA, lon=LO, az=round(m[0]), alt=14, fov=60, ground="land", caption="The Moon over Altenahr at eight in the evening on 7 October 1854, 97% lit."),
  sky=dict(body="moon", phase="behind trees", light="night", other_bodies=[]), site=dict(place="Altenahr, in the valley of the Ahr", country="Germany", observer=dict(lat=LA, lon=LO), certainty="sure", how_identified="Written on the sheet. The ruin on its rock is Are Castle, above the village.", sources=[dict(url=K, what_it_supports="Title, inscription", seen="page")]),
  view=dict(size=list(W), target=dict(x=round(W[0] * .61), y=round(W[1] * .42)), how="Direction not measured. The brightest patch of sky is behind the trees."), clues_title="Four nights to choose from",
  clues=[dict(text="Inscription in pencil, as we read it: \"Burg von Altenahr bei Mondschein d 7 Octob.\" The month was corrected. Under the O there is an S: he first wrote \"Sept.\" and then changed it.", source=K)] + [dict(text=t_, source=LR) for t_ in ("7 October 1854: the Moon was up from just after six in the evening until morning, 97% lit.", "7 October 1855: the Moon rose at about three in the morning, 8% lit. Not enough to draw by.", "The month he crossed out gives the same year. On 7 September 1854 the Moon was full. On 7 September 1855 it was a thin crescent before dawn.")] + [dict(text="He studied in Copenhagen in 1853 and 1854, and in Düsseldorf in 1854 and 1855. Altenahr is about 80 kilometres south of Düsseldorf.", source=DE)],
  weak_points=["We take \"Octob.\" as his final word. If the correction ran the other way, the night is 7 September 1854.", "He may have finished the wash indoors, from a sketch made that night.", "The year depends on the museum's own range, 1854 to 1855. He was in Copenhagen before that."],
  already_dated=[], sources=[dict(url=K, what_it_supports="Title, date range, inscription, his dates, image", seen="page"), dict(url=DE, what_it_supports="Studies in Düsseldorf in 1854 and 1855", seen="page"), dict(url=SV, what_it_supports="Studies in Copenhagen in 1853 and 1854, death from tuberculosis", seen="page")], researched_by="AI")
(R / f"casos/fichas/{i}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); print("ok", i)
