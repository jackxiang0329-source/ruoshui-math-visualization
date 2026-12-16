"""Regression tests for recorded coverage vs actual archive availability."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from engine.qa_segments import audit


def receipt(name, a, b, payload=b'good'):
    return {'interval': [a, b], 'frames': (b-a)*60, 'path': name,
            'bytes': len(payload), 'sha256': hashlib.sha256(payload).hexdigest()}


def manifest(sections):
    spec = {'width': 2160, 'height': 3840, 'fps': 60}
    return {'target': {**spec, 'duration_seconds': 5},
            'parts': {**spec, 'sections': sections}}


class ArchiveCoverageTests(unittest.TestCase):
    def test_record_only_does_not_assert_archive_state(self):
        result = audit(manifest([receipt('a.mp4', 0, 1)]), ['parts'])
        self.assertEqual(result['recorded_frames'], 60)
        self.assertEqual(result['recorded_gap_frames'], 240)
        self.assertIsNone(result['archive_recovery_required'])
        self.assertIsNone(result['archive_unverified_recorded_frames'])
        self.assertFalse(result['archive_coverage_complete'])

    def test_archive_recovery_separate_from_render_plan(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root)
            (p/'ok.mp4').write_bytes(b'good')
            (p/'bad.mp4').write_bytes(b'bad!')
            (p/'short.mp4').write_bytes(b'x')
            rows = [receipt(name, i, i+1) for i, name in enumerate(
                ('ok.mp4', 'bad.mp4', 'short.mp4', 'missing.mp4'))]
            result = audit(manifest(rows), ['parts'], root)
            self.assertEqual(result['recorded_frames'], 240)
            self.assertEqual(result['archive_hash_matched_frames'], 60)
            self.assertEqual(result['archive_unverified_recorded_frames'], 180)
            self.assertEqual(result['recorded_gap_frames'], 60)
            self.assertEqual(result['render_plan_frames'], [[240, 300]])
            self.assertEqual([s['archive'] for s in result['archive_recovery_required']],
                             ['HASH_MISMATCH', 'SIZE_MISMATCH', 'MISSING'])

    def test_complete_record_is_not_complete_archive(self):
        with tempfile.TemporaryDirectory() as root:
            m = manifest([receipt('a.mp4', 0, 5)])
            result = audit(m, ['parts'], root)
            self.assertTrue(result['recorded_coverage_complete'])
            self.assertFalse(result['archive_coverage_complete'])
            self.assertEqual(result['archive_unverified_recorded_frames'], 300)
            self.assertEqual(result['render_plan_frames'], [])
            (Path(root)/'a.mp4').write_bytes(b'good')
            result = audit(m, ['parts'], root)
            self.assertTrue(result['archive_coverage_complete'])
            self.assertEqual(result['archive_recovery_required'], [])
            self.assertEqual(result['archive_unverified_recorded_frames'], 0)

    def test_strict_cli_requires_full_hash_matched_archive(self):
        with tempfile.TemporaryDirectory() as root:
            p = Path(root)
            f = p/'manifest.json'
            cmd = [sys.executable, '-m', 'engine.qa_segments', str(f), '--groups', 'parts']
            f.write_text(json.dumps(manifest([receipt('a.mp4', 0, 1)])))
            (p/'a.mp4').write_bytes(b'good')
            def run(*args):
                return subprocess.run(cmd+list(args), capture_output=True, text=True)
            self.assertEqual(run('--require-complete').returncode, 2)
            self.assertEqual(run('--root', root).returncode, 0)
            strict = run('--root', root, '--require-complete')
            self.assertEqual(strict.returncode, 1)
            self.assertEqual(json.loads(strict.stdout)['recorded_gap_frames'], 240)
            f.write_text(json.dumps(manifest([receipt('a.mp4', 0, 5)])))
            self.assertEqual(run('--root', root, '--require-complete').returncode, 0)
            (p/'a.mp4').write_bytes(b'bad!')
            self.assertEqual(run('--root', root, '--require-complete').returncode, 1)

    def test_invalid_intervals_and_paths_rejected(self):
        with self.assertRaises(ValueError):
            audit(manifest([receipt('a.mp4', 0, 2), receipt('b.mp4', 1, 3)]), ['parts'])
        with self.assertRaises(ValueError):
            audit(manifest([receipt('../a.mp4', 0, 1)]), ['parts'])


if __name__ == '__main__':
    unittest.main()
