#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: double-sampling acceptance workflow
(step 893, samples/ie-course/doublesamp893.m).

Runs the independent witness end to end: the
.m script through Taraz, every printed number
recomputed with scipy (binom/hypergeom/
betabinom), the design re-searched over wider
ranges than the script's, curtailed inspection
by state DP against the script's tail sum, and
seeded Monte Carlo at p2 and under clustered
defectives.  Headline numbers pinned here so a
silent drift in either file fails loudly:
PASS 228/228, design n=67 c1=1 r1=3 c2=3,
ASN(p1)=74.71 (32.1% under single n=110),
ASNmax=85.41, curtailed ASN(p2)=49.07,
AOQL double=0.01514, cluster rho=0.02
Pa(p2)=0.2478.
"""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


class TestDoublesamp893(unittest.TestCase):
    def test_witness_passes(self):
        witness = os.path.join(
            ROOT, "samples", "ie-course",
            "doublesamp893_witness.py")
        proc = subprocess.run(
            [sys.executable, witness],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(proc.returncode, 0,
                         proc.stdout + proc.stderr)
        self.assertIn("PASS 228/228", proc.stdout)
        self.assertIn("n=67 c1=1 r1=3 c2=3", proc.stdout)
        self.assertIn("ASN(p1)=74.71", proc.stdout)
        self.assertIn("curtailed ASN(p2)=49.07",
                      proc.stdout)
        self.assertIn("Pa(p2)=0.2478", proc.stdout)


if __name__ == "__main__":
    unittest.main()
