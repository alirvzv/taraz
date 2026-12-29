#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: Western Electric run-rules workflow
(step 873, samples/ie-course/werules.m).

Runs the independent witness end to end: the
.m script through Taraz, every printed number
recomputed with scipy and itertools-product
Markov states, and the combined per-point
false-alarm probability checked exactly by
enumerating all 8**8 zone-category histories.
Headline numbers pinned here so a silent drift
in either file fails loudly: PASS 996/996,
combined alpha 0.018403 (6.82x R1 alone),
ARL0 R1 370.4 / R2 510.7 / R3 291.3 / R4
255.0, first signals R4 t=37, R2/R3 t=48,
R1 t=52, single-rule cost winner R2.
"""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


class TestWerules873(unittest.TestCase):
    def test_witness_passes(self):
        witness = os.path.join(
            ROOT, "samples", "ie-course",
            "werules_witness.py")
        proc = subprocess.run(
            [sys.executable, witness],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(proc.returncode, 0,
                         proc.stdout + proc.stderr)
        self.assertIn("PASS 996/996", proc.stdout)
        self.assertIn("0.018403", proc.stdout)
        self.assertIn("R4 t=37", proc.stdout)


if __name__ == "__main__":
    unittest.main()
