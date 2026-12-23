"""Embeddings SigLIP2 de todas las imágenes locales. Reanudable. Guarda datos/emb/<fuente>.npz"""
import sys,torch,numpy as np,pathlib,io,time,pandas as pd
from PIL import Image,ImageFile
from transformers import AutoModel,AutoProcessor
ImageFile.LOAD_TRUNCATED_IMAGES=True; Image.MAX_IMAGE_PIXELS=None
M="google/siglip2-base-patch16-256" ; dev="mps"
def model(): return AutoModel.from_pretrained(M,dtype=torch.float16).to(dev).eval(),AutoProcessor.from_pretrained(M)
LOOK=set(open("datos/raw/wikiart_mirar.txt").read().split())
def items(src):
    if src=="wikiart":
        for f in sorted(pathlib.Path("datos/wikiart").glob("*.parquet")):
            d=pd.read_parquet(f,columns=["image"])
            for i,x in enumerate(d.image):
                if f"wa{f.stem}_{i}" in LOOK: yield f"wa{f.stem}_{i}",x["bytes"]
    else:
        for p in sorted(pathlib.Path(src).rglob("*.jpg")): yield p.stem,p
def run(src,tag,limit=None):
    out=pathlib.Path(f"datos/emb/{tag}.npz"); out.parent.mkdir(exist_ok=True)
    ids,E=([],[]) 
    if out.exists(): z=np.load(out); ids,E=list(z["ids"]),[z["e"]]
    seen=set(ids); m,pr=model(); ip=pr.image_processor; B=[];K=[];t0=time.time();n=0
    def flush():
        nonlocal n
        if not B: return
        x=ip(images=B,return_tensors="pt")["pixel_values"].to(dev,torch.float16)
        with torch.no_grad(): o=m.get_image_features(pixel_values=x); o=getattr(o,"pooler_output",o)
        o=torch.nn.functional.normalize(o.float(),dim=-1).cpu().numpy().astype("float16"); E.append(o); ids.extend(K); n+=len(K); B.clear(); K.clear()
        if n%3200==0: np.savez(out,ids=np.array(ids),e=np.concatenate(E)); print(tag,n,round(n/(time.time()-t0),1),"/s",flush=True)
    for k,s in items(src):
        if k in seen: continue
        try: im=Image.open(io.BytesIO(s) if isinstance(s,bytes) else s).convert("RGB")
        except Exception: continue
        B.append(im); K.append(k)
        if len(B)==32: flush()
        if limit and n>=limit: break
    flush()
    if E: np.savez(out,ids=np.array(ids),e=np.concatenate(E))
    print("FIN",tag,len(ids),round(time.time()-t0),"s",flush=True)
if __name__=="__main__": run(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else None)
