"""Build EP001's continuous construction section from audited native Blender frames."""
import argparse, hashlib, io, json, subprocess, zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from engine.construction import construction, STARTS
from engine.timeline import phase_at
from engine.audit_growth_archive import digest


def assemble(archives,audits,out,start=3,end=16):
    out=Path(out); out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    rows=json.loads(Path(audits).read_text()); fps=60; w,h=1080,1920
    assert len(rows)==len(archives)==4 and start==3 and end==16
    assert all(r['status']=='PASS_DOWNLOADED_GROWTH_ONLY' and r['frames']==list(range(round(t*fps)+1,round(t*fps)+50)) and r['unique_rgba_frames']==49 for r,t in zip(rows,STARTS))
    for path,row in zip(archives,rows): assert digest(path)==row['archive_sha256']
    target=out/'geometry.mkv'
    proc=subprocess.Popen(['ffmpeg','-y','-v','error','-xerror','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','ffv1','-level','3','-pix_fmt','bgra','-threads','2',str(target)],stdin=subprocess.PIPE)
    previous=None; data=None; source_frames=set(); reuse=0; hashes=[]; boxes=[]; sources=[]
    files=[zipfile.ZipFile(a) for a in archives]
    try:
        for f in range(start*fps,end*fps):
            t=f/fps; i=max(0,sum(t>=s for s in STARTS)-1); row=rows[i]
            source_frame=min(row['frames'][-1],max(row['frames'][0],f+1)); source_time=(source_frame-1)/fps
            p,vis,u=construction(t); q,vis2,u2=construction(source_time)
            # Hidden coordinates do not affect visible geometry or camera fitting.
            assert vis==vis2 and phase_at(t)==phase_at(source_time)
            np.testing.assert_allclose(p[sorted(vis)],q[sorted(vis)],rtol=0,atol=1e-12)
            if (i,source_frame)!=previous:
                with Image.open(io.BytesIO(files[i].read(f'EP001_blender_growth/frame_{source_frame:05}.png'))) as im:
                    assert im.mode=='RGBA' and im.size==(w,h); box=im.getchannel('A').getbbox(); assert box
                    assert box[0]>=.08*w and box[2]<=.8*w and box[1]>=278*2 and box[3]<=656*2
                    data=im.tobytes(); md5=hashlib.md5(data).hexdigest()
                previous=(i,source_frame); source_frames.add(previous)
            else: reuse+=1
            boxes.append(box); hashes.append(md5); sources.append([f,i,source_frame]); proc.stdin.write(data)
    finally:
        proc.stdin.close(); code=proc.wait()
        for z in files: z.close()
        if code: raise RuntimeError('FFV1 encode failed')
    decoded=subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(target),'-map','0:v:0','-an','-c:v','rawvideo','-pix_fmt','rgba','-threads','1','-f','framemd5','-'],check=True,capture_output=True,text=True)
    actual=[line.rsplit(',',1)[-1].strip() for line in decoded.stdout.splitlines() if line and not line.startswith('#')]
    assert actual==hashes and len(hashes)==780 and len(source_frames)==196 and reuse==584
    report={'status':'BLENDER_SECTION_VERIFIED','source_interval':[start,end],'width':w,'height':h,'fps':fps,'frames':len(hashes),'growth':True,'geometry_backend':'Sculta + Blender Cycles 64 samples; audited native PNGs','alpha_mode':'straight','geometry_sha256':digest(target),'unique_source_frames':len(source_frames),'reused_hold_frames':reuse,'math_states_verified':len(hashes),'alpha_union':[min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)],'archive_sha256':[r['archive_sha256'] for r in rows],'frame_sources':sources}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n'); print({k:v for k,v in report.items() if k!='frame_sources'},flush=True)
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--audits',required=True); p.add_argument('--out',required=True); p.add_argument('archives',nargs=4); a=p.parse_args(); assemble(a.archives,a.audits,a.out)
