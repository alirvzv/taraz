#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: fleet assignment (step 1096,
samples/ie-course/fleetassign1096.m,
ext/misc/ext_ie1096.py).

The independent witness lives beside the sample at
samples/ie-course/fleetassign1096_witness.py: it runs the
.m through Taraz and re-derives every printed optimum by
exhaustive enumeration of all 3^12 assignments (the solver
is a time-space MILP; the witness contains no MILP),
checks every printed assignment feasible and re-costed,
re-derives the LP bounds by an independently assembled
linprog, reimplements both planner rules, and stresses the
ext solver on 40 random small instances against
enumeration.  Headline: optimum 117100 against 121600 by
the rotation-pairing rule and 104600 leg-by-leg cheapest,
which is infeasible.
"""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


def load_witness():
    path = os.path.join(ROOT, "samples", "ie-course",
                        "fleetassign1096_witness.py")
    spec = importlib.util.spec_from_file_location(
        "fleetassign1096_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestIe1096(unittest.TestCase):
    def test_script_against_witness(self):
        checks = load_witness().script_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1096 script checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_witness(self):
        checks = load_witness().random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1096 random witness checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
