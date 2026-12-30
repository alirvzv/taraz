#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: cutting stock (step 1091,
samples/ie-course/cutstock1091.m,
ext/misc/ext_ie1091.py).

The independent witness lives beside the sample at
samples/ie-course/cutstock1091_witness.py: it runs the
.m through Taraz and re-derives every printed LP bound
by LP over the fully enumerated pattern set (the solver
prices patterns by knapsack instead), proves the printed
dual prices optimal against every pattern, re-derives
every integer optimum by DP over capped demand states
(no MILP), and stresses the ext solver on 80 random
small instances against both methods.  Headline: bound
21.8333, optimum 22 bars against 25 by first-fit
decreasing and 23 by rounding the LP plan up.
"""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


def load_witness():
    path = os.path.join(ROOT, "samples", "ie-course",
                        "cutstock1091_witness.py")
    spec = importlib.util.spec_from_file_location(
        "cutstock1091_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestIe1091(unittest.TestCase):
    def test_script_against_witness(self):
        checks = load_witness().script_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1091 script checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_witness(self):
        checks = load_witness().random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1091 random witness checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
