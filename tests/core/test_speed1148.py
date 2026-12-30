#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1148 (speed lane): struct-array field
assignment, third cut.

ext_speed1148 wraps _exec above the dispatch wrappers
(ext_speed1136/1131/1121), the core dispatch and the two
ext_compat exec_lassign guards (audited: both trigger only
on TableArray bases, so an exact StructArray base with two
steps delegates in both), taking exactly the step-1141
subset with a per-statement plan cache and inlined
evaluation. Everything else delegates whole to the captured
_exec predecessor before anything is evaluated.

Every case is differential: the same source run with _exec
seated to mr._speed1148_originals (the whole chain before
this step) against mr._speed1148_patched, comparing the
whole environment (shape, fields, dtype and raw bytes
recursively), printed output, and error type and message
where the source errors. The aliasing cases are the point:
a second reference through a variable, a slice, a cell, a
struct field, a function argument, a global store or a
shared nested workspace must never observe the in-place
write. One test runs the production chain as loaded. The
bench is fuzz/bench1148.py.
"""
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1148_originals
PATCHED = mr._speed1148_patched
CHAIN = mr.Interpreter._exec
SEEDS = {"true", "false", "pi", "inf", "nan", "i", "j",
         "eps", "ans"}


def seat(methods):
    for name, fn in methods.items():
        setattr(mr.Interpreter, name, fn)


def snap(v):
    if type(v) is np.ndarray:
        return ("nd", v.shape, str(v.dtype), v.tobytes())
    if isinstance(v, mr.StructArray):
        return ("struct", type(v).__name__, v.shape,
                tuple(v.fields),
                tuple(tuple(snap(d[f]) for f in v.fields)
                      for row in v.data for d in row))
    if isinstance(v, mr.CellArray):
        return ("cell", v.shape,
                tuple(snap(x) for row in v.data for x in row))
    if isinstance(v, mr.ClassObject):
        return ("object", v.cls.name, v.shape,
                tuple(tuple(sorted(
                    (k, snap(x)) for k, x in d.items()))
                    for row in v.data for d in row))
    if isinstance(v, str):
        return ("str", v)
    return ("other", type(v).__name__, repr(v))


class Speed1148Guard(unittest.TestCase):
    def setUp(self):
        seat(PATCHED)

    def tearDown(self):
        seat(PATCHED)

    def both(self, source):
        out = []
        for methods in (ORIGINALS, PATCHED):
            seat(methods)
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
        seat(PATCHED)
        return out

    def assert_same(self, source):
        pre, post = self.both(source)
        self.assertEqual(pre, post, source)
        return post

    def test_bench_form_and_growth(self):
        self.assert_same(
            "clear st; for i=1:50; st(i).x=i; st(i).y=2*i; "
            "end; disp(size(st)); disp(st(50).y);")
        self.assert_same(
            "st(1).x=1; st(5).x=5; st(3).x=3; "
            "disp(size(st)); disp(st(4).x);")
        self.assert_same(
            "st(1).x=1; st(4,1).x=4; st(2,1).x=2; "
            "disp(size(st));")
        self.assert_same(
            "st(2,3).x=1; st(1,1).x=2; st(3,2).x=3; "
            "disp(size(st));")
        self.assert_same(
            "st=struct('x',{1,2;3,4}); st(5).x=9; "
            "st(6).x=10; st(9).x=11; disp(size(st));")
        self.assert_same(
            "st=struct('x',{1;2}); st(4).x=9; disp(size(st));")
        self.assert_same(
            "st=repmat(struct('x',1),2,0); st(3).x=9; "
            "disp(size(st));")
        self.assert_same(
            "st(1).x=1; st(2).y=2; for i=3:20; st(i).x=i; "
            "st(i).y=-i; end; disp(st(20).y);")

    def test_alias_value_semantics(self):
        self.assert_same(
            "clear st; for i=1:10; st(i).x=i; end; b=st; "
            "st(1).x=999; st(11).x=11; disp(b(1).x); "
            "disp(size(b)); disp(size(st));")
        self.assert_same(
            "clear st; for i=1:10; st(i).x=i; end; "
            "b=st(1:5); st(3).x=99; disp(b(3).x);")
        self.assert_same(
            "clear st; for i=1:5; st(i).x=i; end; c={st}; "
            "st(1).x=9; disp(c{1}(1).x);")
        self.assert_same(
            "clear st; for i=1:5; st(i).x=i; end; "
            "outer.inner=st; st(1).x=9; "
            "disp(outer.inner(1).x);")
        self.assert_same(
            "function s=f(s); for i=1:5; s(i).x=i; end; "
            "end; clear e; e(1).x=1; g=f(e); disp(e(1).x); "
            "disp(size(e)); disp(g(5).x);")
        self.assert_same(
            "clear st; for i=1:5; st(i).x=i; end; "
            "st(6).x=6; b=st; for i=1:6; st(i).x=-i; end; "
            "disp(b(6).x); disp(st(6).x);")

    def test_scopes(self):
        self.assert_same(
            "global g; clear g; g(1).x=1; "
            "function h(); global g; for i=2:5; g(i).x=i; "
            "end; end; h(); disp(size(g)); disp(g(5).x);")
        self.assert_same(
            "function outer(); st(1).x=1; inner(); "
            "disp(st(3).x); function inner(); "
            "for i=2:3; st(i).x=i; end; end; end; outer();")

    def test_pure_shapes_and_delegation(self):
        self.assert_same(
            "i=3; st(1).x=i; st(2).x=2*i; st(3).x=i+1; "
            "st(4).x=i-1; st(5).x=i/2; st(6).x=-i; "
            "st(7).x=+i; st(8).x=true; c=false; st(9).x=c; "
            "st(10).x=c+1; st(11).x=-c; st(12).x=-1*c; "
            "st(13).x=c*-1; z=0; st(14).x=-z; "
            "st(15).x=-1*z; st(16).x=z/-1;")
        self.assert_same(
            "st(1).x=1/0; st(2).x=0/0; st(3).x=-0; "
            "i=0; st(4).x=1/i; st(5).x=sqrt(2); "
            "st(6).x=st(3).x;")
        self.assert_same(
            "a=single(3); st(1).x=a; b=int32(7); "
            "st(2).x=b; st(3).x=2*b; st(4).x='hi'; "
            "st(5).x=[1 2];")
        self.assert_same(
            "i=2; st(i+1).x=1; st(2*i).x=2; st(i).x=3; "
            "disp(size(st));")
        for src in (
                "st(0).x=1;", "st(-1).x=1;", "st(1.5).x=1;",
                "st(true).x=1;", "st(inf).x=1;",
                "st(nan).x=1;", "st(nope).x=1;",
                "st(1).x=nope;", "st(0).x=nope;",
                "x=5; x(1).y=1;", "st='abc'; st(1).x=1;",
                "st(1).x.y=1; disp(st(1).x.y);",
                "st(end+1).x=1; st(end+1).x=2; "
                "disp(size(st));",
                "st(1).x=1",  # echo, no semicolon
        ):
            self.assert_same(src)

    def test_hook_markers_delegate(self):
        self.assert_same(
            "st(1).ID=5; st(1).x=1; st(2).ID=6; "
            "st(2).x=2; disp(st(2).x);")
        self.assert_same(
            "st(1).s='hi'; st(1).x=2; st(2).s='yo'; "
            "st(2).x=3; disp(st(2).x);")

    def test_table_guards_still_decide(self):
        # The two ext_compat exec_lassign guards this layer
        # seats above trigger only on TableArray bases; those
        # forms must still be decided by them, identically.
        self.assert_same(
            "T=table([1;2],[3;4]); T.Variables=[9 9;8 8]; "
            "disp(T.Variables);")
        self.assert_same(
            "T=table(); T.A=[1;2;3]; disp(height(T)); "
            "disp(T.A);")

    def test_production_chain(self):
        # The chain as loaded, this layer on top; the build
        # must be correct and the alias must not observe the
        # write.
        seat({"_exec": CHAIN})
        try:
            it = mr.Interpreter()
            it.run(mr.parse_source(
                "clear st; for i=1:20; st(i).x=i; "
                "st(i).y=2*i; end; b=st; st(1).x=999; "
                "st(21).x=21;"))
            st, b = it.env["st"], it.env["b"]
            self.assertEqual(st.shape, (1, 21))
            self.assertEqual(b.shape, (1, 20))
            self.assertEqual(b.data[0][0]["x"].item(), 1.0)
            self.assertEqual(st.data[0][0]["x"].item(), 999.0)
            self.assertEqual(st.data[0][19]["y"].item(), 40.0)
        finally:
            seat(PATCHED)


if __name__ == "__main__":
    unittest.main()
