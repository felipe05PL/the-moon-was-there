"""Hoja de contactos numerada. hoja(lista de (etiqueta, imagen o ruta o bytes), salida, columnas, lado)"""
from PIL import Image,ImageDraw,ImageFont; import io
def hoja(L,out,cols=5,side=256,q=88):
    f=ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",15); rows=-(-len(L)//cols); W=Image.new("RGB",(cols*(side+6),rows*(side+24)),"#222"); d=ImageDraw.Draw(W)
    for i,(t,s) in enumerate(L):
        im=s if isinstance(s,Image.Image) else Image.open(io.BytesIO(s) if isinstance(s,bytes) else s); im=im.convert("RGB"); im.thumbnail((side,side),Image.LANCZOS)
        if max(im.size)<side: k=side/max(im.size); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
        x,y=(i%cols)*(side+6),(i//cols)*(side+24); W.paste(im,(x+(side-im.width)//2,y+20)); d.text((x+3,y+2),t,fill="#ffe082",font=f)
    W.save(out,quality=q)
