#!/usr/bin/env python3
"""Guard: script local functions (external campaign 2026-12-23).

The documented MathWorks fmincon pattern -- @unitdisk handle at
the top of the script, local function at the end -- died with
"undefined function: unitdisk" when the file ran through the
CLI, because run_source never hoisted script local functions
(_run_script_file already did for named scripts). MATLAB makes
script local functions visible throughout the script.
"""
import unittest

import numpy as np

from mr import run_source


class TestScriptLocalFunctions(unittest.TestCase):
    def test_call_above_definition(self):
        e = run_source(
            "y = f(2);\n"
            "function r = f(x)\n"
            "r = x^2;\n"
            "end\n").env
        self.assertEqual(float(np.asarray(e["y"]).ravel()[0]), 4.0)

    def test_handle_above_definition(self):
        e = run_source(
            "h = @unitdisk;\n"
            "[c, ceq] = h([0.6; 0.8]);\n"
            "function [c, ceq] = unitdisk(x)\n"
            "c = x(1)^2 + x(2)^2 - 1;\n"
            "ceq = [];\n"
            "end\n").env
        self.assertAlmostEqual(
            float(np.asarray(e["c"]).ravel()[0]), 0.0, places=12)

    def test_documented_fmincon_pattern(self):
        e = run_source(
            "fun = @(x) 100*(x(2)-x(1)^2)^2 + (1-x(1))^2;\n"
            "x0 = [0, 0];\n"
            "[x, fval] = fmincon(fun, x0, [], [], [], [], [], [], "
            "@unitdisk);\n"
            "function [c, ceq] = unitdisk(x)\n"
            "c = x(1)^2 + x(2)^2 - 1;\n"
            "ceq = [];\n"
            "end\n").env
        x = np.asarray(e["x"], dtype=float).ravel()
        self.assertLessEqual(x[0] ** 2 + x[1] ** 2, 1.0 + 1e-6)
        self.assertAlmostEqual(
            float(np.asarray(e["fval"]).ravel()[0]),
            100 * (x[1] - x[0] ** 2) ** 2 + (1 - x[0]) ** 2,
            places=6)


if __name__ == "__main__":
    unittest.main()
