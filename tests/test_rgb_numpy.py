import unittest
import numpy as np
from engine.color_pipeline import LUT,encode_rgb709,selftest
from engine.qa_story import bright_bbox


class RGBTests(unittest.TestCase):
    def test_lut_all_codes_all_channels(self):
        rgb=np.arange(768,dtype=np.int64).reshape(16,16,3).astype(np.uint8)
        for c in range(3):
            np.testing.assert_array_equal(encode_rgb709(rgb)[:,:,c],LUT[rgb[:,:,c]])
        self.assertEqual(selftest()['status'],'PASS_DISPLAY_REFERRED_COLOR_PATCHES')

    def test_bright_bbox_inclusive_any_channel(self):
        im=np.full((8,9,3),75,dtype=np.uint8)
        with self.assertRaises(ValueError): bright_bbox(im)
        im[2,7,0]=76; im[5,1,2]=255
        self.assertEqual(bright_bbox(im),(1,7,2,5))
