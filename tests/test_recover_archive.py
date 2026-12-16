"""Exercise non-destructive archive recovery using small byte fixtures."""
import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from engine.recover_archive import recover


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.root = self.base / 'archive'
        self.source = self.base / 'source'
        self.source.mkdir()
        self.payload = b'original media'
        spec = {'width': 2160, 'height': 3840, 'fps': 60}
        sha = hashlib.sha256(self.payload).hexdigest()
        self.receipt = {'path': 'canonical/preview.mp4', 'interval': [0, 1], 'frames': 60,
                        'bytes': len(self.payload), 'sha256': sha}
        self.manifest = {'target': {**spec, 'duration_seconds': 1}, 'parts': {**spec, 'sections': [self.receipt]}}
        self.report = json.dumps({**spec, 'source_interval': [0, 1], 'frames': 60, 'sha256': sha}).encode()
        (self.source / 'renamed.mp4').write_bytes(self.payload)
        (self.source / 'report.json').write_bytes(self.report)

    def run_recovery(self, apply=False, source=None):
        return recover(self.manifest, ['parts'], self.root, [source or self.source], apply)

    def test_dry_run_no_writes(self):
        result = self.run_recovery()
        self.assertEqual(result['matches'][0]['media'], 'READY_TO_RESTORE')
        self.assertFalse(self.root.exists())
        self.assertFalse(result['join_preflight_ready'])

    def test_restore_renamed_media_and_idempotent_repeat(self):
        result = self.run_recovery(True)
        self.assertTrue(result['join_preflight_ready'])
        self.assertEqual(result['after_frames'], 60)
        self.assertEqual((self.root / self.receipt['path']).read_bytes(), self.payload)
        self.assertEqual(self.run_recovery(True)['matches'][0]['media'], 'ALREADY_MATCHED')

    def test_zip_paths_not_extracted(self):
        zpath = self.base / 'source.zip'
        with zipfile.ZipFile(zpath, 'w') as z:
            z.writestr('../outside/renamed.mp4', self.payload)
            z.writestr('../outside/report.json', self.report)
        self.assertTrue(self.run_recovery(True, zpath)['join_preflight_ready'])
        self.assertFalse((self.base / 'outside').exists())

    def test_wrong_hash_rejected(self):
        (self.source / 'renamed.mp4').write_bytes(b'x' * len(self.payload))
        self.assertEqual(self.run_recovery(True)['matches'], [])
        self.assertFalse(self.root.exists())

    def test_conflict_preserved(self):
        dest = self.root / self.receipt['path']
        dest.parent.mkdir(parents=True)
        dest.write_bytes(b'other')
        self.assertEqual(self.run_recovery(True)['matches'][0]['media'], 'CONFLICT_NOT_OVERWRITTEN')
        self.assertEqual(dest.read_bytes(), b'other')

    def test_wrong_report_does_not_claim_ready(self):
        (self.source / 'report.json').write_bytes(b'{}')
        result = self.run_recovery(True)
        self.assertEqual(result['after_frames'], 60)
        self.assertFalse(result['join_preflight_ready'])
        self.assertFalse((self.root / 'canonical/report.json').exists())

    def test_report_conflict_preserved(self):
        dest = self.root / 'canonical/report.json'
        dest.parent.mkdir(parents=True)
        dest.write_bytes(b'{}')
        result = self.run_recovery(True)
        self.assertEqual(result['matches'][0]['report'], 'CONFLICT_NOT_OVERWRITTEN')
        self.assertFalse(result['join_preflight_ready'])
        self.assertEqual(dest.read_bytes(), b'{}')


if __name__ == '__main__':
    unittest.main()
