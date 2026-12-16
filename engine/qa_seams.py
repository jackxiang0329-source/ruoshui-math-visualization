"""Measure decoded video and PCM continuity at adjacent render boundaries."""
import argparse
import json
import subprocess
from fractions import Fraction
from pathlib import Path

import numpy as np


def probe(path):
    data = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', str(path)]))
    video = next(s for s in data['streams'] if s['codec_type'] == 'video')
    audio = next(s for s in data['streams'] if s['codec_type'] == 'audio')
    fps = Fraction(video['avg_frame_rate'])
    if fps <= 0 or Fraction(video['r_frame_rate']) != fps:
        raise ValueError('inconsistent frame rate')
    return video, audio, fps, int(video['nb_frames'])


def edge_frames(path, index, fps, count=3):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-xerror', '-threads', '1',
        '-ss', f'{float(index/fps):.9f}', '-i', str(path), '-map', '0:v:0', '-an',
        '-filter_threads', '1', '-vf', 'scale=360:640,format=rgb24', '-frames:v', str(count),
        '-c:v', 'rawvideo', '-threads', '1', '-f', 'rawvideo', '-'])
    a = np.frombuffer(raw, np.uint8)
    if a.size != count*360*640*3:
        raise ValueError('incomplete edge-frame decode')
    return a.reshape(count,640,360,3)


def pcm(path, channels):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-xerror', '-i', str(path),
        '-map', '0:a:0', '-vn', '-c:a', 'pcm_f32le', '-f', 'f32le', '-'])
    a = np.frombuffer(raw, '<f4').reshape(-1, channels)
    if not np.isfinite(a).all():
        raise ValueError('nonfinite decoded PCM')
    return a


def audit(left, right, window=480):
    lv, la, fps, nl = probe(left)
    rv, ra, rfps, nr = probe(right)
    if fps != rfps or min(nl,nr) < 3 or any(lv[k] != rv[k] for k in ('width','height','pix_fmt','codec_name')):
        raise ValueError('incompatible video sections')
    if any(la[k] != ra[k] for k in ('sample_rate','channels','codec_name')):
        raise ValueError('incompatible audio sections')
    rate, channels = int(la['sample_rate']), int(la['channels'])
    expected = [Fraction(n*rate,1)/fps for n in (nl,nr)]
    if any(x.denominator != 1 for x in expected):
        raise ValueError('video boundary is not on the PCM sample grid')
    expected = [int(x) for x in expected]
    a,b = pcm(left,channels),pcm(right,channels)
    lengths = [len(a),len(b)]
    # AAC decoding may include trailing padding. Do not silently accept a short track.
    if any(not 0 <= n-e <= 1024 for n,e in zip(lengths,expected)):
        raise ValueError(f'unexpected decoded sample counts: {lengths}, expected {expected}')
    if not 2 <= window <= min(expected):
        raise ValueError('invalid PCM window')
    a,b = a[:expected[0]],b[:expected[1]]
    samples = np.concatenate((a[-window:],b[:window])).astype(np.float64)
    diffs = np.max(np.abs(np.diff(samples,axis=0)),axis=1)
    jump = float(diffs[window-1]); nearby = np.delete(diffs,window-1)
    rgb = np.concatenate((edge_frames(left,nl-3,fps),edge_frames(right,0,fps))).astype(np.int16)
    mae = np.mean(np.abs(np.diff(rgb,axis=0)),axis=(1,2,3)).tolist()
    return {'status':'MEASURED_NOT_FINAL_APPROVAL','video_frames':[nl,nr],
            'fps':str(fps),'video_boundary_mae':mae[2],'nearby_video_mae':mae[:2]+mae[3:],
            'rgb_proxy_size':[360,640],'audio_sample_rate':rate,'audio_channels':channels,
            'decoded_audio_samples':lengths,'expected_audio_samples':expected,
            'trimmed_trailing_samples':[n-e for n,e in zip(lengths,expected)],
            'audio_window_samples':window,'audio_boundary_jump':jump,
            'nearby_audio_jump_p95':float(np.percentile(nearby,95)),
            'nearby_audio_jump_max':float(nearby.max()),
            'scope':'Decoded RGB and PCM edge measurements, not a guarantee of gapless muxing, artistic continuity, or physical phone playback.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('left',type=Path); p.add_argument('right',type=Path)
    p.add_argument('--window',type=int,default=480)
    a=p.parse_args()
    print(json.dumps(audit(a.left,a.right,a.window),indent=2))


if __name__ == '__main__':
    main()
