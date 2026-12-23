"""Exam 1: feed published azimuth/altitude of the Sun in Monet's London canvases to the engine and see whether the published date and time come back."""
import json,sys,pathlib,datetime as dt; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from motor.cielo import *
L=[r for r in json.load(open("casos/investigacion/publicados.json")) if "monet" in r["id"] and r.get("altitude_deg") and r["view_azimuth_deg"]]
out=[]; eph=Ephemeris("1900-01-01","1901-04-30",("sun",))
for r in L:
    s=r["site"] or {}; lat=s.get("latitude") or s.get("lat") or 51.5; lon=s.get("longitude") or s.get("lon") or -0.12; az,al=r["view_azimuth_deg"],r["altitude_deg"]; y=r["result"]["date"][:4]
    w=("1900-02-09","1900-04-05") if y=="1900" else ("1901-01-24","1901-04-01")
    N=search(Constraint(lat,lon,*w,body="sun",az=az,az_tol=.8,alt=(al-.8,al+.8),sun_alt=(-2,60),step_min=1),eph); b=min(N,key=lambda n:n.fit) if N else None; ds=sorted({n.date for n in N})
    def mins(t): return int(t[:2])*60+int(t[3:])
    ok=r["result"]["date"] in ds; dd=(dt.date.fromisoformat(b.date)-dt.date.fromisoformat(r["result"]["date"])).days if b else None
    out.append(dict(id=r["id"],published=r["result"]["date"]+" "+r["result"]["time"],engine_best=b and f"{b.date} {b.ut_mid[11:16]} UT",days_off=dd,minutes_off=b and mins(b.ut_mid[11:16])-mins(r["result"]["time"]),published_date_in_list=ok,all_dates=ds,lat=lat,lon=lon)); print(out[-1]["id"],out[-1]["published"],"->",out[-1]["engine_best"],dd,"d",out[-1]["minutes_off"],"min",ok,len(ds))
json.dump(out,open("examen/monet_londres.json","w"),indent=1); print(sum(o["published_date_in_list"] for o in out),"/",len(out))
