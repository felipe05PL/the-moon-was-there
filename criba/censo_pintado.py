"""Census of painted Moon phases, without duplicates (image vectors) -> criba/censo_pintado.json"""
import numpy as np, pandas as pd, json, glob, re
d=pd.read_parquet("datos/etiquetas.parquet"); m=d[d.body.str.contains("moon")&~d.body.str.contains("hidden")&(d.phase!="-")].reset_index(drop=True)
C=json.load(open("criba/fases_corregidas.json")); m["phase"]=[C.get(i,[p])[0] for i,p in zip(m.id,m.phase)]; m=m[m.phase!="drop"].reset_index(drop=True)  # checked by eye on enlarged pictures
V={}
for f in glob.glob("datos/emb/*.npz"):
    z=np.load(f,allow_pickle=True)
    if "ids" not in z: continue
    w=set(m.id); I=[i for i,k in enumerate(z["ids"]) if k in w]; e=z["e"][I].astype("f4"); V.update({z["ids"][i]:x for i,x in zip(I,e)})
m=m[m.id.isin(V)].reset_index(drop=True); E=np.stack([V[k] for k in m.id]); E/=np.linalg.norm(E,axis=1,keepdims=True); S=E@E.T
last=m.artist.fillna("").str.lower().str.replace(r"[^a-zà-ÿ ]","",regex=True).str.split().str[-1].fillna("").values
T_=[set(re.findall(r'[a-zà-ÿ]{3,}',str(t).lower()))-{'the','and','moonlight','night','moon'} for t in m.title]
jac=lambda i,j: len(T_[i]&T_[j])/max(1,len(T_[i]|T_[j]))
g=list(range(len(m)))
def root(i):
    while g[i]!=i: i=g[i]
    return i
pairs=[]
for i,j in zip(*np.where(np.triu(S,1)>.85)):
    if S[i,j]>.975 or (last[i]==last[j] and (S[i,j]>.955 or jac(i,j)>=.5)): g[root(j)]=root(i); pairs.append((round(float(S[i,j]),3),m.title[i][:30],m.title[j][:30],m.phase[i],m.phase[j]))
m["g"]=[root(i) for i in range(len(m))]; order={"half":0,"gibbous":1,"crescent":2,"full":3,"unclear":4}; u=m.sort_values("phase",key=lambda s:s.map(order)).drop_duplicates("g")
print(len(m),"->",len(u),"repetidos",len(m)-len(u)); print([p for p in pairs if p[3]!=p[4]][:12])
mus=~u.id.str.startswith("wa"); obs=u.seen.fillna(0).astype(int)>=1
T={}
for n,s in (("all",u),("museum",u[mus]),("real_scene",u[obs])): T[n]=s.phase.value_counts().to_dict(); c=sum(v for k,v in T[n].items() if k!="unclear"); print(n,T[n],"claras",c)
print(u[u.phase=="half"][["id","title","artist","date","lit","seen","why"]].to_string())
u[u.phase.isin(["half","gibbous","unclear"])].to_parquet("datos/fases_dudosas.parquet"); json.dump(T,open("criba/censo_pintado.json","w"),indent=1)
