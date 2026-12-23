#!/usr/bin/env python3
"""Guard: intlinprog documented shape (external campaign 2026-12-23).

The documented MathWorks binary intlinprog example uses
ub=[Inf;Inf;1] and the full ten-argument call with x0 and
options; Taraz rejected Inf entries inside a bound vector and
any call past eight arguments. Witness: that example's optimum
fval=-12 with equality 4x1+2x2+x3=12 (multiple optima, so x
itself is not pinned).
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


CALL = ("f=[-3;-2;-1]; intcon=3; A=[1 1 1]; b=7; "
        "Aeq=[4 2 1]; beq=12; lb=zeros(3,1); ub=[Inf;Inf;1]; ")


class TestIntlinprogShape(unittest.TestCase):
    def test_inf_bound_vector(self):
        e = env(CALL + "[x, fval] = intlinprog(f, intcon, A, b, "
                "Aeq, beq, lb, ub);")
        self.assertAlmostEqual(
            float(np.asarray(e["fval"]).ravel()[0]), -12.0, places=9)
        x = np.asarray(e["x"], dtype=float).ravel()
        self.assertAlmostEqual(4 * x[0] + 2 * x[1] + x[2], 12.0,
                               places=9)

    def test_x0_and_options_args(self):
        e = env(CALL + "options = optimoptions('intlinprog', "
                "'Display', 'off'); "
                "[x, fval] = intlinprog(f, intcon, A, b, Aeq, beq, "
                "lb, ub, [0;0;0], options);")
        self.assertAlmostEqual(
            float(np.asarray(e["fval"]).ravel()[0]), -12.0, places=9)

    def test_bad_x0_length(self):
        with self.assertRaises(EvalError):
            env(CALL + "[x, fval] = intlinprog(f, intcon, A, b, "
                "Aeq, beq, lb, ub, [0;0]);")

    def test_nan_bound_rejected(self):
        with self.assertRaises(EvalError):
            env(CALL + "ub = [NaN;Inf;1]; "
                "[x, fval] = intlinprog(f, intcon, A, b, Aeq, beq, "
                "lb, ub);")


if __name__ == "__main__":
    unittest.main()
