#!/usr/bin/env python3
"""Guard step 112: documented lsim/initial contract (MathWorks).

lsim(sys,u,t,x0,method) and [y,t,x] = lsim(...) died before:
x0/method were rejected outright and a third output was refused,
although ss() models exist.  The initial condition applies at
t(1) (MathWorks: "initial condition IC at t(1)"; states are zero
at the start of the simulation by default), so lsim with
t(1) > 0 starts there -- unlike step/impulse, whose event is at
0.  Every expected value below is analytic (diagonal A or
1/(s+1)), recomputed here, not copied from the implementation.
"""
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


def arr(src, var="y"):
    return np.asarray(env(src)[var], dtype=float)


SS = ("sys = ss([-1 0; 0 -2], [1; 1], [1 1], 0); ")


class TestLsim112(unittest.TestCase):
    def test_x0_applies_at_t1_not_at_zero(self):
        e = env(SS + "[y, t, x] = lsim(sys, [0; 0], [5; 6], "
                     "[1; 1]);")
        y = np.asarray(e["y"], dtype=float).ravel()
        x = np.asarray(e["x"], dtype=float)
        np.testing.assert_allclose(
            y, [2.0, np.exp(-1) + np.exp(-2)], rtol=1e-12)
        np.testing.assert_allclose(
            x, [[1.0, 1.0], [np.exp(-1), np.exp(-2)]],
            rtol=1e-12)

    def test_zero_state_at_t1_by_default(self):
        y = arr("sys = tf(1, [1 1]); "
                "[y, t] = lsim(sys, [1; 1], [5; 6]);").ravel()
        np.testing.assert_allclose(
            y, [0.0, 1 - np.exp(-1)], rtol=1e-12)

    def test_ss_step_input_with_state_trajectory(self):
        e = env(SS + "[y, t, x] = lsim(sys, ones(3, 1), "
                     "[0; 1; 2]);")
        y = np.asarray(e["y"], dtype=float).ravel()
        x = np.asarray(e["x"], dtype=float)
        want_y = [(1 - np.exp(-k))
                  + 0.5 * (1 - np.exp(-2 * k))
                  for k in (0, 1, 2)]
        np.testing.assert_allclose(y, want_y, rtol=1e-12)
        np.testing.assert_allclose(
            x[2], [1 - np.exp(-2), 0.5 * (1 - np.exp(-4))],
            rtol=1e-12)

    def test_method_zoh_vs_foh_and_default(self):
        base = ("sys = tf(1, [1 1]); t = [0; 1; 2]; "
                "u = t; ")
        foh = arr(base + "[y, tt] = lsim(sys, u, t, [], "
                         "'foh');").ravel()
        zoh = arr(base + "[y, tt] = lsim(sys, u, t, [], "
                         "'zoh');").ravel()
        dflt = arr(base + "[y, tt] = lsim(sys, u, t);").ravel()
        # ramp into 1/(s+1): foh is exact, y = t - 1 + e^-t
        np.testing.assert_allclose(
            foh, [0.0, np.exp(-1), 1 + np.exp(-2)], rtol=1e-12)
        # zoh holds u=0 then u=1: y(1)=0, y(2)=1-e^-1
        np.testing.assert_allclose(
            zoh, [0.0, 0.0, 1 - np.exp(-1)], rtol=1e-12)
        np.testing.assert_allclose(dflt, foh, rtol=1e-12)

    def test_mimo_ss(self):
        e = env("sys = ss([-1 0; 0 -2], eye(2), eye(2), "
                "zeros(2)); "
                "[y, t, x] = lsim(sys, [1 0; 1 0; 1 0], "
                "[0; 1; 2], [0; 1]);")
        y = np.asarray(e["y"], dtype=float)
        # channel 1: step into 1/(s+1); channel 2: free decay
        np.testing.assert_allclose(
            y, [[0.0, 1.0],
                [1 - np.exp(-1), np.exp(-2)],
                [1 - np.exp(-2), np.exp(-4)]], rtol=1e-12)

    def test_initial_ss_form(self):
        e = env(SS + "[y, t, x] = initial(sys, [1; 1], "
                     "[0.5; 1]);")
        y = np.asarray(e["y"], dtype=float).ravel()
        # x0 is at t(1)=0.5 for initial? No: initial's event is
        # the state at time 0, answered at absolute t (step-110
        # era guard test_extcamp_control pins this), so the
        # decay runs from 0.
        np.testing.assert_allclose(
            y, [np.exp(-0.5) + np.exp(-1.0),
                np.exp(-1.0) + np.exp(-2.0)], rtol=1e-12)
        x = np.asarray(e["x"], dtype=float)
        np.testing.assert_allclose(
            x[0], [np.exp(-0.5), np.exp(-1.0)], rtol=1e-12)

    def test_named_errors(self):
        bad = [
            # x0 is state-space only in MATLAB
            "sys = tf(1, [1 1]); [y, t] = lsim(sys, [1; 1], "
            "[0; 1], 1);",
            # state trajectory is state-space only
            "sys = tf(1, [1 1]); [y, t, x] = lsim(sys, "
            "[1; 1], [0; 1]);",
            SS + "[y, t] = lsim(sys, [1; 1], [0; 1], "
                 "[1; 1; 1]);",
            SS + "[y, t] = lsim(sys, [1; 1], [0; 1], [], "
                 "'cubic');",
            SS + "[y, t] = lsim(sys, [1 1; 1 1], [0; 1]);",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                run_source(src)


if __name__ == "__main__":
    unittest.main()
