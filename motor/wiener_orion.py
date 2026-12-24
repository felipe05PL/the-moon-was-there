"""Karl Wiener, 'Konstellation 4.9.1942 um 5 Uhr frueh' (Wien Museum 43483): Orion as a clock.
Seven pencil dots measured on the 3500 px scan. The tilt of the figure gives the hour; the rooflines on the sheet give the level (0.5 deg).
Then the scale found with Orion says where the Moon and the bright 'Venus or Jupiter?' should be."""
import numpy as np, math, astronomy as A
from .wiener import VIE, B, T, pos
DOTS={"Betelgeuse":(1805,1467),"Bellatrix":(2281,1204),"Mintaka":(2379,1607),"Alnilam":(2322,1722),"Alnitak":(2266,1848),"Rigel":(2844,2000),"Saiph":(2443,2391)}
STAR={"Betelgeuse":(5.919,7.407),"Bellatrix":(5.418,6.35),"Mintaka":(5.533,-.3),"Alnilam":(5.604,-1.2),"Alnitak":(5.679,-1.94),"Rigel":(5.242,-8.2),"Saiph":(5.796,-9.67)}
MOON=(1606,982); PLANET=(638,1347); ROLL=0.5
def altaz(n,t):
    # J2000 -> of date
    v=A.VectorFromSphere(A.Spherical(STAR[n][1],STAR[n][0]*15,1),t); e=A.EquatorFromVector(A.RotateVector(A.Rotation_EQJ_EQD(t),v)); h=A.Horizon(t,A.Observer(*VIE),e.ra,e.dec,A.Refraction.Normal); return h.azimuth,h.altitude
def plane(p,c):
    a,h=map(math.radians,p); a0,h0=map(math.radians,c); d=a-a0; k=math.sin(h0)*math.sin(h)+math.cos(h0)*math.cos(h)*math.cos(d)
    return math.degrees(math.cos(h)*math.sin(d)/k),-math.degrees((math.cos(h0)*math.sin(h)-math.sin(h0)*math.cos(h)*math.cos(d))/k)
def fit(t):
    c=altaz("Alnilam",t); P=np.array([complex(*DOTS[n]) for n in DOTS]); Q=np.array([complex(*plane(altaz(n,t),c)) for n in DOTS])
    q=Q-Q.mean(); p=P-P.mean(); s=(np.conj(q)*p).sum()/(abs(q)**2).sum(); r=p-s*q; return abs(s),math.degrees(np.angle(s)),np.sqrt((abs(r)**2).mean())/abs(s),s,Q.mean(),P.mean(),c
if __name__=="__main__":
    m=np.array([complex(-v.real,v.imag) for v in [complex(*DOTS[n]) for n in DOTS]])
    for h in range(0,5):
        for mi in (0,20,40):
            t=T(f"1942-09-04T{h:02d}:{mi:02d}:00Z"); a=altaz("Rigel",t)
            if a[1]<0: continue
            k=fit(t); print(f"{h+2}:{mi:02d} summer time  px/deg {k[0]:.1f}  tilt of the drawing {k[1]:+.1f} deg  rms {k[2]:.1f} deg")
    t=T("1942-09-04T03:00:00Z"); k=fit(t)
    for n,b,xy in (("Moon","Moon",MOON),("Jupiter","Jupiter",PLANET),("Venus","Venus",PLANET)):
        w=complex(*plane(pos(B[b],t,VIE)[:2],k[6])); z=k[5]+k[3]*(w-k[4]); print(n,"should be at",(round(z.real),round(z.imag)),"| drawn at",xy,"| off by",round(abs(z-complex(*xy))/k[0],1),"deg")
