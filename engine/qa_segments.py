"""Audit half-open render intervals and optionally verify archived media bytes."""
import argparse
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path


def frame(value, fps):
    n = Fraction(str(value)) * fps
    if n.denominator != 1:
        raise ValueError(f'off-grid time: {value}')
    return int(n)


def audit(manifest, keys, root=None, chunk_seconds=3):
    target = manifest['target']
    fps = target['fps']
    if type(fps) is not int or fps <= 0:
        raise ValueError('invalid fps')
    total = frame(target['duration_seconds'], fps)
    step = frame(chunk_seconds, fps)
    if total <= 0 or step <= 0:
        raise ValueError('invalid duration or chunk size')
    if not keys or len(set(keys)) != len(keys):
        raise ValueError('select distinct section groups')
    sections = []
    paths = set()
    root = Path(root).resolve() if root is not None else None
    for key in keys:
        group = manifest[key]
        if any(group[k] != target[k] for k in ('width', 'height', 'fps')):
            raise ValueError(f'incompatible media specification: {key}')
        for s in group['sections']:
            a, b = (frame(t, fps) for t in s['interval'])
            if not 0 <= a < b <= total or type(s['frames']) is not int or s['frames'] != b-a:
                raise ValueError(f'invalid interval or frame count: {s}')
            if not re.fullmatch(r'[0-9a-f]{64}', s['sha256']) or type(s['bytes']) is not int or s['bytes'] <= 0:
                raise ValueError('invalid media receipt')
            p = Path(s['path'])
            if p.is_absolute() or '..' in p.parts or p in paths:
                raise ValueError(f'unsafe or repeated path: {p}')
            paths.add(p)
            state = 'NOT_CHECKED'
            if root is not None:
                f = (root / p).resolve()
                if not f.is_relative_to(root):
                    raise ValueError(f'path escapes archive: {p}')
                if not f.is_file():
                    state = 'MISSING'
                elif f.stat().st_size != s['bytes']:
                    state = 'SIZE_MISMATCH'
                else:
                    with f.open('rb') as stream:
                        state = 'HASH_MATCH' if hashlib.file_digest(stream, 'sha256').hexdigest() == s['sha256'] else 'HASH_MISMATCH'
            sections.append({'frames': [a,b], 'path': str(p), 'archive': state})
    sections.sort(key=lambda s: s['frames'])
    cursor = 0
    gaps = []
    for s in sections:
        a,b = s['frames']
        if a < cursor:
            raise ValueError(f'overlapping frame intervals: {s}')
        if cursor < a:
            gaps.append([cursor,a])
        cursor = b
    if cursor < total:
        gaps.append([cursor,total])
    chunks = [[i,min(i+step,b)] for a,b in gaps for i in range(a,b,step)]
    recorded = sum(b-a for a,b in (s['frames'] for s in sections))
    verified = sum(b-a for s in sections if s['archive']=='HASH_MATCH' for a,b in [s['frames']])
    recovery = [s for s in sections if s['archive'] != 'HASH_MATCH'] if root is not None else None
    return {'fps': fps, 'target_frames': total, 'recorded_frames': recorded,
            'recorded_gap_frames': total-recorded, 'archive_hash_matched_frames': verified,
            'archive_check_requested': root is not None, 'sections': sections,
            'archive_recovery_required': recovery,
            'archive_unverified_recorded_frames': recorded-verified if root is not None else None,
            'gaps_frames': gaps, 'render_plan_frames': chunks,
            'render_plan_seconds': [[a/fps,b/fps] for a,b in chunks],
            'recorded_coverage_complete': not gaps,
            'archive_coverage_complete': root is not None and verified == total,
            'scope': 'Manifest intervals and optional file hashes only; no decode, seam, or final-master approval.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest', type=Path)
    p.add_argument('--groups', nargs='+', required=True)
    p.add_argument('--root', type=Path, help='Archive root; omit for record-only audit')
    p.add_argument('--chunk-seconds', default='3')
    p.add_argument('--require-complete', action='store_true',
                   help='Fail unless the entire timeline is covered by hash-matched originals; requires --root')
    a = p.parse_args()
    if a.require_complete and a.root is None:
        p.error('--require-complete requires --root')
    report = audit(json.loads(a.manifest.read_text(encoding='utf-8')), a.groups, a.root, a.chunk_seconds)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    if a.require_complete and not report['archive_coverage_complete']:
        return 1
    if a.root is not None and any(s['archive'] != 'HASH_MATCH' for s in report['sections']):
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
