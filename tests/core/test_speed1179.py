#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1179 (speed lane): struct build loop,
fused view/dict pass.

ext_speed1179 wraps _exec_for above ext_speed1172 and
takes exactly step 1172's form (1:n range, n >= 64,
distinct fields, absent or empty StructArray base, rhs
vectorizing bit-identically over the arange buffer); the
only change is construction: one fused comprehension over
the reshaped buffers mints each (1,1) view inside its
dict, no per-field view list is materialized, and fresh
rhs buffers are not copied (the first identity rhs takes
ownership of the arange, a second identity rhs copies, so
no two fields alias one buffer). Every other form
delegates whole to step 1172.

Every case is differential: the same source run with
_exec_for seated to mr._speed1179_originals (behaviour
before this step, step 1172's layer included) against
mr._speed1179_patched, comparing the whole environment bit
for bit (shape, fields, dict key order, dtype, raw bytes),
printed output, and error type and message. Representation
is asserted only where the point is that the taken path
fired (views sharing one buffer root per field, distinct
buffers across fields -- including two identity fields).
One test runs the production chain as loaded. The bench
is fuzz/bench1179.py.
"""
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1179_originals
PATCHED = mr._speed1179_patched
PRODUCTION = mr.Interpreter._exec_for
SEEDS = {"true", "false", "pi", "inf", "Inf", "nan", "NaN",
         "i", "j", "eps", "ans"}


def snap(v):
    if type(v) is np.ndarray:
        return ("nd", v.shape, str(v.dtype), v.tobytes())
    if isinstance(v, mr.StructArray):
        return ("struct", type(v).__name__, v.shape,
                tuple(v.fields),
                tuple(tuple(
                    (tuple(d), tuple(snap(d[f]) for f in v.fields))
                    for d in row) for row in v.data))
    if isinstance(v, mr.CellArray):
        return ("cell", v.shape,
                tuple(snap(x) for row in v.data for x in row))
    if isinstance(v, str):
        return ("str", v)
    return ("other", type(v).__name__, repr(v))


class Speed1179Guard(unittest.TestCase):
    def setUp(self):
        mr.Interpreter._exec_for = PATCHED["_exec_for"]

    def tearDown(self):
        mr.Interpreter._exec_for = PRODUCTION

    def both(self, source):
        out = []
        for arm in (ORIGINALS["_exec_for"],
                    PATCHED["_exec_for"]):
            mr.Interpreter._exec_for = arm
            it = mr.Interpreter()
            try:
                it.run(mr.parse_source(source))
                got = ("ok", tuple(sorted(
                    (k, snap(v)) for k, v in it.env.items()
                    if k not in SEEDS)))
            except Exception as e:  # noqa: BLE001 - compared
                got = ("error", type(e).__name__, str(e),
                       tuple(sorted(
                           (k, snap(v))
                           for k, v in it.env.items()
                           if k not in SEEDS)))
            out.append((got, list(it.output)))
        mr.Interpreter._exec_for = PATCHED["_exec_for"]
        return out

    def assert_same(self, source):
        pre, post = self.both(source)
        self.assertEqual(pre, post, source)
        return post

    def test_taken_forms(self):
        # bench form and field order
        self.assert_same(
            "clear st; for i=1:200; st(i).x=i; st(i).y=2*i; "
            "end; disp(size(st)); disp(st(200).y); disp(i);")
        self.assert_same(
            "clear st; for i=1:100; st(i).y=2*i; st(i).x=i; "
            "end; disp(fieldnames(st));")
        # general rhs, invariant, constant denominator
        self.assert_same(
            "clear st; k=3; for i=1:100; st(i).x=i*k+1; "
            "st(i).y=i/3; st(i).z=-i; end; disp(st(7).y);")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i*1.5+2; "
            "st(i).y=3\\i; end; disp(st(4).y);")
        # bool results and logical operators
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i>50; "
            "st(i).y=(i>10)&(i<20); st(i).z=~(i==7); end; "
            "disp(st(1).x); disp(st(15).y); disp(st(7).z);")
        # constant rhs (no loop variable)
        self.assert_same(
            "clear st; k=2.5; for i=1:100; st(i).x=k*2; "
            "st(i).y=7; end; disp(st(100).x);")
        # NaN / Inf invariants keep their bits
        self.assert_same(
            "clear st; k=0/0; m=1/0; for i=1:100; "
            "st(i).x=k+1; st(i).y=m-i; st(i).z=i*0; end;")
        # empty struct base, fields a subset of the body's
        self.assert_same(
            "st=struct('x',{},'y',{}); for i=1:100; "
            "st(i).x=i; st(i).y=2*i; end; disp(size(st));")
        self.assert_same(
            "st=struct('y',{}); for i=1:100; st(i).x=i; "
            "st(i).y=2*i; end; disp(fieldnames(st));")
        # identity rhs on two fields: no shared buffer
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i; st(i).y=i; "
            "end; st(1).x(1)=99; disp(st(1).y); "
            "disp(st(2).x);")

    def test_delegations(self):
        # pow, possibly-zero and zero denominators
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i^2; end; "
            "disp(st(10).x);")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=1/(i-50); end;")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i/0; end;")
        # complex and logical invariant, bool arithmetic
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i+1i; end; "
            "disp(st(2).x);")
        self.assert_same(
            "clear st; k=true; for i=1:100; st(i).x=i+k; "
            "end; disp(st(2).x);")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=(i>50)+1; end; "
            "disp(st(60).x);")
        # duplicate field, descending, stepped, under floor
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i; st(i).x=i*5; "
            "end; disp(st(3).x);")
        self.assert_same(
            "clear st; for i=100:-1:1; st(i).x=i; end; "
            "disp(st(1).x); disp(i);")
        self.assert_same(
            "clear st; for i=3:2:201; st(i).x=i; end; "
            "disp(size(st)); disp(st(201).x);")
        self.assert_same(
            "clear st; for i=1:10; st(i).x=i; end; "
            "disp(size(st));")
        # subscript not the loop variable, break, ID field
        self.assert_same(
            "clear st; for i=1:100; st(i+1).x=i; end; "
            "disp(size(st));")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i; "
            "if i==5; break; end; end; disp(size(st));")
        self.assert_same(
            "clear st; for i=1:100; st(i).ID=i; end; "
            "disp(size(st));")
        # non-empty and non-struct bases, extra base field
        self.assert_same(
            "st=struct('x',{1,2}); for i=1:100; st(i).x=i; "
            "end; disp(size(st)); disp(st(2).x);")
        self.assert_same(
            "st=5; for i=1:100; st(i).x=i; end;")
        self.assert_same(
            "st=struct('x',{},'z',{}); for i=1:100; "
            "st(i).x=i; end; disp(size(st)); disp(st(5).z);")

    def test_representation(self):
        mr.Interpreter._exec_for = PATCHED["_exec_for"]
        it = mr.Interpreter()
        it.run(mr.parse_source(
            "clear st; for i=1:200; st(i).x=i; st(i).y=2*i; "
            "end;"))
        st = it.env["st"]
        xs = [d["x"] for d in st.data[0]]
        ys = [d["y"] for d in st.data[0]]
        # one buffer root per field, distinct across fields
        def root(a):
            while a.base is not None:
                a = a.base
            return a
        self.assertIs(root(xs[0]), root(xs[-1]))
        self.assertIs(root(ys[0]), root(ys[-1]))
        self.assertIsNot(root(xs[0]), root(ys[0]))
        self.assertEqual(xs[0].shape, (1, 1))
        self.assertEqual(float(ys[-1][0, 0]), 400.0)
        # two identity fields: the first takes the arange,
        # the second must copy -- buffers stay distinct and
        # an in-place write through one is invisible to the
        # other and to sibling elements
        it.run(mr.parse_source(
            "clear st; for i=1:200; st(i).x=i; st(i).y=i; "
            "end;"))
        st = it.env["st"]
        xs = [d["x"] for d in st.data[0]]
        ys = [d["y"] for d in st.data[0]]
        self.assertIsNot(root(xs[0]), root(ys[0]))
        xs[0][0, 0] = 999.0
        self.assertEqual(float(ys[0][0, 0]), 1.0)
        self.assertEqual(float(xs[1][0, 0]), 2.0)

    def test_production_chain(self):
        mr.Interpreter._exec_for = PRODUCTION
        it = mr.Interpreter()
        it.run(mr.parse_source(
            "clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; "
            "end;"))
        st = it.env["st"]
        self.assertEqual(st.shape, (1, 2000))
        self.assertEqual(float(st.data[0][-1]["y"][0, 0]),
                         4000.0)


if __name__ == "__main__":
    unittest.main()
