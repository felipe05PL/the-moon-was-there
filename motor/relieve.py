"""The skyline seen from a point: height of the real terrain in every direction, from the open Terrain Tiles (AWS, elevation-tiles-prod, no key).
python -m motor.relieve LAT LON EYE_M AZ0 AZ1 [KM] [out.png]   prints peaks; draws the skyline. EYE_M = metres above the ground (or @2100 = above the sea).
Curvature and refraction included (k = 0.13). Knows nothing about dates."""
import os, sys, io, math, pathlib, numpy as np, requests
from PIL import Image, ImageDraw
D = pathlib.Path(__file__).resolve().parents[1] / "datos/relieve"; S = requests.Session(); S.mount("https://", requests.adapters.HTTPAdapter(max_retries=requests.adapters.Retry(4, backoff_factor=.6, status_forcelist=(500, 502, 503)))); S.headers["User-Agent"] = "paintings-sky-research/0.1 (non-commercial research script)"; T = {}
def tile(z, x, y):
    if (z, x, y) not in T:
        p = D / f"{z}_{x}_{y}.png"
        if not p.exists(): p.parent.mkdir(parents=True, exist_ok=True); r = S.get(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png", timeout=30); r.raise_for_status(); q = p.with_suffix(f".{os.getpid()}"); q.write_bytes(r.content); q.replace(p)
        a = np.asarray(Image.open(p).convert("RGB"), float); T[z, x, y] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return T[z, x, y]
def elev(lat, lon, z):
    lat, lon = np.atleast_1d(lat), np.atleast_1d(lon); n = 2 ** z * 256; X = (lon + 180) / 360 * n - .5; r = np.radians(lat); Y = (1 - np.arcsinh(np.tan(r)) / np.pi) / 2 * n - .5
    x0, y0 = np.floor(X).astype(int), np.floor(Y).astype(int); fx, fy = X - x0, Y - y0; out = np.zeros(X.shape)
    for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
        px, py = x0 + dx, y0 + dy; v = np.zeros(X.shape)
        for tx, ty in {(int(a), int(b)) for a, b in zip((px // 256).ravel(), (py // 256).ravel())}:
            m = (px // 256 == tx) & (py // 256 == ty); v[m] = tile(z, tx, ty)[py[m] % 256, px[m] % 256]
        out += w * v
    return out
def skyline(lat, lon, eye, azs, km=40, near=.15):
    """for each azimuth: (angle of the skyline, distance km, height m)"""
    h0 = float(eye[1:]) if str(eye).startswith("@") else float(elev(lat, lon, 13)[0]) + float(eye); out = []
    A = np.radians(np.asarray(azs, float)); best = np.full(A.shape, -90.); bd = np.zeros(A.shape); bh = np.zeros(A.shape)
    for lo, hi, step, z in ((near, 4, .04, 13), (4, 15, .08, 12), (15, km, .15, 11)):
        d = np.arange(lo, min(hi, km), step)
        if not len(d): continue
        dd, aa = np.meshgrid(d, A); la = lat + dd * np.cos(aa) / 111.195; lo_ = lon + dd * np.sin(aa) / (111.195 * math.cos(math.radians(lat)))
        h = elev(la.ravel(), lo_.ravel(), z).reshape(dd.shape); g = np.degrees(np.arctan2(h - h0 - (dd * 1000) ** 2 * .87 / (2 * 6371000), dd * 1000)); k = g.argmax(1); i = np.arange(len(A)); m = g[i, k] > best
        best[m], bd[m], bh[m] = g[i, k][m], d[k][m], h[i, k][m]
    return best, bd, bh, h0
if __name__ == "__main__":
    a = sys.argv[1:]; lat, lon, a0, a1 = float(a[0]), float(a[1]), float(a[3]), float(a[4]); km = float(a[5]) if len(a) > 5 else 40; az = np.arange(a0, a1, .25); g, d, h, h0 = skyline(lat, lon, a[2], az, km); print("eye at", round(h0), "m")
    for i in range(3, len(az) - 3):
        if g[i] == g[i - 3:i + 4].max() and g[i] > min(g[max(0, i - 12):i + 13]) + .35: print(f"peak az {az[i]%360:6.1f}  alt {g[i]:5.1f}  {d[i]:5.1f} km  {h[i]:.0f} m")
    if len(a) > 6:
        W = 1400; f = W / (a1 - a0); t = max(g.max() + 3, 12); b = min(g.min() - 2, -2); H = int((t - b) * f); im = Image.new("RGB", (W, H), (190, 205, 225)); dr = ImageDraw.Draw(im)
        for x in range(W): i = min(int(x / W * len(az)), len(az) - 1); c = 60 + int(min(d[i], 30) * 4); dr.line([(x, (t - g[i]) * f), (x, H)], fill=(c, c, c + 15))
        for q in range(int(a0), int(a1) + 1, 10): dr.line([((q - a0) * f, H - 14), ((q - a0) * f, H)], fill=(255, 220, 90), width=2); dr.text(((q - a0) * f + 4, H - 14), str(q % 360), fill=(255, 220, 90))
        im.save(a[6]); print(im.size)
