"""Manifest-bound full-length join preflight (no media decode)."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from engine.qa_segments import join_folders


class ManifestJoinTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.spec = {'width': 2160, 'height': 3840, 'fps': 60}
        self.sections = []
        for name, a, b in [('later', 3, 5), ('earlier', 0, 3)]:
            folder = self.root / name
            folder.mkdir()
            payload = name.encode()
            (folder / 'preview.mp4').write_bytes(payload)
            sha = hashlib.sha256(payload).hexdigest()
            self.sections.append({'path': f'{name}/preview.mp4', 'interval': [a, b],
                                  'frames': (b-a)*60, 'bytes': len(payload), 'sha256': sha})
            (folder / 'report.json').write_text(json.dumps({**self.spec, 'source_interval': [a, b],
                                                           'frames': (b-a)*60, 'sha256': sha}))
        self.manifest = {'target': {**self.spec, 'duration_seconds': 5},
                         'parts': {**self.spec, 'sections': self.sections}}

    def run_gate(self):
        return join_folders(self.manifest, ['parts'], self.root)

    def mutate_report(self, **fields):
        path = self.root / 'earlier/report.json'
        report = json.loads(path.read_text())
        path.write_text(json.dumps({**report, **fields}))

    def test_sorted_by_timeline_not_manifest_order(self):
        self.assertEqual(self.run_gate(), [self.root / 'earlier', self.root / 'later'])

    def test_missing_archive_rejected(self):
        (self.root / 'earlier/preview.mp4').unlink()
        with self.assertRaisesRegex(ValueError, 'archive incomplete'):
            self.run_gate()

    def test_gap_rejected(self):
        self.sections.pop()
        with self.assertRaisesRegex(ValueError, 'archive incomplete'):
            self.run_gate()

    def test_corrupt_media_even_if_local_report_changed(self):
        bad = b'corrupt'
        (self.root / 'earlier/preview.mp4').write_bytes(bad)
        self.mutate_report(sha256=hashlib.sha256(bad).hexdigest())
        with self.assertRaisesRegex(ValueError, 'archive incomplete'):
            self.run_gate()

    def test_report_interval_mismatch_rejected(self):
        self.mutate_report(source_interval=[1, 4])
        with self.assertRaisesRegex(ValueError, 'report disagrees'):
            self.run_gate()

    def test_report_hash_mismatch_rejected(self):
        self.mutate_report(sha256='0'*64)
        with self.assertRaisesRegex(ValueError, 'report disagrees'):
            self.run_gate()

    def test_report_spec_mismatch_rejected(self):
        self.mutate_report(width=1080)
        with self.assertRaisesRegex(ValueError, 'report disagrees'):
            self.run_gate()

    def test_missing_report_rejected(self):
        (self.root / 'earlier/report.json').unlink()
        with self.assertRaisesRegex(ValueError, 'missing or unsafe report'):
            self.run_gate()


if __name__ == '__main__':
    unittest.main()
