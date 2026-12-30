#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1186 (speed lane): plain-names clear
without a fresh Interpreter construction.

ext_speed1186 wraps Interpreter._clear_names and takes
exactly the plain-names form (non-empty str names, no
'-except', no special form), delegating whole -- env
pristine -- when any would-be candidate is a
CleanupObject or handle ClassObject, and for every
other form. On the taken path constants are restored
from a cached template, copied per restore, instead of
constructing a whole Interpreter per clear.

Every case is differential: the same source run with
_clear_names seated to mr._speed1186_originals
(behaviour before this step) against
mr._speed1186_patched, comparing the whole environment
bit for bit (constants included), classes and
persistent-store keys, printed output, and error type
and message. One test asserts restored constants are
distinct objects across clears, and one runs the
production chain as loaded. The bench is
fuzz/bench1186.py.
"""
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1186_originals
PATCHED = mr._speed1186_patched
PRODUCTION = mr.Interpreter._clear_names


def snap(v):
    if type(v) is np.ndarray:
        return ("nd", v.shape, str(v.dtype), v.tobytes())
    if isinstance(v, mr.StructArray):
        return ("struct", type(v).__name__, v.shape,
                tuple(v.fields),
                tuple(tuple(
                    (tuple(d),
                     tuple(snap(d[f]) for f in v.fields))
                    for d in row) for row in v.data))
    if isinstance(v, mr.CellArray):
        return ("cell", v.shape,
                tuple(snap(x) for row in v.data for x in row))
    if isinstance(v, str):
        return ("str", v)
    return ("other", type(v).__name__, repr(v))


class Speed1186Guard(unittest.TestCase):
    def setUp(self):
        mr.Interpreter._clear_names = PATCHED["_clear_names"]

    def tearDown(self):
        mr.Interpreter._clear_names = PRODUCTION

    def both(self, source):
        out = []
        for arm in (ORIGINALS["_clear_names"],
                    PATCHED["_clear_names"]):
            mr.Interpreter._clear_names = arm
            it = mr.Interpreter()
            try:
                it.run(mr.parse_source(source))
                got = ("ok",)
            except Exception as e:  # noqa: BLE001 - compared
                got = ("error", type(e).__name__, str(e))
            got += (tuple(sorted(
                        (k, snap(v))
                        for k, v in it.env.items())),
                    tuple(sorted(it.classes)),
                    tuple(sorted(
                        str(k) for k in it._persistents)),
                    tuple(sorted(
                        str(k) for k in it._globals)))
            out.append((got, list(it.output)))
        mr.Interpreter._clear_names = PATCHED["_clear_names"]
        return out

    def assert_same(self, source):
        pre, post = self.both(source)
        self.assertEqual(pre, post, source)
        return post

    def test_taken_forms(self):
        # bench form: clear of an absent, then present, name
        self.assert_same(
            "clear st; for i=1:200; st(i).x=i; st(i).y=2*i; "
            "end; clear st; disp(exist('st','var'));")
        # several names at once, mixed present/absent
        self.assert_same(
            "a=1; b=[1 2;3 4]; c='x'; clear a b zz; "
            "disp(exist('a','var')); disp(c);")
        # clearing a constant restores it bit for bit
        self.assert_same(
            "clear pi; disp(pi); clear pi true i; "
            "disp(true); disp(i);")
        # shadowed constant, then clear: original returns
        self.assert_same(
            "pi=3; clear pi; disp(pi);")
        # clearvars plain names (vars_only path)
        self.assert_same(
            "a=1; b=2; clearvars a; disp(b); "
            "disp(exist('a','var'));")
        # struct / cell values as candidates
        self.assert_same(
            "st=struct('x',1); ce={1,'a'}; clear st ce; "
            "disp(exist('st','var'));")

    def test_delegations(self):
        # special forms stay with core
        self.assert_same("a=1; b=2; clear all; disp(a);")
        self.assert_same("a=1; clear; disp(exist('a','var'));")
        self.assert_same(
            "global g; g=5; clear global g; "
            "disp(exist('g','var'));")
        self.assert_same("a=1; clear functions; disp(a);")
        self.assert_same("a=1; clear classes; disp(a);")
        self.assert_same("a=1; clear import; disp(a);")
        self.assert_same(
            "a=1; b=2; c=3; clearvars -except b; disp(b);")
        # cleanup candidate: task must still run on clear
        self.assert_same(
            "c=onCleanup(@() disp('bye')); clear c; "
            "disp('after');")
        # cleanup reachable from another variable: no run
        self.assert_same(
            "c=onCleanup(@() disp('bye')); d=c; clear c; "
            "disp('after'); clear d; disp('end');")

    def test_restored_constants_are_copies(self):
        mr.Interpreter._clear_names = PATCHED["_clear_names"]
        it = mr.Interpreter()
        it.run(mr.parse_source("clear pi;"))
        first = it.env["pi"]
        it.run(mr.parse_source("clear pi;"))
        second = it.env["pi"]
        self.assertIsNot(first, second)
        first[0, 0] = 99.0
        self.assertNotEqual(float(second[0, 0]), 99.0)
        it.run(mr.parse_source("clear pi; disp(pi);"))
        self.assertAlmostEqual(float(it.env["pi"][0, 0]),
                               3.141592653589793)

    def test_production_chain(self):
        mr.Interpreter._clear_names = PRODUCTION
        it = mr.Interpreter()
        it.run(mr.parse_source(
            "clear st; for i=1:2000; st(i).x=i; "
            "st(i).y=2*i; end; disp(st(2000).y);"))
        self.assertEqual(it.env["st"].shape, (1, 2000))
        self.assertIn("4000", " ".join(it.output))


if __name__ == "__main__":
    unittest.main()
