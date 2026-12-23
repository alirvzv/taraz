#!/usr/bin/env python3
"""Guard: PI step controller for ode45/ode23 (external campaign).

At MATLAB default RelTol=1e-3 on the documented Lotka-Volterra
problem the elementary I controller ended at [17.52, 19.85]
(ode45) against the tight-tolerance reference [19.6842, 20.2418],
an endpoint error of 2.2. The Gustafsson PI controller measured
0.27 (ode45) and 0.23 (ode23, from 0.48), with failed steps
falling 7 -> 2 and 15 -> 1. Witnesses pin the improved endpoint
within 0.5 of the reference and tight-tolerance accuracy intact.
"""
import unittest

import numpy as np

from mr import run_source

LV = ("f = @(t,y) [(1 - 0.01*y(2))*y(1); "
      "(-1 + 0.02*y(1))*y(2)]; ")
REF = np.array([19.6842, 20.2418])


def endpoint(src):
    e = run_source(src).env
    y = np.asarray(e["y"], dtype=float)
    return y[-1]


class TestOdePiController(unittest.TestCase):
    def test_ode45_default_tol_endpoint(self):
        got = endpoint(LV + "[t,y] = ode45(f, [0 15], [20; 20]);")
        self.assertLess(np.linalg.norm(got - REF), 0.5)

    def test_ode23_default_tol_endpoint(self):
        got = endpoint(LV + "[t,y] = ode23(f, [0 15], [20; 20]);")
        self.assertLess(np.linalg.norm(got - REF), 0.5)

    def test_ode45_tight_tol_still_accurate(self):
        got = endpoint(
            LV + "opts = odeset('RelTol', 1e-9, 'AbsTol', 1e-12);"
            "[t,y] = ode45(f, [0 15], [20; 20], opts);")
        self.assertLess(np.linalg.norm(got - REF), 1e-4)


if __name__ == "__main__":
    unittest.main()
