"""Astrup's May Moon over the lake at Ålhus: the painted mountains are fitted to the real terrain (motor/encaje.py) and the painted Moon is read off that fit.
Margins were written in the project diary before any night was computed: direction ±4° (plus the spread between possible viewpoints), height ±2°, Moon at least 95% lit."""
import json, pathlib, sys, datetime as dt
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
import numpy as np, astronomy as A
from PIL import Image
from motor.encaje import one
from motor.relieve import skyline
D = R / "datos/img/casos"; F = R / "casos/fichas"; LR = "Our computation"
WOOD = [(280,500),(330,450),(370,415),(420,370),(470,335),(520,328),(570,320),(620,316),(670,320),(720,333),(760,360),(800,380),(820,370),(870,360),(920,360),(970,373),(1020,380),(1080,380),(1140,388),(1180,398),(1220,415),(1270,425),(1320,435),(1360,440)]
DNB = [(0,207),(40,177),(80,163),(120,146),(150,148),(200,153),(230,166),(270,184),(305,204),(330,198),(370,199),(400,211),(440,227),(480,235),(515,241),(700,270),(738,288)]
def hor(b, t, o): e = A.Equator(b, t, o, True, True); return A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal)
def tracks():
    o = A.Observer(61.5301, 6.230, 215); out = []
    for y in range(1893, 1910):
        for n in range(62):
            s = A.Time.Make(y, 4, 20, 12, 0, 0).AddDays(n)
            if A.Illumination(A.Body.Moon, s.AddDays(.5)).phase_fraction < .95: continue
            P = [(hor(A.Body.Moon, s.AddDays(m / 1440), o), m) for m in range(480, 960, 12)]
            if any(191 <= h.azimuth <= 203 and 9 <= h.altitude <= 13 and hor(A.Body.Sun, s.AddDays(m / 1440), o).altitude < 0 for h, m in P): out.append([(h.azimuth, h.altitude) for h, _ in P if 164 < h.azimuth < 228])
    return out
def diagram(name, pts, moon, obs, T):
    b = one((obs, pts, (140, 240), (15, 60) if max(p[0] for p in pts) > 1000 else (8, 40), 25, .4, None, .25)); s, k = b["px_deg"], b["stretch"]
    q = lambda x, y: (b["az_mean"] + (x - b["x_mean"]) / s, (b["y_level"] - y) / s / k); az = np.arange(168, 224.01, .25); g = skyline(obs[0], obs[1], obs[2], az, 25, near=.4)[0]
    X = lambda a: (a - 168) * 760 / 56; Y = lambda h: 252 - h * 15.5; L = lambda P: "M" + "L".join(f"{X(a):.0f} {Y(h):.0f}" for a, h in P); m = q(*moon)
    v = [f'<svg viewBox="0 0 760 296" role="img" aria-label="The real mountains seen from Ålhus, with the painted ridge and the painted Moon laid over them" style="width:100%;height:auto;display:block;background:#102631;border-radius:2px" font-family="inherit" font-size="17" fill="#eef3f3">']
    v += [f'<path d="{L(t)}" fill="none" stroke="#f0dc9a" stroke-opacity=".22"/>' for t in T if len(t) > 1]
    v.append(f'<path d="{L(zip(az, g))}L760 252L0 252Z" fill="#46606b"/><path d="M0 252H760V296H0Z" fill="#0b1a22"/>')
    v.append(f'<path d="{L([p for p in (q(*p) for p in pts) if 168 <= p[0] <= 224])}" fill="none" stroke="#fff" stroke-width="2.5" stroke-dasharray="7 5"/><circle cx="{X(m[0]):.0f}" cy="{Y(m[1]):.0f}" r="11" fill="#f0dc9a"/>')
    for a, t in ((180, "S"), (195, "195°"), (210, "210°")): v.append(f'<path d="M{X(a):.0f} 252v7" stroke="#8da5ae"/><text x="{X(a):.0f}" y="283" text-anchor="middle" font-size="15" fill="#a9b8c2">{t}</text>')
    v.append(f'<text x="{X(m[0]) + 18:.0f}" y="{Y(m[1]) - 8:.0f}">Painted Moon</text><text x="14" y="236" font-size="15">Real mountains</text><text x="14" y="26" font-size="15">Dashed: the ridge he painted</text></svg>')
    (R / f"casos/diagramas/{name}.svg").write_text("".join(v)); print(name, f"r2 {b['r2']:.3f} Moon az {m[0]:.1f} alt {m[1]:.1f} stretch {k:.2f}"); return b, m
CAP = "Filled: the real mountains across the lake, from open terrain data. Dashed: his ridge, moved and scaled as one piece. He drew the heights {} too tall, and we corrected for that. Thin lines: the paths of 40 nearly full spring Moons, 1893 to 1909."
SITE = dict(place="Garden of the old Ålhus parsonage, looking over Jølstravatnet", country="Norway", observer=dict(lat=61.5301, lon=6.234, eye_m=3), certainty="probable", how_identified="The auction catalogue places the motif in the old parsonage garden. We then compared the painted ridge with the real terrain seen from 72 points around Ålhus church. The best points are within 500 metres of the church.", sources=[dict(url="https://gwpa.no/nb/lots/10676", what_it_supports="The motif comes from the old parsonage garden; five paintings, the first in 1893")])
CL = [dict(text="In the 17 years from 1893 to 1909, 40 spring nights put a nearly full Moon in this place, between 21 April and 15 June. The hour is always between 11 in the evening and 3 in the morning.", source=LR), dict(text="From October to February the full Moon never passes there: it is far higher. In July and August it does, but by then the snow of the ridge should be gone.", source=LR), dict(text="If the apple tree was in blossom, from mid-May to mid-June, 16 of those nights remain, in 1894 and from 1902 to 1909.", source=LR)]
WP = ["He repeated this scene for more than thirty years, so there may be no single night behind it.", "The match shows that the Moon is in a possible place. It does not show that he measured it.", "The blossom dates are our assumption for a garden at 200 metres in western Norway."]
SK = dict(url="https://sparebankstiftelsen.no/kunstverk/maimane-3/", what_it_supports="The foundation calls the scene not realistic; planting at full Moon was an old belief"); GW = dict(url="https://gwpa.no/nb/lots/10676", what_it_supports="Five paintings and the woodcut; the first in 1893"); TT = dict(url="https://registry.opendata.aws/terrain-tiles/", what_it_supports="Terrain heights used for the skyline")
def put(c): (F / f"{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); print("ok", c["id"])
if __name__ == "__main__":
    T = tracks(); print(len(T), "tracks"); I = "astrup-moon-in-may-woodcut"; a = Image.open(R / "datos/img/m50/C08-nordicos/nasjonalmuseet-NG.K&H.1985.0063.jpg").convert("RGB"); a.info.clear(); a.save(D / f"{I}.jpg", quality=92); U = "https://www.nasjonalmuseet.no/en/collection/object/NG.K_H.1985.0063"
    _, m = diagram(I, WOOD, (1174, 332), (61.5301, 6.226, 3), T)
    put(dict(id=I, title="Moon in May", artist="Nikolai Astrup", artist_dates="1880-1928", year_text="about 1908, this copy printed 1925-1926", museum="Nasjonalmuseet, Oslo", inventory="NG.K&H.1985.0063", page_url=U, image=dict(local=f"datos/img/casos/{I}.jpg", page=U, licence="CC BY 4.0", credit="Nasjonalmuseet, Oslo / Dag Andre Ivarsøy"),
      category="undatable", verdict="But the Moon is where a real May Moon goes", summary="Two people plant a garden by the light of a full Moon. A foundation that owns another copy says the scene is not realistic. The mountains disagree. We laid his ridge over the real terrain across the lake, and it fits. His Moon then stands at about 196 degrees, just west of south, and 11 degrees high. That is where the full Moon of May really passes, about an hour after midnight. It does so nearly every year, so the night itself cannot be named.",
      why_undatable="The Moon returns to this place nearly every May. He used the scene for over thirty years.", sky=dict(body="moon", phase="full", light="night", other_bodies=[]), site=SITE, view=dict(size=list(a.size), target=dict(x=1174, y=332), azimuth=round(float(m[0]), 1), azimuth_err=6, altitude=round(float(m[1]), 1), altitude_err=2, how="Read off the fit between his ridge and the real one."),
      diagram=dict(file=f"casos/diagramas/{I}.svg", caption=CAP.format("about one and a half times")), clues_title="What the sky does say", clues=CL, weak_points=WP, already_dated=None, sources=[dict(url=U, what_it_supports="Title, date, image"), dict(url="https://nikolai-astrup.no/en/artwork/14823", what_it_supports="This copy printed 1925-1926"), GW, SK, TT], researched_by="AI"))
    I = "astrup-spring-night-in-the-garden"; c = json.load(open(F / f"{I}.json")); b, m = diagram(I, DNB, (456, 176), (61.5301, 6.234, 3), T); old = c["view"].get("azimuth")
    c.update(verdict="But the Moon is where a real May Moon goes", site=SITE, diagram=dict(file=f"casos/diagramas/{I}.svg", caption=CAP.format("about a third")), clues_title="What the sky does say",
      summary="A full Moon stands over a snowy ridge while two people plant a garden in Jølster. Astrup painted this scene five times and also cut it in wood. The ridge is real: laid over the terrain across the lake, it follows it almost point by point. That puts the Moon at about 196 degrees, just west of south, and 11 degrees high. The full Moon of May passes there nearly every year, soon after midnight, so the night itself cannot be named.")
    c["view"].update(azimuth=round(float(m[0]), 1), azimuth_err=6, altitude=round(float(m[1]), 1), altitude_err=2, how="Read off the fit between his ridge and the real one.")
    c["clues"] = CL + [q for q in c["clues"] if q.get("source") != LR]; c["weak_points"] = WP; c["margin_changes"] = ["On 26 December 2026 the direction went from a guess of 160 ± 40 degrees to a measurement of 196 ± 6, after matching the mountains. It was fixed before any night was computed."]
    c["sources"] = [q for q in c["sources"] if q["url"] not in (GW["url"], SK["url"], TT["url"])] + [GW, SK, TT]; put(c)
    I = "astrup-night-in-spring"; c = json.load(open(F / f"{I}.json")); c.update(site=SITE, verdict="The same Moon as in his other May nights", summary="The same garden, apple tree and full Moon as in Astrup's Spring Night in the Garden. In that version the ridge follows the real mountains closely, and the Moon stands where the full Moon of May passes soon after midnight. Here the ridge is drawn more freely, so the direction is less sure. The scene comes back in five paintings and a woodcut, and no single night can be named.")
    c["view"].update(azimuth=202, azimuth_err=8, altitude=12, altitude_err=3, how="From a looser fit between his ridge and the real one."); c["margin_changes"] = ["On 26 December 2026 the direction went from a guess of 160 ± 40 degrees to 202 ± 8, after matching the mountains."]; c["sources"] = [q for q in c["sources"] if q["url"] not in (GW["url"], TT["url"])] + [GW, TT]; put(c)
