"""Puntúa cada embedding contra frases de cielo. Salida: datos/puntos_<tag>.parquet"""
import sys,torch,numpy as np,pandas as pd,re
from clip import model,dev
P={"luna":["a painting of the full moon in the night sky","a painting of a moonlit landscape with the moon visible","a painting of the moon over the sea","a crescent moon in the sky of a painting","a landscape painting with a small moon in the evening sky","a town by moonlight, the moon in the sky"],
"estrellas":["a painting of a starry night sky","a painting with stars in the night sky","a painting of a comet in the sky","the evening star shining in a twilight landscape painting","a painting of a meteor or shooting star"],
"sol":["a painting of the setting sun on the horizon","a painting of the sun rising over the sea, the sun disc visible"],
"noche":["a nocturne painting, a night scene outdoors","a painting of twilight after sunset"],
"no":["a portrait painting","a still life painting","a landscape painting in daylight","an abstract painting","a religious painting of the Virgin and Child","an interior scene with figures","a painting of a group of people","a drawing","a cloudy daytime sky over a landscape"]}
def text():
    m,pr=model(); T={}
    for k,v in P.items():
        x=pr.tokenizer(v,padding="max_length",max_length=64,truncation=True,return_tensors="pt").to(dev)
        with torch.no_grad(): o=m.get_text_features(input_ids=x["input_ids"]); o=getattr(o,"pooler_output",o)
        T[k]=torch.nn.functional.normalize(o.float(),dim=-1).cpu().numpy()
    return T
if __name__=="__main__":
    T=text(); np.savez("datos/emb/textos.npz",**T)
    for tag in sys.argv[1:]:
        z=np.load(f"datos/emb/{tag}.npz"); E=z["e"].astype("float32"); s={k:(E@v.T).max(1) for k,v in T.items()}
        d=pd.DataFrame({"id":z["ids"],**s}); d["m_luna"]=d.luna-d.no; d["m_est"]=d.estrellas-d.no; d["m_sol"]=d.sol-d.no; d.to_parquet(f"datos/puntos_{tag}.parquet"); print(tag,len(d),d[["luna","estrellas","sol","no","m_luna"]].describe().round(3).to_string())
