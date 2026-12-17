"""Join adjacent H.264 previews without video re-encoding; encode one continuous score."""
import argparse
import hashlib
import json
import subprocess
import tempfile
import wave
from fractions import Fraction
from pathlib import Path

from engine.join_alpha import digest, frame_hashes, sequence_digest
from engine.color_pipeline import assert_metadata
from engine.qa_story import audit
from engine.qa_segments import join_folders


def video_info(path):
    j = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    return next(s for s in j['streams'] if s['codec_type']=='video')


def check_video(path, width, fps, count):
    v = video_info(path)
    if (v['width'],v['height'],v['codec_name'],v['pix_fmt'],int(v['nb_frames'])) != (width,width*16//9,'h264','yuv420p',count):
        raise ValueError('video specification mismatch')
    if Fraction(v['avg_frame_rate']) != fps or Fraction(v['r_frame_rate']) != fps:
        raise ValueError('frame rate mismatch')
    assert_metadata(v)
    j = json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_frames','-show_entries','frame=best_effort_timestamp','-of','json',str(path)]))
    stamps = [int(f['best_effort_timestamp']) for f in j['frames']]
    tick = Fraction(v['time_base'])
    if len(stamps)!=count or any(t*tick!=Fraction(i,fps) for i,t in enumerate(stamps)):
        raise ValueError('video PTS is not the exact zero-based frame grid')



def check_audio(path, samples):
    j = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))
    streams = j['streams']
    if sorted(s['codec_type'] for s in streams) != ['audio','video']:
        raise ValueError('expected exactly one video and one audio stream')
    a = next(s for s in streams if s['codec_type']=='audio')
    if (a['codec_name'],a['sample_rate'],a['channels']) != ('aac','48000',2):
        raise ValueError('audio delivery specification mismatch')
    tick = Fraction(a['time_base'])
    if int(a['start_pts'])*tick != 0 or int(a['duration_ts'])*tick != Fraction(samples,48000):
        raise ValueError('audio track timing differs from source sample interval')
    return {'start_pts':int(a['start_pts']),'duration_ts':int(a['duration_ts']),
            'time_base':str(tick),'expected_pcm_samples':samples,
            'scope':'muxed track timestamps; decoded AAC may contain tail padding'}

def common_render_identity(reports):
    """Do not splice Blender and legacy VTK or incompatible Blender jobs."""
    identities=[r.get('render_identity') for r in reports]
    if any(x is not None for x in identities):
        if any(x is None or x!=identities[0] for x in identities):
            raise ValueError('mixed render identities; render a homogeneous timeline')
        return identities[0]
    return None


def join(folders, score, out, gain_db=10.4, provenance=None):
    folders = [Path(p).resolve() for p in folders]
    out = Path(out).resolve(); score = Path(score).resolve()
    if not folders or len(set(folders))!=len(folders) or out in folders:
        raise ValueError('missing or duplicate inputs, or output aliases input')
    reports = [json.loads((p/'report.json').read_text()) for p in folders]
    identity=common_render_identity(reports)
    w,fps = reports[0]['width'],reports[0]['fps']
    if w not in (540,720,1080,2160) or fps not in (30,60):
        raise ValueError('unsupported native specification')
    start = cursor = Fraction(str(reports[0]['source_interval'][0]))
    expected = []; refs = []
    for p,r in zip(folders,reports):
        a,b = map(lambda x: Fraction(str(x)),r['source_interval'])
        n = (b-a)*fps
        if a!=cursor or not 0<=a<b<=45 or (a*fps).denominator!=1 or n.denominator!=1 or r['frames']!=n:
            raise ValueError('gap, overlap or invalid frame count')
        if (r['width'],r['height'],r['fps'])!=(w,w*16//9,fps):
            raise ValueError('mixed render specification')
        if digest(p/'preview.mp4')!=r['sha256']:
            raise ValueError('source file hash mismatch')
        refs.append({'interval':[float(a),float(b)],'sha256':r['sha256'],'frames':int(n)})
        cursor=b
    end=cursor; count=int((end-start)*fps)
    with wave.open(str(score),'rb') as wav:
        rate=wav.getframerate()
        if (rate,wav.getnchannels(),wav.getsampwidth(),wav.getnframes())!=(48000,2,2,45*48000):
            raise ValueError('expected full 45s 48kHz stereo PCM16 source')
    a,b=start*rate,end*rate
    if a.denominator!=1 or b.denominator!=1:
        raise ValueError('interval not on audio sample grid')
    out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out,prefix='join-') as td:
        tmp=Path(td); listing=[]
        for i,(p,r) in enumerate(zip(folders,reports)):
            source=p/'preview.mp4'; n=r['frames']
            check_video(source,w,fps,n)
            hashes=frame_hashes(source,'yuv420p')
            if len(hashes)!=n: raise ValueError('source decoded frame count mismatch')
            expected.extend(hashes)
            silent=tmp/f'{i:04}.mp4'
            subprocess.run(['ffmpeg','-y','-v','error','-xerror','-i',str(source),'-map','0:v:0','-c:v','copy',str(silent)],check=True)
            listing.append(f"file '{silent.name}'\nduration {n/fps:.9f}\n")
        playlist=tmp/'inputs.txt'; playlist.write_text(''.join(listing))
        target=tmp/'preview.mp4'
        subprocess.run(['ffmpeg','-y','-v','error','-xerror','-f','concat','-safe','0','-i',str(playlist),'-i',str(score),'-map','0:v:0','-map','1:a:0','-c:v','copy','-af',f'atrim=start_sample={int(a)}:end_sample={int(b)},asetpts=PTS-STARTPTS,volume={gain_db}dB','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)],check=True)
        check_video(target,w,fps,count)
        audio_timing=check_audio(target,int(b-a))
        if frame_hashes(target,'yuv420p')!=expected:
            raise ValueError('decoded output frame sequence differs')
        result=audit(target,w,fps,float(start),float(end))
        result.update(status='JOINED_PREVIEW_CHECKS_PASS',segments=refs,video_reencoded=False,video_pts_grid_exact=True,decoded_sequence_sha256=sequence_digest(expected),score_sha256=digest(score),source_audio_samples=[int(a),int(b)],continuous_audio_encoded_once=True,audio_track_timing=audio_timing,physical_phone='NOT_RUN',formal_master='NOT_RUN')
        if provenance is not None:
            result['manifest_preflight'] = provenance
        if identity is not None:
            result['render_identity'] = identity
        target.replace(out/'preview.mp4')
    pending=out/'report.json.tmp'; pending.write_text(json.dumps(result,indent=2)+'\n'); pending.replace(out/'report.json')
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--score', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--gain-db', type=float, default=10.4)
    p.add_argument('--manifest', type=Path, help='Require a complete manifest-bound archive')
    p.add_argument('--groups', nargs='+')
    p.add_argument('--root', type=Path)
    p.add_argument('folders', nargs='*')
    a = p.parse_args()
    if a.manifest is not None:
        if a.folders or a.groups is None or a.root is None:
            p.error('--manifest requires --groups and --root, without positional folders')
        raw = a.manifest.read_bytes()
        folders = join_folders(json.loads(raw), a.groups, a.root)
        provenance = {'manifest_sha256': hashlib.sha256(raw).hexdigest(), 'groups': a.groups,
                      'archive_preflight': 'COMPLETE_HASH_MATCHED'}
    else:
        if not a.folders or a.groups is not None or a.root is not None:
            p.error('provide folders or --manifest with --groups and --root')
        folders, provenance = a.folders, None
    print(json.dumps(join(folders, a.score, a.out, a.gain_db, provenance), indent=2))


if __name__ == '__main__':
    main()
