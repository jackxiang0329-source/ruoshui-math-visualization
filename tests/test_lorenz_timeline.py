"""Check all global frame states and segment boundaries, without rendering libraries."""
import unittest

from engine.lorenz_timeline import DURATION, SHOTS, frame_state


class LorenzTimelineTests(unittest.TestCase):
    def test_storyboard_intervals(self):
        self.assertEqual([(s[0], s[1], s[2], s[3], s[4]) for s in SHOTS],
                         [(0, 3, 19, 23, 2), (3, 9, 0, 4, 0),
                          (9, 15, 4, 10, 1), (15, 33, 10, 28, 2),
                          (33, 42, 28, 35, 2), (42, 45, 35, 35, 2)])
        self.assertEqual(DURATION, 45)
        for a, b in zip(SHOTS[1:], SHOTS[2:]):
            self.assertEqual(a[3], b[2])

    def test_every_frame_matches_legacy_sampler(self):
        for fps in (30, 60):
            for f in range(45 * fps):
                t = f / fps
                j = next(i for i, s in enumerate(SHOTS) if s[0] <= t < s[1])
                s = SHOTS[j]
                u = (t - s[0]) / (s[1] - s[0])
                model = s[2] + (s[3] - s[2]) * u
                n = min(7000, round(model / .005))
                self.assertEqual(frame_state(f, fps, .005, 7001), (j, model, n))
                self.assertLessEqual(abs(n * .005 - model), .0025 + 1e-12)

    def test_cut_and_final_hold(self):
        self.assertEqual(frame_state(180, 60, .005, 7001), (1, 0., 0))
        self.assertEqual(frame_state(540, 60, .005, 7001), (2, 4., 800))
        self.assertEqual(frame_state(900, 60, .005, 7001), (3, 10., 2000))
        self.assertEqual(frame_state(1080, 60, .005, 7001), (3, 13., 2600))
        self.assertEqual(frame_state(2520, 60, .005, 7001), (5, 35., 7000))
        self.assertEqual(frame_state(2699, 60, .005, 7001), (5, 35., 7000))

    def test_invalid_inputs(self):
        for args in ((-1, 60, .005, 7001), (2700, 60, .005, 7001),
                     (0, 24, .005, 7001), (0, 60, 0, 7001),
                     (0, 60, .005, 7000), (0, 60, float('nan'), 7001),
                     (0., 60, .005, 7001)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                frame_state(*args)


if __name__ == '__main__':
    unittest.main()
