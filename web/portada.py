# executed inside build.py, before pages.py: the front page above the catalogue
import astros, numpy as np
PROJECT = "An independent project by one person, made with AI."
FOUND = [  # case, what the record said, what the sky adds, one line of evidence
 ("church-belalp-moonrise-1868", "The Alps, June to September 1868", "31 August or 1 September 1868", "Seven painted summits show that Church stood at Belalp, above the Aletsch glacier."),
 ("poole-donati-1858", "1858", "The evening of 4 October 1858", "The comet moved among the stars every night, and Poole painted eight stars that can be named."),
 ("church-el-altar-moonlight-1853", "Colombia or Ecuador, 1853", "El Altar in Ecuador, most likely 15 September 1853", "A pencil sketch in the same collection has the same peak, the same ridge and Church's own note."),
 ("drachmann-skagen-1907", "18 January 1907", "10 January 1907", "On the 18th the Moon was lit on the other side. A crack in the paint had turned a 0 into an 8."),
 ("andriessen-comet-1807", "19 November, some year from 1805 to 1808", "9 November 1807", "The caption mentions a comet and \"45th week\". The museum had read a scraped corner of the frame as a 1."),
 ("doomer-comet-alkmaar-1680", "January 1681", "Between 22 and 28 December 1680", "Only in Christmas week was the comet that low, with a thin Moon to its left."),
 ("antwerp-moon-ghosts-1826", "Ghosts in a church, said a thousand people", "Moonlight, said the police, and the sky backs them", "The full Moon had just risen in the south-east, low enough to shine in through a window."),
 ("homer-long-bridge-1861", "2 a.m. on May 24, 1861, says the caption", "Two in the morning, under a full Moon", "It had become exactly full at one o'clock, an hour before the troops marched over the bridge."),
 ("beckmann-synagogue-frankfurt-1919", "A walk home at dawn, says the museum", "An evening Moon", "The thin Moon is lit on the right, as it is after sunset. Beckmann had spoken of \"a green evening sky\"."),
 ("turner-modern-rome-campo-vaccino", "Painted in London in 1839, from memory", "An October Moon: 2 October 1819 or 20 October 1828", "The Moon by the Colosseum fits two evenings of his two stays in Rome."),
 ("bellermann-puerto-cabello-sunset", "The harbour at sunset, says the title", "A morning", "Seen from that fort in Venezuela, the painted Sun is in the north-east. It never sets there."),
 ("locher-midsummer-1887", "Midsummer Eve, 1882 or 1887", "23 June 1887", "In 1882 the Moon was half lit that evening. In 1887 it was the thin crescent he painted.")]
def hero(C):
    h = J("web/hero.json"); c = next((c for c in C if h and c["id"] == h["id"]), None)
    if not c: return ""
    W = (900, 1600, 2200); (D / "img").mkdir(parents=True, exist_ok=True)
    for w in W: shutil.copy(R / f"datos/img/web/hero-{w}.avif", D / f"img/hero-{w}.avif")
    ss = ", ".join(f"img/hero-{w}.avif {w}w" for w in W); im = f'<picture><source type="image/avif" srcset="{ss}" sizes="(max-aspect-ratio:1/1) 88vh, 100vw"><img src="img/{c["pic"]["id"]}.jpg" width="3840" height="2966" fetchpriority="high" alt="{E(c["title"])} by {E(c["artist"])}"></picture>'
    n = sum(x["conf"] in ("secure", "confirmed", "probable", "reported", "shortlist", "approximate") for x in C)
    return f'''<section class="opening"><div class="stage" id="stage" data-hero='{json.dumps(h)}' data-nights='{json.dumps(J("web/hero_nights.json", []), separators=(",", ":"))}'><div class="sky">{im}<svg viewBox="0 0 {h["w"]} {h["h"]}" aria-hidden="true"></svg></div></div>
<div class="wrap opening-text"><div><h1>{E(h["title"])}</h1><p class="lede">If we know where a painter stood and which way they looked, the painted Moon gives away the night. Here are {n} painted skies with a date, a short list of nights or a range of days.</p><p class="byline">{PROJECT}</p></div>
<div class="scrub"><div class="now"><span id="d">13 July 1889</span><span id="s">21:08. The Moon is where it was painted</span></div><input type="range" id="night" min="0" max="{h["nights"]}" value="{h["first"]}" step="1" aria-label="Choose a night"><div class="ticks"><span>{day(h["start"])}</span><span>{day(h["end"])}</span></div>
<p class="small">Slide through Van Gogh's evenings in Saint-Rémy. The ring is the real Moon at that height; the sideways scale is approximate. Donald Olson's team found this night in 2003, and <a href="cases/{c["id"]}.html">our program finds it again</a>.</p></div></div></section>'''
def first_day(c): K = keep(c); return c.get("date") or (min(x["date"] for x in K) if K else (c.get("window") or {}).get("start") or "9999")
def wall(show):
    """One picture holds every cut, so the wall is a single request."""
    from PIL import Image
    S = 144; T = []
    for c in sorted(show, key=first_day):
        try: im = Image.open(R / c["image"]["local"]).convert("RGB")
        except Exception: continue
        t = astros.cut(im, c, S)
        if t: T.append((c, t))
    flat = lambda t: float(np.asarray(t.convert("L"), float).std())   # full rows only: the faintest cuts give way
    for x in sorted(T, key=lambda x: flat(x[1]))[:len(T) % 16 if len(T) >= 16 else 0]: T.remove(x)
    n = len(T); N = 16; rows = -(-n // N); o = Image.new("RGB", (N * S, rows * S))
    for i, (c, t) in enumerate(T): o.paste(t, (i % N * S, i // N * S))
    key = hashlib.sha1(o.tobytes()).hexdigest()[:10]; K = R / "datos/cache_web"; K.mkdir(parents=True, exist_ok=True)
    for ext, kw in (("avif", dict(quality=48, speed=4)), ("jpg", dict(quality=72, optimize=True, progressive=True))):
        f = K / f"wall-{key}.{ext}"
        if not f.exists(): o.save(f, **kw)
        shutil.copy(f, D / f"img/{f.name}")
    tile = lambda i, c: f'<a href="cases/{c["id"]}.html" style="--x:{i % N};--y:{i // N}" data-tip="{E(headline(c))}|{E(c["artist"])}, {E(c["title"])}" aria-label="{E(c["title"])}, {E(c["artist"])}: {E(headline(c))}"></a>'
    return f'''<section class="skies"><div class="wrap"><h2>{n} painted skies, in the order they were seen</h2><p class="lede">Each tile is cut from one painting: its Moon, Sun, star or comet. The first was seen in {first_day(T[0][0])[:4].lstrip("0")}, the last in {first_day(T[-1][0])[:4]}. Pick one to see how it got its date.</p></div><div class="tiles" style="--rows:{rows};--avif:url(../img/wall-{key}.avif);--jpg:url(../img/wall-{key}.jpg)">{"".join(tile(i, c) for i, (c, _) in enumerate(T))}</div></section>'''
def found(C):
    B = {c["id"]: c for c in C}; r = ""
    for i, was, now, why in FOUND:
        c = B.get(i)
        if not c or not c["pic"]: continue
        r += f'<li><a href="cases/{i}.html">{img(c["pic"], c["title"], "(max-width:700px) 92vw, 380px", cap=720)}</a><div><h3><a href="cases/{i}.html">{E(c["title"])}</a></h3><p class="by">{E(c["artist"])}</p><dl><div><dt>On record</dt><dd>{E(was)}</dd></div><div class="new"><dt>From the sky</dt><dd>{E(now)}</dd></div></dl><p class="why">{E(why)}</p></div></li>'
    return f'<section class="day found"><div class="wrap"><h2>What the records said, and what the sky added</h2><ul>{r}</ul></div></section>'
def example(C):
    b = next((c for c in C if c["id"] == "church-belalp-moonrise-1868" and c["pic"]), None)
    if not b: return ""
    N = J("web/ejemplo.json", []); k = lambda s: sum(x[2] >= s for x in N); M = {}
    for d, p, s in N: M.setdefault(d[:7], []).append((d, p, s))
    cal = "".join(f'<div class="month"><b>{MON[int(m[5:]) - 1]}</b>{"".join(f"""<span class="n s{s}">{phase(p)}{f"<em>{int(d[8:])}</em>" if s == 3 else ""}</span>""" for d, p, s in L)}</div>' for m, L in M.items())
    st = [(k(0), "nights", "The museum gives June to September 1868, somewhere in the Alps."), (k(1), "had that Moon", "It was full, or nearly, and stood as low as he painted it while the Sun was setting."), (k(2), "had it in that place", "Seven summits match the view from Belalp, in Switzerland. From there the painted Moon stands in the east-south-east."), (k(3), "are left", "His dated sketches put him at Belalp from 28 August to 3 September. On one of them he wrote “Moon, rich gold color, Bel Alp, Sep 1st 68”.")]
    li = "".join(f'<li><button type="button" data-s="{i}" aria-pressed="{"true" if i == 3 else "false"}"><b>{n}</b><span><strong>{t}</strong>{E(x)}</span></button></li>' for i, (n, t, x) in enumerate(st))
    return f'''<section class="example"><div class="wrap"><div class="ex-top"><div><h2>From {k(0)} nights to {["none", "one", "two", "three"][k(3)]}</h2><p class="lede">This is how one of them was worked out: a moonrise that Frederic Church painted in the Alps.</p></div><a href="cases/{b["id"]}.html">{img(b["pic"], b["title"] + " by " + b["artist"], "300px", cap=720)}</a></div><div class="ex-grid"><div class="cal" data-s="3" role="img" aria-label="Every night from June to September 1868 as a small Moon. Two are left: 31 August and 1 September.">{cal}</div><ol>{li}</ol></div><p class="after"><a href="cases/church-belalp-moonrise-1868.html">See the painting and all the evidence</a></p></div></section>'''
def made(F):
    return f'''<section class="made" id="about"><div class="wrap"><div><h2>One person, with AI</h2><p class="lede">The question and the rules of evidence came first: fix the margins before seeing any date, give every night that fits, and say so when a sky cannot be dated.</p><p>AI then did the looking, at a scale one person could not reach. It went through museum catalogues, letters and maps, and measured the pictures. Ordinary astronomy code, not AI, computed every date. Each page shows its evidence and what could make it wrong.</p><p><a href="method.html">How it works, step by step</a></p></div><ol class="sums">{"".join(f"<li><b>{n}</b><span>{E(t)}</span></li>" for n, t in F)}</ol></div></section>'''
