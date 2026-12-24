"""Aert Schouman, the comet of 1769 from the Amstel locks: the Pleiades are drawn above the comet's head. Margins: see motor/cometa_campo.py (fixed before computing)."""
import numpy as np, json, pathlib, astronomy as A
from .cometas import track, star
LAT, LON = 52.3625, 4.9020; H, C, Y = (384, 340), (390, 150), 515   # comet head, cluster, horizon in a 1500-px crop of the sky; tail leaves through (740, 10)
DIR, RATIO, TAIL = np.degrees(np.arctan2(C[0] - H[0], H[1] - C[1])), (Y - C[1]) / (Y - H[1]), np.degrees(np.arctan2(740 - H[0], H[1] - 10))
def nights():
    o = A.Observer(LAT, LON, 0); out = []
    for x in track("datos/docs/hz_1769_amsterdam.txt", LAT, LON):
        if x["alt"] < 3 or x["sun"][1] > -10: continue
        u = x["ut"]; t = A.Time.Make(u.year, u.month, u.day, u.hour, u.minute, 0); a, h = star(3.7911, 24.105, t, o); d = np.degrees(np.arctan2(((a - x["az"] + 180) % 360 - 180) * np.cos(np.radians((h + x["alt"]) / 2)), h - x["alt"])); q = h / x["alt"]
        out.append(dict(ut=u, lmt=x["lmt"], az=x["az"], alt=x["alt"], lean=x["lean"], paz=a, palt=h, dir=d, ratio=q, ok=abs(d - DIR) < 20 and abs(q / RATIO - 1) < .35 and abs(x["lean"] - TAIL) < 20, miss=((d - DIR) / 20) ** 2 + ((q / RATIO - 1) / .35) ** 2 + ((x["lean"] - TAIL) / 20) ** 2))
    return out
def diagram(N, out):
    k = 6.0; X = lambda a, h: 70 + (a - 78) * k * np.cos(np.radians(h)) * 1.25; Yy = lambda h: 300 - h * k * .98; s = []
    P = [x for x in N if x["ut"].hour == 1 and x["ut"].minute == 30 and ((x["ut"].month == 8 and x["ut"].day >= 25) or (x["ut"].month == 9 and x["ut"].day <= 7))]; e = lambda v: f"{v:.1f}"
    s.append(f'<path d="M0,300 H760" stroke="#5f8291" stroke-width="1.5"/>'); pts = [(X(x["az"], x["alt"]), Yy(x["alt"])) for x in P]; s.append('<path d="M' + " L".join(f"{e(a)},{e(b)}" for a, b in pts) + '" fill="none" stroke="#f3dc9a" stroke-width="1.5" stroke-dasharray="3 6"/>')
    m = next(x for x in P if x["ut"].month == 9 and x["ut"].day == 1)
    for x, (a, b) in zip(P, pts):
        if x is m: r = np.radians(x["lean"]); s.append(f'<path d="M{e(a)},{e(b)} l{e(230 * np.sin(r))},{e(-230 * np.cos(r))}" stroke="#f3dc9a" stroke-width="7" stroke-linecap="round" opacity=".35"/>')
        s.append(f'<circle cx="{e(a)}" cy="{e(b)}" r="{6 if x["ok"] else 3}" fill="{"#f3dc9a" if x["ok"] else "#8fa9b3"}"/>'); n = x["ut"].day; L = {(8, 25): "25 Aug", (8, 29): "29", (9, 1): "1 Sept", (9, 5): "5", (9, 7): "7 Sept"}.get((x["ut"].month, n))
        if L: s.append(f'<text x="{e(a - 14)}" y="{e(b + 6)}" text-anchor="end" fill="{"#f3dc9a" if x["ok"] else "#a9bfc7"}"{' font-weight="700"' if x is m else ""}>{L}</text>')
    for x in (P[0], m, P[-1]):
        a, b = X(x["paz"], x["palt"]), Yy(x["palt"])
        for i, j in ((0, 0), (7, -4), (13, 1), (5, 6), (-6, 4), (10, 8)): s.append(f'<circle cx="{e(a + i)}" cy="{e(b + j)}" r="1.9" fill="#fff" opacity="{1 if x is m else .45}"/>')
        if x is m: s.append(f'<text x="{e(a + 26)}" y="{e(b + 6)}">The Pleiades</text>')
    s += ['<text x="70" y="322" fill="#a9bfc7">East</text>', f'<text x="{e(X(135, 0))}" y="322" fill="#a9bfc7" text-anchor="middle">South-east</text>']; X0 = X(90, 0); s[-2] = f'<text x="{e(X0)}" y="322" fill="#a9bfc7" text-anchor="middle">East</text>'
    pathlib.Path(out).write_text('<svg viewBox="0 0 760 335" role="img" aria-label="The comet of 1769 and the Pleiades above Amsterdam, night by night" style="width:100%;height:auto;display:block;background:#102631;border-radius:2px" font-family="inherit" font-size="17" fill="#eef3f3">' + "".join(s) + "</svg>")
if __name__ == "__main__":
    N = nights(); D = {}
    for x in N:
        if x["ok"]: D.setdefault(f"{x['ut']:%m-%d}" if x["lmt"] < 12 else f"{x['ut']:%m-%d} before midnight", []).append(x)
    print("drawn", round(DIR, 1), round(RATIO, 2), round(TAIL, 1))
    for k, v in D.items(): b = min(v, key=lambda x: x["miss"]); print(k, f"{v[0]['lmt']:.1f}-{v[-1]['lmt']:.1f} h", "best miss", round(b["miss"], 2), "at", round(b["lmt"], 1), "comet az", round(b["az"]), "alt", round(b["alt"]), "Pleiades alt", round(b["palt"]), "tail", round(b["lean"]))
    diagram(N, "casos/diagramas/schouman-comet-1769.svg")
