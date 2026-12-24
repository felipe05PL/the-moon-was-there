"""Hojas con lo encontrado por palabras en los catálogos de los museos (datos/museos/pal_*.json). Uso: montar_pal.py <lote> fuente…  Quita lo ya mirado (id o autor+título)."""
import sys,re,json,pathlib,unicodedata
from PIL import Image,ImageDraw,ImageFont
lote,src=sys.argv[1],sys.argv[2:]; out=pathlib.Path(f"datos/hojas/{lote}"); out.mkdir(parents=True,exist_ok=True)
N=lambda s:re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",str(s or "").lower())); K=lambda a,t:N(a)[-7:]+"|"+N(t)[:16]
vis=set();ids=set()
for f in pathlib.Path("datos/hojas").glob("*/*.tsv"):
    for l in open(f): q=l.rstrip("\n").split("\t"); ids.add(q[1]); vis.add(K(q[3],q[2]))
WT=re.compile(r"moon|star|night|sunset|sunrise|twilight|evening|comet|eclipse|aurora|dusk|dawn|nocturn|sun\\b|crescent|venus|jupiter|afterglow",re.I)
L=[]
for m in src:
    for r in json.load(open(f"datos/museos/pal_{m}.json")).values():
        if m=="rijksp":
            a=re.search(r":\s*([^(;:]+)",r["artist"]); r["artist"]=a.group(1).strip(" ,") if a else ""; d=re.findall(r'"content": "([^"]+)"',r["date"]); r["date"]=d[0] if d else ""
            if re.search(r"photograph|fotograaf",json.dumps(r),re.I): continue
        if m.startswith("si_") and not WT.search(r["title"]): continue
        k=K(r["artist"].split(",")[0],r["title"])
        if r["id"] in ids or (r["artist"] and k in vis) or not pathlib.Path(f"datos/img/pal/{r['id']}.jpg").exists(): continue
        vis.add(k); L.append(r)
F=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",17,layout_engine=ImageFont.Layout.BASIC); S=300
for h in range(0,len(L),20):
    im=Image.new("RGB",(5*S+24,4*(S+22)+18),(30,30,30)); g=ImageDraw.Draw(im); rows=[]
    for j,r in enumerate(L[h:h+20]):
        x,y=(j%5)*(S+6),(j//5)*(S+27); a=Image.open(f"datos/img/pal/{r['id']}.jpg").convert("RGB"); a.thumbnail((S,S)); im.paste(a,(x+(S-a.width)//2,y+22+(S-a.height)//2))
        g.text((x+4,y+2),f"#{j+1}",font=F,fill=(255,225,110)); g.text((x+42,y+2),str(r["title"])[:28],font=F,fill=(200,200,200)); rows.append("\t".join([str(j+1),r["id"],re.sub(r"\s+"," ",r["title"])[:110],re.sub(r"\s+"," ",r["artist"])[:60],re.sub(r"[^0-9A-Za-z .–-]+"," ",r["date"])[:40]]))
    im.save(out/f"{h//20:03d}.jpg",quality=84); (out/f"{h//20:03d}.tsv").write_text("\n".join(rows)+"\n")
print(len(L),"nuevas;",-(-len(L)//20),"hojas")
