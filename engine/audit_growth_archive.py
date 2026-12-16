"""Independently audit downloaded Blender growth artifacts against pinned CI receipts."""
import argparse, hashlib, json, subprocess, zipfile, io
from pathlib import Path
from PIL import Image
from engine.construction import construction
from engine.geometry import hypercube


def digest(path):
    with open(path,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()


def audit(archive,out,expected):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    prefix='EP001_blender_growth/'
    with zipfile.ZipFile(archive) as z:
        raw=z.read(prefix+'render-report.json'); report=json.loads(raw)
        assert hashlib.sha256(raw).hexdigest()==expected['report_sha256']
        assert (report['width'],report['height'],report['fps'],report['samples'],report['growth'])==(1080,1920,60,64,True)
        assert report['asset']['sha256']==expected['asset_sha256']
        frames=list(range(expected['first'],expected['last']+1))
        assert [r['frame'] for r in report['renders']]==frames==[r['frame'] for r in report['checks']]
        hashes=[]; boxes=[]; _,edges=hypercube()
        for r,c in zip(report['renders'],report['checks']):
            frame=r['frame']; t=(frame-1)/60; _,vis,u=construction(t)
            assert abs(c['time']-t)<1e-9 and abs(c['growth_progress']-u)<1e-12
            assert c['visible_nodes']==len(vis) and c['visible_edges']==sum(i in vis and j in vis for i,j,_ in edges)
            png=z.read(prefix+f'frame_{frame:05}.png'); assert hashlib.sha256(png).hexdigest()==r['sha256']
            with Image.open(io.BytesIO(png)) as im:
                assert im.mode=='RGBA' and im.size==(1080,1920)
                a=im.getchannel('A'); box=a.getbbox(); assert box and a.getextrema()[0]==0
                assert box[0]>=.08*1080 and box[2]<=.8*1080 and box[1]>=.12*1920 and box[3]<=.78*1920
                boxes.append(box); hashes.append(hashlib.md5(im.tobytes()).hexdigest())
                if frame in (frames[0],frames[24],frames[-1]):
                    bg=Image.new('RGBA',im.size,(8,16,30,255)); bg.alpha_composite(im); bg.convert('RGB').resize((270,480),Image.Resampling.LANCZOS).save(out/f'frame_{frame:05}.png')
        assert len(set(hashes))==len(frames)
        motion=out/'motion.mkv'; motion.write_bytes(z.read(prefix+'motion.mkv')); assert digest(motion)==expected['motion_sha256']
        (out/'scene.blend').write_bytes(z.read(prefix+'scene.blend'))
    p=subprocess.run(['ffmpeg','-v','error','-xerror','-threads','2','-i',str(motion),'-map','0:v:0','-an','-c:v','rawvideo','-pix_fmt','rgba','-threads','1','-f','framemd5','-'],check=True,capture_output=True,text=True)
    decoded=[line.rsplit(',',1)[-1].strip() for line in p.stdout.splitlines() if line and not line.startswith('#')]
    assert decoded==hashes
    union=[min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)]
    assert union==expected['alpha_union']
    return {'status':'PASS_DOWNLOADED_GROWTH_ONLY','frames':frames,'unique_rgba_frames':len(set(hashes)),'alpha_union':union,'motion_sha256':digest(motion),'archive_sha256':digest(archive),'scene_sha256':digest(out/'scene.blend'),'render_seconds_sum':sum(r['seconds'] for r in report['renders']),'render_seconds_min':min(r['seconds'] for r in report['renders']),'render_seconds_max':max(r['seconds'] for r in report['renders'])}

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('archive'); p.add_argument('expected'); p.add_argument('out'); a=p.parse_args()
    result=audit(a.archive,a.out,json.loads(Path(a.expected).read_text())); (Path(a.out)/'local-audit.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result),flush=True)
