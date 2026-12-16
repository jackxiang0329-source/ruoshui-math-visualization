"""Splice already audited EP001 previews at exact frame boundaries, retaining full original audio."""
import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from fractions import Fraction
from engine.join_alpha import digest, frame_hashes
from engine.qa_story import audit


def streams(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))


def decoded_audio(path):
    return subprocess.check_output(['ffmpeg','-v','error','-xerror','-threads','1','-i',str(path),'-map','0:a:0','-vn','-c:a','pcm_s16le','-f','hash','-hash','sha256','-'],text=True).strip()


def validate(config):
    width,height,fps=config['width'],config['height'],config['fps']; cursor=0
    assert width in (540,720,1080,2160) and height==width*16//9 and fps in (30,60)
    for seg in config['segments']:
        a,b=seg['interval']; sa,sb=seg['source_interval']
        if a!=cursor or not sa<=a<b<=sb or sb>45 or sa<0 or any(abs(t*fps-round(t*fps))>1e-9 for t in (a,b,sa,sb)):
            raise ValueError('missing, overlapping or non-grid section')
        cursor=b
    if cursor!=45: raise ValueError('full 45s timeline required')
    return width,height,fps


def assemble(config,out):
    w,h,fps=validate(config); segments=config['segments']; out=Path(out).resolve(); out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').unlink(missing_ok=True)
    source_hashes={}; expected=[]; inputs=[]; filters=[]; refs=[]
    audio=Path(config['audio']['path']).resolve()
    assert digest(audio)==config['audio']['sha256']
    astream=next(s for s in streams(audio)['streams'] if s['codec_type']=='audio')
    assert astream['codec_name']=='aac' and astream['sample_rate']=='48000' and astream['channels']==2 and abs(float(astream['duration'])-45)<.05
    audio_hash=decoded_audio(audio)
    for i,seg in enumerate(segments):
        source=Path(seg['path']).resolve(); sha=seg['sha256']; a,b=seg['interval']; sa,sb=seg['source_interval']
        if source not in source_hashes:
            assert digest(source)==sha
            v=next(s for s in streams(source)['streams'] if s['codec_type']=='video')
            assert (v['width'],v['height'],v['codec_name'],v['pix_fmt'])==(w,h,'h264','yuv420p')
            assert Fraction(v['r_frame_rate'])==fps and Fraction(v['avg_frame_rate'])==fps
            assert int(v['nb_frames'])==round((sb-sa)*fps)
            hashes=frame_hashes(source,'yuv420p'); assert len(hashes)==round((sb-sa)*fps)
            source_hashes[source]=(sha,sa,sb,hashes)
        old_sha,old_sa,old_sb,hashes=source_hashes[source]; assert (old_sha,old_sa,old_sb)==(sha,sa,sb)
        first,last=round((a-sa)*fps),round((b-sa)*fps); expected.extend(hashes[first:last]); refs.append({'interval':[a,b],'sha256':sha,'source_frame_range':[first,last],'backend':seg['backend']})
        inputs+=['-threads','2','-i',str(source)]
        filters.append(f'[{i}:v]trim=start_frame={first}:end_frame={last},setpts=PTS-STARTPTS[v{i}]')
        print(f'checked source section {a}-{b}: {last-first} frames',flush=True)
    assert len(expected)==45*fps
    filters.append(''.join(f'[v{i}]' for i in range(len(segments)))+f'concat=n={len(segments)}:v=1:a=0,settb=1/{fps},setpts=N,split=2[video][audit]')
    with tempfile.TemporaryDirectory(dir=out,prefix='splice-') as d:
        target=Path(d)/'preview.mp4'; check=Path(d)/'preencode.md5'
        cmd=['ffmpeg','-y','-v','error','-xerror',*inputs,'-threads','1','-i',str(audio),'-filter_complex_threads','1','-filter_complex',';'.join(filters),'-map','[video]','-map',f'{len(segments)}:a:0','-c:v','libx264','-threads','2','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-movflags','+faststart',str(target),'-map','[audit]','-an','-c:v','rawvideo','-threads','1','-pix_fmt','yuv420p','-f','framemd5',str(check)]
        subprocess.run(cmd,check=True)
        actual=[line.rsplit(',',1)[-1].strip() for line in check.read_text().splitlines() if line and not line.startswith('#')]
        assert actual==expected, 'pre-encode pixels or frame order changed'
        assert decoded_audio(target)==audio_hash, 'audio changed'
        result=audit(target,w,fps,0,45)
        check.replace(out/'preencode.md5'); target.replace(out/'preview.mp4')
    result.update(status='HYBRID_PREVIEW_CHECKS_PASS',width=w,height=h,fps=fps,segments=refs,preencode_pixels_match=True,preencode_sequence_sha256=hashlib.sha256(('\n'.join(expected)+'\n').encode()).hexdigest(),audio_decoded_hash=audio_hash,video_reencoded=True,physical_phone='NOT_RUN',formal_master='NOT_RUN')
    (out/'report.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2),flush=True)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('config'); p.add_argument('out'); a=p.parse_args(); assemble(json.loads(Path(a.config).read_text()),a.out)
