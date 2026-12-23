"""Monta hojas de 20 (5x4) con los candidatos aún no montados. Uso: montar.py <lote> <corte>. Escribe datos/hojas/<lote>/NNN.jpg y NNN.tsv"""
import sys,io,re,pathlib,pandas as pd
from PIL import Image,ImageDraw,ImageFont
lote=sys.argv[1]; d=pd.read_parquet("datos/candidatos.parquet"); out=pathlib.Path(f"datos/hojas/{lote}"); out.mkdir(parents=True,exist_ok=True)
hechos=set()
for f in pathlib.Path("datos/hojas").glob("*/*.tsv"): hechos|={l.split("\t")[1] for l in open(f)}
T=d.title.fillna("").astype(str)
fuera=T.str.contains(r"virgin|madonna|immaculate|apocalyp|diana and|venus and|bacch|portrait|self-portrait|still life",case=False)&~T.str.contains("moonl|night|star",case=False)
ver=set(open("datos/raw/wikiart_mirar.txt").read().split()); d=d[~d.id.isin(hechos)&~fuera&(~d.id.str.startswith("wa")|d.id.isin(ver))]
d["cl"]=(d.artist.fillna("").str.lower().str.replace(r"[^a-z]","",regex=True).str[-9:]+"|"+T.str.lower().str.replace(r"[^a-z0-9]","",regex=True).str[:22]+"|"+d.y.map(lambda v:"" if pd.isna(v) else str(int(v)))); assert d.cl.notna().all(); d=d.sort_values("s",ascending=False).drop_duplicates("cl")
d["f"]=d.id.str[:6]; src={}
def img(k):
    if k[:2]!="wa": return Image.open(f"datos/img/m/{k}.jpg").convert("RGB")
    f,i=k[2:].split("_")
    if f not in src: src.clear(); src[f]=pd.read_parquet(f"datos/wikiart/{f}.parquet",columns=["image"]).image
    return Image.open(io.BytesIO(src[f].iloc[int(i)]["bytes"])).convert("RGB")
F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",17,layout_engine=ImageFont.Layout.BASIC); S=300; L=list(d.sort_values(["f","s"],ascending=[True,False]).itertuples()); n0=0
for h in range(0,len(L),20):
    im=Image.new("RGB",(5*S+24,4*(S+22)+18),(30,30,30)); g=ImageDraw.Draw(im); rows=[]
    for j,r in enumerate(L[h:h+20]):
        x,y=(j%5)*(S+6),(j//5)*(S+27)
        try: a=img(r.id); a.thumbnail((S,S)); im.paste(a,(x+(S-a.width)//2,y+22+(S-a.height)//2))
        except Exception as e: pass
        g.text((x+4,y+2),f"#{j+1}",font=F,fill=(255,225,110)); g.text((x+42,y+2),str(r.title)[:28],font=F,fill=(200,200,200))
        rows.append("\t".join([str(j+1),r.id,re.sub(r"\s+"," ",str(r.title))[:110],re.sub(r"\s+"," ",str(r.artist))[:50],str(r.date)[:24]]))
    im.save(out/f"{h//20:03d}.jpg",quality=84); (out/f"{h//20:03d}.tsv").write_text("\n".join(rows)+"\n"); n0+=1
print(len(L),"obras",n0,"hojas")
