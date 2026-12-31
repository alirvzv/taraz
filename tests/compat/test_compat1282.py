#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1282 guard (coordinator): corpus failures control/01 and
stats/07.

control/01: step(sys, t) with t starting after 0 must evaluate
the response to a step applied at t=0 (closed form for
25/(s^2+6s+25): y=1-exp(-3t)(cos4t+0.75 sin4t)); before the fix
the first requested time was treated as the initial time and
y(0.2) came back 0 instead of 0.3223692235.

stats/07: chi2gof EMin default 5 pools tail bins whose Expected
count is below 5 even when 'Expected' is given explicitly
(documented pooling); 5 bins with Expected [3 4 5 5 3] pool to
3 bins, chi2stat 0.325, df 2.  The corpus expected values were
corrected to the documented semantics.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    return mr.run_source(src).env[var]


class TestStepLateTimeVector1282(unittest.TestCase):
    def test_step_t_starts_after_zero(self):
        y = np.asarray(val(
            "sys=tf(25,[1 6 25]);[y,t]=step(sys,[0.2 0.5 1 2]);"
        ), dtype=float).ravel()
        t = np.array([0.2, 0.5, 1.0, 2.0])
        want = 1 - np.exp(-3 * t) * (np.cos(4 * t)
                                     + 0.75 * np.sin(4 * t))
        np.testing.assert_allclose(y, want, atol=1e-9)

    def test_impulse_t_starts_after_zero(self):
        y = np.asarray(val(
            "sys=tf(25,[1 6 25]);[y,t]=impulse(sys,[0.5 1]);"
        ), dtype=float).ravel()
        t = np.array([0.5, 1.0])
        want = 25 / 4 * np.exp(-3 * t) * np.sin(4 * t)
        np.testing.assert_allclose(y, want, atol=1e-9)


class TestChi2gofPooling1282(unittest.TestCase):
    def test_emin_pools_with_explicit_expected(self):
        out = np.asarray(val(
            "x=[1 1 2 2 2 3 3 3 3 4 4 5 5 6 2 3 4 3 2 4]';"
            "[h,p,st]=chi2gof(x,'Edges',[0 1.5 2.5 3.5 4.5 7],"
            "'Expected',[3 4 5 5 3]);"
            "y=[h p st.chi2stat st.df];"
        ), dtype=float).ravel()
        np.testing.assert_allclose(
            out, [0.0, np.exp(-0.325 / 2), 0.325, 2.0],
            atol=1e-9)


if __name__ == "__main__":
    unittest.main()
