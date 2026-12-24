"""Draws the real ridges (all of them, not only the skyline) over a painting, for a given fit. python helper used by eye only."""
import numpy as np
from PIL import Image, ImageDraw
from .relieve import elev
def ridges(lat, lon, eye, azs, km, near=.2):
    """height angle of the terrain along each azimuth for growing distance: returns the visible crest lines as [(distance, angle)] per azimuth"""
    d = np.concatenate([np.arange(near, 3, .03), np.arange(3, 10, .06), np.arange(10, km, .12)]); a = np.radians(azs)[:, None]; la = lat + d[None] * np.cos(a) / 111.195; lo = lon + d[None] * np.sin(a) / 111.195 / np.cos(np.radians(lat)); z = 12 if km < 30 else 11
    h = elev(la.ravel(), lo.ravel(), z).reshape(la.shape); h0 = float(elev(lat, lon, 13)[0]) + eye; g = np.degrees(np.arctan2(h - h0 - (d * 1000) ** 2 * .87 / 12742000, d * 1000)); m = np.maximum.accumulate(g, 1); out = []
    for i in range(len(azs)):
        vis = g[i] >= m[i] - 1e-9; j = np.where(vis[:-1] & ~vis[1:])[0]; out.append([(float(d[k]), float(g[i, k])) for k in j] + ([(float(d[-1]), float(g[i, -1]))] if vis[-1] else []))
    return out
def draw(path, W, r, x_ref, km, out, near=.2, crop=None):
    im = Image.open(path).convert("RGB"); im = im.resize((W, round(im.height * W / im.width))); dr = ImageDraw.Draw(im); X = np.arange(0, W, 2); az = r["az_mean"] + (X - r["x_mean"]) / r["px_deg"]
    for x, L in zip(X, ridges(r["lat"], r["lon"], r["eye"], az, km, near)):
        for d, g in L: y = r["y_level"] - g * r["px_deg"] * r["stretch"]; c = int(min(1, d / 15) * 255); dr.rectangle([x, y - 1, x + 1, y], fill=(255, c, 0))
    for q in range(int(az[0]) // 5 * 5 + 5, int(az[-1]) + 1, 5): x = r["x_mean"] + (q - r["az_mean"]) * r["px_deg"]; dr.text((x - 8, 4), str(q % 360), fill=(255, 255, 0))
    (im.crop(crop) if crop else im).save(out, quality=90)
