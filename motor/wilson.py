"""Edward Wilson's moonlit watercolours, Cape Evans, Antarctica, 1911. The 22-degree ring is the ruler. Observations written first: casos/investigacion/wilson_observado.json."""
import sys, pathlib, astronomy as A
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
O = A.Observer(-77.636, 166.40, 10)
def sky(y, m, d, h, zone=12):
    t = A.Time.Make(y, m, d, 0, 0, 0).AddDays((h - zone) / 24); P = []
    for b in (A.Body.Moon, A.Body.Sun): e = A.Equator(b, t, O, True, True); q = A.Horizon(t, O, e.ra, e.dec, A.Refraction.Normal); P.append((q.azimuth, q.altitude))
    return P[0], P[1], A.Illumination(A.Body.Moon, t).phase_fraction
def line(y, m, d, h): s = sky(y, m, d, h); return f"{d}/{m}/{y} {int(h):02d}:{round(h % 1 * 60):02d}  Moon az {s[0][0]:.0f} alt {s[0][1]:.1f}  Sun az {s[1][0]:.0f} alt {s[1][1]:.1f}  lit {s[2]:.2f}"
def day(y, m, d): S = [sky(y, m, d, k / 6) for k in range(144)]; return f"{d}/{m}/{y} Moon from {min(s[0][1] for s in S):.1f} to {max(s[0][1] for s in S):.1f}, lit {S[72][2]:.2f}"
if __name__ == "__main__":
    print("A", line(1911, 6, 15, 21.33)); print("A", line(1911, 6, 15, 21.5)); print("B", line(1911, 6, 20, 10.5)); print("B if 10 June", line(1911, 6, 10, 10.5)); print("D", *[line(1911, 6, 6, h) for h in (8, 12, 20, 22)], sep="\n  ")
    print("13 May", *[line(1911, 5, 13, h) for h in (8, 10, 12)], sep="\n  ")
    for d in range(4, 24): print(day(1911, 6, d))
    print("C: Moon in the west (240 to 300) and 2 to 18 degrees up, August 1911")
    for d in range(1, 32):
        S = [(k / 6, sky(1911, 8, d, k / 6)) for k in range(144)]; g = [s for s in S if 240 <= s[1][0][0] <= 300 and 2 <= s[1][0][1] <= 18]
        print(d, day(1911, 8, d), "|", f"{g[0][0]:.1f}h-{g[-1][0]:.1f}h alt {g[0][1][0][1]:.0f} to {g[-1][1][0][1]:.0f}, Sun {g[0][1][1][1]:.0f} to {g[-1][1][1][1]:.0f}" if g else "-")
