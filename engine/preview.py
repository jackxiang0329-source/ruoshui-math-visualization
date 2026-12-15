"""M1 proof-of-pipeline, NOT final Blender/Manim render. Run from repo root."""
from pathlib import Path
import subprocess
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont
from engine.geometry import hypercube, rotation, project, selftest
from engine.latex import compile_formula


def main():
    selftest()
    cv2.setNumThreads(1)
    out = Path('renders/EP001_preview')
    out.mkdir(parents=True, exist_ok=True)
    w, h, fps, seconds = 540, 960, 30, 12
    font = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    titles = ['第四维的影子', '十六个顶点 · 三十二条棱', '四维空间开始旋转', '我们看到的是投影']
    formulas = [s for s in Path('episodes/EP001/formulas.tex').read_text().splitlines() if s and not s.startswith('%')]
    overlays = []
    for i, formula in enumerate(formulas):
        eq = compile_formula(formula, out / f'F{i+1:02}.png')
        scale = min(388/eq.width, 65/eq.height)
        eq = eq.resize((max(1, round(eq.width*scale)), max(1, round(eq.height*scale))), Image.Resampling.LANCZOS)
        layer = Image.new('RGBA', (w,h))
        draw = ImageDraw.Draw(layer)
        draw.text((w*0.44, 124), titles[i], font=ImageFont.truetype(font, 25), fill=(238,242,255), anchor='mt')
        draw.text((w*0.44, 98), 'MATHEMATICAL WONDERS  /  EP001', font=ImageFont.truetype(font, 12), fill=(130,161,198), anchor='mt')
        layer.alpha_composite(eq, (round(w*.44-eq.width/2), 190))
        draw.text((w*.44, 720), '三千弱水杂谈', font=ImageFont.truetype(font, 18), fill=(180,190,213), anchor='mt')
        a = np.asarray(layer)
        mask = a[:,:,3]>0
        overlays.append((mask, a[mask,:3][:,::-1], a[mask,3:4]/255))
    v, edges = hypercube()
    yy, xx = np.mgrid[:h,:w]
    r = ((xx-w*.44)/w)**2+((yy-490)/h)**2
    bg = np.stack([12+40*np.exp(-r*13), 8+18*np.exp(-r*13), 9+20*np.exp(-r*13)],-1).astype(np.uint8)
    rng = np.random.default_rng(17)
    for x,y in rng.integers([0,0],[w,h],size=(240,2)):
        cv2.circle(bg,(int(x),int(y)),1,(54,39,31),-1)
    path = out/'preview.mp4'
    enc = subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(path)],stdin=subprocess.PIPE)
    try:
        for frame in range(fps*seconds):
            t = frame/fps
            theta = 2*np.pi*t/seconds
            q = v @ rotation(4,0,3,theta).T @ rotation(4,1,2,theta).T
            p = project(q,4) @ rotation(3,0,2,.45+theta).T @ rotation(3,1,2,.35).T
            xy = project(p,7)*77
            xy[:,1] *= -1
            xy += [w*.44, 480]
            img = bg.copy()
            core = np.zeros_like(img)
            for i,j,axis in sorted(edges,key=lambda e:(p[e[0],2]+p[e[1],2])/2):
                color = (60,183,255) if axis==3 else ((255,207,87) if v[i,3]<0 else (220,115,200))
                a,b = tuple(xy[i].astype(int)),tuple(xy[j].astype(int))
                cv2.line(core,a,b,color,3,cv2.LINE_AA)
                cv2.line(core,a,b,(241,240,230),1,cv2.LINE_AA)
            for pt in xy:
                cv2.circle(core,tuple(pt.astype(int)),3,(255,246,226),-1,cv2.LINE_AA)
            img = cv2.add(cv2.add(img,cv2.GaussianBlur(core,(0,0),5)),core)
            mask, colors, alpha = overlays[min(frame//(3*fps),3)]
            img[mask] = (img[mask]*(1-alpha)+colors*alpha).astype(np.uint8)
            if frame == 210:
                cv2.imwrite(str(out/'keyframe.png'),img)
            enc.stdin.write(img.tobytes())
    finally:
        enc.stdin.close()
        if enc.wait() != 0:
            raise RuntimeError('ffmpeg failed')
    print(path)


if __name__ == '__main__':
    main()
