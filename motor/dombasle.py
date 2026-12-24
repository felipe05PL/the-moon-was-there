"""Adele de Dombasle (1819-1901), Tahuata and Fatu Hiva from the sea, August 1848 (Musee des explorations du monde, Cannes).
SEEN BEFORE COMPUTING (24 Dec 2026): thin crescent, horns at the lower left and the top right, bright side towards 150 degrees (0 = up, clockwise); a star left of the Moon and a little lower,
 towards 252 degrees, about 2.5 to 3 Moon widths away as drawn; both over the right end of the island; Moon about 1.35 times as high above the sea as the highest peak.
RULE: a night is accepted if at 3 a.m. (2 to 4) the Moon is up, waning, less than 25 % lit, and its bright side is within 20 degrees of the drawn one."""
import astronomy as A, math
from .wiener import pos, ang, B
P = (-9.95, -139.08)
def T(d, h, m=0): return A.Time.Make(1848, 8, d, h, m, 0).AddDays(-P[1] / 360)
if __name__ == "__main__":
    for d in range(24, 30):
        for h in (2, 3, 4, 5):
            t = T(d, h); m = pos(B["Moon"], t, P); s = pos(B["Sun"], t, P); lit = A.Illumination(A.Body.Moon, t).phase_fraction; k = [(n, tuple(round(x) for x in pos(B[n], t, P)[:2]), tuple(round(x, 1) for x in ang(m, pos(B[n], t, P)))) for n in ("Venus", "Mars", "Jupiter", "Saturn", "Mercury")]
            if m[1] > -3: print(f"{d} Aug {h}h  Moon az {m[0]:.0f} alt {m[1]:.0f} lit {lit:.2f} bright side {ang(m, s)[0]:.0f} | Sun alt {s[1]:.0f} |", [(n, a, b) for n, a, b in k if a[1] > 0])
    print("nueva", A.SearchMoonPhase(0, T(20, 0), 40))
    for h in (20, 21, 22): t = T(25, h); print("25 Aug", h, "Moon alt", round(pos(B["Moon"], t, P)[1]), [(n, tuple(round(x) for x in pos(B[n], t, P)[:2])) for n in ("Venus", "Mars", "Jupiter", "Saturn")])
