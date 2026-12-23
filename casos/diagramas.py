"""Sun-centred chart of the Great Comet of 1843 as seen from the Cape: real hourly positions (JPL Horizons) against the painted angle."""
import astronomy as A, math, datetime as dt, json, pathlib
def comet_svg():
    o = A.Observer(-33.80, 18.46, 0); r = open("datos/docs/horizons_1843_dia.txt").read(); r = r[r.find("$$SOE") + 6:r.find("$$EOE")]; P = []
    for l in r.strip().splitlines():
        p = [x.strip() for x in l.split(",")]; d = dt.datetime.strptime(p[0], "%Y-%b-%d %H:%M"); t = A.Time.Make(d.year, d.month, d.day, d.hour, d.minute, 0); e = A.Equator(A.Body.Sun, t, o, True, True); q = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal)
        if q.altitude < 3 or d.day != 28: continue
        dx = ((float(p[5]) - q.azimuth + 180) % 360 - 180) * math.cos(math.radians(q.altitude)); P.append((d.hour + 18.46 / 15, dx, float(p[6]) - q.altitude))
    W, H, cx, cy, k = 760, 620, 300, 400, 100; X = lambda x: round(cx + k * x, 1); Y = lambda y: round(cy - k * y, 1); a = math.radians(50.3)
    s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Real positions of the comet around the Sun on 28 February 1843, with the painted direction" style="width:100%;height:auto;display:block;background:#102631;border-radius:2px" font-family="inherit" font-size="19" fill="#eef3f3">']
    s.append(f'<line x1="{cx}" y1="{cy}" x2="{X(3.6*math.cos(a))}" y2="{Y(3.6*math.sin(a))}" stroke="#f3dc9a" stroke-width="2" stroke-dasharray="7 7"/><text x="{X(3.0*math.cos(a))+14}" y="{Y(3.0*math.sin(a))+16}" fill="#f3dc9a">Painted direction</text>')
    s.append(f'<polyline points="{" ".join(f"{X(x)},{Y(y)}" for _, x, y in P)}" fill="none" stroke="#5f8291" stroke-width="2"/><circle cx="{cx}" cy="{cy}" r="{k*.27:.0f}" fill="#ffe7a3"/><text x="{cx-36}" y="{cy+6}" text-anchor="end">Sun</text>')
    for h, x, y in P:
        n = math.hypot(x, y); hit = abs(h - 13.23) < .05; s.append(f'<line x1="{X(x)}" y1="{Y(y)}" x2="{X(x*(1+.28/n))}" y2="{Y(y*(1+.28/n))}" stroke="#fff" stroke-width="{4 if hit else 2}" stroke-linecap="round"/><circle cx="{X(x)}" cy="{Y(y)}" r="{7 if hit else 4}" fill="#fff"/>')
        lab = f"{int(h)}:{round(h % 1 * 60):02d}"; left = y > 2.3
        if round(h) in (6, 11, 12, 13, 15, 17): left = left or hit or h < 7; s.append(f'<text x="{X(x)+(-14 if left else 14)}" y="{Y(y)+(24 if h < 7 or 10 < h < 12.9 else 6)}" text-anchor="{"end" if left else "start"}"{" font-weight=\"600\"" if hit else ""}>{lab}</text>')
    s.append(f'<line x1="{W-150}" y1="{H-30}" x2="{W-50}" y2="{H-30}" stroke="#eef3f3" stroke-width="2"/><text x="{W-100}" y="{H-42}" text-anchor="middle">1 degree</text></svg>'); return "".join(s)
def eclipse_svg():
    """Friedrich's disc beside both eclipses at their maximum from Dresden (motor.eclipse_forma). Width of the rim c, size of the dark disc, direction of the widest rim."""
    from motor.eclipse_forma import shape
    def at(y, m, d):
        o = A.Observer(51.05, 13.74, 100); return shape(51.05, 13.74, A.SearchLocalSolarEclipse(A.Time.Make(y, m, d, 0, 0, 0), o).peak.time)
    D = json.load(open("casos/ajustes/friedrich-riesengebirge-eclipse.json")); m = D["disc_measurement"]; rows = [("Painted disc", dict(crescent=m["max_width_over_diameter"], size=D["our_check"]["dark_to_bright_disc_ratio_measured"], lit=m["rim_thickest_direction_deg"]), "as measured"), ("7 September 1820", at(1820, 9, 6), "ring eclipse"), ("19 November 1816", at(1816, 11, 18), "larger Moon")]
    W, H, r = 760, 330, 92; s = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="The painted disc beside the eclipses of 1820 and 1816 as seen from Dresden" style="width:100%;height:auto;display:block;background:#102631;border-radius:2px" font-family="inherit" font-size="19" fill="#eef3f3" text-anchor="middle">']
    for i, (n, q, t) in enumerate(rows):
        x, y = 130 + i * 250, 130; d = r * (2 * q["crescent"] - 1 + q["size"]); a = math.radians(q["lit"]); s.append(f'<clipPath id="ec{i}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath><circle cx="{x}" cy="{y}" r="{r}" fill="#ffe7a3"/><circle clip-path="url(#ec{i})" cx="{x - d * math.cos(a):.1f}" cy="{y + d * math.sin(a):.1f}" r="{r * q["size"]:.1f}" fill="#2c4552"/><text x="{x}" y="268">{n}</text><text x="{x}" y="296" fill="#a9bec7" font-size="17">{t}</text>')
    return "".join(s) + "</svg>"
def poole_svg():
    """Poole's stars (rings) over the real sky (dots), with the comet's nightly path; the fit uses the eight named stars only (motor.poole)."""
    from motor import poole as m; from motor.cometas import track
    q, _, _ = m.fit(list(m.P)); k = 760 / 500; XY = lambda p: (round(p[0] * k, 1), round(p[1] * k, 1)); X = {"Cor Caroli": (12.9338, 38.318)}; s = [f'<svg viewBox="0 0 760 330" role="img" aria-label="Painted stars and comet compared with the real sky of October 1858" style="width:100%;height:auto;display:block;background:#102631;border-radius:2px" font-family="inherit" font-size="17" fill="#eef3f3">']
    R = {n: XY(m.project(q, m.vec(*v)[None])[0]) for n, v in {**m.S, **X}.items()}; pl = ["Alkaid", "Mizar", "Alioth", "Megrez", "Phecda", "Merak", "Dubhe"]
    s.append('<path d="M' + " L".join(f"{R[n][0]},{R[n][1]}" for n in pl + ["Megrez"]) + '" fill="none" stroke="#5f8291" stroke-width="1.5"/>')
    T = [t for t in track("datos/docs/hz_1858_fino.txt", 53.38, -1.47) if t["ut"].hour == 18 and t["ut"].month == 10 and t["ut"].day < 9]; C = [(t["ut"].day, XY(m.project(q, m.vec(t["ra"], t["dec"])[None])[0])) for t in T]
    s.append('<path d="M' + " L".join(f"{c[0]},{c[1]}" for _, c in C) + '" fill="none" stroke="#f3dc9a" stroke-width="1.5" stroke-dasharray="3 6"/>')
    for d, c in C:
        t, a, dx = {1: ("1 Oct", "start", 0), 8: ("8 Oct", "end", 0)}.get(d, (str(d), "middle", 0)); w = ' font-weight="700"' if d == 4 else ""
        s.append(f'<circle cx="{c[0]}" cy="{c[1]}" r="{6 if d == 4 else 3.5}" fill="#f3dc9a"/><text x="{c[0] + dx}" y="{c[1] - 14}" text-anchor="{a}" fill="#f3dc9a"{w}>{t}</text>')
    for n, c in R.items(): s.append(f'<circle cx="{c[0]}" cy="{c[1]}" r="{4.5 if n == "Arcturus" else 3.5}" fill="#fff"/>')
    for n, c in {**m.P, "Cor Caroli": (252.7, 125.1)}.items(): x, y = XY(c); s.append(f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="#fff" stroke-width="1.6"/>')
    h = XY(m.HEAD); s.append(f'<path d="M{h[0]},{h[1]} q8,-66 46,-112" stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none" opacity=".35"/><circle cx="{h[0]}" cy="{h[1]}" r="10" fill="none" stroke="#f3dc9a" stroke-width="2.4"/>')
    s.append(f'<text x="{R["Merak"][0] + 24}" y="{R["Merak"][1] + 34}">The Plough</text><text x="{R["Cor Caroli"][0] + 14}" y="{R["Cor Caroli"][1] + 24}">Cor Caroli</text><text x="{R["Arcturus"][0] - 16}" y="{R["Arcturus"][1] + 34}" text-anchor="middle">Arcturus</text></svg>'); return "".join(s)
if __name__ == "__main__":
    pathlib.Path("casos/diagramas").mkdir(exist_ok=True); pathlib.Path("casos/diagramas/smyth-comet-daylight-1843.svg").write_text(comet_svg()); pathlib.Path("casos/diagramas/friedrich-eclipse.svg").write_text(eclipse_svg()); pathlib.Path("casos/diagramas/poole-donati-1858.svg").write_text(poole_svg())
