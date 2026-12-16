"""Independently check both short-horizon paths and the displayed log-distance."""
import unittest

import numpy as np
from scipy.integrate import solve_ivp

from engine.lorenz import DT, INITIAL, integrate, rhs


class LorenzDistanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.end = 8.0
        cls.refs = [solve_ivp(lambda t, y: rhs(y), [0, cls.end], q,
                              method='DOP853', rtol=2e-13, atol=2e-14,
                              dense_output=True) for q in INITIAL]
        if not all(r.success for r in cls.refs):
            raise RuntimeError('independent reference solve failed')

    def compare(self, step):
        t = np.linspace(0, self.end, round(self.end / step) + 1)
        ref = np.stack([r.sol(t).T for r in self.refs], axis=1)
        paths = integrate(INITIAL, step, self.end)
        d = np.linalg.norm(paths[:, 0] - paths[:, 1], axis=1)
        dref = np.linalg.norm(ref[:, 0] - ref[:, 1], axis=1)
        self.assertTrue(np.all(np.isfinite(d) & (d > 0)))
        self.assertTrue(np.all(np.isfinite(dref) & (dref > 0)))
        return (np.max(np.linalg.norm(paths-ref, axis=2), axis=0),
                float(np.max(np.abs(np.log10(d)-np.log10(dref)))))

    def test_both_production_step_paths(self):
        errors, log_error = self.compare(DT)
        self.assertTrue(np.all(errors < .002), errors)
        self.assertLess(log_error, 5e-6)
        print('short-horizon state errors:', errors.tolist(),
              'log10-distance error:', log_error)

    def test_displayed_log_distance_convergence(self):
        steps = (.02, .01, .005, .0025)
        errors = [self.compare(h)[1] for h in steps]
        self.assertTrue(all(0 < b < a / 8 for a, b in zip(errors, errors[1:])), errors)
        print('short-horizon log10-distance errors:', errors)
        # No assertion of pointwise accuracy beyond t=8, or of a Lyapunov exponent.


if __name__ == '__main__':
    unittest.main()
