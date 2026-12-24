"""Karl Wiener (Wien Museum): drawings on which the artist wrote the day, and often the hour, of the sky he saw.
What is seen was written down here (SEEN) BEFORE computing anything. Angles: 0 = towards the zenith, positive clockwise as seen (to the right).
Clock: Austria kept Central European SUMMER time without a break from 1 April 1940 to 2 November 1942, and again from 29 March to 4 October 1943."""
import math,astronomy as A
SEEN={
 "42637":"Graz, 26.9.1931, 'totale Mondesfinsternis': red Moon, a brighter rim at the lower right",
 "42636":"eve of that eclipse: full-looking disc inside a corona (yellow-green, then green, yellow, red)",
 "28979":"Vienna-Graz, 9-10.9.1940: Jupiter (bigger) upper left, Saturn lower right; direction Jupiter->Saturn 115 deg, 85 px apart",
 "42129":"20.9.1940, 1:15 a.m.: Jupiter left, Saturn right and a little lower, the Moon under them, between the two",
 "44466":"21.12.1941, 6 p.m.: crescent lit at the lower right (towards 135), Venus below and to the left of it (towards 218)",
 "43483":"4.9.1942, 5 a.m.: crescent lit on the left (towards 250), a bright point lower left (towards 245) labelled 'Venus or Jupiter?', Orion to the right",
 "42571":"15.8.1943, 9:30 p.m., by the Danube: Moon in eclipse, lit sliver at the bottom, a little to the right (towards 165), about 15-20 % of the diameter",
 "42570":"same night: lit sliver at the bottom, a little to the right (towards 165), about 25 % of the diameter",
 "43944":"19.8.1943, moonrise from the Waldegger Huette, Hohe Wand: a complete disc, thicker outline on the upper right",
 "43670":"9.7.1945, Vienna, solar eclipse 'from 14:14 to 16:36': the bite is at the upper right, Sun left as a thick crescent open to the upper right"}
VIE=(48.209,16.373,190); GRZ=(47.071,15.438,360); WAL=(47.82,16.03,1000)
B={"Sun":A.Body.Sun,"Moon":A.Body.Moon,"Venus":A.Body.Venus,"Jupiter":A.Body.Jupiter,"Saturn":A.Body.Saturn,"Mars":A.Body.Mars,"Mercury":A.Body.Mercury}
def T(s): return A.Time.Parse(s)
def pos(b,t,P):
    o=A.Observer(*P); e=A.Equator(b,t,o,True,True); h=A.Horizon(t,o,e.ra,e.dec,A.Refraction.Normal); return h.azimuth,h.altitude,e.ra,e.dec
def ang(p,q):
    """direction from p to q as seen by the observer: 0 = up, clockwise to the right; and the separation"""
    a1,h1,a2,h2=map(math.radians,(p[0],p[1],q[0],q[1])); d=a2-a1
    x=math.cos(h2)*math.sin(d); y=math.sin(h2)*math.cos(h1)-math.cos(h2)*math.sin(h1)*math.cos(d); z=math.sin(h1)*math.sin(h2)+math.cos(h1)*math.cos(h2)*math.cos(d)
    return round(math.degrees(math.atan2(x,y))%360),round(math.degrees(math.acos(max(-1,min(1,z)))),1)
def sky(t,P,names=("Moon","Venus","Jupiter","Saturn")):
    q={n:pos(B[n],t,P) for n in ("Sun",)+tuple(names)}; ill=A.Illumination(A.Body.Moon,t).phase_fraction
    print("  ",t," Moon lit",round(100*ill),"%, lit side towards",ang(q["Moon"],q["Sun"])[0]); 
    for n,v in q.items(): print("     ",n,"az",round(v[0],1),"alt",round(v[1],1),"| from the Moon:",ang(q["Moon"],v) if n!="Moon" else "-")
    return q
if __name__=="__main__":
    print("1931 eclipse"); e=A.SearchLunarEclipse(T("1931-09-20T00:00:00Z")); print(e.kind,e.peak,"semi",round(e.sd_partial),round(e.sd_total)); sky(e.peak,GRZ)
    print("9 Sept 1940"); 
    for s in ("1940-09-09T21:00:00Z","1940-09-10T01:00:00Z"): q=sky(T(s),VIE); print("      Jupiter->Saturn",ang(q["Jupiter"],q["Saturn"]))
    print("20 Sept 1940 1:15 CEST"); q=sky(T("1940-09-19T23:15:00Z"),VIE); print("      Jupiter->Saturn",ang(q["Jupiter"],q["Saturn"]))
    print("21 Dec 1941 18h CEST / CET"); sky(T("1941-12-21T16:00:00Z"),VIE); sky(T("1941-12-21T17:00:00Z"),VIE)
    print("4 Sept 1942 5h CEST / CET"); sky(T("1942-09-04T03:00:00Z"),VIE,("Moon","Venus","Jupiter","Saturn","Mars")); 
    o=A.Observer(*VIE)
    for n,ra,de in (("Betelgeuse",5.919,7.407),("Rigel",5.242,-8.2)):
        h=A.Horizon(T("1942-09-04T03:00:00Z"),o,ra,de,A.Refraction.Normal); print("     ",n,round(h.azimuth),round(h.altitude))
    print("15 Aug 1943"); e=A.SearchLunarEclipse(T("1943-08-10T00:00:00Z")); print(e.kind,e.peak,"semi",round(e.sd_partial),"obsc",round(e.obscuration,3)); 
    for s in ("1943-08-15T19:00:00Z","1943-08-15T19:30:00Z","1943-08-15T20:00:00Z"):
        t=T(s); sky(t,VIE,("Moon",)); m=A.GeoVector(A.Body.Moon,t,True); u=A.GeoVector(A.Body.Sun,t,True); eq=A.EquatorFromVector(A.Vector(-u.x,-u.y,-u.z,t)); 
        o=A.Observer(*VIE); rm=A.EquatorFromVector(m); hm=A.Horizon(t,o,rm.ra,rm.dec,A.Refraction.Airless); hs=A.Horizon(t,o,eq.ra,eq.dec,A.Refraction.Airless); d,sep=ang((hm.azimuth,hm.altitude),(hs.azimuth,hs.altitude))
        par=math.degrees(math.asin(6378.14/(m.Length()*A.KM_PER_AU))); mr=math.degrees(math.asin(1737.4/(m.Length()*A.KM_PER_AU))); ur=1.02*(par+.0024-.2633); print("      shadow centre towards",d,"sep",sep,"-> lit side",(d+180)%360,"fraction of the diameter in shadow",round((ur+mr-sep)/(2*mr),2))
    print("19 Aug 1943 moonrise"); r=A.SearchRiseSet(A.Body.Moon,A.Observer(*WAL),A.Direction.Rise,T("1943-08-19T16:00:00Z"),1); print(r); sky(r.AddDays(1/24),WAL,("Moon",))
    print("9 July 1945"); s=A.SearchLocalSolarEclipse(T("1945-07-05T00:00:00Z"),A.Observer(*VIE)); print(s.kind,"obsc",round(s.obscuration,3)); print("  begin",s.partial_begin.time,round(s.partial_begin.altitude),"peak",s.peak.time,round(s.peak.altitude),"end",s.partial_end.time)
    for k in (-60,-30,0,30,60):
        t=s.peak.time.AddDays(k/1440); a=pos(B["Sun"],t,VIE); b=pos(B["Moon"],t,VIE); print("   ",t,"Moon centre from Sun centre",ang(a,b)[0],round(math.degrees(math.acos(min(1,math.sin(math.radians(a[1]))*math.sin(math.radians(b[1]))+math.cos(math.radians(a[1]))*math.cos(math.radians(b[1]))*math.cos(math.radians(a[0]-b[0]))))),3),"Sun az",round(a[0]),"alt",round(a[1]))
