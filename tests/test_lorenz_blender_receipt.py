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
