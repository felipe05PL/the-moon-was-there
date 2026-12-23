"""Hojas con las nocturnas de Wikimedia Commons (datos/img/500). Uso: montar_commons.py <lote> <corte>. Quita las obras cuyo autor+título ya se miró."""
import sys,re,pathlib,unicodedata,pandas as pd,numpy as np
from PIL import Image,ImageDraw,ImageFont
lote,cut=sys.argv[1],float(sys.argv[2]); out=pathlib.Path(f"datos/hojas/{lote}"); out.mkdir(parents=True,exist_ok=True)
p=pd.read_parquet("datos/puntos_commons.parquet"); u=pd.read_parquet("datos/universo.parquet").drop_duplicates("p"); d=p.merge(u,left_on="id",right_on="p",how="left"); d["s"]=np.maximum.reduce([d.m_luna,d.m_est-.005,d.m_sol-.02])
N=lambda s:re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",str(s or "").lower()))
K=lambda a,t:N(a)[-7:]+"|"+N(t)[:16]
vis=set();ids=set()
for f in pathlib.Path("datos/hojas").glob("*/*.tsv"):
    for l in open(f): q=l.rstrip("\n").split("\t"); ids.add(q[1]); vis.add(K(q[3],q[2]))
T=d.title.fillna("").astype(str); d["k"]=[K(a,t) for a,t in zip(d.artist,T)]; n0=(d.s>cut).sum()
d=d[(d.s>cut)&~d.k.isin(vis)&~d.id.isin(ids)&~T.str.contains("virgin|madonna|portrait|still life",case=False)&~d.artist.fillna("").str.contains("Hitler")].drop_duplicates("k").sort_values("s",ascending=False); L=list(d.itertuples())
F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",17,layout_engine=ImageFont.Layout.BASIC); S=300
for h in range(0,len(L),20):
    im=Image.new("RGB",(5*S+24,4*(S+22)+18),(30,30,30)); g=ImageDraw.Draw(im); rows=[]
    for j,r in enumerate(L[h:h+20]):
        x,y=(j%5)*(S+6),(j//5)*(S+27); a=Image.open(next(pathlib.Path("datos/img/500").glob(f"*/{r.id}.jpg"))).convert("RGB"); a.thumbnail((S,S)); im.paste(a,(x+(S-a.width)//2,y+22+(S-a.height)//2))
        g.text((x+4,y+2),f"#{j+1}",font=F,fill=(255,225,110)); g.text((x+42,y+2),str(r.title)[:28],font=F,fill=(200,200,200)); rows.append("\t".join([str(j+1),r.id,re.sub(r"\s+"," ",str(r.title))[:110],re.sub(r"\s+"," ",str(r.artist))[:50],str(r.y1)[:24]]))
    im.save(out/f"{h//20:03d}.jpg",quality=84); (out/f"{h//20:03d}.tsv").write_text("\n".join(rows)+"\n")
print(n0,"superan el corte;",len(L),"nuevas;",-(-len(L)//20),"hojas")
