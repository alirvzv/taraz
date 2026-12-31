#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1311 guard (Lane 1, corpus/compatibility): the two
pinned defect classes of fuzz1307 (notes/fuzz/fuzz1307-fa.md).

Witness: fuzz/fuzz1307.py (seed 13071307), exact rerun
before/after: 1,464 cases, 5,519 elements, mismatches
130 -> 50; D01 40 -> 0 and D02 40 -> 0.  The remaining 50
are the oracle-uncertain O01/O02 cases, never counted as
defects.  Fixed corpus before the change:
samples/run_external.py 141/141; fuzz1300 before: 7,604
cases, 107 mismatches.
"""
import unittest

import numpy as np

import mr


def env_of(src):
    return mr.run_source(src).env


def truth(src):
    v = env_of(src)["y"]
    return bool(np.asarray(getattr(v, "data", v)).ravel()[0])


class TestIntlinprogOptionsOnly1311(unittest.TestCase):
    def test_d01_optimoptions_ninth(self):
        self.assertTrue(truth(
            "[x,f,e]=intlinprog([-3;-2],[1 2],[1 1],3,[],[],"
            "[0;0],[10;10],"
            "optimoptions('intlinprog','Display','off')); "
            "y=isequal(x,[3;0]) && f==-9 && e==1;"))

    def test_d01_optimset_ninth(self):
        self.assertTrue(truth(
            "[x,f,e]=intlinprog([-3;-2],[1 2],[1 1],3,[],[],"
            "[0;0],[10;10],optimset('Display','off')); "
            "y=isequal(x,[3;0]) && f==-9 && e==1;"))

    def test_x0_and_options_still_work(self):
        self.assertTrue(truth(
            "[x,f,e]=intlinprog([-3;-2],[1 2],[1 1],3,[],[],"
            "[0;0],[10;10],[0;0],"
            "optimoptions('intlinprog','Display','off')); "
            "y=isequal(x,[3;0]) && f==-9 && e==1;"))

    def test_wrong_length_x0_still_errors(self):
        self.assertTrue(truth(
            "y=false; try; intlinprog([-3;-2],[1 2],[1 1],3,"
            "[],[],[0;0],[10;10],[0;0;0]); catch; y=true; end;"))


class TestOptimproblemPairs1311(unittest.TestCase):
    def test_d02_objective_constraints_pairs(self):
        self.assertTrue(truth(
            "v=optimvar('x'); "
            "p=optimproblem('Objective',(v-2)^2,"
            "'Constraints',v<=1); s=solve(p); "
            "y=abs(s.x-1)<1e-6;"))

    def test_pairs_any_order_with_sense(self):
        self.assertTrue(truth(
            "v=optimvar('x','LowerBound',0,'UpperBound',4); "
            "p=optimproblem('Constraints',v>=1,"
            "'ObjectiveSense','maximize','Objective',v,"
            "'Description','t'); s=solve(p); "
            "y=abs(s.x-4)<1e-6;"))

    def test_objective_only_then_property_constraint(self):
        self.assertTrue(truth(
            "v=optimvar('x'); "
            "p=optimproblem('Objective',(v-2)^2); "
            "p.Constraints.c=v<=1; s=solve(p); "
            "y=abs(s.x-1)<1e-6;"))

    def test_unknown_pair_still_errors(self):
        self.assertTrue(truth(
            "y=false; try; optimproblem('Bogus',1); "
            "catch; y=true; end;"))

    def test_numeric_constraints_still_errors(self):
        self.assertTrue(truth(
            "y=false; try; v=optimvar('x'); "
            "optimproblem('Objective',(v-2)^2,"
            "'Constraints',5); catch; y=true; end;"))


if __name__ == "__main__":
    unittest.main()
