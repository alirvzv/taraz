#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: airport gate assignment (step 1101,
samples/ie-course/gateassign1101.m,
ext/misc/ext_ie1101.py).

The independent witness lives at
fuzz/fuzz1101_gateassign_witness.py: it runs the .m
through Taraz and re-derives every printed optimum by
subset DP over flight masks, gate by gate (the solver
is a conflict-graph MILP; the witness contains no MILP),
checks every printed assignment feasible and re-costed,
re-derives the LP bounds by an independently assembled
linprog, reimplements the three planner rules, and
stresses the ext solver on 40 random small instances
against the DP.  Headline: optimum 21545 against 23735
by the arrival rule (+10.2%), 26870 wide-first (+24.7%)
and 23690 largest-first (+10.0%).
"""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


def load_witness():
    path = os.path.join(ROOT, "fuzz",
                        "fuzz1101_gateassign_witness.py")
    spec = importlib.util.spec_from_file_location(
        "fuzz1101_gateassign_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestIe1101(unittest.TestCase):
    def test_script_against_witness(self):
        checks = load_witness().script_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1101 script checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_witness(self):
        checks = load_witness().random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1101 random witness checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
