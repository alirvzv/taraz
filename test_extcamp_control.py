#!/usr/bin/env python3
"""Guard: step/impulse absolute time, lsim FOH (wave 2).

step(sys, [0.2 0.5 1 2]) answered at t - t(1); MATLAB answers
at absolute t with the input applied from 0. lsim held u
constant between samples (ZOH); MATLAB interpolates linearly
(FOH), so a ramp into 1/(s+1) read 0.3357 at t=1 against the
exact 0.3678794412 = t - 1 + e^-t.
"""
import unittest

import numpy as np

from mr import run_source


def col(src, var="y"):
    return np.asarray(run_source(src).env[var],
                      dtype=float).ravel()


class TestControlTime(unittest.TestCase):
    def test_step_absolute_time(self):
        y = col("sys = tf(1, [1 1]); "
                "[y, t] = step(sys, [0.2 0.5 1 2]);")
        want = 1 - np.exp(-np.array([0.2, 0.5, 1.0, 2.0]))
        np.testing.assert_allclose(y, want, rtol=1e-9)

    def test_impulse_absolute_time(self):
        y = col("sys = tf(1, [1 1]); "
                "[y, t] = impulse(sys, [0.5 1 2]);")
        want = np.exp(-np.array([0.5, 1.0, 2.0]))
        np.testing.assert_allclose(y, want, rtol=1e-9)

    def test_initial_absolute_time(self):
        y = col("[y, t] = initial([-1 0; 0 -2], [1 1], "
                "[1; 1], [0.5 1]);")
        want = np.exp(-np.array([0.5, 1.0])) \
            + np.exp(-2 * np.array([0.5, 1.0]))
        np.testing.assert_allclose(y, want, rtol=1e-9)

    def test_lsim_ramp_foh_exact(self):
        y = col("sys = tf(1, [1 1]); t = 0:0.1:2; "
                "[y, tt] = lsim(sys, t, t);")
        want = np.array([0.1 * k - 1 + np.exp(-0.1 * k)
                         for k in range(21)])
        want[0] = 0.0
        np.testing.assert_allclose(y, want, rtol=1e-9, atol=1e-12)


if __name__ == "__main__":
    unittest.main()
