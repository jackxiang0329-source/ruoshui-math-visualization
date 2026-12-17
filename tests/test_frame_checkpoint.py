import json
import tempfile
import unittest
from pathlib import Path
from PIL import Image
from engine.frame_checkpoint import FrameCheckpoint,digest,png_header


class FrameCheckpointTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)
        self.job={'width':4,'height':8,'frames':[4,5],'seed':21}
        self.states={4:(3,.25,50),5:(3,.30,60)}

    def open(self,job=None):
        return FrameCheckpoint(self.folder,job or self.job,self.states)

    def write(self,c,f,mode='RGBA',size=(4,8)):
        p=c.path(f)
        Image.new(mode,size).save(p)
        shot,mt,sample=self.states[f]
        return dict(frame=f,shot=shot,model_time=mt,sample=sample,path=p.name,sha256=digest(p),seconds=1)

    def test_partial_then_resume_and_finish(self):
        c=self.open()
        first=self.write(c,4); c.add(first)
        with self.assertRaises(ValueError): c.finish({'status':'GEOMETRY_ONLY'})
        self.assertFalse(c.report.exists())
        c=self.open(); self.assertEqual(c.reused,1)
        self.assertEqual(c.ordered,[first])
        c.add(self.write(c,5)); c.finish({'status':'GEOMETRY_ONLY'})
        self.assertEqual(self.open().reused,2)

    def test_job_change_rejected(self):
        self.open()
        with self.assertRaises(ValueError): self.open(dict(self.job,seed=22))

    def test_corrupt_png_rejected(self):
        c=self.open(); c.add(self.write(c,4))
        c.path(4).write_bytes(b'corrupt')
        with self.assertRaises(ValueError): self.open()

    def test_tampered_state_rejected(self):
        c=self.open(); row=self.write(c,4); row['sample']+=1
        with self.assertRaises(ValueError): c.add(row)

    def test_unbound_png_preserved_then_regenerated(self):
        c=self.open(); row=self.write(c,4)
        c=self.open()
        self.assertEqual(c.reused,0); self.assertFalse(c.path(4).exists())
        self.assertEqual(digest(self.folder/c.orphans[0]),row['sha256'])
        c.add(self.write(c,4)); self.assertEqual(self.open().reused,1)

    def test_unbound_old_folder_rejected(self):
        Image.new('RGBA',(4,8)).save(self.folder/'geometry_0004.png')
        with self.assertRaises(ValueError): self.open()
        self.assertTrue((self.folder/'geometry_0004.png').exists())

    def test_wrong_dimensions_or_mode_rejected(self):
        c=self.open()
        for mode,size in [('RGB',(4,8)),('RGBA',(8,4))]:
            row=self.write(c,4,mode,size)
            with self.assertRaises(ValueError): c.add(row)

    def test_duplicate_frame_rejected(self):
        c=self.open(); row=self.write(c,4); c.add(row)
        with self.assertRaises(ValueError): c.add(row)

    def test_job_hash_tampering_rejected(self):
        c=self.open(); c.add(self.write(c,4))
        j=json.loads(c.progress.read_text()); j['job_sha256']='bad'
        c.progress.write_text(json.dumps(j))
        with self.assertRaises(ValueError): self.open()
