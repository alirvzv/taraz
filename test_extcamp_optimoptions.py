#!/usr/bin/env python3
"""Guard: optimoptions (external-sample campaign 2026-12-23).

Five documented MathWorks workflows (linprog, intlinprog,
fminunc Rosenbrock, fsolve, fminunc tutorial) died at
optimoptions(...) while their no-options twins passed: the
modern MATLAB options constructor was undefined although
optimset existed. Witnesses are the documented calls themselves
plus the alias mapping StepTolerance->TolX,
FunctionTolerance->TolFun, MaxIterations->MaxIter,
MaxFunctionEvaluations->MaxFunEvals.
"""
import unittest

import numpy as np

from mr import EvalError, run_source


def env(src):
    return run_source(src).env


class TestOptimoptions(unittest.TestCase):
    def test_documented_calls(self):
        e = env("o = optimoptions('linprog', 'Display', 'off');")
        self.assertEqual(e["o"].data[0][0]["Display"], "off")
        e = env("o = optimoptions('fminunc', 'Display', 'off', "
                "'Algorithm', 'quasi-newton');")
        self.assertEqual(e["o"].data[0][0]["Algorithm"],
                         "quasi-newton")

    def test_aliases(self):
        e = env("o = optimoptions('fmincon', 'StepTolerance', 1e-9,"
                " 'FunctionTolerance', 1e-8,"
                " 'MaxIterations', 250,"
                " 'MaxFunctionEvaluations', 900);")
        d = e["o"].data[0][0]
        self.assertEqual(float(np.asarray(d["TolX"]).ravel()[0]), 1e-9)
        self.assertEqual(float(np.asarray(d["TolFun"]).ravel()[0]),
                         1e-8)
        self.assertEqual(float(np.asarray(d["MaxIter"]).ravel()[0]),
                         250.0)
        self.assertEqual(
            float(np.asarray(d["MaxFunEvals"]).ravel()[0]), 900.0)

    def test_merge_over_old(self):
        e = env("o = optimoptions('fsolve', 'Display', 'off');"
                "o = optimoptions(o, 'MaxIterations', 77);")
        d = e["o"].data[0][0]
        self.assertEqual(d["Display"], "off")
        self.assertEqual(float(np.asarray(d["MaxIter"]).ravel()[0]),
                         77.0)

    def test_solver_accepts_it(self):
        e = env("options = optimoptions('linprog', 'Display', 'off');"
                "[x, fval] = linprog([-5; -4; -6], "
                "[1 -1 1; 3 2 4; 3 2 0], [20; 42; 30], "
                "[], [], zeros(3,1), [], options);")
        self.assertAlmostEqual(
            float(np.asarray(e["fval"]).ravel()[0]), -78.0, places=9)

    def test_unknown_solver_and_option(self):
        with self.assertRaises(EvalError):
            env("o = optimoptions('nosuchsolver');")
        with self.assertRaises(EvalError):
            env("o = optimoptions('linprog', 'NoSuchOption', 1);")


if __name__ == "__main__":
    unittest.main()


class TestFminuncAcceptsOptimoptions(unittest.TestCase):
    """fminunc's own parser rejected the full optimset field set
    (Display/Algorithm/empty fields) that optimoptions returns."""

    def test_documented_rosenbrock_call(self):
        e = env(
            "options = optimoptions('fminunc', 'Display', 'off', "
            "'Algorithm', 'quasi-newton');"
            "[x, fval] = fminunc("
            "@(x) 100*(x(2)-x(1)^2)^2 + (1-x(1))^2, [-1.2; 1], "
            "options);")
        x = np.asarray(e["x"], dtype=float).ravel()
        np.testing.assert_allclose(x, [1.0, 1.0], atol=1e-4)
