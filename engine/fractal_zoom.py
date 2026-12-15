"""EP011 continuous, numerically recomputed planar zoom; preview, not 3D master."""
import hashlib, json, math, subprocess, time
from pathlib import Path
import numpy as np
from numba import njit
from PIL import Image, ImageDraw, ImageFont
from engine.fractal import escape, selftest
from engine.latex import compile_formula
from engine.score import make_score

W,H,FPS,SECONDS=540,960,30,18
SIZE,N=368,256
START=-.55+0j
END=-.743643887+.131825904j
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'

@njit(cache=True)
def grid(cr,ci,span,size,limit):
    count=np.zeros((size,size),np.int32); smooth=np.full((size,size),float(limit))
    for y in range(size):
        b=ci+span*(.5-(y+.5)/size)
        for x in range(size):
            a=cr+span*((x+.5)/size-.5); u=v=0.
            for n in range(1,limit+1):
                u,v=u*u-v*v+a,2*u*v+b
                r2=u*u+v*v
                if r2>4:
                    count[y,x]=n; smooth[y,x]=n+1-math.log2(.5*math.log(r2)); break
    return count,smooth


def verify():
    import mpmath as mp
    selftest(); rng=np.random.default_rng(1102); results=[]
    with mp.workdps(70):
        for center,span in [(START,3.25),(END,.06),(END,.008)]:
            n=41; count,smooth=grid(center.real,center.imag,span,n,N)
            a=center.real+span*((np.arange(n)+.5)/n-.5)
            b=center.imag+span*(.5-(np.arange(n)+.5)/n)
            old,_=escape(a[None,:]+1j*b[:,None],N)
            np.testing.assert_array_equal(count,old); assert np.isfinite(smooth).all()
            for k in rng.choice(n*n,64,replace=False):
                y,x=divmod(int(k),n); c=mp.mpc(float(a[x]),float(b[y])); z=mp.mpc(0); e=0
                for i in range(1,N+1):
                    z=z*z+c
                    if abs(z)>2: e=i; break
                assert count[y,x]==e
            more,_=grid(center.real,center.imag,span,n,512)
            np.testing.assert_array_equal(more[count>0],count[count>0])
            results.append({'center':[center.real,center.imag],'span':span,'grid':n,'new_escapes_at_512':int(np.count_nonzero((count==0)&(more>0)))})
    print('PASS: 5043 grid comparisons, 192 high-precision sample comparisons',flush=True); return results


def picture(center,span,fractions=None):
    count,smooth=grid(center.real,center.imag,span,SIZE,N)
    if fractions is not None:
        fraction=float(np.count_nonzero(count)/count.size)
        assert .05<=fraction<=.95, (center,span,fraction)
        fractions.append(fraction)
    t=np.clip(np.log1p(np.maximum(smooth,0))/np.log1p(N),0,1)
    stops=[0,.25,.43,.61,.78,1]; palette=np.array([[5,16,32],[12,37,68],[14,100,133],[62,206,186],[248,181,74],[255,242,193]])
    rgb=np.stack([np.interp(t,stops,palette[:,k]) for k in range(3)],axis=-1).astype(np.uint8)
    rgb[count==0]=[6,13,25]
    return Image.fromarray(rgb)


def main():
    start=time.monotonic(); tests=verify(); out=Path('renders/EP011_zoom'); out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    eq=compile_formula(Path('episodes/EP011/formulas.tex').read_text().splitlines()[0],out/'F01.png'); k=min(370/eq.width,55/eq.height); eq=eq.resize((round(eq.width*k),round(eq.height*k)),Image.Resampling.LANCZOS)
    yy,xx=np.mgrid[:H,:W]; glow=np.exp(-(((xx-238)/220)**2+((yy-466)/300)**2))
    bg=Image.fromarray(np.stack([5+glow*10,13+glow*23,22+glow*34],-1).astype(np.uint8)).convert('RGBA')
    layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
    for label,y,size,color in [('MATHEMATICAL WONDERS / 011',122,13,(145,185,196)),('沿着边界继续深潜',153,27,(246,240,217)),('每帧重新计算 · 256步上限',678,17,(213,231,229)),('三千弱水杂谈',724,17,(168,192,202))]:
        d.text((238,y),label,font=ImageFont.truetype(FONT,size),anchor='mt',fill=color)
    layer.alpha_composite(eq,(238-eq.width//2,211)); box=layer.getbbox(); assert box[0]>=43 and box[2]<=432 and box[1]>=115 and box[3]<=748
    bg=Image.alpha_composite(bg,layer); x,y=238-SIZE//2,466-SIZE//2; assert x>=43 and x+SIZE<=432 and y>=278 and y+SIZE<=655
    score=make_score(out/'score.wav'); target=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(score),'-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-af','volume=10.4dB,afade=t=out:st=17.4:d=0.6','-c:a','aac','-b:a','192k','-t',str(SECONDS),'-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    params=[]; fractions=[]
    try:
        for f in range(FPS*SECONDS):
            u=f/(FPS*SECONDS-1); v=u*u*(3-2*u); k=min(u/.22,1); q=k*k*(3-2*k)
            center=START*(1-q)+END*q; span=3.25*(.008/3.25)**v
            panel=picture(center,span,fractions); d=ImageDraw.Draw(panel); d.rectangle((0,0,115,22),fill=(6,15,27)); d.text((5,3),f'{3.25/span:6.1f}x',font=ImageFont.truetype(FONT,14),fill=(236,220,173))
            im=bg.copy(); im.alpha_composite(panel.convert('RGBA'),(x,y)); params.append([f,center.real,center.imag,span])
            if f in (0,90,180,270,360,450,539): im.save(out/f'frame_{f:04}.png')
            enc.stdin.write(im.tobytes())
            if f%90==0: print(f'{f}/{FPS*SECONDS}',flush=True)
    finally:
        enc.stdin.close(); code=enc.wait()
        if code: raise RuntimeError('encoder failed')
    assert len(params)==540 and all(a[3]>b[3] for a,b in zip(params,params[1:])); np.testing.assert_allclose(params[-1][1:],[END.real,END.imag,.008],atol=1e-12)
    report={'status':'PREVIEW_ONLY','width':W,'height':H,'fps':FPS,'frames':len(params),'seconds':SECONDS,'grid':SIZE,'iteration_limit':N,'precision_checks':tests,'parameters':params,'escape_fraction_min':min(fractions),'escape_fraction_max':max(fractions),'panel_bounds':[x,x+SIZE-1,y,y+SIZE-1],'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'elapsed_seconds':round(time.monotonic()-start,2)}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print({k:v for k,v in report.items() if k!='parameters'},flush=True)

if __name__=='__main__': main()
