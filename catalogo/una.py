"""Baja UNA imagen de Commons a datos/img/casos/<nombre>.jpg, con paciencia. Uso: una.py <nombre> <QID o archivo> [ancho]"""
import sys,time,requests,pandas as pd,urllib.parse,pathlib
n,q=sys.argv[1:3]; W=sys.argv[3] if len(sys.argv)>3 else "1280"; o=pathlib.Path(f"datos/img/casos/{n}.jpg")
if q[0]=="Q" and q[1:].isdigit(): g=pd.read_parquet("datos/catalogo.parquet",columns=["p","file"]); q=g[g.p==q].file.iloc[0]
S=requests.Session(); S.headers["User-Agent"]="paintings-sky-research/0.1 (non-commercial research script)"
for i in range(12):
    r=S.get("https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(q,safe=""),params={"width":W},timeout=60)
    if r.status_code==200 and r.headers.get("content-type","").startswith("image"): o.write_bytes(r.content); print("ok",o,len(r.content),q); break
    if r.status_code!=429: print("error",r.status_code,q); break
    time.sleep(max(8,int(r.headers.get("Retry-After") or 8)))
