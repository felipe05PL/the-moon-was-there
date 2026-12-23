"""Small sky charts for the page on eclipses and comets. All positions come from motor/ (astronomy-engine, JPL Horizons tables)."""
import math, pathlib
O = pathlib.Path("casos/diagramas"); G, W, L = "#f3dc9a", "#ffffff", "#5f8291"
def svg(w, h, label, body): return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" style="width:100%;height:auto;display:block;background:#102631;border-radius:2px" font-family="inherit" font-size="21" fill="#eef3f3">{body}</svg>'
def T(x, y, t, a="middle", c="#eef3f3", b=False): return f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{a}" style="fill:{c}"{" font-weight=\"700\"" if b else ""}>{t}</text>'
def tail(x, y, lean, n, c, w=3, o=.8): a = math.radians(lean); return f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x + n * math.sin(a):.1f}" y2="{y - n * math.cos(a):.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{o}"/>'
def dot(x, y, r, c): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"/>'
def ring(x, y, r=11, c=W): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{c}" stroke-width="2.2"/>'
def sun(x, y, r=11): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 2.1:.1f}" fill="#dfe9ea" opacity=".22"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.35:.1f}" fill="#eef3f3" opacity=".75"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#071218"/>'
def ground(w, h, y, t=""): return f'<rect x="0" y="{y}" width="{w}" height="{h - y}" fill="#0b1a22"/><line x1="0" x2="{w}" y1="{y}" y2="{y}" stroke="{L}" stroke-width="1.5"/>' + (T(16, y + 28, t, "start", "#8da5ae") if t else "")
def butler():
    r = 58; cx, cy = 380, 372; V = (cx - .19 / .2763 * r, cy - 1.41 / .2763 * r); P = (cx + 39 / 166 * r, cy - 881 / 166 * r)
    return svg(760, 460, "Venus above the eclipsed Sun, real and painted", sun(cx, cy, r) + f'<line x1="{cx}" y1="{cy - r}" x2="{cx}" y2="40" stroke="{L}" stroke-dasharray="3 7"/>' + dot(*V, 6, G) + ring(*P) + T(V[0] - 18, V[1] + 6, "Venus, computed", "end", G) + T(P[0] + 22, P[1] + 6, "Butler's bright point", "start") + T(cx + r * 1.7, cy + 6, "Eclipsed Sun", "start", "#b4c6cc"))
def aivaz():
    k, y = 15.2, 330; s = lambda a: y - a * k; return svg(760, 400, "Height of the Sun in the two total eclipses at Feodosia", ground(760, 400, y, "Horizon") + sun(230, s(14.8)) + sun(560, s(4.9)) + ring(230, s(15), 30, G) + T(275, s(14.8) + 6, "28 July 1851, 15° high", "start") + T(560, s(4.9) - 34, "22 December 1870, 5° high") + T(275, s(14.8) + 32, "Ring: the painted height", "start", G))
def verschuier():
    """Head and tail each evening with the Sun 10 degrees below the horizon at Rotterdam (JPL Horizons elements)."""
    D = [(23, 1.0, 9), (24, 2.8, 7), (25, 4.9, 5), (26, 7.1, 4), (27, 9.5, 2), (28, 12.1, 1), (29, 14.8, 0), (30, 17.9, -2), (31, 21.0, -3)]; k, y = 11, 350; b = ground(760, 400, y, "Horizon, south-west")
    for i, (d, a, l) in enumerate(D): x = 60 + i * 66; b += tail(x, y - a * k, l, 62, G, 3, .55) + dot(x, y - a * k, 4, G) + (T(x, y - a * k + 22, str(d), "middle", G) if a > 3 else T(x + 14, y - a * k + 2, str(d), "start", G))
    b += tail(690, y - 60, 20, 90, W, 4, .9) + ring(690, y - 60, 7) + T(706, y - 26, "Painted", "middle"); return svg(760, 400, "The comet of 1680 over Rotterdam, evening by evening", b)
def dyce():
    k, y = 9, 330; x = lambda az: 380 + (az - 266) * k; X = 250 / 1600; b = ground(760, 390, y, "Horizon, west") + dot(x(266), y + 24, 10, "#e2a65a") + T(x(266) + 20, y + 30, "Sun, just set", "start", "#e2a65a") + tail(x(266), y - 28.7 * k, 0, 48, G, 4) + dot(x(266), y - 28.7 * k, 5, G) + T(x(266) - 16, y - 28.7 * k + 6, "Comet at 5.45 pm", "end", G) + ring(x(294), y - 24 * k, 9) + tail(x(294), y - 24 * k, 12, 34, W, 3, .8) + T(x(294) + 18, y - 24 * k + 36, "Where Dyce put it", "middle")
    return svg(760, 390, "The comet above the sunset on 5 October 1858", b)
def velasco():
    D = [("26 Sep", 3.9, 29), ("30 Sep", 8.9, 28), ("4 Oct", 13.5, 28), ("8 Oct", 17.7, 28), ("12 Oct", 21.7, 29), ("16 Oct", 25.5, 30), ("20 Oct", 29, 32), ("28 Oct", 35.3, 37), ("5 Nov", 40.3, 44)]; k, y = 6.6, 350; b = ground(760, 400, y, "Horizon, east")
    for i, (d, a, l) in enumerate(D): x = 60 + i * 66; b += tail(x, y - a * k, l, 60, G, 3, .6) + dot(x, y - a * k, 4, G) + T(x, y - a * k + 23, d, "middle", G)
    b += tail(690, y - 62, 21, 100, W, 4, .9) + ring(690, y - 62, 7) + T(690, y - 26, "Painted"); return svg(760, 400, "The comet of 1882 before dawn over Mexico", b)
if __name__ == "__main__":
    for n, f in dict(butler=butler, aivazovsky=aivaz, verschuier=verschuier, dyce=dyce, velasco=velasco).items(): (O / f"ef-{n}.svg").write_text(f())
