"""Gérôme, Le Forum, la nuit: do the painted stars match the real sky? Controls: mirrored sky and random dots. Result (24 Dec 2026): real 19.7, mirror 18.9, random up to 18.0. No."""
import time,json,pathlib
import numpy as np
from .estrellas import catalogue
from multiprocessing import Pool
c=catalogue(); sph,V,names=c
V=np.asarray(V,float); sph=np.asarray(sph,float); k=V<4.3; sph=sph[k]; V=V[k]; NM=np.asarray(names,dtype=object)[k]
la=np.radians(41.89); zen=lambda t: np.array([np.cos(la)*np.cos(t),np.cos(la)*np.sin(t),np.sin(la)])
P0=np.array(json.load(open(pathlib.Path(__file__).with_name("gerome_stars.json"))),float); W=np.log(P0[:,0]/P0[:,0].min()*1.5)
def sky(t):
    z=zen(t); e=np.array([-np.sin(t),np.cos(t),0]); n=np.cross(z,e); return np.degrees(np.arctan2(sph@e,sph@n))%360,np.degrees(np.arcsin(np.clip(sph@z,-1,1)))
def score(xy,az,al,az0,hz,s,mir,tol=1.6):
    # pinhole, camera level: x=f tan(daz), y up = f tan(alt)/cos(daz)
    f=s*57.2958; d=(az-az0+180)%360-180; g=(np.abs(d)<62)&(al>4); d=np.radians(d[g]); X=960+f*np.tan(d)*(-1 if mir else 1); Y=hz-f*np.tan(np.radians(al[g]))/np.cos(d); v=V[g]
    i=(((X-960)/860)**2+((Y-1010)/960)**2<.9)&(Y<950)&~((X>745)&(X<940)&(Y>310)); X,Y,v=X[i],Y[i],v[i]
    if len(X)<3: return -9
    D=np.hypot(xy[:,0][:,None]-X,xy[:,1][:,None]-Y)/s; q=np.exp(-(D/tol)**2); b=np.clip(4.8-v,.3,4)
    p=(W*(q*np.minimum(b,W[:,None]*1.6)).max(1)).sum(); m=(b*(1-q.max(0))).sum(); return p-1.0*m
def run(a):
    mode,seed=a; xy=P0[:,1:3].copy(); r=np.random.default_rng(seed)
    if mode=="random":
        for i in range(len(xy)):
            while 1:
                x,y=r.uniform(100,1820),r.uniform(60,900)
                if ((x-960)/860)**2+((y-1010)/960)**2<.9 and not(745<x<940 and y>310): break
            xy[i]=x,y
    B=[]
    for t in np.radians(np.arange(0,360,2)):
        az,al=sky(t)
        for s in (22,25,28.5,32.5,37,42):
            for az0 in range(200,301,5):
                for hz in (1500,1700,1900): B.append((score(xy,az,al,az0,hz,s,mode=="mirror",2.2),t,s,az0,hz))
    B.sort(reverse=True); out=[]
    for b in B[:25]:
        p=np.array(b[1:],float); best=score(xy,*sky(p[0]),p[3-1],p[3],p[1],mode=="mirror"); st=np.array([.02,2,2.,60]); 
        for it in range(500):
            q=p+r.normal(size=4)*st*(.5 if it>150 else 1)*(.4 if it>330 else 1)
            if not(20<q[1]<48 and 195<q[2]<305 and 1400<q[3]<2000): continue
            v=score(xy,*sky(q[0]),q[2],q[3],q[1],mode=="mirror")
            if v>best: best,p=v,q
        out.append((round(best,1),[round(x,3) for x in p]))
    out.sort(reverse=True); return mode,seed,out[:3]
if __name__=="__main__":
    t=time.time(); J=[("real",1),("mirror",1),("random",1),("random",2),("random",3),("random",4),("random",5)]
    with Pool(7) as p:
        for r in p.imap_unordered(run,J): print(r,round(time.time()-t),flush=True)
