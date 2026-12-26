"""Cuts the painted Moon, Sun, star or comet out of every dated picture, for the wall of skies on the front page.
Centre: the measured target in the case file, or SPOT below (fractions of width and height, looked up by eye). Third number: half the side of the cut, as a fraction of the shorter side."""
SPOT = {"augsburg-moon-ring-1549": (.51, .215, .24), "ekman-altenahr-moonlight-1854": (.61, .4, .45), "homer-long-bridge-1861": (.29, .357, .3), "beckmann-synagogue-frankfurt-1919": (.603, .15, .3), "dahl-holmestrand-fjord-1843": (.303, .58, .3), "van-veen-comet-beverwijk-1680": (.5, .62, .5), "antwerp-moon-ghosts-1826": (.188, .118, .2), "griendt-forest-moonlight-1886": (.374, .362, .3), "dahl-skjolden-moonlight-1850": (.375, .287, .25), "agricola-eclipse-vienna-1842": (.609, .226, .2), "andriessen-comet-1807": (.051, .062, .09), "doomer-comet-alkmaar-1680": (.735, .33, .32), "schoeller-eclipse-biberbastei-1842": (.5, .22, .16), "schoeller-eclipse-crowd-1842": (.496, .123, .12), "church-twilight-jamaica-1865": (.26, .06, .2), "forbes-us-ford-road-1863": (.605, .09, .1), "fort-conger-moon-ring-1882": (.5, .61, .27), "gmelin-moon-ring-1742": (.63, .62, .2), "lear-karnak-930-1867": (.48, .07, .15),
 "manet-boulogne-moonlight": (.12, .08, .1), "monet-etretat-sunset": (.72, .47, .1), "monet-impression-sunrise": (.61, .31, .1), "monet-london-w1554": (.295, .14, .12), "monet-london-w1573": (.605, .125, .11), "monet-london-w1574": (.315, .17, .12), "monet-london-w1575": (.295, .21, .13), "monet-london-w1602": (.64, .305, .1), "monet-london-w1604": (.865, .33, .1), "monet-london-w1607": (.5, .12, .13), "monet-london-w1610": (.46, .11, .13),
 "moore-lindisfarne-moonlight": (.345, .545, .14), "munch-sunrise-asgardstrand": (.345, .25, .14), "nansen-polar-night-1893": (.48, .38, .3), "poole-donati-1858": (.33, .42, .25), "schouman-comet-1769": (.35, .2, .22), "smyth-comet-daylight-1843": (.62, .27, .2), "trouvelot-comet-1881": (.74, .62, .22), "trouvelot-jupiter-1880": (.5, .5, .4), "trouvelot-moon-eclipse-1874": (.5, .5, .41),
 "van-gogh-cafe-terrace": (.6, .17, .2), "van-gogh-moonrise": (.605, .1, .12), "van-gogh-poplars-sunset": (.49, .67, .14), "van-gogh-road-cypress-star": (.7, .075, .11), "van-gogh-starry-night-rhone": (.55, .17, .17), "van-gogh-starry-night": (.885, .17, .15), "van-gogh-white-house-at-night": (.745, .12, .13), "wiener-jupiter-saturn-moon-1940": (.5, .44, .3), "wiener-lunar-eclipse-danube-1943": (.405, .225, .1), "wiener-moon-venus-1941": (.555, .16, .13), "wiener-solar-eclipse-1945": (.4, .24, .16), "wiener-total-lunar-eclipse-1931": (.37, .19, .1), "wiener-venus-or-jupiter-1942": (.405, .185, .1), "wilson-paraselene-1911": (.5, .43, .36)}
SKIP = {"andriessen-bright-moon-1806", "constable-dedham-vale-evening-1802", "constable-hayfield", "ekman-altenahr", "homer-summer-night", "homer-moonlight-wood", "turner-petworth", "alt-eclipse-vienna"}   # beginnings of ids: nothing to see at this size
SIZE = {"canaletto-san-pietro-di-castello": .06, "canaletto-santa-marta": .06, "brown-hayfield-1855": .065, "kreuger-march-evening": .055, "locher-midsummer-1887": .07, "levitan-twilight-crescent": .06, "querena-venice-gardens": .07}
def cut(im, c, px=144):
    """Square cut around the painted body, or None when nobody has located it."""
    from PIL import Image
    w, h = im.size; s = min(w, h); k = c["id"]
    if k.startswith(tuple(SKIP)): return None
    if k in SPOT: x, y, r = SPOT[k]; x, y, r = x * w, y * h, r * s
    else:
        v = c.get("view") or {}; t = v.get("target") or {}; z = v.get("size") or [w, h]
        if t.get("x") is None or t.get("y") is None: return None
        x, y, r = t["x"] * w / z[0], t["y"] * h / z[1], next((z for i, z in SIZE.items() if k.startswith(i)), .1) * s
    r = max(r, 14); x = min(max(x, r), w - r); y = min(max(y, r), h - r)
    return im.crop((round(x - r), round(y - r), round(x + r), round(y + r))).resize((px, px), Image.LANCZOS)
