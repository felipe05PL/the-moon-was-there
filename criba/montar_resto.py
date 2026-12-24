"""Contact sheets of WikiArt and museum works just under the first cut, never looked at. Usage: montar_resto.py <batch> <cut wikiart> <cut museums>"""
import sys,io,re,json,glob,pathlib,unicodedata,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
lote,cw,cm=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); out=pathlib.Path(f"datos/hojas/{lote}"); out.mkdir(parents=True,exist_ok=True)
N=lambda s:re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",str(s or "").lower())); K=lambda a,t:N(a)[-7:]+"|"+N(t)[:16]
vis=set();ids=set()
for f in pathlib.Path("datos/hojas").glob("*/*.tsv"):
    for l in open(f): q=l.rstrip("\n").split("\t"); ids.add(q[1]); vis.add(K(q[3],q[2]))
w=pd.read_parquet("datos/wikiart_meta.parquet")[["id","title","artist","date","y","genre","died","artist_fame"]]
m=pd.concat([pd.DataFrame(json.load(open(f))) for f in glob.glob("datos/museos/*.json")],ignore_index=True)[["id","title","artist","date","y1"]].rename(columns={"y1":"y"}); m["y"]=pd.to_numeric(m.y,errors="coerce")
d=pd.concat([pd.read_parquet(f"datos/puntos_{t}.parquet").merge(x,on="id",how="left").assign(cut=c) for t,x,c in (("wikiart",w,cw),("museos",m,cm))],ignore_index=True)
d["s"]=np.maximum.reduce([d.m_luna,d.m_est,d.m_sol]); d["k"]=[K(a,t) for a,t in zip(d.artist,d.title)]
T=d.title.fillna("").astype(str); G=d.genre.fillna("").astype(str)
bad=T.str.contains(r"virgin|madonna|immaculate|portrait|still life|christ|saint |holy |nude|annunciation|nativity|adoration|resurrection|crucifix|buddha",case=False)|G.str.contains("portrait|still|abstract|nude|religious|symbolic|mytholog|figurative|illustration|flower|animal|allegor",case=False)|d.artist.fillna("").str.contains("Hitler|Roerich|Hiroshi|Hokusai|Hasui|Yoshitoshi|Koson|Eyvind Earle",case=False)|(pd.to_numeric(d.died,errors="coerce")>1960)
d=d[(d.s>d.cut)&~bad&~d.k.isin(vis)&~d.id.isin(ids)&((d.y.isna())|((d.y>=1500)&(d.y<=1945)))].drop_duplicates("k"); d["f"]=d.id.str[:6]; L=list(d.sort_values(["f","s"],ascending=[True,False]).itertuples()); print(len(L),"obras",flush=True)
src={}
def img(k):
    if k[:2]!="wa": return Image.open(f"datos/img/m/{k}.jpg").convert("RGB")
    f,i=k[2:].split("_")
    if f not in src: src.clear(); src[f]=pd.read_parquet(f"datos/wikiart/{f}.parquet",columns=["image"]).image
    return Image.open(io.BytesIO(src[f].iloc[int(i)]["bytes"])).convert("RGB")
F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",17,layout_engine=ImageFont.Layout.BASIC); S=300
for h in range(0,len(L),20):
    im=Image.new("RGB",(5*S+24,4*(S+22)+18),(30,30,30)); g=ImageDraw.Draw(im); rows=[]
    for j,r in enumerate(L[h:h+20]):
        x,y=(j%5)*(S+6),(j//5)*(S+27)
        try: a=img(r.id); a.thumbnail((S,S)); im.paste(a,(x+(S-a.width)//2,y+22+(S-a.height)//2))
        except Exception as e: pass
        g.text((x+4,y+2),f"#{j+1}",font=F,fill=(255,225,110)); g.text((x+42,y+2),str(r.title)[:28],font=F,fill=(200,200,200))
        rows.append("\t".join([str(j+1),r.id,re.sub(r"\s+"," ",str(r.title))[:110],re.sub(r"\s+"," ",str(r.artist))[:50],str(r.date)[:24]]))
    im.save(out/f"{h//20:03d}.jpg",quality=84); (out/f"{h//20:03d}.tsv").write_text("\n".join(rows)+"\n")
print(-(-len(L)//20),"hojas",flush=True)
