#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1167 (speed lane): struct build loop.

ext_speed1167 wraps _exec_for above ext_speed1160 and takes
a range loop whose whole body is name(i).field = rhs;
statements on one target (subscript exactly the loop
variable, pure scalar rhs over the loop variable and
invariant scalars, >=64 iterations, base absent or an exact
StructArray), building the final grid directly with
buffer-backed (1,1) field views. Everything else delegates
whole to the captured predecessor.

Every case is differential: the same source run with
_exec_for seated to mr._speed1167_originals (behaviour
before this step, the whole statement chain included)
against mr._speed1167_patched, comparing the whole
environment bit for bit (shape, fields, dict key order,
dtype, raw bytes), printed output, and error type and
message. Representation is asserted only where the point is
that the taken path fired (views sharing one buffer root,
distinct filler empties). One test runs the production
chain as loaded. The bench is fuzz/bench1167.py.
"""
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1167_originals
PATCHED = mr._speed1167_patched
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


class Speed1167Guard(unittest.TestCase):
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

    def test_bench_form_and_rhs(self):
        self.assert_same(
            "clear st; for i=1:200; st(i).x=i; st(i).y=2*i; "
            "end; disp(size(st)); disp(st(200).y); disp(i);")
        self.assert_same(
            "clear st; for i=1:100; st(i).y=2*i; st(i).x=i; "
            "end; disp(fieldnames(st));")
        self.assert_same(
            "clear st; k=3; for i=1:100; st(i).x=i*k+1; "
            "st(i).y=i/3; st(i).z=-i; end; disp(st(7).y);")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i>50; "
            "st(i).y=i+1i; end; disp(st(1).x); disp(st(2).y);")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i; st(i).x=i*5; "
            "end; disp(st(3).x);")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=(i-50)^0.5; end;")

    def test_growth_shapes(self):
        self.assert_same(
            "st=struct('a',9); for i=2:100; st(i).x=i; end; "
            "disp(size(st)); disp(st(1).a); disp(st(1).x);")
        self.assert_same(
            "st=struct('x',{1;2}); for i=1:100; st(i).x=i*10; "
            "end; disp(size(st)); disp(st(100).x);")
        self.assert_same(
            "st=struct('x',{1,2;3,4}); for i=1:100; "
            "st(i).x=i*10; end; disp(size(st)); disp(st(2,3).x);")
        self.assert_same(
            "st=struct('x',{},'y',{}); for i=1:100; st(i).x=i; "
            "end; disp(size(st)); disp(st(5).y);")
        self.assert_same(
            "clear st; for i=100:-1:1; st(i).x=i; end; "
            "disp(st(1).x); disp(i);")
        self.assert_same(
            "clear st; for i=3:2:201; st(i).x=i; end; "
            "disp(size(st)); disp(st(4).x); disp(st(201).x);")

    def test_alias_value_semantics(self):
        self.assert_same(
            "st=struct('a',{1,2}); al=st; for i=1:100; "
            "st(i).x=i; end; disp(size(al)); disp(al(1).a); "
            "disp(size(st));")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i; end; "
            "b=st(1:5); st(3).x=99; disp(b(3).x);")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i; end; "
            "v=st(1).x; v(1)=99; disp(st(1).x); disp(v);")
        self.assert_same(
            "function build(); global st; "
            "for i=1:100; st(i).x=i; end; end; "
            "clear st; build(); disp(size(st)); disp(st(100).x);")

    def test_delegations(self):
        # below the iteration floor
        self.assert_same(
            "clear st; for i=1:10; st(i).x=i; end; disp(st(10).x);")
        # impure rhs / subscript not the bare loop variable
        self.assert_same(
            "clear st; for i=1:100; st(i).x=sin(i); end;")
        self.assert_same(
            "clear st; for i=1:100; st(i+1).x=i; end; "
            "disp(size(st));")
        # two targets, extra body statement, break
        self.assert_same(
            "clear st; clear su; for i=1:100; st(i).x=i; "
            "su(i).x=i; end; disp(size(su));")
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i; "
            "if i>5; break; end; end; disp(size(st));")
        # non-struct base errors identically
        self.assert_same(
            "st=5; for i=1:100; st(i).x=i; end;")
        # ID field present: hook territory, delegated
        self.assert_same(
            "st=struct('ID',1,'x',2); for i=1:100; st(i).x=i; "
            "end; disp(st(100).x);")
        # echo form without semicolons
        self.assert_same(
            "clear st; for i=1:100; st(i).x=i\nend;")

    def test_representation(self):
        it = mr.Interpreter()
        it.run(mr.parse_source(
            "clear st; for i=1:200; st(i).x=i; st(i).y=2*i; end;"))
        st = it.env["st"]
        xs = [d["x"] for d in st.data[0]]
        self.assertTrue(all(type(v) is np.ndarray for v in xs))
        self.assertEqual(len({id(v) for v in xs}), 200)
        roots = {id(v.base) for v in xs}
        self.assertEqual(len(roots), 1)
        self.assertTrue(all(v.shape == (1, 1) for v in xs))
        # gap fillers stay distinct empties, as sequential
        # growth leaves them
        it.run(mr.parse_source(
            "clear su; for i=3:2:201; su(i).x=i; end;"))
        su = it.env["su"]
        fillers = [su.data[0][k]["x"] for k in (0, 1, 3)]
        self.assertTrue(all(v.shape == (0, 0) for v in fillers))
        self.assertEqual(len({id(v) for v in fillers}), 3)

    def test_production_chain(self):
        mr.Interpreter._exec_for = PRODUCTION
        it = mr.Interpreter()
        it.run(mr.parse_source(
            "clear st; for i=1:2000; st(i).x=i; st(i).y=2*i; "
            "end;"))
        st = it.env["st"]
        self.assertEqual(st.shape, (1, 2000))
        self.assertEqual(st.fields, ["x", "y"])
        self.assertEqual(st.data[0][-1]["y"].item(), 4000.0)
        self.assertEqual(it.env["i"].item(), 2000.0)


if __name__ == "__main__":
    unittest.main()
