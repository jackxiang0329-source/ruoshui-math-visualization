"""Shared EP021 display-referred formula, subtitle and distance graph composition."""
import hashlib
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from engine.lorenz import DT,T
from engine.lorenz_timeline import SHOTS
from engine.latex import compile_formula

FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'


class LorenzGraphics:
    def __init__(self,width,out,dist):
        W,H=width,width*16//9; k=W/540; out=Path(out)
        out.mkdir(parents=True,exist_ok=True)
        def px(x): return round(x*k)
        def font(s): return ImageFont.truetype(FONT,px(s),index=2)
        def digest(path):
            with Path(path).open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
        eqs=[]; formulas=[]
        for i,s in enumerate(Path('episodes/EP021/formulas.tex').read_text().splitlines()):
            path=out/f'F{i+1:02}.png'; display=s
            if i==2: display=r'\begin{gathered}'+s.replace(r',\qquad',r'\\')+r'\end{gathered}'
            eq=compile_formula(display,path); scale=min(368*k/eq.width,83*k/eq.height)
            eqs.append(eq.resize((max(1,round(eq.width*scale)),max(1,round(eq.height*scale))),Image.Resampling.LANCZOS))
            formulas.append({'tex':s,'display_tex':display,'png_sha256':digest(path),'display_size':list(eqs[-1].size)})
        yy,xx=np.ogrid[:H,:W]; glow=np.exp(-(((xx-238*k)/(200*k))**2+((yy-454*k)/(310*k))**2)); bg=Image.fromarray(np.stack([5+glow*11,10+glow*20,21+glow*33],-1).astype(np.uint8)).convert('RGBA'); del yy,xx,glow
        layers=[]
        for shot in SHOTS:
            layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
            for text,y,size,col in [('MATHEMATICAL WONDERS / 021',122,13,(151,182,204)),(shot[5],153,27,(244,243,231)),(shot[6],710,16,(214,230,240)),('三千弱水杂谈',735,15,(167,190,210))]:
                d.text((px(238),px(y)),text,font=font(size),anchor='mt',fill=col)
            eq=eqs[shot[4]]; layer.alpha_composite(eq,(px(238)-eq.width//2,px(200))); box=layer.getbbox(); assert box[0]>=43*k and box[2]<=432*k and box[1]>=115*k and box[3]<=758*k,box
            layers.append(Image.alpha_composite(bg,layer))
        logs=np.log10(dist); lo=min(-6.,float(logs.min())); hi=2.; gx,gy,gw,gh=78,626,336,56
        graph=[(px(gx+gw*i/(len(logs)-1)),px(gy+gh*(hi-float(logs[i]))/(hi-lo))) for i in range(0,len(logs),10)]
        self.layers,self.formulas=layers,formulas
        self.px,self.font=px,font
        self.graph,self.log_limits,self.graph_box=graph,(lo,hi),(gx,gy,gw,gh)

    def compose(self,rgba,j,n):
        layers=self.layers; px,font=self.px,self.font
        graph=self.graph; lo,hi=self.log_limits; gx,gy,gw,gh=self.graph_box
        im=Image.alpha_composite(layers[j],Image.fromarray(rgba)); d=ImageDraw.Draw(im)
        d.text((px(gx),px(604)),f't = {n*DT:05.2f}    log10 distance',font=font(12),fill=(193,212,226))
        d.rectangle((px(gx),px(gy),px(gx+gw),px(gy+gh)),outline=(73,101,126),width=px(1)); d.line(graph,fill=(135,178,202),width=px(1))
        for tick in (-5,0):
            y=px(gy+gh*(hi-tick)/(hi-lo)); d.line((px(gx-3),y,px(gx),y),fill=(135,178,202),width=px(1)); d.text((px(gx-6),y),str(tick),font=font(11),anchor='rm',fill=(193,212,226))
        pos=px(gx+gw*n*DT/T); d.line((pos,px(gy),pos,px(gy+gh)),fill=(255,200,112),width=px(2))
        d.text((px(gx),px(688)),'青圆：轨迹1    金方：轨迹2',font=font(12),fill=(195,220,230))
        return im
