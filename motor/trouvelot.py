"""E. L. Trouvelot's dated plates (observed 1874-1881, printed 1881-82) against the computed sky.
Seen on the plates before computing: Jupiter (1 Nov 1880, 9:30 pm): two pale discs near the left limb, two black round shadows, one on the red spot and one left of it, below;
Moon (24 Oct 1874): shadow over the lower left, bright part at the upper right, about a quarter of the disc;
Comet (25-26 June 1881, 1:30 am): head low over the trees, tail up and slightly to the left."""
import astronomy as A, math
CAM = A.Observer(42.38, -71.13, 10)          # Cambridge, Massachusetts (where he worked until 1882)
def T(y, mo, d, h, mi, lon=-71.13): return A.Time.Make(y, mo, d, h, mi, 0).AddDays(-lon / 360)   # local mean time -> UT
def moons(t):
    """Offsets of the four big moons and of their shadows from Jupiter's centre, in Jupiter radii: x along the equator, west positive; y north."""
    R = 71492 / 149597870.7; e = A.GeoVector(A.Body.Jupiter, t, True); d = e.Length(); lt = t.AddDays(-d / 173.1446)
    J = A.JupiterMoons(lt); ax = A.RotationAxis(A.Body.Jupiter, t).north; h = A.HelioVector(A.Body.Jupiter, lt); out = {}
    def proj(v, los, n):
        L = math.sqrt(sum(c * c for c in los)); u = [c / L for c in los]; k = sum(a * b for a, b in zip(n, u)); N = [a - k * b for a, b in zip(n, u)]; q = math.sqrt(sum(c * c for c in N)); N = [c / q for c in N]
        W = [u[1] * N[2] - u[2] * N[1], u[2] * N[0] - u[0] * N[2], u[0] * N[1] - u[1] * N[0]]   # to the right of north on the sky = west
        return sum(a * b for a, b in zip(v, W)) / R, sum(a * b for a, b in zip(v, N)) / R, sum(a * b for a, b in zip(v, u)) / R
    n = (ax.x, ax.y, ax.z); le = (e.x, e.y, e.z); ls = (h.x, h.y, h.z); Ls = math.sqrt(sum(c * c for c in ls)); us = [c / Ls for c in ls]
    for name in ("io", "europa", "ganymede", "callisto"):
        m = getattr(J, name); v = (m.x, m.y, m.z); x, y, z = proj(v, le, n)
        a = sum(p * q for p, q in zip(v, us)); b = sum(p * p for p in v) - R * R; D = a * a - b; sh = None     # shadow: from the moon along the sunlight to the sphere
        if D > 0 and -a - math.sqrt(D) > 0: k = -a - math.sqrt(D); sh = proj([p + k * q for p, q in zip(v, us)], le, n)
        out[name] = ((x, y, z), sh)
    return out
if __name__ == "__main__":
    for hh, mm in ((20, 30), (21, 0), (21, 30), (22, 0), (22, 30)):
        r = moons(T(1880, 11, 1, hh, mm)); print(f"1 Nov 1880 {hh}:{mm:02d}", {k: ((round(v[0][0], 2), round(v[0][1], 2), "delante" if v[0][2] < 0 else "detras"), v[1] and (round(v[1][0], 2), round(v[1][1], 2))) for k, v in r.items() if abs(v[0][0]) < 1.6 or v[1]})
    j = A.Horizon(T(1880, 11, 1, 21, 30), CAM, *[(lambda e: (e.ra, e.dec))(A.Equator(A.Body.Jupiter, T(1880, 11, 1, 21, 30), CAM, True, True))][0], A.Refraction.Normal); print("Júpiter", round(j.azimuth), round(j.altitude))
    e = A.SearchLunarEclipse(A.Time.Make(1874, 10, 20, 0, 0, 0)); print(e.kind, e.peak, round(e.obscuration, 2), e.sd_partial, e.sd_total)
    g = A.SearchLocalSolarEclipse(A.Time.Make(1878, 7, 20, 0, 0, 0), A.Observer(41.68, -107.7, 2000)); print(g.kind, g.peak.time, round(g.peak.altitude), round(g.obscuration, 2), g.total_begin and g.total_begin.time, g.total_end and g.total_end.time)
