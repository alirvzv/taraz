#!/usr/bin/env python3
"""Guard: Global Optimization options (external campaign wave 2).

Documented optimoptions('patternsearch'/'fminimax', ...) died in
the registry, MeshTolerance was an unknown field, the ext
solvers rejected a full optimoptions struct (empty standard
fields included), and bintprog crashed on any options struct.
Witnesses are the three documented workflows plus ga /
particleswarm / simulannealbnd registry acceptance.
"""
import unittest

import numpy as np

from mr import run_source


def env(src):
    return run_source(src).env


class TestGlobalOptimOptions(unittest.TestCase):
    def test_patternsearch_optimoptions(self):
        e = env(
            "options = optimoptions('patternsearch', 'Display', "
            "'off', 'MeshTolerance', 1e-6);"
            "[x, fval] = patternsearch(@(x) (x(1)-1)^2 + "
            "(x(2)-2)^2, [0 0], [], [], [], [], [], [], options);")
        np.testing.assert_allclose(
            np.asarray(e["x"], dtype=float).ravel(), [1, 2],
            atol=1e-3)
        self.assertLess(float(np.asarray(e["fval"]).ravel()[0]),
                        1e-6)

    def test_fminimax_optimoptions(self):
        e = env(
            "fun = @(x) [(x(1)-1)^2 + 1; (x(1)+1)^2 + 1];"
            "options = optimoptions('fminimax', 'Display', 'off');"
            "[x, fval, maxfval] = fminimax(fun, 0.5, [], [], [], "
            "[], [], [], [], options);")
        self.assertAlmostEqual(
            float(np.asarray(e["x"]).ravel()[0]), 0.0, places=4)
        self.assertAlmostEqual(
            float(np.asarray(e["maxfval"]).ravel()[0]), 2.0,
            places=4)

    def test_bintprog_optimset_struct(self):
        e = env(
            "f = [-3;-2;-4;-1]; A = [2 1 3 1]; b = 4;"
            "options = optimset('Display', 'off');"
            "[x, fval] = bintprog(f, A, b, [], [], [], options);")
        self.assertEqual(float(np.asarray(e["fval"]).ravel()[0]),
                         -6.0)

    def test_registry_global_solvers(self):
        for solver in ("ga", "particleswarm", "simulannealbnd"):
            e = env(f"o = optimoptions('{solver}', 'Display', "
                    "'off');")
            self.assertIn("Display", e["o"].fields)


if __name__ == "__main__":
    unittest.main()
