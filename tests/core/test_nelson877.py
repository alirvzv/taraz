#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: Nelson eight run-rules workflow
(step 877, samples/ie-course/nelson.m).

Runs the independent witness end to end: the
.m script through Taraz, every printed number
recomputed with scipy and itertools-product
Markov states, E14 counted by Entringer
numbers, trend/alternating ARL0 by
Gauss-Legendre collocation cross-checked by
Monte Carlo, and the combined per-point
false-alarm probability estimated on a
1.5M-point simulated stream.  Headline
numbers pinned here so a silent drift in
either file fails loudly: PASS 1516/1516,
union bound 0.025911 (9.60x N1 alone),
first signals N2 t=34, N3 t=46, N8 t=54
before N4 t=60, N7 t=79, N5/N6 t=86,
N1 t=88, single-rule cost winner N2,
exact same-side run-length optimum r=12.
"""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


class TestNelson877(unittest.TestCase):
    def test_witness_passes(self):
        witness = os.path.join(
            ROOT, "samples", "ie-course",
            "nelson_witness.py")
        proc = subprocess.run(
            [sys.executable, witness],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(proc.returncode, 0,
                         proc.stdout + proc.stderr)
        self.assertIn("PASS 1516/1516", proc.stdout)
        self.assertIn("0.025911", proc.stdout)
        self.assertIn("N2 t=34", proc.stdout)
        self.assertIn("r=12", proc.stdout)


if __name__ == "__main__":
    unittest.main()
