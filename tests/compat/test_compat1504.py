#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1504 guard: complex plot data renders its real part.

Witness: corpus48 butterworth project.m figure 2 plots impulse
responses stored complex (zero imaginary part); the ASCII
renderer crashed with a raw TypeError from range() over a
float64 cell index, after steps 1502/1503 let the script get
there. MATLAB ignores imaginary parts of complex plot data
(with a warning) instead of crashing.
"""
import unittest
import warnings

import mr


class Test1504(unittest.TestCase):
    def test_complex_y_renders(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            r = mr.run_source(
                "t = 0:0.1:1; h = exp(-t) + 0i;"
                "plot(t, h, 'LineWidth', 2);")
        self.assertTrue(any("+" in line for line in r.output))

    def test_complex_x_and_y(self):
        r = mr.run_source("plot([1+2i 2+0i 3-1i],[1 2 3]);")
        self.assertTrue(r.output)


if __name__ == "__main__":
    unittest.main()
