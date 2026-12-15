"""Resumable EP001 native render jobs; reuse only hash-verified, audited chunks."""
import argparse
import importlib.metadata
import json
import subprocess
import sys
from pathlib import Path

from engine.join_alpha import digest, join, validate
from engine.timeline import DURATION

ROOT=Path(__file__).resolve().parents[1]
SOURCES=('engine/alpha_pass.py','engine/qa_alpha.py','engine/join_alpha.py',
         'engine/render_chunks.py','engine/geometry.py','engine/scene_data.py',
         'engine/timeline.py','engine/construction.py','engine/sculta_asset.py','engine/vtk_preview.py',
         'engine/latex.py','episodes/EP001/formulas.tex')
FONT=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')


def plan(start,end,chunk_seconds):
    if not 0<=start<end<=DURATION or chunk_seconds<1:
        raise ValueError('invalid interval or chunk length')
    return [[a,min(a+chunk_seconds,end)] for a in range(start,end,chunk_seconds)]


def atomic_json(path,obj):
    path=Path(path); temp=path.with_suffix(path.suffix+'.tmp')
    temp.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
    temp.replace(path)


def version(command):
    p=subprocess.run(command,check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    return p.stdout.splitlines()[0]


def job_spec(glb,start,end,width,fps,chunk_seconds,growth=False):
    return {'interval':[start,end],'chunks':plan(start,end,chunk_seconds),
            'width':width,'height':width*16//9,'fps':fps,'growth':growth,'asset_sha256':digest(glb),
            'sources':{p:digest(ROOT/p) for p in SOURCES},'font_sha256':digest(FONT),
            'python':sys.version,'tools':{**{p:importlib.metadata.version(p) for p in ('vtk','numpy','Pillow','trimesh')},
            'ffmpeg':version(['ffmpeg','-version']),'tex':version(['pdflatex','--version']),
            'poppler':version(['pdftoppm','-v'])}}


def verify_chunk(folder,job,interval):
    folder=Path(folder); report=json.loads((folder/'report.json').read_text()); receipt=json.loads((folder/'receipt.json').read_text())
    if receipt['job_sha256']!=job or receipt['interval']!=interval or receipt['report_sha256']!=digest(folder/'report.json'):
        raise ValueError('receipt does not match job or report')
    validate([report],*interval)
    for name,key in [('geometry.mkv','geometry_sha256'),('preview.mp4','preview_sha256')]:
        if digest(folder/name)!=report[key]: raise ValueError(f'changed chunk {name}')
    if receipt['status']!='PASS_ALPHA_AND_MEDIA': raise ValueError('missing successful audit')
    return report


def run(glb,out,start,end,width,fps,chunk_seconds,plan_only=False,growth=False):
    glb=Path(glb).resolve(); out=Path(out).resolve(); out.mkdir(parents=True,exist_ok=True)
    spec=job_spec(glb,start,end,width,fps,chunk_seconds,growth); jobfile=out/'job.json'
    if jobfile.exists():
        if json.loads(jobfile.read_text())!=spec: raise ValueError('job configuration changed; choose a new output directory')
    else: atomic_json(jobfile,spec)
    job=digest(jobfile); print(f'PLAN {len(spec["chunks"])} chunks, {fps*(end-start)} frames, job {job}',flush=True)
    if plan_only: return
    folders=[]; reused=0; rendered=0
    for a,b in spec['chunks']:
        folder=out/f'{a:02d}-{b:02d}'; folders.append(folder); folder.mkdir(exist_ok=True)
        try:
            r=verify_chunk(folder,job,[a,b])
            if (r['width'],r['height'],r['fps'],r['node_asset']['sha256'],bool(r.get('growth',False)))!=(width,width*16//9,fps,spec['asset_sha256'],growth):
                raise ValueError('chunk specification changed')
        except (OSError,ValueError,KeyError,TypeError):
            (folder/'receipt.json').unlink(missing_ok=True)
            subprocess.run([sys.executable,'-m','engine.alpha_pass','--glb',str(glb),'--out',str(folder),
                            '--start',str(a),'--end',str(b),'--width',str(width),'--fps',str(fps)]+(['--growth'] if growth else []),cwd=ROOT,check=True)
            subprocess.run([sys.executable,'-m','engine.qa_alpha',str(folder)],cwd=ROOT,check=True)
            r=json.loads((folder/'report.json').read_text()); validate([r],a,b)
            if (r['width'],r['height'],r['fps'],r['node_asset']['sha256'],bool(r.get('growth',False)))!=(width,width*16//9,fps,spec['asset_sha256'],growth):
                raise ValueError('unexpected renderer output')
            atomic_json(folder/'receipt.json',{'job_sha256':job,'interval':[a,b],'report_sha256':digest(folder/'report.json'),'status':'PASS_ALPHA_AND_MEDIA'})
            verify_chunk(folder,job,[a,b]); rendered+=1
            print(f'RENDERED {a}-{b}',flush=True)
        else:
            reused+=1; print(f'REUSED {a}-{b}',flush=True)
    # Join only after every expected interval has a valid receipt. Decode comparison is mandatory.
    join(folders,out/'joined',start,end)
    subprocess.run([sys.executable,'-m','engine.qa_alpha',str(out/'joined')],cwd=ROOT,check=True)
    summary={'job_sha256':job,'interval':[start,end],'rendered_chunks':rendered,'reused_chunks':reused,
             'joined_report_sha256':digest(out/'joined'/'report.json'),'status':'PASS_JOINED_PREVIEW_ONLY'}
    atomic_json(out/'summary.json',summary); print(json.dumps(summary),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--glb',required=True); p.add_argument('--out',required=True)
    p.add_argument('--start',type=int,default=0); p.add_argument('--end',type=int,default=DURATION)
    p.add_argument('--width',type=int,choices=[540,720,1080,2160],default=2160)
    p.add_argument('--fps',type=int,choices=[30,60],default=60); p.add_argument('--chunk-seconds',type=int,default=1)
    p.add_argument('--plan-only',action='store_true'); p.add_argument('--growth',action='store_true'); a=p.parse_args()
    run(a.glb,a.out,a.start,a.end,a.width,a.fps,a.chunk_seconds,a.plan_only,a.growth)
