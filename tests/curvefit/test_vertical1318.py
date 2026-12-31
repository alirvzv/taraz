#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1318 guard: Curve Fitting Toolbox vertical pass (Lane 2).

Runs the differential suite in fuzz/vertical1318.py (numpy/scipy/
closed-form oracles, documented MATLAB semantics; Octave absent on
this boot) and pins the three defect classes it found: curve-fitting
smooth shadowed by the tracking RTS smooth, custom fittype
exp-decay stranded by all-positive starts, and smoothingspline
ignoring SmoothingParam.  See notes/curvefit/vertical1318-fa.md.
"""
import importlib.util
import unittest

import numpy as np

import mr


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


class TestCurveFitVertical1318(unittest.TestCase):
    def test_differential_suite(self):
        root = _os.path.dirname(_os.path.dirname(
            _os.path.dirname(_os.path.abspath(__file__))))
        spec = importlib.util.spec_from_file_location(
            "vertical1318", _os.path.join(root, "fuzz",
                                          "vertical1318.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertGreaterEqual(mod.CASES, 320)
        self.assertEqual(mod.MISMATCHES, [],
                         "\n".join(str(m) for m in mod.MISMATCHES[:10]))
        self.assertEqual(sum(mod.GREEN.values()), mod.CASES)

    def test_smooth_is_curve_fitting_for_numeric(self):
        # moving average, documented shrinking odd end windows
        np.testing.assert_allclose(
            run("y=smooth([1;2;9;4;5],3);").ravel(),
            [1, 4, 5, 6, 5], atol=1e-12)
        np.testing.assert_allclose(
            run("y=smooth([1 2 9 4 5],3);").shape, (1, 5))

    def test_custom_exp_decay_recovers(self):
        got = run("x=(0:0.5:5)'; ft=fittype('a*exp(b*x)+c');"
                  " f=fit(x,2*exp(-0.4*x)+1,ft); y=coeffvalues(f);")
        np.testing.assert_allclose(got.ravel(), [2, -0.4, 1],
                                   atol=1e-6)

    def test_smoothingspline_param_zero_is_line(self):
        got = run("x=(0:6)'; yv=[0;1;0;1;0;1;0];"
                  " f=fit(x,yv,'smoothingspline','SmoothingParam',0);"
                  " y=f(x);")
        np.testing.assert_allclose(got.ravel(), np.full(7, 3 / 7),
                                   atol=1e-8)


if __name__ == "__main__":
    unittest.main()
