"""Pending Met landscapes from the Met's own API (no key, 80 requests/s allowed; we use ~3). Usage: directo_met.py faltan.parquet"""
import sys,re,io,time,pathlib,requests,pandas as pd,concurrent.futures as cf
from PIL import Image
N=lambda s:re.sub(r"[^A-Z0-9.]","",str(s).upper()); S=requests.Session(); S.headers["User-Agent"]="paintings-sky-research/0.1 (non-commercial research script)"
f=pd.read_parquet(sys.argv[1]); f=f[f.museum.fillna("").str.contains("Metropolitan")]
c=pd.read_csv("datos/museos/MetObjects.csv",dtype=str,keep_default_na=False,encoding="utf-8-sig",usecols=["Object ID","Object Number"]); ix={N(b):a for a,b in zip(c["Object ID"],c["Object Number"])}
st={}
def one(t):
    q,inv=t; o=pathlib.Path(f"datos/img/330/{q[-2:]}/{q}.jpg"); i=next((ix[N(x)] for x in str(inv).split("|") if N(x) in ix),None)
    if o.exists(): return "had"
    if not i: return "no id"
    try:
        r=S.get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}",timeout=30); time.sleep(2.5)
        if r.status_code==403: time.sleep(90); return "api 403"
        if not r.ok: return f"api {r.status_code}"
        u=r.json().get("primaryImageSmall")
        if not u: return "no image"
        im=Image.open(io.BytesIO(S.get(u,timeout=60).content)).convert("RGB"); im.thumbnail((900,900)); o.parent.mkdir(parents=True,exist_ok=True); im.save(o,quality=88); return "ok"
    except Exception as e: return type(e).__name__
with cf.ThreadPoolExecutor(1) as x:
    for n,k in enumerate(x.map(one,zip(f.p,f.inv)),1):
        st[k]=st.get(k,0)+1
        if n%40==0: print(time.strftime("%H:%M"),n,st,flush=True)
print("FIN",st)
