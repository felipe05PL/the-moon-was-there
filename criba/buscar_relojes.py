"""Daylight idea: sunlit town views where a public clock might be legible. Ranks all local vectors and makes sheets datos/hojas_reloj/NNN.jpg"""
import sys,glob,io,re,pathlib,json,numpy as np,pandas as pd,torch; sys.path.insert(0,"criba"); from clip import model,dev
from PIL import Image,ImageDraw,ImageFont
Q=["a painting of a town square with a clock tower in sunshine","a city view painting with a church tower clock and long shadows on the ground","a detailed topographic view of a sunlit street with a clock on a building","a painting of a market square with a town hall clock, strong sunlight and cast shadows"]
m,pr=model(); x=pr.tokenizer(Q,padding="max_length",max_length=64,truncation=True,return_tensors="pt").to(dev)
with torch.no_grad(): o=m.get_text_features(input_ids=x["input_ids"]); o=getattr(o,"pooler_output",o)
T=torch.nn.functional.normalize(o.float(),dim=-1).cpu().numpy(); no=np.load("datos/emb/textos.npz")["no"]; R=[]
for tag in ("wikiart","museos","commons","ampl"):
    z=np.load(f"datos/emb/{tag}.npz"); E=z["e"].astype("f4"); R.append(pd.DataFrame({"id":z["ids"],"s":(E@T.T).mean(1)}))
d=pd.concat(R).drop_duplicates("id")
w=pd.read_parquet("datos/wikiart_meta.parquet")[["id","title","artist","date"]]; mm=pd.concat([pd.DataFrame(json.load(open(f))) for f in glob.glob("datos/museos/*.json")],ignore_index=True)[["id","title","artist","date"]]
a=pd.concat([pd.read_parquet(f"datos/{f}.parquet")[["p","title","title_alt","artist","y0"]] for f in ("ampliacion","universo")]).drop_duplicates("p").rename(columns={"p":"id","y0":"date"}); a["title"]=a.title.where(a.title.fillna("")!="",a.title_alt)
d=d.merge(pd.concat([w,mm,a[["id","title","artist","date"]]]).drop_duplicates("id"),on="id",how="left"); y=pd.to_numeric(d.date.astype(str).str.extract(r"(1[5-9]\d\d)")[0],errors="coerce"); d=d[(y.isna())|(y<=1945)]
N=lambda s:re.sub(r"[^a-z0-9]","",str(s).lower()); d["k"]=[N(a)[-7:]+N(t)[:14] for a,t in zip(d.artist,d.title)]; d=d.sort_values("s",ascending=False).drop_duplicates("k").head(240); d["f"]=d.id.str[:6]
src={}
def img(k):
    if k[0]=="Q": return Image.open(next(iter(glob.glob(f"datos/img/500/*/{k}.jpg")+glob.glob(f"datos/img/330/*/{k}.jpg"))))
    if k[:2]!="wa": return Image.open(f"datos/img/m/{k}.jpg")
    f,i=k[2:].split("_")
    if f not in src: src[f]=pd.read_parquet(f"datos/wikiart/{f}.parquet",columns=["image"]).image
    return Image.open(io.BytesIO(src[f].iloc[int(i)]["bytes"]))
out=pathlib.Path("datos/hojas_reloj"); out.mkdir(exist_ok=True); F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",17,layout_engine=ImageFont.Layout.BASIC); S=300; L=list(d.itertuples())
for h in range(0,len(L),20):
    im=Image.new("RGB",(5*S+24,4*(S+22)+18),(30,30,30)); g=ImageDraw.Draw(im); rows=[]
    for j,r in enumerate(L[h:h+20]):
        x,y=(j%5)*(S+6),(j//5)*(S+27); q=img(r.id).convert("RGB"); q.thumbnail((S,S)); im.paste(q,(x+(S-q.width)//2,y+22+(S-q.height)//2)); g.text((x+4,y+2),f"#{j+1} {str(r.title)[:30]}",font=F,fill=(255,225,110)); rows.append("\t".join(map(str,(j+1,r.id,r.title,r.artist,r.date))))
    im.save(out/f"{h//20:03d}.jpg",quality=84); (out/f"{h//20:03d}.tsv").write_text("\n".join(rows)+"\n")
from collections import Counter; print(len(L),Counter(d.artist.astype(str)).most_common(25))
