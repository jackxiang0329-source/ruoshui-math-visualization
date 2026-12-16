"""Locate and restore manifest-pinned preview media from folders or ZIPs."""
import argparse
import hashlib
import json
import os
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

from engine.qa_segments import audit, frame, join_folders


def candidates(source, sizes):
    source = Path(source)
    if source.is_dir():
        for p in sorted(source.rglob('*.mp4')):
            if p.is_symlink() or not p.is_file() or p.stat().st_size not in sizes:
                continue
            report = p.with_name('report.json')
            raw = report.read_bytes() if report.is_file() and not report.is_symlink() and report.stat().st_size <= 2_000_000 else None
            yield str(p), p.read_bytes(), raw
    else:
        with zipfile.ZipFile(source) as z:
            for entry in z.infolist():
                p = PurePosixPath(entry.filename)
                if entry.is_dir() or p.suffix.lower() != '.mp4' or entry.file_size not in sizes:
                    continue
                try:
                    report = z.getinfo(str(p.with_name('report.json')))
                    raw = z.read(report) if report.file_size <= 2_000_000 else None
                except KeyError:
                    raw = None
                # Read members by identity; never extract paths supplied by a ZIP.
                yield f'{source}!{entry.filename}', z.read(entry), raw


def report_matches(raw, receipt, target):
    if raw is None:
        return False
    try:
        r = json.loads(raw)
        fps = target['fps']
        return (type(r['frames']) is int and r['frames'] == receipt['frames']
                and [frame(t, fps) for t in r['source_interval']] == [frame(t, fps) for t in receipt['interval']]
                and all(r[k] == target[k] for k in ('width', 'height', 'fps'))
                and r['sha256'] == receipt['sha256'])
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
        return False


def place(root, relative, data, apply):
    dest = root / relative
    if not dest.resolve().is_relative_to(root) or dest.is_symlink():
        raise ValueError(f'unsafe destination: {relative}')
    if dest.exists():
        return 'ALREADY_MATCHED' if dest.is_file() and dest.read_bytes() == data else 'CONFLICT_NOT_OVERWRITTEN'
    if not apply:
        return 'READY_TO_RESTORE'
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as f:
        temp = Path(f.name)
        f.write(data)
    try:
        try:
            os.link(temp, dest)  # Atomic, fails rather than replacing any existing file.
        except FileExistsError:
            return 'CONFLICT_NOT_OVERWRITTEN'
    finally:
        temp.unlink(missing_ok=True)
    return 'RESTORED'


def recover(manifest, keys, root, sources, apply=False):
    root = Path(root).resolve()
    before = audit(manifest, keys, root)
    receipts = [s for key in keys for s in manifest[key]['sections']]
    index = {}
    for s in receipts:
        index.setdefault((s['bytes'], s['sha256']), []).append(s)
    matches = []
    for source in sources:
        for name, media, raw in candidates(source, {s['bytes'] for s in receipts}):
            for s in index.get((len(media), hashlib.sha256(media).hexdigest()), []):
                path = Path(s['path'])
                if path.name != 'preview.mp4':
                    raise ValueError(f'expected preview.mp4: {path}')
                video = place(root, path, media, apply)
                report = 'NO_MATCHING_SOURCE_REPORT'
                if report_matches(raw, s, manifest['target']):
                    report = place(root, path.parent / 'report.json', raw, apply)
                matches.append({'source': name, 'path': str(path), 'media': video, 'report': report})
    after = audit(manifest, keys, root)
    try:
        join_folders(manifest, keys, root)
        ready, blocker = True, None
    except (ValueError, OSError, KeyError, TypeError) as exc:
        ready, blocker = False, str(exc)
    return {'mode': 'APPLY' if apply else 'DRY_RUN', 'matches': matches,
            'before_frames': before['archive_hash_matched_frames'],
            'after_frames': after['archive_hash_matched_frames'],
            'target_frames': after['target_frames'], 'join_preflight_ready': ready,
            'blocker': blocker, 'remaining': after['archive_recovery_required'],
            'scope': 'Archive recovery only; not media decode or formal master approval.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest', type=Path)
    p.add_argument('--groups', nargs='+', required=True)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--source', type=Path, action='append', required=True)
    p.add_argument('--apply', action='store_true')
    a = p.parse_args()
    result = recover(json.loads(a.manifest.read_text(encoding='utf-8')), a.groups, a.root, a.source, a.apply)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['join_preflight_ready'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
