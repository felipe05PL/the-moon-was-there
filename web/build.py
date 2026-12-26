"""Builds the static site: casos/ + examen/ + criba/ -> web/dist/. No external requests at view time. Usage: .venv/bin/python web/build.py"""
import hashlib, json, html, math, pathlib, shutil, re, datetime as dt, collections, sys, urllib.parse
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import encuadre
from PIL import Image
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R)); S = R / "web/src"; D = R / "web/dist.tmp"; E = html.escape; NAME = "The Moon Was There"
J = lambda p, d=None: json.load(open(R / p)) if (R / p).exists() else d
CONF = {"secure": ("Secure", 180), "confirmed": ("Signed date, and the sky agrees", 155), "reported": ("Dated by others, partly checked here", 90), "probable": ("Probable", 125), "shortlist": ("Shortlist", 55), "approximate": ("Approximate dates", 28), "undatable": ("Cannot be dated", 0), "no_match": ("No night fits", 0), "impossible": ("Does not add up", -1)}
MON = "January February March April May June July August September October November December".split()
def day(s): y, m, d = map(int, s.split("-")); return f"{d} {MON[m-1]} {y}"
def span(a, b):
    """Dates as people write them: 3–19 March 1873, 28 February – 9 March 1873, 30 December 1880 – 4 January 1881"""
    if a == b: return day(a)
    return f"{int(a[8:])}–{day(b)}" if a[:7] == b[:7] else f"{day(a)[:-5] if a[:4] == b[:4] else day(a)} – {day(b)}"
def phase(p, cls="phase", title=""):
    """Moon glyph for an elongation in degrees; right side lit while waxing."""
    p %= 360; k = math.cos(math.radians(p)); r = 10; wax = p <= 180; x = abs(k) * r; sweep = (1 if k < 0 else 0) if wax else (0 if k < 0 else 1)
    lit = "" if min(p, 360 - p) < 4 else f'<path d="M12 2A{r} {r} 0 0 {1 if wax else 0} 12 22A{x:.2f} {r} 0 0 {sweep} 12 2Z" fill="#f3dc9a"/>'
    return f'<svg class="{cls}" viewBox="0 0 24 24" {"role=img aria-label="+chr(34)+E(title)+chr(34) if title else "aria-hidden=true"}><circle cx="12" cy="12" r="10" fill="#0b1a22" stroke="#8da5ae" stroke-width="1"/>{lit}</svg>'
def theirs(c): return c["category"] == "published" or c["conf"] == "reported"
def conf(c, cls="phase"): return phase(CONF[c][1], cls) if CONF[c][1] >= 0 else f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M5.5 18.5L18.5 5.5" stroke="currentColor" stroke-width="1.6"/></svg>'
SPEC = '{"prefetch":[{"where":{"href_matches":"/*"},"eagerness":"moderate"}]}'
def page(path, title, body, desc="", active="", scripts=""):
    up = "../" * path.count("/"); nav = [("index.html#cases", "Paintings", "cases"), ("index.html#map", "Map", "map"), ("eclipses-and-comets.html", "Eclipses", "eph"), ("famous-nights.html", "Famous nights", "nights"), ("oath.html", "Painters under oath", "oath"), ("undatable.html", "Undatable", "undatable"), ("method.html", "Method", "method")]
    n = "".join(f'<a href="{up}{h}"{" aria-current=page" if k == active else ""}>{t}</a>' for h, t, k in nav)
    t = f'<!doctype html><html lang="en"><head><script>if(location.hash)document.documentElement.className="jump"</script><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="icon" href="{up}icon.svg"><meta name="theme-color" content="#17323f"><link rel="preload" href="{up}fonts/hanken-latin.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{up}css/style.css"><script src="{up}js/ui.js" data-base="{up}" defer></script><script type="speculationrules">{SPEC}</script></head><body><header class="wrap top"><a class="brand" href="{up}index.html">{NAME}</a><nav aria-label="Main">{n}</nav></header><main>{body}</main><footer><div class="wrap"><p><b>{NAME}</b> is an independent project by one person, made with AI. <a href="{up}index.html#about">How it was made</a></p><p>The date of a painted sky is not the date the painting was finished. Every date here is computed from measured positions; every assumption is listed on its page. Artworks are in the public domain. A few photographs of them are not, and carry the name of the photographer and the licence.</p><p>Ephemeris: Astronomy Engine (MIT). Stars: Yale Bright Star Catalogue. Coastlines: Natural Earth. Typefaces: Old Standard and Hanken Grotesk (OFL).</p></div></footer><div id="tip" role="status"></div></body></html>'
    f = D / path; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(t)
def usable(p):
    try: Image.open(p).verify(); return True
    except Exception: return False
def picture(cid, src, wikidata=None):
    """Falls back to the 500 px triage copy when the large file is missing or is a saved error page."""
    p = next((q for q in [R / src, *(R / "datos/img/500").glob(f"*/{wikidata}.jpg")] if q.exists() and usable(q)), None) if wikidata else (R / src if (R / src).exists() and usable(R / src) else None)
    if p is None: return None
    key, o = encode(p); kd = R / "datos/cache_web" / key; (D / "img").mkdir(parents=True, exist_ok=True)
    if key not in SEEN:   # the same photograph is published once, whatever page it is on
        SEEN[key] = cid
        for x in o["ws"]: hard(kd / f"{x}.avif", D / f"img/{cid}-{x}.avif")
        hard(kd / "fb.jpg", D / f"img/{cid}.jpg")
    return dict(w=o["w"], h=o["h"], ws=o["ws"], id=SEEN[key])
def encode(p):
    """Kept between builds, so only new pictures cost time."""
    st = p.stat(); key = hashlib.sha1(f"{p}|{st.st_size}|{int(st.st_mtime)}|{WIDTHS}|{AVIF_Q}".encode()).hexdigest()[:16]; kd = R / "datos/cache_web" / key
    if not (kd / "ok.json").exists():
        kd.mkdir(parents=True, exist_ok=True); im = Image.open(p).convert("RGB"); w, h = im.size; im.info.clear(); ws = sorted({min(w, x) for x in WIDTHS})
        for x in ws: a = im.resize((x, max(1, round(h * x / w))), Image.LANCZOS) if x < w else im; a.save(kd / f"{x}.avif", quality=AVIF_Q, speed=5)
        a = im.copy(); a.thumbnail((800, 800), Image.LANCZOS); a.save(kd / "fb.jpg", quality=76, optimize=True, progressive=True); (kd / "ok.json").write_text(json.dumps(dict(w=w, h=h, ws=ws)))
    return key, json.loads((kd / "ok.json").read_text())
def hard(a, b):
    """A hard link instead of a copy: the cached picture never changes, and the disk is the slow part of a build."""
    import os
    try: b.unlink(missing_ok=True); os.link(a, b)
    except OSError: shutil.copy(a, b)
SEEN = {}
WIDTHS, AVIF_Q = (360, 720, 1200), 52
def img(im, alt, sizes, up="", first=False, cap=1200, extra=""):
    """AVIF at the width the screen needs, JPEG for old browsers. Only the first picture of a page is loaded at once."""
    ss = ", ".join(f'{up}img/{im["id"]}-{x}.avif {x}w' for x in im["ws"] if x <= cap or x == im["ws"][0]); load = 'fetchpriority="high"' if first else 'loading="lazy" decoding="async"'
    return f'<picture><source type="image/avif" srcset="{ss}" sizes="{sizes}"><img src="{up}img/{im["id"]}.jpg" width="{im["w"]}" height="{im["h"]}" {load} alt="{E(alt)}"{extra}></picture>'
OPEN = ("commons.wikimedia.org", "metmuseum.org", "nga.gov", "clevelandart.org", "artic.edu", "rijksmuseum.nl", "si.edu", "collection.cooperhewitt.org", "wellcomecollection.org", "kokoelma.kansallisgalleria.fi", "nasjonalmuseet.no/en/collection/object/NMK.2008.0538", "nasjonalmuseet.no/en/collection/object/NG.K_H.B.02847", "sammlungenonline.albertina.at", "sammlung.wienmuseum.at", "smk.dk", "artsmia.org", "staedelmuseum.de/en/work/view-of-rome-at-night", "cyfrowe.mnw.art.pl/en/catalog/445603", "cyfrowe.mnw.art.pl/en/catalog/894000", "cyfrowe.mnw.art.pl/en/catalog/919440", "cyfrowe.mnw.art.pl/en/catalog/926414", "zbiory.mnk.pl/en/catalog/431724", "collections.artsmia.org/art/62573", "collections.artsmia.org/art/37797", "collections.artsmia.org/art/62483", "zbiory.mnk.pl/en/catalog/371922", "zbiory.mnk.pl/en/catalog/366109", "staedelmuseum.de/en/work/greek-landscape-on-the-island-of-aegina", "staedelmuseum.de/en/work/the-synagogue-in-frankfurt-am-main", "id.smb.museum/object/965623", "id.smb.museum/object/1401534", "nasjonalmuseet.no/en/collection/object/NG.K_H.1985.0063", "nasjonalmuseet.no/en/collection/object/NG.M.00387", "nasjonalmuseet.no/en/collection/object/NG.M.01795", "getty.edu/art/collection/object/103QTP", "id.smb.museum/object/1371209", "gutenberg.org/cache/epub/34120/")
def open_image(c):
    """Only Commons or open-access museum files are ever published. Anything else stays a working copy."""
    i = c.get("image") or {}; u = " ".join(str(i.get(k) or "") for k in ("page", "url", "commons_file")); return bool(i.get("commons_file")) or any(d in u for d in OPEN)
def load():
    C = []; from concurrent.futures import ThreadPoolExecutor
    L = [R / ((json.load(open(f)).get("image") or {}).get("local") or f"datos/img/casos/{f.stem}.jpg") for f in (R / "casos/fichas").glob("*.json")]
    with ThreadPoolExecutor(5) as ex: list(ex.map(encode, {p for p in L if p.exists() and usable(p)}))
    for f in sorted((R / "casos/fichas").glob("*.json")):
        g = R / "casos/ajustes" / f.name; c = json.load(open(g if g.exists() else f)); check_licence(c); r = J(f"casos/resultados/{c['id']}.json"); r = None if c["category"] in ("undatable", "impossible", "confirmed") or c.get("conf_fixed") else r; c["res"] = r; c["conf"] = c.get("conf_fixed") or (c["category"] if c["category"] in ("impossible", "confirmed") else None) or (r or {}).get("confidence") or ("undatable" if c["category"] == "undatable" else None); c["conf"] = c.get("conf_cap") or c["conf"]; c["pic"] = open_image(c) and picture(c["id"], (c.get("image") or {}).get("local") or f"datos/img/casos/{c['id']}.jpg", c.get("wikidata")); C.append(c)
    return C
def public(c):
    """What the visitor downloads: no working paths, and no picture terms for pictures we do not publish."""
    o = {k: q for k, q in c.items() if k not in ("pic", "conf", "source_batch")}; i = dict(o.get("image") or {}); i.pop("local", None)
    drop = lambda q: {k: drop(v) for k, v in q.items() if not (isinstance(v, str) and re.match(r"(datos|casos|motor|criba)/\S+$", v))} if isinstance(q, dict) else [drop(v) for v in q] if isinstance(q, list) else q
    o = drop(o); o["image"] = drop(i) if c["pic"] else {"page": i.get("page"), "note": "No freely licensed picture found, so none is shown here."}; return o
def UN(r): return "days" if r["constraint"]["body"] == "sun" else "nights"
def keep(c): return [x for x in (c["res"] or {}).get("candidates", []) if not x["clues_against"]]
def headline(c):
    N = keep(c)
    if c.get("headline"): return c["headline"]
    if c["conf"] in ("undatable", None): return c.get("why_undatable") or "Not enough in the picture"
    if not N: return "The painted sky matches no real night"
    if len(N) == 1: return day(N[0]["date"])
    L = c["res"]["lunations"]
    if len(L) == 1: return span(L[0][0], L[0][-1])
    if c["conf"] == "approximate":
        q = c["res"]["runs"]; m = lambda s: f"{MON[int(s[5:7])-1]} {s[:4]}"
        return " or ".join(span(a, b) for a, b, _ in q) if len(q) < 3 else f"{len(N)} possible {UN(c['res'])}, {m(q[0][0])} to {m(q[-1][1])}"
    return f"{len(N)} possible nights"
def card(c):
    if not c["pic"]: return ""
    ours = "" if theirs(c) else "ours"
    return f'<a class="work" href="cases/{c["id"]}.html" data-conf="{c["conf"]}" data-own="{ours or "theirs"}"><div class="pic">{img(c["pic"], c["title"] + " by " + c["artist"], "(max-width:560px) 42vw, (max-width:960px) 45vw, 370px", cap=720)}</div><div class="label"><h3>{E(c["title"])}</h3><div class="by">{E(c["artist"])}, {E(str(c.get("year_text") or ""))}</div><div class="when">{conf(c["conf"])}<span>{E(headline(c)) if c["conf"] not in ("undatable",) else "Cannot be dated"}<br><small>{CONF[c["conf"]][0]}{"" if ours or c["conf"] in ("impossible", "reported") else ", first dated by others"}</small></span></div></div></a>'
LIC = json.load(open(R / "casos/licencias.json")) if (R / "casos/licencias.json").exists() else {}
def check_licence(c):
    """Every Commons picture must have been looked up (casos/licencias.json), and a CC BY file must say so on the page. Otherwise the build stops."""
    i = c.get("image") or {}; n = (i.get("commons_file") or "").replace("_", " "); have = LIC.get(n)
    if not n or not i.get("page"): return
    if not have: raise SystemExit(f"licence not looked up: {c['id']}: {n}")
    if have.lower().startswith("cc by") and have.lower() not in (i.get("licence") or "").lower(): raise SystemExit(f"licence is {have}, the case says {i.get('licence')}: {c['id']}")
def licence(t):
    """Closed list: anything else stops the build, so nothing is published under the wrong terms."""
    t = (t or "").lower()
    if "by-sa 4.0" in t: return '<a href="https://creativecommons.org/licenses/by-sa/4.0/" rel="noopener license">CC BY-SA 4.0</a>'
    if "by-sa 3.0" in t: return '<a href="https://creativecommons.org/licenses/by-sa/3.0/" rel="noopener license">CC BY-SA 3.0</a>'
    if "by 4.0" in t: return '<a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener license">CC BY 4.0</a>'
    if "by 3.0" in t: return '<a href="https://creativecommons.org/licenses/by/3.0/" rel="noopener license">CC BY 3.0</a>'
    if "cc0" in t: return "CC0"
    if "public domain" in t: return "Public domain"
    raise SystemExit(f"licence not on the list: {t!r}")
TOOLS = ("api.openstreetmap.org", "collectionapi.metmuseum.org", "api.vam.ac.uk", "api.nga.gov", "api3.geo.admin.ch", "raw.githubusercontent.com", "data.geopf.fr", "overpass-api.de", "opentopodata.org", "nominatim.openstreetmap.org", "{z}")   # services for programs: named, not linked
WEAK = ("artchive.com", "wikiart.org", "gallerix", "topofart.com", "freeart.com", "blogspot.com", "wildticketasia.com", "silkadv.com", "allrus.me", "vimpel-v.com", "thehistoryofart.org", "chestofbooks.com", "//note.com", "flickr.com", "alex-grdn.ru", "echofm.online", "valentina-site.ru", "myheimat.de", "meisterwerke-online.de", "sublimesites.co", "wikiquote.org", "vollmond.info", "vischny-volochok.ru")   # shops, blogs and picture copies
def weak(s): return any(w in str(s) for w in WEAK)
def link(s):
    if isinstance(s, str): s = {"url": s} if s.startswith("http") else {"what_it_supports": s}
    u = s.get("url") or ""; w = s.get("what_it_supports") or s.get("title") or u; dom = re.sub(r"^https?://(www\.)?([^/]+).*", r"\2", u); return f'<li>{E(w)}' + (f' <span class="muted">{E(dom)}</span>' if any(k in u for k in TOOLS) else f' <a class="muted" href="{E(u)}" rel="noopener">{E(dom)}</a>' if u.startswith("http") else "") + (' <span class="muted">(seen only as a search summary)</span>' if s.get("seen") in ("snippet", "search_snippet") else "") + '</li>'
def view(c):
    """What the live sky needs: place, instant, and the framing of the painting itself (web/encuadre.py)."""
    q, r, w, m = c.get("real_sky"), c["res"], c.get("view") or {}, ((c["res"] or {}).get("measurement") or {}); a = c["pic"]["w"] / c["pic"]["h"] if c["pic"] else (w["size"][0] / w["size"][1] if w.get("size") else 1.3); k = (r or {}).get("constraint") or {}; sb = (c.get("sky") or {}).get("body"); body = k.get("body") or (sb if sb in THE else "moon"); N = keep(c)
    if not q and not N: return None
    if q: o = dict(ut=q["ut"], lat=q["lat"], lon=q["lon"], half=0)
    else: o = dict(ut=N[0]["ut_mid"], lat=k["lat"], lon=k["lon"], half=(N[0].get("minutes") or 0) / 2)
    f = encuadre.frame(c, a, body=body, az=k.get("az") if k.get("az") is not None else w.get("azimuth"), az_err=k.get("az_tol") if k.get("az") is not None else w.get("azimuth_err"), alt=m.get("alt", w.get("altitude")), fov=m.get("field_of_view_deg") or (q or {}).get("fov"), **o)
    g = (q or {}).get("ground") or ("water" if (c.get("sky") or {}).get("over_water") else "land"); v = dict(lat=o["lat"], lon=o["lon"], aspect=round(a, 3), ground=g, body=body)
    return {**v, **f} if f else {**v, "date": o["ut"], "az": q["az"], "alt": q["alt"], "fov": q["fov"], "ring": None, "mode": "free"} if q else None
FRAMED = {"measured": "Framed like the painting: the ring marks where the painter put {b}.", "turned": "The painting does not fix the direction, so the view is turned to {b}. The ring marks the painted place: compare the height, not the side.",
          "fitted": "Neither the direction nor the scale can be measured, so the view is fitted to the painted place (ring). Only the shape can be compared.", "above": "{B} is outside the canvas, so the view is tilted up to show it.", "free": ""}
THE = {"none": "", "moon": "the Moon", "sun": "the Sun", "venus": "Venus", "jupiter": "Jupiter"}
def CAP(b): return THE[b][:1].upper() + THE[b][1:]
def case_page(c):
    r = c["res"] or {}; N = r.get("candidates", []); ok = keep(c); v = view(c); s = c.get("site") or {}; im = c.get("image") or {}; b = []
    b.append(f'<section style="padding-top:26px"><div class="wrap"><h1 style="font-size:clamp(32px,4.6vw,58px)"><i>{E(c["title"])}</i></h1><p class="lede" style="margin:.5em 0 1.4em">{E(c["artist"])}{" (" + E(c["artist_dates"]) + ")" if c.get("artist_dates") else ""}, {E(str(c.get("year_text") or ""))}. {E(c.get("museum") or "")}</p><div class="case-grid">')
    if c["pic"]: b.append(f'<figure>{img(c["pic"], c["title"], "(max-width:959px) 94vw, 580px", "../", first=True)}<figcaption>{E(im.get("credit") or c.get("museum") or "")}. {licence(im.get("licence"))}.' + (f' <a href="{E(im["page"])}" rel="noopener">Image source</a>' if im.get("page") else "") + '</figcaption></figure>')
    if c.get("diagram"): b.append(f'<figure>{(R / c["diagram"]["file"]).read_text()}<figcaption>{E(c["diagram"]["caption"])}</figcaption></figure>'); v = None
    if v: b.append(f'<figure><canvas data-sky=\'{json.dumps(v)}\' style="aspect-ratio:{v["aspect"]}" role="img" aria-label="Computed sky"></canvas><div class="scrub"><input type="range" min="-180" max="180" value="0" step="2" aria-label="Minutes before or after"><div class="now" style="font-size:20px"><span data-clock></span><span data-pos></span></div></div><figcaption>{E(c["real_sky"]["caption"]) if c.get("real_sky") else f'Computed sky, {day(ok[0]["date"])}{", one of the dates that fit" if c["conf"] == "approximate" else ""}. {E(s.get("place") or "")}.'} {(FRAMED[v["mode"]] if v["body"] == "moon" else FRAMED[v["mode"]].replace("Only the shape can be compared.", "It shows the scene, it does not test it.")).format(b=THE[v["body"]], B=CAP(v["body"]))}{" " + CAP(v["body"]) + " is drawn at three times its real size." if v["body"] in ("moon", "sun") else ""} Drag to move through the {"day" if v["body"] == "sun" else "night"}.</figcaption></figure>')
    b.append('</div></div></section><section class="band"><div class="wrap cols"><div>')
    cf = c["conf"] or "undatable"; b.append(f'<div class="verdict">{conf(cf)}<div><strong>{E(headline(c)) if cf not in ("undatable",) else "Cannot be dated"}</strong><span class="muted">{c.get("verdict") or (CONF[cf][0] if cf != "undatable" else "The sky leaves too much open")}' + (f'. About {ok[0]["lmt_mid"]} local mean time' if ok and len(ok) == 1 else "") + ("" if c["category"] != "published" or cf == "reported" else ". First dated by others; recomputed here") + f'</span></div></div><p class="lede">{E(c.get("summary") or c.get("why_undatable") or "")}</p>')
    if N and cf == "approximate":
        sun = UN(r) == "days"; b.append(f'<h2 style="margin:1.1em 0 .5em">The {UN(r)} that fit</h2><div class="scroll"><table><thead><tr><th>From</th><th>To</th><th class="num">{UN(r).title()}</th><th>Local mean time</th></tr></thead><tbody>')
        for a, z, n in r["runs"]: T = [x for x in ok if a <= x["date"] <= z]; b.append(f'<tr><td>{day(a)}</td><td>{day(z)}</td><td class="num">{n}</td><td>{min(x["lmt_start"] for x in T)}–{max(x["lmt_end"] for x in T)}</td></tr>')
        b.append('</tbody></table></div><p class="small muted" style="margin-top:14px">' + ("The Sun comes back to the same place at the same hour on nearly the same days every year. It can give a stretch of the calendar, never a single day, and never the year by itself." if sun else "Too many nights fit for a shortlist, but they all fall in the same season.") + "</p>")
    elif N:
        show = N[:14]; moon = (r.get("constraint") or {}).get("body", "moon") == "moon"; b.append('<h2 style="margin:1.1em 0 .5em">Every ' + UN(r)[:-1] + ' that fits the sky</h2><div class="scroll"><table><thead><tr><th>Date</th><th>Local mean time</th><th' + ("" if moon else " hidden") + '>Moon</th><th class="num">Azimuth</th><th class="num">Altitude</th><th>Other clues</th></tr></thead><tbody>')
        for x in show: b.append(f'<tr class="{"out" if x["clues_against"] else "best" if x is ok[0] and len(ok) < 7 else ""}"><td>{day(x["date"])}</td><td>{x["lmt_start"] if x["lmt_start"] == x["lmt_end"] else x["lmt_start"] + "–" + x["lmt_end"]}</td><td{"" if moon else " hidden"}>{phase(x["phase"]) if x["phase"] is not None else ""} {round(100*x["illum"]) if x.get("illum") is not None else ""}%</td><td class="num">{x["az"]:.1f}°</td><td class="num">{x["alt"]:.1f}°</td><td>{"Against: " if x["clues_against"] else ""}{E("; ".join(x["clues_against"]) or "; ".join(x["clues_for"]) or "none")}</td></tr>')
        b.append("</tbody></table></div>" + (f'<p class="small muted" style="margin-top:12px">And {len(N)-len(show)} more, in the data file.</p>' if len(N) > len(show) else "")); q = r["chance"]
        if q["expected_by_chance"] is None: b.append(f'<p class="small muted" style="margin-top:14px">No direction can be measured, so we cannot test it against a random direction. In the {r["years_searched"]} years searched, {r["n_sky_only"]} nights fit the height and shape, {r["n_after_clues"]} after the other clues.</p>')
        else: b.append(f'<p class="small muted" style="margin-top:14px">Could this be luck? With the same margins but {q.get('basis', 'a random compass direction')}, {q["expected_by_chance"]} {UN(r)} would fit on average in the {r["years_searched"]} years searched; {r["n_sky_only"]} fit what was measured, {r["n_after_clues"]} after the other clues.</p>')
    if c.get("clues"): b.append('<h2 style="margin:1.2em 0 .5em">' + E(c.get("clues_title") or "Clues besides the sky") + '</h2><ul class="list">' + "".join(f'<li>{E(q["text"])}' + (f' <a class="muted" href="{E(q["source"])}" rel="noopener">source</a>' if str(q.get("source", "")).startswith("http") else "") + '</li>' for q in c["clues"]) + '</ul>')
    if c.get("weak_points") or c.get("assumptions"): b.append('<h2 style="margin:1.2em 0 .5em">What could make this wrong</h2><ul class="list">' + "".join(f"<li>{E(q)}</li>" for q in c.get("weak_points", []) + [f"Assumed: {a}" for a in c.get("assumptions", [])]) + "</ul>")
    if c.get("margin_changes"): b.append('<h2 style="margin:1.2em 0 .5em">Changed after the dates were known</h2><ul class="list">' + "".join(f"<li>{E(q if isinstance(q, str) else q.get('text') or q.get('what') or json.dumps(q))}</li>" for q in c["margin_changes"]) + "</ul>")
    b.append('</div><aside>'); f = []
    if s.get("place"): f.append(("Place", s["place"]))
    if s.get("observer"): f.append(("Painter stood at", f'{s["observer"]["lat"]:.4f}, {s["observer"]["lon"]:.4f} ({s.get("certainty")})'))
    if r.get("constraint"):
        k = r["constraint"]; f += [("Direction", f'{k["az"]:.1f}° ± {k["az_tol"]:.1f}°' if k["az"] is not None else "not measurable"), ("Height of " + THE.get(k["body"], k["body"].title()), f'{k["alt"][0]:.1f}° to {k["alt"][1]:.1f}°')]
        if k["phase"] is not None: f.append(("Phase accepted", f'{k["phase"]:.0f}° ± {k["phase_tol"]:.0f}° from new Moon'))
        if k["body"] != "sun": f.append(("Sun", f'{k["sun_alt"][0]}° to {k["sun_alt"][1]}°'))
        f.append(("Searched", f'{day(k["start"])} to {day(k["end"])}'))
    if (c.get("window") or {}).get("why"): f.append(("Why that window", c["window"]["why"]))
    if c.get("finished_or_exhibited"): f.append(("Finished or shown", f'{c["finished_or_exhibited"].get("date")}'))
    b.append('<h3 style="margin-bottom:12px">Measurements</h3><dl class="facts">' + "".join(f"<dt>{E(a)}</dt><dd>{E(str(z))}</dd>" for a, z in f) + "</dl>")
    if s.get("how_identified"): b.append(f'<h3 style="margin:30px 0 8px">How the spot was found</h3><p class="small">{E(s["how_identified"])}</p>')
    if c.get("already_dated"): a = c["already_dated"]; b.append(f'<h3 style="margin:30px 0 8px">Dated before by</h3><p class="small">{E(str(a.get("by")))}: {E(str(a.get("result")))}</p>')
    src = [*(s.get("sources") or []), *((c.get("window") or {}).get("sources") or []), *(c.get("sources") or [])]
    if src: b.append('<h3 style="margin:30px 0 8px">Sources</h3><ul class="list small">' + "".join(dict.fromkeys(link(q) for q in src if not weak(q))) + "</ul>")
    if any(map(weak, src)): b.append('<h3 style="margin:30px 0 8px">Weaker sources</h3><p class="small muted">Shops, blogs and picture sites. A fact that rests only on one of these is less safe.</p><ul class="list small">' + "".join(dict.fromkeys(link(q) for q in src if weak(q))) + "</ul>")
    b.append(f'<p class="small" style="margin-top:20px"><a href="../data/{c["id"]}.json">Download the case file</a></p></aside></div></section>')
    (D / "data").mkdir(exist_ok=True); (D / f"data/{c['id']}.json").write_text(json.dumps(public(c), indent=1, ensure_ascii=False))
    page(f"cases/{c['id']}.html", f'{c["title"]}, {c["artist"]} | {NAME}', "".join(b), c.get("summary", "")[:150], )
exec((R / "web/portada.py").read_text())
exec((R / "web/pages.py").read_text())
if __name__ == "__main__":
    main()   # built aside, then copied over in one go, so a failed build never breaks the live copy
    import subprocess; subprocess.run(["rsync", "-a", "--delete", f"{D}/", str(R / "web/dist") + "/"], check=True); shutil.rmtree(D)
