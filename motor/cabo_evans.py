"""Skyline of the Western Mountains from Cape Evans, Antarctica (77.636 S, 166.40 E), from the open Terrain Tiles. At this latitude zoom 9 is already about 65 m per pixel."""
import sys, math, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from motor.relieve import elev
def sky(az, h0=8., lat=-77.636, lon=166.40):
    A = np.radians(np.asarray(az, float)); d = np.arange(12, 170, .15); dd, aa = np.meshgrid(d, A); s1 = math.radians(lat); r = dd / 6371.0
    la = np.arcsin(np.sin(s1) * np.cos(r) + np.cos(s1) * np.sin(r) * np.cos(aa)); lo = math.radians(lon) + np.arctan2(np.sin(aa) * np.sin(r) * math.cos(s1), np.cos(r) - math.sin(s1) * np.sin(la)); lo = (np.degrees(lo) + 180) % 360 - 180
    h = elev(np.degrees(la).ravel(), lo.ravel(), 9).reshape(dd.shape); g = np.degrees(np.arctan2(h - h0 - (dd * 1000) ** 2 * .87 / (2 * 6371000), dd * 1000)); k = g.argmax(1); i = np.arange(len(A)); return g[i, k], d[k], h[i, k]
if __name__ == "__main__":
    az = np.arange(205, 325, .25); g, d, h = sky(az)
    for i in range(4, len(az) - 4):
        if g[i] == g[i - 4:i + 5].max() and g[i] > min(g[max(0, i - 10):i + 11]) + .12: print(f"peak az {az[i]:6.1f} alt {g[i]:.2f} {d[i]:.0f} km {h[i]:.0f} m")
    from PIL import Image, ImageDraw
    W, S, V = 1700, 1700 / 120, 60; im = Image.new("RGB", (W, 260), (200, 210, 230)); dr = ImageDraw.Draw(im)
    for x in range(W): i = min(int(x / S * 4), len(az) - 1); dr.line([(x, 220 - g[i] * V), (x, 220)], fill=(90, 90, 120))
    for q in range(210, 325, 10): dr.text(((q - 205) * S, 225), str(q), fill="black"); dr.line([((q - 205) * S, 220), ((q - 205) * S, 226)], fill="red")
    im.save(sys.argv[1])
