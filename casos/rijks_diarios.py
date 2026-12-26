"""Case files: three drawings of the Rijksmuseum whose sky corrects or completes the record (26 Dec 2026).
Andriessen's comet (9, not 19 November; 1807), his bright Moon of 30 April (1806), and Doomer's comet over Alkmaar (Christmas week 1680, not January 1681).
Numbers: casos/doomer1681.py, motor/cometas.py with the JPL tables hz_1807_amsterdam_18.txt and hz_1681_alkmaar.txt, and the calls below."""
import sys, json, math, pathlib, datetime as D
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
import astronomy as A
from PIL import Image
from motor import cometas
LR, RK = "Our computation", "https://www.rijksmuseum.nl/en/collection/"
def save(c): (R / f"casos/fichas/{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); print("ok", c["id"])
def pic(src, i):
    a = Image.open(R / f"datos/img/m50/s05/{src}.jpg").convert("RGB"); a = a.crop((0, 0, a.width - 14, a.height - 14)); a.thumbnail((1600, 1600)); a.save(R / f"datos/img/casos/{i}.jpg", quality=88); return a.size
def disc(x, y, r, lit, tilt, col="#f3dc9a"):
    """Moon with its lit side turned `tilt` degrees clockwise from the right."""
    k = r * abs(1 - 2 * lit); s = 1 if lit > .5 else 0
    return f'<g transform="translate({x:.1f},{y:.1f}) rotate({tilt:.0f})"><circle r="{r}" fill="#23404d"/><path d="M0,{-r} A{r},{r} 0 0 1 0,{r} A{k:.1f},{r} 0 0 {s} 0,{-r} Z" fill="{col}"/></g>'
def svg(w, h, label, body): return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" style="width:100%;height:auto;display:block;background:#102631;border-radius:2px" font-family="inherit" font-size="17" fill="#eef3f3">{body}</svg>'
def frame(az0, az1, k, top, marks):
    y0 = top * k + 16; s = f'<path d="M0,{y0:.0f} H760" stroke="#5f8291" stroke-width="1.5"/>'
    for n, a in marks: s += f'<text x="{(a - az0) * k:.0f}" y="{y0 + 24:.0f}" text-anchor="middle" fill="#a9bfc7">{n}</text>'
    return y0, s, (lambda az, alt: ((az - az0) * k, y0 - alt * k))
def tilt(x):
    (ma, mh), (sa, sh) = x["moon"], x["sun"]; f = math.radians; return math.degrees(math.atan2(-(math.sin(f(sh)) * math.cos(f(mh)) - math.cos(f(sh)) * math.sin(f(mh)) * math.cos(f(sa - ma))), math.cos(f(sh)) * math.sin(f(sa - ma))))
def tail(P, x, L, k, w):
    X, Y = P(x["az"], x["alt"]); a = math.radians(x["lean"]); return f'<path d="M{X:.1f},{Y:.1f} l{L * k * math.sin(a):.1f},{-L * k * math.cos(a):.1f}" stroke="#f3dc9a" stroke-width="{w}" stroke-linecap="round" opacity=".4"/><circle cx="{X:.1f}" cy="{Y:.1f}" r="5" fill="#fff6dc"/>'
# --- 9 November 1807
N = {x["ut"].date(): x for x in cometas.track(str(R / "datos/docs/hz_1807_amsterdam_18.txt"), 52.355, 4.908)}; a, b = N[D.date(1807, 11, 9)], N[D.date(1807, 11, 19)]
assert a["moon"][1] > 30 and b["moon"][1] < 0 and abs(a["az"] - 277) < 1
def week(y, m, d): n = D.date(y, 1, 1); f = n + D.timedelta((7 - n.weekday()) % 7); return (D.date(y, m, d) - f).days // 7 + 1, D.date(y, m, d).strftime("%A")
print({y: (week(y, 11, 9), week(y, 11, 19)) for y in range(1805, 1809)}); assert week(1807, 11, 9) == (45, "Monday")
y0, s, P = frame(140, 300, 4.75, 48, (("South", 180), ("South-west", 225), ("West", 270))); X, Y = P(*a["moon"]); C = P(a["az"], a["alt"])
s += disc(X, Y, 15, a["moon_lit"], tilt(a)) + f'<text x="{X + 26:.0f}" y="{Y - 4:.0f}">The Moon, {a["moon_lit"]:.0%} lit</text><text x="{X + 26:.0f}" y="{Y + 17:.0f}" fill="#a9bfc7">35° up</text>' + tail(P, a, 5, 4.75, 5) + f'<text x="{C[0] - 14:.0f}" y="{C[1] + 6:.0f}" text-anchor="end">The comet, 37° up</text>'
s += f'<text x="380" y="{y0 - 26:.0f}" text-anchor="middle" fill="#a9bfc7">On 19 November the Moon was still below the horizon, in the north-east.</text>'
def crop(src, box, w, x, y):
    """A piece of the museum's own scan, inside the chart."""
    import base64, io; from PIL import ImageOps; m = ImageOps.autocontrast(Image.open(R / f"datos/img/m50/s05/{src}").convert("RGB").crop(box), cutoff=1); h = round(w * m.height / m.width); b = io.BytesIO(); m.resize((w * 2, h * 2), Image.LANCZOS).save(b, "JPEG", quality=72)
    return f'<image x="{x}" y="{y:.0f}" width="{w}" height="{h}" href="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"/>', h
y1 = y0 + 78; i1, h1 = crop("k1.png", (6, 10, 290, 140), 300, 24, y1); i2, h2 = crop("d3.jpg", (330, 8, 745, 150), 400, 336, y1)
s += f'<text x="24" y="{y1 - 12:.0f}">The caption starts "9 Nov."</text>{i1}<text x="336" y="{y1 - 12:.0f}">and ends "45e week"</text>{i2}'
(R / "casos/diagramas/andriessen-comet-1807.svg").write_text(svg(760, round(y1 + max(h1, h2) + 22), "The Moon and the comet over the Amstel at seven in the evening on 9 November 1807", s))
W = pic("and_big", "andriessen-comet-1807"); K = RK + "RP-T-1911-77"
save(dict(id="andriessen-comet-1807", title="The Weesp Boat Pulling In at the Buiten Amstel", original_title="'t Aankomen der weesper schuit aan de Buiten Amstel", artist="Christiaan Andriessen", artist_dates="1775-1846", year_text="1805-1808 in the record", museum="Rijksmuseum, Amsterdam", inventory="RP-T-1911-77", page_url=K,
  image=dict(local="datos/img/casos/andriessen-comet-1807.jpg", page=K, licence="Public domain", credit="Rijksmuseum, Amsterdam"), category="event", conf_fixed="probable", date="1807-11-09", headline="9 November 1807, not the 19th",
  summary="Andriessen kept a diary in drawings. On this sheet a boatman points up, and the caption explains why: \"there I see the comet! but very faint\". The museum's record says 19 November, some year between 1805 and 1808. Enlarged, the \"1\" looks like the left edge of the black frame, scraped down the middle: the caption says \"9 Nov.\" and, at the other end, \"45th week\". A bright comet hung over Europe in the autumn of 1807, and in that year week 45, counted from the first Monday, begins on Monday 9 November. The sky agrees. At seven that evening the comet stood in the west, over the far bank, with the Moon to the left. On the 19th the Moon had not even risen.",
  diagram=dict(file="casos/diagramas/andriessen-comet-1807.svg", caption="Top: the sky over the far bank of the Amstel on 9 November 1807 at 7 pm, Amsterdam local time. The tail is drawn 5 degrees long, only to show its direction. Comet orbit from NASA's Jet Propulsion Laboratory. Bottom: two details of the caption, enlarged. We take the scraped bar on the left for the edge of the frame, like the one that closes it on the right."),
  sky=dict(body="comet", phase="-", light="night", other_bodies=["the Moon"]), site=dict(place="Landing stage of the Weesp boat on the Weesperzijde, Amsterdam", country="Netherlands", observer=dict(lat=52.359, lon=4.9065), certainty="probable", how_identified="The caption says Buiten Amstel. Another sheet of the diary shows the landing stage of the same boat on the Weesperzijde, the east bank, so he was looking west across the river.", sources=[dict(url=RK + "KOG-ZG-3-253", what_it_supports="Where the Weesp boat landed", seen="record")]),
  view=dict(size=list(W), target=dict(x=round(W[0] * .491), y=round(W[1] * .06)), how="Direction taken from the bank of the river, not measured."), clues_title="What fixes the night",
  clues=[dict(text="Caption, as we read it: \"9 Nov. 't aankomen der weesper schuit aan de Buiten Amstel. 7 uuren daar, daar zie ik de Comeet! maar zeer flaauw\", and in a corner \"45e week\".", source=K), dict(text="The Great Comet of 1807 could be seen with the naked eye from September to December.", source="https://en.wikipedia.org/wiki/Great_Comet_of_1807"), dict(text="Counted from the first Monday, 9 November falls in week 45 in 1807 and 1808 only. In 1807 it was a Monday, the first day of that week. 19 November is never in week 45.", source=LR), dict(text="At 7 pm on the 9th the comet was in the west, 37 degrees up, and the Moon in the south, 35 degrees up. On the 19th the Moon was below the horizon until about eight and rose in the north-east, behind him.", source=LR)],
  weak_points=["The Moon he drew is a thin crescent. The real one was three-quarters lit. The right side is lit, as it should be.", "Moon and comet were 111 degrees apart along the horizon, too far for one view. He must have brought them closer.", "He tilted the tail about 30 degrees to the left. The real one stood upright.", "The hour could be a 7 or an 8. The date does not depend on it.", "The museum, which has the sheet itself, reads 19."],
  already_dated=[], sources=[dict(url=K, what_it_supports="Title, inscription, image", seen="page")], notes_log=["2026-12-26: found by a search of the Rijksmuseum's open data; caption enlarged from the museum's own image."], researched_by="AI"))
# --- 30 April 1806
O = A.Observer(52.367, 4.90, 0); Q = {}
for y in range(1805, 1809):
    t = A.Time.Make(y, 4, 30, 20, 40, 0); e = A.Equator(A.Body.Moon, t, O, True, True); h = A.Horizon(t, O, e.ra, e.dec, A.Refraction.Normal); Q[y] = (A.Illumination(A.Body.Moon, t).phase_fraction, h.altitude, h.azimuth)
print({y: [round(v, 2) for v in q] for y, q in Q.items()}); assert Q[1806][0] > .9 and Q[1806][1] > 20
W = pic("apr_big", "andriessen-bright-moon-1806"); K = RK + "KOG-ZG-3-181"
save(dict(id="andriessen-bright-moon-1806", title="Christiaan Andriessen Talking to Two Ladies on Their Doorstep", artist="Christiaan Andriessen", artist_dates="1775-1846", year_text="April 1806 in the record", museum="Rijksmuseum, Amsterdam (Royal Antiquarian Society)", inventory="KOG-ZG-3-181", page_url=K,
  image=dict(local="datos/img/casos/andriessen-bright-moon-1806.jpg", page=K, licence="Public domain", credit="Rijksmuseum, on loan from the Koninklijk Oudheidkundig Genootschap"), category="event", conf_fixed="confirmed", date="1806-04-30", headline="\"How brightly the Moon is shining\"",
  summary="The Moon is only in the caption, and that is enough. \"30 April. What a lovely evening, how brightly the Moon is shining.\" The diary ran from 1805 to 1808, so there are four such evenings to choose from. In 1805 the Moon was a sliver about to set, in 1807 it had not risen, and in 1808 it was a crescent. In 1806 it was almost full, high enough to light the doorstep. The museum had put the sheet in April 1806. The Moon agrees, and the caption gives the day.",
  sky=dict(body="moon", phase="-", light="night", other_bodies=[]), site=dict(place="A doorstep in Amsterdam", country="Netherlands", observer=dict(lat=52.367, lon=4.90), certainty="weak", how_identified="He lived in Amsterdam. The street is not named.", sources=[dict(url=K, what_it_supports="Title, inscription", seen="record")]),
  real_sky=dict(ut="1806-04-30T20:40Z", lat=52.367, lon=4.90, az=159, alt=16, fov=60, ground="town", caption="The Moon over Amsterdam at nine in the evening on 30 April 1806, 95% lit."), view=dict(size=list(W), how="The Moon is not in the picture."), clues_title="Four evenings to choose from",
  clues=[dict(text="Caption: \"30 april wat een schoone avond, wat schijnt de maan helder\".", source=K)] + [dict(text=f"30 April {y}, nine in the evening: " + t, source=LR) for y, t in ((1805, "3% lit and about to set."), (1806, "95% lit, 24 degrees up in the south."), (1807, "below the horizon."), (1808, "22% lit, in the west."))],
  weak_points=["A crescent can also look bright on a clear evening, so 1808 is less likely but not impossible.", "The sheet is signed \"J Andriessen\" on the back. The museum gives the diary to Christiaan."], already_dated=[], sources=[dict(url=K, what_it_supports="Title, date, inscription", seen="record")], researched_by="AI"))
# --- Christmas week 1680
T = {x["ut"].date(): x for x in cometas.track(str(R / "datos/docs/hz_1681_alkmaar.txt"), 52.633, 4.742)}
y0, s, P = frame(150, 265, 6.6, 42, (("South", 180), ("South-west", 225), ("West-south-west", 247)))
for d in (24, 25, 26, 27):
    x = T[D.date(1680, 12, d)]; X, Y = P(*x["moon"]); s += disc(X, Y, 13, x["moon_lit"], tilt(x)) + f'<text x="{X:.0f}" y="{Y - 21:.0f}" text-anchor="middle">{d} Dec</text>'
x = T[D.date(1681, 1, 3)]; C = P(x["az"], x["alt"]); s += tail(P, T[D.date(1680, 12, 25)], 26, 6.6, 9)
for d in (24, 26, 27): c = P(T[D.date(1680, 12, d)]["az"], T[D.date(1680, 12, d)]["alt"]); s += f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="3.5" fill="#f3dc9a"/>'
c = P(T[D.date(1680, 12, 25)]["az"], T[D.date(1680, 12, 25)]["alt"]); s += f'<text x="{c[0] - 16:.0f}" y="{c[1] + 6:.0f}" text-anchor="end">The comet, 25 Dec</text><circle cx="{C[0]:.1f}" cy="{C[1]:.1f}" r="4" fill="none" stroke="#a9bfc7" stroke-width="1.5"/><text x="{C[0] - 12:.0f}" y="{C[1] + 6:.0f}" text-anchor="end" fill="#a9bfc7">3 Jan 1681</text>'
(R / "casos/diagramas/doomer-comet-alkmaar-1680.svg").write_text(svg(760, round(y0 + 36), "The crescent Moon and the comet over Alkmaar on the evenings of 24 to 27 December 1680", s))
W = pic("doo_big", "doomer-comet-alkmaar-1680"); K = RK + "RP-T-00-341"
save(dict(id="doomer-comet-alkmaar-1680", title="The Comet over Alkmaar", original_title="Staartster boven Alkmaar, 1681", artist="Lambert Doomer", artist_dates="1624-1700", year_text="January 1681 in the record", museum="Rijksmuseum, Amsterdam", inventory="RP-T-00-341", page_url=K,
  image=dict(local="datos/img/casos/doomer-comet-alkmaar-1680.jpg", page=K, licence="Public domain", credit="Rijksmuseum, Amsterdam"), category="event", conf_fixed="shortlist", date="1680-12-25", headline="Christmas week 1680, not January",
  summary="Snow, bare trees, and people throwing up their arms at a comet as tall as the sky. The museum dates the scene to January 1681. The sky says a little earlier. Doomer drew the comet's head almost on the horizon, with a thin waxing Moon to the left of it and higher up. That happened over Alkmaar only at dusk between 22 and 28 December 1680, and the spacing fits best on the 23rd, 24th and 25th. By New Year the Moon was nearly full, and the comet stood more than 20 degrees up. The crescent came back in late January, but by then the comet was far above it.",
  diagram=dict(file="casos/diagramas/doomer-comet-alkmaar-1680.svg", caption="The Moon and the comet over Alkmaar at about a quarter past five in the evening, local time. The tail is drawn for 25 December. By 3 January, the open circle, the comet was 30 degrees up and the Moon was full. Comet orbit from NASA's Jet Propulsion Laboratory."),
  sky=dict(body="comet", phase="-", light="dusk", other_bodies=["the Moon"]), site=dict(place="Outside the Geesterpoort, Alkmaar", country="Netherlands", observer=dict(lat=52.633, lon=4.742), certainty="probable", how_identified="Named in the museum's description. A few hundred metres do not change where a comet stands.", sources=[dict(url=K, what_it_supports="Place, title", seen="page")]),
  view=dict(size=list(W), target=dict(x=round(W[0] * .697), y=round(W[1] * .592)), how="Direction not measured. The Moon and the comet are compared with each other."), clues_title="How the week was found",
  clues=[dict(text="We tried every hour of every night from 18 December 1680 to 20 February 1681, and asked for four things: the comet up, a waxing Moon less than half lit, the Moon to the left of the comet, and the Moon higher than the comet. Seven evenings pass, 22 to 28 December.", source=LR), dict(text="On 24 December at dusk the comet was 4 degrees up and the Moon 17. Measured with the same scale, the drawing puts them at 3 and 20.", source=LR), dict(text="Another sheet in the same museum confirms it. In Beverwijk, 17 kilometres to the south, somebody drew the same comet beside a thin Moon and wrote down the day: 22 December 1680.", source=RK + "RP-T-00-3653"), dict(text="Holland already used the Gregorian calendar, so these are the dates people in Alkmaar would have written.", source="https://en.wikipedia.org/wiki/Adoption_of_the_Gregorian_calendar")],
  weak_points=["Our rules were written after a first look at the computed positions. They are loose on purpose.", "Doomer may have drawn the scene in January from what he remembered.", "The real tail leaned less to the right, 4 to 7 degrees instead of 18, and was longer than the sheet can show."],
  already_dated=[], sources=[dict(url=K, what_it_supports="Title, date, place, image", seen="page")], notes_log=["2026-12-26: casos/doomer1681.py."], researched_by="AI"))
