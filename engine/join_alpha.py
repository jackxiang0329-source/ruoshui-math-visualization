"""Join audited native EP001 chunks without scaling, interpolation or re-encoding."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def validate(reports, start, end):
    if not reports or not 0 <= start < end <= 45:
        raise ValueError('invalid interval')
    first = reports[0]
    spec = tuple(first[k] for k in ('width', 'height', 'fps'))
    w, h, fps = spec
    if w not in (540, 720, 1080, 2160) or h != w*16//9 or fps not in (30, 60):
        raise ValueError('invalid native specification')
    asset = first['node_asset']['sha256']
    growth = bool(first.get('growth',False))
    cursor = start
    for r in reports:
        a, b = r['source_interval']
        if a != cursor or not a < b <= end or r['frames'] != (b-a)*fps:
            raise ValueError('gap, overlap, out-of-order chunk or incorrect frame count')
        if tuple(r[k] for k in ('width', 'height', 'fps')) != spec or r['node_asset']['sha256'] != asset:
            raise ValueError('mixed specification or asset')
        if bool(r.get('growth',False)) != growth:
            raise ValueError('mixed coordinate growth modes')
        if r.get('alpha_mode','binary') != first.get('alpha_mode','binary'):
            raise ValueError('mixed alpha conventions')
        cursor = b
    if cursor != end:
        raise ValueError('incomplete interval')
    return spec


def frame_hashes(path, pixel_format):
    # Hash decoded pixel data, not compressed packets or timestamps.
    p = subprocess.run(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(path),
                        '-map','0:v:0','-an','-c:v','rawvideo','-threads','1',
                        '-pix_fmt',pixel_format,'-f','framemd5','-'], check=True,
                       stdout=subprocess.PIPE, text=True)
    return [line.rsplit(',',1)[-1].strip() for line in p.stdout.splitlines()
            if line and not line.startswith('#')]


def sequence_digest(hashes):
    return hashlib.sha256(('\n'.join(hashes)+'\n').encode()).hexdigest()


def probe(path, spec, frames, codec, pixel_format, count=True):
    p = subprocess.run(['ffprobe','-v','error',*(['-count_frames'] if count else []),'-show_streams','-show_format',
                        '-of','json',str(path)],check=True,stdout=subprocess.PIPE,text=True)
    j=json.loads(p.stdout); streams=j['streams']; w,h,fps=spec
    if len(streams)!=1:
        raise ValueError('expected one silent video stream')
    s=streams[0]
    if (s['width'],s['height'],s['codec_name'],s['pix_fmt']) != (w,h,codec,pixel_format) or (count and int(s['nb_read_frames'])!=frames):
        raise ValueError('media specification mismatch')
    from fractions import Fraction
    if Fraction(s['r_frame_rate']) != fps or abs(float(j['format']['duration'])-frames/fps) > .002:
        raise ValueError('media timing mismatch')


def pinned_geometry_sequence(folder, report):
    proof=report.get('geometry_decoded_sequence_sha256')
    path=folder/'alpha-audit.json'
    if path.exists():
        audit=json.loads(path.read_text())
        if (audit.get('status') not in ('PASS_GEOMETRY_ALPHA_ONLY','PASS_PREVIEW_ALPHA_ONLY')
                or audit.get('source_report_sha256')!=digest(folder/'report.json')
                or audit.get('geometry_sha256')!=report['geometry_sha256']
                or audit.get('decoded_alpha_frames')!=report['frames']
                or audit.get('decoded_pixel_format')!='bgra'):
            raise ValueError('independent alpha audit does not match source receipt')
        audited=audit['geometry_decoded_sequence_sha256']
        if proof is not None and proof!=audited: raise ValueError('conflicting sequence receipts')
        proof=audited
    return proof


def join(folders, out, start, end, geometry_only=False, receipt_sequences=False):
    folders=[Path(p).resolve() for p in folders]; out=Path(out).resolve()
    if out in folders or len(set(folders))!=len(folders):
        raise ValueError('duplicate input or output aliases input')
    reports=[json.loads((p/'report.json').read_text()) for p in folders]
    spec=validate(reports,start,end); frames=sum(r['frames'] for r in reports)
    out.mkdir(parents=True,exist_ok=True); (out/'report.json').unlink(missing_ok=True)
    checks=[]
    media=[('geometry.mkv','geometry_sha256','ffv1','bgra')]
    if not geometry_only: media.append(('preview.mp4','preview_sha256','h264','yuv420p'))
    with tempfile.TemporaryDirectory(dir=out,prefix='join-') as temp:
        tmp=Path(temp)
        for name, key, codec, fmt in media:
            expected=[]; listing=[]
            for p,r in zip(folders,reports):
                src=p/name
                if digest(src)!=r[key]: raise ValueError(f'input hash mismatch: {src}')
                probe(src,spec,r['frames'],codec,fmt,count=False)
                proof=pinned_geometry_sequence(p,r) if receipt_sequences and name=='geometry.mkv' else None
                if proof is not None:
                    if len(proof)!=64 or any(c not in '0123456789abcdef' for c in proof): raise ValueError('invalid pinned sequence hash')
                    method='pinned receipt'
                else:
                    hashes=frame_hashes(src,fmt)
                    if len(hashes)!=r['frames']: raise ValueError('input decode count mismatch')
                    proof=sequence_digest(hashes); method='fresh decode'
                expected.append((r['frames'],proof,method))
                # ffconcat uses single-quoted paths with escaped embedded apostrophes.
                listing.append("file '"+str(src).replace("'","'\\''")+"'\n")
                listing.append(f"duration {r['frames']/spec[2]:.9f}\n")
                print(f'checked {p.name} {name} {r["frames"]} frames ({method})',flush=True)
            playlist=tmp/'inputs.txt'; playlist.write_text(''.join(listing))
            target=tmp/name
            subprocess.run(['ffmpeg','-y','-v','error','-xerror','-f','concat','-safe','0','-i',str(playlist),'-map','0:v:0','-c','copy',str(target)],check=True)
            probe(target,spec,frames,codec,fmt,count=False)
            actual=frame_hashes(target,fmt)
            if len(actual)!=frames: raise ValueError('output decode count mismatch')
            cursor=0; proofs=[]
            for count,proof,method in expected:
                if sequence_digest(actual[cursor:cursor+count])!=proof: raise ValueError(f'decoded pixel sequence mismatch: {name}')
                cursor+=count; proofs.append({'frames':count,'sequence_sha256':proof,'method':method})
            checks.append({'name':name,'decoded_frames':len(actual),'sequence_sha256':sequence_digest(actual),'sha256':digest(target),'section_proofs':proofs})
        for c in checks: (tmp/c['name']).replace(out/c['name'])
    report={'source_interval':[start,end],'frames':frames,'distinct_renders':sum(r['distinct_renders'] for r in reports),
            'width':spec[0],'height':spec[1],'fps':spec[2], 'node_asset':reports[0]['node_asset'],
            'alpha_bounds_min':[min(r['alpha_bounds_min'][i] for r in reports) for i in range(4)],
            'alpha_bounds_max':[max(r['alpha_bounds_max'][i] for r in reports) for i in range(4)],
            'geometry_sha256':checks[0]['sha256'],'geometry_decoded_sequence_sha256':checks[0]['sequence_sha256'],
            'chunks':[{'interval':r['source_interval'],'geometry_sha256':r['geometry_sha256'],**({'preview_sha256':r['preview_sha256']} if 'preview_sha256' in r else {})} for r in reports],
            'decoded_sequence_checks':checks,'growth':bool(reports[0].get('growth',False)),'alpha_mode':reports[0].get('alpha_mode','binary'),'status':'JOINED_GEOMETRY_ONLY' if geometry_only else 'JOINED_PREVIEW_ONLY'}
    if not geometry_only: report['preview_sha256']=checks[1]['sha256']
    pending=out/'report.json.tmp'; pending.write_text(json.dumps(report,indent=2)+'\n'); pending.replace(out/'report.json')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--start',type=int,required=True); p.add_argument('--end',type=int,required=True)
    p.add_argument('--out',required=True); p.add_argument('--geometry-only',action='store_true'); p.add_argument('--receipt-sequences',action='store_true',help='Use independently trusted decoded BGRA sequence SHA256 receipts; always decode and verify every output frame'); p.add_argument('chunks',nargs='+'); a=p.parse_args()
    join(a.chunks,a.out,a.start,a.end,a.geometry_only,a.receipt_sequences)
