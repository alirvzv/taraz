#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1521 guard (Lane 2): documented 9-argument patternsearch
with a nonlinear constraint,
x = patternsearch(fun,x0,A,b,Aeq,beq,lb,ub,nonlcon),
died before the fix (argument 9 was read as options by the
phase-282 path: "options are name-value pairs"), while the
10-argument form with options worked and enforced the
constraint. Oracles are analytic constrained optima.
"""
import unittest

import numpy as np

import mr


def flat(src, var="y"):
    v = mr.run_source(src).env[var]
    return np.asarray(v, dtype=float).ravel()


class TestCompat1521(unittest.TestCase):
    def test_nine_arg_nonlcon_inequality(self):
        # min (x-2)^2 s.t. x-1 <= 0, 0<=x<=5 -> x=1, f=1
        y = flat("[x,f,e]=patternsearch(@(x)(x-2)^2,0,[],[],"
                 "[],[],0,5,@(x)deal(x-1,[])); y=[x;f;e];")
        np.testing.assert_allclose(y, [1, 1, 1], atol=1e-4)

    def test_nine_arg_nonlcon_matches_ten_arg(self):
        nine = flat("[x,f,e]=patternsearch(@(x)(x-2)^2,0,[],[],"
                    "[],[],0,5,@(x)deal(x-1,[])); y=[x;f;e];")
        ten = flat("[x,f,e]=patternsearch(@(x)(x-2)^2,0,[],[],"
                   "[],[],0,5,@(x)deal(x-1,[]),"
                   "optimoptions('patternsearch')); y=[x;f;e];")
        np.testing.assert_allclose(nine, ten, atol=1e-9)
        np.testing.assert_allclose(ten, [1, 1, 1], atol=1e-4)

    def test_nine_arg_nonlcon_two_vars(self):
        # min ||x-[2;2]||^2 s.t. x1+x2-2 <= 0 -> x=[1;1], f=2
        y = flat("[x,f,e]=patternsearch("
                 "@(x)sum((x-[2;2]).^2),[0;0],[],[],[],[],"
                 "[-5;-5],[5;5],"
                 "@(x)deal(x(1)+x(2)-2,[])); y=[x;f;e];")
        np.testing.assert_allclose(y, [1, 1, 2, 1], atol=1e-4)

    def test_nine_arg_nonlcon_equality(self):
        # min (x-2)^2 s.t. x-1 == 0 -> x=1, f=1
        y = flat("[x,f,e]=patternsearch(@(x)(x-2)^2,1,[],[],"
                 "[],[],0,5,@(x)deal([],x-1)); y=[x;f;e];")
        np.testing.assert_allclose(y, [1, 1, 1], atol=1e-4)

    def test_nine_arg_empty_nonlcon(self):
        # Documented form with nonlcon=[] and no options.
        y = flat("[x,f,e]=patternsearch(@(x)(x-2)^2,0,[],[],"
                 "[],[],0,5,[]); y=[x;f;e];")
        np.testing.assert_allclose(y, [2, 0, 1], atol=1e-6)

    def test_nine_arg_options_struct_legacy_kept(self):
        # Internal/legacy form: options struct in position 9
        # (phase-282 signature) keeps working unchanged.
        y = flat("[x,f,e]=patternsearch(@(x)(x-2)^2,0,[],[],"
                 "[],[],0,5,optimoptions('patternsearch',"
                 "'MaxIterations',100)); y=[x;f;e];")
        np.testing.assert_allclose(y, [2, 0, 1], atol=1e-6)

    def test_nine_arg_output_maxconstraint(self):
        y = flat("[x,f,e,o]=patternsearch(@(x)(x-2)^2,0,[],[],"
                 "[],[],0,5,@(x)deal(x-1,[]));"
                 " y=[x;o.maxconstraint];")
        np.testing.assert_allclose(y, [1, 0], atol=1e-4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
