"""Chełmoński's Morning Star (1891): when did Venus stand 2-5 degrees up in the dawn glow? Margins in DIARIO.md, written before computing."""
import json, pathlib
import astronomy as A
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[1]; LR = "Our computation"; M = "National Museum in Krakow"; U = "https://zbiory.mnk.pl/en/catalog/371922"; I = "chelmonski-morning-star-1891"
O = A.Observer(52.03, 20.58, 120)
def hor(b, t): e = A.Equator(b, t, O, True, True); return A.Horizon(t, O, e.ra, e.dec, A.Refraction.Normal)
def dawns():
    L = []
    for d in range(396):
        r = A.SearchAltitude(A.Body.Sun, O, A.Direction.Rise, A.Time.Make(1890, 12, 1, 0, 0, 0).AddDays(d), 1, -9)
        for k in range(60):
            u = r.AddDays(k / 1440)
            if hor(A.Body.Sun, u).altitude > -3: break
            if 2 <= hor(A.Body.Venus, u).altitude <= 5: L.append(u.Utc().strftime("%Y-%m-%d")); break
    return L
if __name__ == "__main__":
    D = dawns(); S = [d for d in D if d > "1891-02"]; W = [d for d in D if d < "1891-02"]; print(W[0], W[-1], "|", S[0], S[-1], len(S)); assert (S[0], S[-1]) == ("1891-03-13", "1891-08-28")
    a = Image.open(R / "datos/img/m50/mnk/371922_g.jpg").convert("RGB"); a.info.clear(); a.save(R / f"datos/img/casos/{I}.jpg", quality=92); src = [dict(url=U, what_it_supports="Title, signature 'Jozef Chełmoński 1891', image in the public domain")]
    c = dict(id=I, title="Morning Star (Jutrzenka)", artist="Józef Chełmoński", artist_dates="1849-1914", year_text="1891", museum=M, page_url=U, image=dict(local=f"datos/img/casos/{I}.jpg", page=U, licence="Public domain", credit=M), category="event", conf_fixed="approximate", date="1891-08-02", headline="Venus at dawn, between 13 March and 28 August 1891",
      summary="An empty road, a line of forest, and one bright point in the pink of the dawn. The title names it: the morning star, which is Venus. Venus was the morning star for only part of 1891. And only for part of that time was it as low as this when the sky was already so bright.",
      real_sky=dict(ut="1891-08-02T02:23Z", lat=52.03, lon=20.58, az=60, alt=4, fov=50, ground="land", caption="One of the mornings that fit: 2 August 1891, 37 minutes before sunrise. The brightest part of the sky is a little to the left of Venus, as he painted it."),
      sky=dict(body="venus", phase=None, light="dawn", other_bodies=[]), site=dict(place="Open country in Mazovia, probably near his house at Kuklówka", country="Poland", observer=dict(lat=52.03, lon=20.58), certainty="possible", assumption=True, how_identified="The museum only says Poland. We used Kuklówka, where he lived. Anywhere else in central Poland gives almost the same dates.", sources=src),
      view=dict(size=list(a.size), target=dict(x=584, y=319), horizon_y=375, altitude=3.5, altitude_err=1.5, how="The star is a little above the trees. For a normal width of view that makes 2 to 5 degrees above the horizon."), clues_title="How the dates come out",
      clues=[dict(text="Venus became the morning star in December 1890 and was lost in the Sun's light by September 1891.", source=LR), dict(text="In January and February it was already high by the time the sky turned pink. So the winter does not fit, and the grass in the picture is green.", source=LR), dict(text="From 13 March to 28 August 1891 there was a moment on every clear morning when Venus was that low and the sky that bright.", source=LR), dict(text="The palest part of the painted glow is just left of the star. In spring the Sun came up 30 to 40 degrees to the left of Venus, and in late July and August only 5 to 14. That points to summer, but the paint may have changed with age.", source=LR)],
      weak_points=["We take the star for Venus because of the title. In Polish the word can also mean the dawn itself. Jupiter was in the morning sky too, but farther right and fainter.", "The height depends on how wide his view was, which we can only guess.", "He may have painted it from memory in the studio. In that case the date is only that of the year."], already_dated=None, sources=src, researched_by="AI")
    (R / f"casos/fichas/{I}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); print("ok")
