#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: dial-a-ride / demand-responsive paratransit
(step 1064, samples/ie-course/dialaride1064.m,
ext/misc/ext_ie1064.py).

The independent witness lives beside the sample at
samples/ie-course/dialaride1064_witness.py: it runs the
.m through Taraz and re-derives every printed number by
exhaustive stop-sequence enumeration (a different method
from the solver's label-setting DP), Kruskal where the
.m uses Prim, and Python reimplementations of all eight
thumb rules; then it stresses the ext solver on 200
random small instances against the same enumeration.
Headline: optimum 154 (total ride 182) against 178 for
the nearest-feasible-stop dispatcher rule.
"""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


def load_witness():
    path = os.path.join(ROOT, "samples", "ie-course",
                        "dialaride1064_witness.py")
    spec = importlib.util.spec_from_file_location(
        "dialaride1064_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestIe1064(unittest.TestCase):
    def test_script_against_witness(self):
        checks = load_witness().script_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1064 script checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_witness(self):
        checks = load_witness().random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1064 random witness checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
