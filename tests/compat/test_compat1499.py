#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1499 guard: function `end` is optional at end of file.

Witness: corpus48 Chapter 3 interpolationMethodsScript died with
"expected 'end', input ended" at line 65 of
lagrangianInterpolationBarycentric.m — a single function whose
for/if blocks are all closed but which has no function `end`.
MATLAB and Octave both accept that (Octave oracle on this machine,
2027-01-01: f.m without end returns f(2)=3); Taraz demanded it.

Unclosed for/if at EOF must still error (Octave parse-errors too).
"""
import os
import tempfile
import unittest

import numpy as np

import mr


class Test1499(unittest.TestCase):
    def test_function_without_end_callable(self):
        # Gholam: دقیقاً الگوی فایل barycentric فصل ۳.
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "f1499.m"), "w") as fh:
                fh.write("function y = f1499(x)\n"
                         "    y = 0;\n"
                         "    for m = 1:length(x)\n"
                         "        if x(m) > 0\n"
                         "            y = y + x(m);\n"
                         "        end\n"
                         "    end\n")
            env = mr.run_source(
                f"addpath('{d}'); a = f1499([1 -2 3]);").env
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float), [[4.0]])

    def test_function_with_end_still_works(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "g1499.m"), "w") as fh:
                fh.write("function y = g1499(x)\n"
                         "    y = x + 1;\n"
                         "end\n")
            env = mr.run_source(
                f"addpath('{d}'); a = g1499(2);").env
        np.testing.assert_allclose(
            np.asarray(env["a"], dtype=float), [[3.0]])

    def test_unclosed_for_still_errors(self):
        # Gholam: نبود end برای for همچنان خطاست، مثل Octave.
        with self.assertRaises(Exception):
            mr.run_source("for m = 1:3\n    disp(m)\n")

    def test_unclosed_if_in_function_still_errors(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "h1499.m"), "w") as fh:
                fh.write("function y = h1499(x)\n"
                         "    if x > 0\n"
                         "        y = x;\n")
            with self.assertRaises(Exception):
                mr.run_source(f"addpath('{d}'); a = h1499(2);")


if __name__ == "__main__":
    unittest.main()
