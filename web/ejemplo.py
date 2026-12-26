"""Numbers for the worked example on the front page (Church at Belalp, 1868) -> web/ejemplo.json. Usage: .venv/bin/python web/ejemplo.py"""
import sys, json, pathlib, datetime as dt, dataclasses
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
from motor import fechar; from motor.cielo import search; import astronomy as A
c = json.load(open(R / "casos/fichas/church-belalp-moonrise-1868.json")); k = fechar.constraint(c); k = k[0] if isinstance(k, tuple) else k
day = lambda n: getattr(n, "date", None) or n["date"]
exact = {str(day(n)) for n in search(k)}; anyaz = {str(day(n)) for n in search(dataclasses.replace(k, az_tol=180))}
keep = {x["date"] for x in json.load(open(R / f"casos/resultados/{c['id']}.json"))["candidates"] if "1868-08-28" <= x["date"] <= "1868-09-03"}
a, b = dt.date(1868, 6, 1), dt.date(1868, 9, 30); N = []
while a <= b: s = str(a); N.append([s, round(A.MoonPhase(A.Time.Make(a.year, a.month, a.day, 18, 0, 0))), 3 if s in keep else 2 if s in exact else 1 if s in anyaz else 0]); a += dt.timedelta(1)
json.dump(N, open(R / "web/ejemplo.json", "w")); print(len(N), sum(x[2] >= 1 for x in N), sum(x[2] >= 2 for x in N), sum(x[2] >= 3 for x in N), [x for x in N if x[2] >= 2])
