import copy
import unittest
from engine.compose_lorenz_blender import validate_receipt
from engine.lorenz_timeline import frame_state


class BlenderReceiptTests(unittest.TestCase):
    def setUp(self):
        self.r={'status':'GEOMETRY_ONLY','backend':'Blender Cycles','trajectory_sha256':'fixture',
                'width':540,'height':960,'fps':60,'frames':[]}
        for f in (1260,1261):
            shot,model,sample=frame_state(f,60,.005,7001)
            self.r['frames'].append(dict(frame=f,shot=shot,model_time=model,sample=sample,path=f'geometry_{f:04}.png'))

    def test_accept_exact_frame_clock(self):
        self.assertEqual(validate_receipt(self.r,'fixture',7001),(540,960,60,[1260,1261]))

    def test_reject_wrong_sample_and_model_time(self):
        for field in ('sample','model_time','shot'):
            with self.subTest(field=field):
                r=copy.deepcopy(self.r); r['frames'][0][field]+=1
                with self.assertRaises(ValueError): validate_receipt(r,'fixture',7001)

    def test_reject_wrong_hash_or_path(self):
        with self.assertRaises(ValueError): validate_receipt(self.r,'different',7001)
        self.r['frames'][0]['path']='../geometry_1260.png'
        with self.assertRaises(ValueError): validate_receipt(self.r,'fixture',7001)

    def test_reject_duplicate_or_unsorted_frames(self):
        for records in ([self.r['frames'][0]]*2,list(reversed(self.r['frames']))):
            r=copy.deepcopy(self.r); r['frames']=records
            with self.assertRaises(ValueError): validate_receipt(r,'fixture',7001)


class BlenderJoinIdentityTests(unittest.TestCase):
    def test_legacy_unlabelled_reports_still_allowed(self):
        from engine.join_preview import common_render_identity
        self.assertIsNone(common_render_identity([{},{}]))

    def test_homogeneous_blender_identity(self):
        from engine.join_preview import common_render_identity
        a={'backend':'Blender Cycles','samples':32}
        self.assertEqual(common_render_identity([{'render_identity':a},{'render_identity':a}]),a)

    def test_reject_backend_mix_and_settings_mix(self):
        from engine.join_preview import common_render_identity
        a={'render_identity':{'backend':'Blender Cycles','samples':32}}
        for b in ({},{'render_identity':{'backend':'Blender Cycles','samples':16}}):
            with self.assertRaises(ValueError):
                common_render_identity([a,b])


class JobBindingTests(unittest.TestCase):
    def test_require_exact_job_and_complete_checkpoint(self):
        import json
        import tempfile
        from pathlib import Path
        from engine.compose_lorenz_blender import validate_checkpoint
        from engine.frame_checkpoint import digest
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            job={'backend':'Blender Cycles','blender':'4.3.2','width':540,'height':960,'fps':60,
                 'samples':16,'border':True,'trajectory_sha256':'fixture','frames':[1,2]}
            (p/'job.json').write_text(json.dumps(job))
            sha=digest(p/'job.json')
            records=[{'frame':1},{'frame':2}]
            receipt={**job,'frames':records,'job_sha256':sha}
            (p/'checkpoint.json').write_text(json.dumps({'job_sha256':sha,'records':records}))
            self.assertEqual(validate_checkpoint(p,receipt,[1,2]),{k:v for k,v in job.items() if k!='frames'})
            with self.assertRaises(ValueError): validate_checkpoint(p,receipt,[1])
            with self.assertRaises(ValueError): validate_checkpoint(p,{**receipt,'samples':32},[1,2])
            with self.assertRaises(ValueError): validate_checkpoint(p,{'frames':records},[1,2])
            (p/'checkpoint.json').write_text(json.dumps({'job_sha256':sha,'records':records[:1]}))
            with self.assertRaises(ValueError): validate_checkpoint(p,receipt,[1,2])
