"""EP011 full storyboard: reuse verified 3D footage, compute new orbit panels and zoom."""
import hashlib,json,subprocess
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from engine.fractal_zoom import W,H,FPS,SIZE,START,FONT,picture
from engine.latex import compile_formula
from engine.score import make_score


def orbit(c):
    z=0j; pts=[z]
    for _ in range(6):
        z=z*z+c; pts.append(z)
        if abs(z)>2: break
    return pts


def orbit_panel(t):
    im=Image.new('RGB',(SIZE,SIZE),(8,21,38)); d=ImageDraw.Draw(im)
    for j,(c,label) in enumerate([(-1+0j,'c = -1'),(1j,'c = i'),(1+1j,'c = 1 + i')]):
        y0=j*122; d.text((12,y0+8),label,font=ImageFont.truetype(FONT,17),fill=(230,240,245))
        pts=orbit(c); step=min(len(pts),1+int(t/.85)); visible=pts[:step]
        xy=[(205+21*z.real,y0+91-21*z.imag) for z in visible]
        d.line((150,y0+91,298,y0+91),fill=(53,78,92)); d.line((205,y0+22,205,y0+114),fill=(53,78,92))
        if len(xy)>1: d.line(xy,fill=(80,217,194),width=2)
        for k,(x,y) in enumerate(xy):
            assert 0<=x<SIZE and y0<=y<y0+122
            d.ellipse((x-3,y-3,x+3,y+3),fill=(255,198,100) if k==len(xy)-1 else (80,217,194))
        note='已检测到逃逸' if abs(visible[-1])>2 else ('进入周期轨道' if step==len(pts) and c!=1+1j else f'n = {step-1}')
        d.text((12,y0+37),note,font=ImageFont.truetype(FONT,14),fill=(166,194,210))
        if j<2: d.line((12,y0+121,356,y0+121),fill=(38,65,80))
    return im


def digest(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def frames(path,start,seconds):
    proc=subprocess.Popen(['ffmpeg','-v','error','-xerror','-ss',str(start),'-i',str(path),'-t',str(seconds),'-an','-f','rawvideo','-pix_fmt','rgb24','-threads','2','-'],stdout=subprocess.PIPE)
    try:
        for _ in range(seconds*FPS):
            buf=proc.stdout.read(W*H*3); assert len(buf)==W*H*3
            yield buf
        assert not proc.stdout.read(1)
    finally:
        proc.stdout.close(); assert proc.wait()==0


def main():
    assert orbit(-1)==[0,-1,0,-1,0,-1,0]
    assert orbit(1j)==[0,1j,-1+1j,-1j,-1+1j,-1j,-1+1j]
    assert orbit(1+1j)==[0,1+1j,1+3j]
    out=Path('renders/EP011_story'); out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    relief=Path('renders/EP011_relief/preview.mp4'); zoom=Path('renders/EP011_zoom/preview.mp4')
    for path in (relief,zoom): assert digest(path)==json.loads((path.parent/'report.json').read_text())['sha256']
    eq=compile_formula(Path('episodes/EP011/formulas.tex').read_text().splitlines()[0],out/'F01.png'); k=min(370/eq.width,55/eq.height); eq=eq.resize((round(eq.width*k),round(eq.height*k)),Image.Resampling.LANCZOS)
    panels=[]
    for title,subtitle in [('每个像素都是一个参数','横轴 Re(c) · 纵轴 Im(c)'),('同一规则，不同命运','从零开始 · 三组真实轨迹')]:
        layer=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(layer)
        for label,y,size,color in [('MATHEMATICAL WONDERS / 011',122,13,(145,185,196)),(title,153,27,(246,240,217)),(subtitle,678,17,(213,231,229)),('三千弱水杂谈',724,17,(168,192,202))]:
            d.text((238,y),label,font=ImageFont.truetype(FONT,size),anchor='mt',fill=color)
        layer.alpha_composite(eq,(238-eq.width//2,211)); box=layer.getbbox(); assert box[0]>=43 and box[2]<=432 and box[1]>=115 and box[3]<=748
        bg=Image.new('RGBA',(W,H),(7,17,30,255)); panels.append(Image.alpha_composite(bg,layer).convert('RGB'))
    whole=picture(START,3.25); d=ImageDraw.Draw(whole); d.line((0,SIZE//2,SIZE-1,SIZE//2),fill=(100,130,140)); x=round((.55/3.25+.5)*SIZE); d.line((x,0,x,SIZE-1),fill=(100,130,140))
    for c in (-1+0j,1j,1+1j):
        x=round(((c.real+.55)/3.25+.5)*SIZE); y=round((.5-c.imag/3.25)*SIZE); d.ellipse((x-4,y-4,x+4,y+4),fill=(255,213,120))
    x,y=238-SIZE//2,466-SIZE//2; assert x>=43 and x+SIZE<=432 and y>=278 and y+SIZE<=655
    score=make_score(out/'score.wav'); target=out/'preview.mp4'
    enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(score),'-c:v','libx264','-threads','2','-preset','fast','-crf','18','-pix_fmt','yuv420p','-af','volume=10.4dB,afade=t=out:st=39.4:d=0.6','-c:a','aac','-b:a','192k','-t','40','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    count=0
    def put(buf):
        nonlocal count
        if count in (0,30,60,180,240,330,450,600,750,900,989,990,1095,1199): Image.frombytes('RGB',(W,H),buf).save(out/f'frame_{count:04}.png')
        enc.stdin.write(buf); count+=1
    try:
        for buf in frames(relief,8,2): put(buf)
        for f in range(13*FPS):
            t=f/FPS; idx=int(t>=6); im=panels[idx].copy(); im.paste(whole if idx==0 else orbit_panel(t-6),(x,y)); put(im.tobytes())
        for buf in frames(zoom,0,18): put(buf)
        for buf in frames(relief,5,7): put(buf)
    finally:
        enc.stdin.close(); assert enc.wait()==0
    assert count==1200
    report={'status':'PREVIEW_ONLY','frames':count,'duration':40,'width':W,'height':H,'fps':FPS,'new_panel_frames':390,'new_zoom_frames':540,'reused_relief_frames':270,'panel_bounds':[x,x+SIZE-1,y,y+SIZE-1],'relief_sha256':digest(relief),'zoom_sha256':digest(zoom),'sha256':digest(target)}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print(report)

if __name__=='__main__': main()
