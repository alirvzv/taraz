#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: orienteering / selective routing (step 1075,
samples/ie-course/orienteer1075.m,
ext/misc/ext_ie1075.py).

The independent witness lives beside the sample at
samples/ie-course/orienteer1075_witness.py: it runs the
.m through Taraz and re-derives every printed optimum by
exhaustive enumeration of ordered subsets (a different
method from the solver's Held-Karp subset DP), simulates
the printed routes stop by stop, reimplements the three
thumb rules in Python, and stresses the ext solver on
120 random small instances against the same enumeration.
Headline: optimum 170 in 120 minutes against 146 for
the profit-per-minute greedy rule.
"""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


def load_witness():
    path = os.path.join(ROOT, "samples", "ie-course",
                        "orienteer1075_witness.py")
    spec = importlib.util.spec_from_file_location(
        "orienteer1075_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestIe1075(unittest.TestCase):
    def test_script_against_witness(self):
        checks = load_witness().script_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1075 script checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_witness(self):
        checks = load_witness().random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1075 random witness checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
