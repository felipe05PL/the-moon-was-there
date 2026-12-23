"""Baja miniaturas de Commons. Reanudable. Uso: descargar.py ancho conexiones [lista.txt con QIDs]"""
import asyncio,aiohttp,hashlib,urllib.parse,sys,time,pathlib,pandas as pd
W,N=int(sys.argv[1]),int(sys.argv[2]); OUT=pathlib.Path(f"datos/img/{W}"); H={"User-Agent":"paintings-sky-research/0.1 (non-commercial research script)"}
u=pd.read_parquet("datos/universo.parquet")
if len(sys.argv)>3: ids=[x.split()[0] for x in open(sys.argv[3]) if x.strip()]; u=u.reindex(ids).dropna(subset="file") if u.index.name=="p" else u.set_index("p").reindex(ids).dropna(subset="file").reset_index()
if u.index.name=="p": u=u.reset_index()
def url(f):
    f=f.replace(" ","_"); f=f[0].upper()+f[1:]; h=hashlib.md5(f.encode()).hexdigest(); e=urllib.parse.quote(f,safe="")
    x=f.lower().rsplit(".",1)[-1]; t={"tif":f"lossy-page1-{W}px-{e}.jpg","tiff":f"lossy-page1-{W}px-{e}.jpg","svg":f"{W}px-{e}.png"}.get(x,f"{W}px-{e}")
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{e}/{t}"
def path(p): return OUT/p[-2:]/f"{p}.jpg"
RATE=0.95; nxt=0.0   # Commons admite ~1 miniatura nueva/s a clientes anónimos (medido 2026-12-23)
async def turno():
    global nxt
    t=max(time.time(),nxt); nxt=t+1/RATE; await asyncio.sleep(max(0,t-time.time()))
st={"ok":0,"err":0,"429":0}; back=0.0
async def one(s,p,f):
    global back
    o=path(p)
    for i in range(6):
        if back>time.time(): await asyncio.sleep(back-time.time())
        await turno()
        try:
            async with s.get(url(f)) as r:
                if r.status==200: b=await r.read(); o.parent.mkdir(parents=True,exist_ok=True); o.write_bytes(b); st["ok"]+=1; return
                if r.status in (429,503): st["429"]+=1; back=time.time()+max(5,int(r.headers.get("Retry-After","10") or 10)); continue
                if r.status in (400,404) and i==0:   # imagen más pequeña que el ancho: original vía FilePath
                    async with s.get("https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(f,safe="")+f"?width={W}") as q:
                        if q.status==200 and q.headers.get("Content-Type","").startswith("image"): b=await q.read(); o.parent.mkdir(parents=True,exist_ok=True); o.write_bytes(b); st["ok"]+=1; return
                break
        except Exception: await asyncio.sleep(1+i)
    st["err"]+=1; open(OUT/"fallos.txt","a").write(f"{p}\t{f}\n")
async def main():
    OUT.mkdir(parents=True,exist_ok=True); todo=[(p,f) for p,f in zip(u.p,u.file) if not path(p).exists()]; print("pendientes",len(todo),flush=True)
    q=asyncio.Queue(); [q.put_nowait(t) for t in todo]; t0=time.time()
    async with aiohttp.ClientSession(headers=H,timeout=aiohttp.ClientTimeout(total=40)) as s:
        async def w():
            while not q.empty():
                await one(s,*q.get_nowait()); n=st["ok"]+st["err"]
                if n%200==0: print(time.strftime("%H:%M"),n,st,round(n/(time.time()-t0),1),"/s",flush=True)
        await asyncio.gather(*[w() for _ in range(N)])
    print("FIN",st,flush=True)
asyncio.run(main())
