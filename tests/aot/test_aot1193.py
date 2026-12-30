#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1193 (speed lane): [S.field] comma-list
assembly without MultiOut + np.hstack over (1,1)s.

ext_speed1193 wraps Interpreter.eval and takes exactly a
matrix literal whose every cell is a plain name.field
read on an exact StructArray, field present, every value
an exact (1,1) ndarray of one shared dtype (kind
f/i/u/b/c), row widths equal, total >= 64; assembly is
np.fromiter over the element dicts in column-major
order. Everything else delegates whole, env pristine.

Every case is differential: the same source run with
eval seated to mr._speed1193_originals (behaviour before
this step) against mr._speed1193_patched, comparing the
whole environment bit for bit, printed output, and error
type and message. One test runs the production chain as
loaded. The bench is fuzz/bench1193.py.
"""
import contextlib
import io
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1193_originals
PATCHED = mr._speed1193_patched
PRODUCTION = mr.Interpreter.eval

BUILD = "for i=1:200; st(i).x=i; st(i).y=2*i; end;"


def snap(v):
    if type(v) is np.ndarray:
        return ("nd", v.shape, str(v.dtype), v.tobytes())
    if isinstance(v, mr.StructArray):
        return ("struct", v.shape, list(v.fields), [
            [(f, snap(d[f])) for f in v.fields]
            for row in v.data for d in row])
    return ("other", type(v).__name__, repr(v))


def run_case(arm, setup, src):
    mr.Interpreter.eval = arm
    it = mr.Interpreter()
    out = io.StringIO()
    err = None
    try:
        with contextlib.redirect_stdout(out):
            if setup:
                it.run(mr.parse_source(setup))
            it.run(mr.parse_source(src))
    except Exception as e:  # compared, not swallowed
        err = (type(e).__name__, str(e))
    env = {k: snap(v) for k, v in sorted(it.env.items())}
    return env, out.getvalue(), err


class TestSpeed1193(unittest.TestCase):
    def check(self, setup, src):
        pre = run_case(ORIGINALS["eval"], setup, src)
        post = run_case(PATCHED["eval"], setup, src)
        self.assertEqual(pre, post, src)

    def tearDown(self):
        mr.Interpreter.eval = PRODUCTION

    def test_taken_forms(self):
        for src in ("x=[st.x];", "x=[st.x st.y];",
                    "x=[st.x; st.y];", "s=sum([st.x]);",
                    "x=[[st.x]];", "x=[st.y st.x st.y];"):
            self.check(BUILD, src)

    def test_taken_shapes_and_dtypes(self):
        # column struct, 2-D struct (column-major order),
        # int64 / single / bool / complex fields, specials
        self.check("for i=1:200; st(i,1).x=i; end;",
                   "x=[st.x];")
        self.check(
            "for i=1:20; for j=1:20; "
            "st(i,j).x=i*100+j; end; end;", "x=[st.x];")
        self.check(
            "for i=1:200; st(i).x=int64(i); end;",
            "x=[st.x];")
        self.check(
            "for i=1:200; st(i).x=single(i); end;",
            "x=[st.x];")
        self.check(
            "for i=1:200; st(i).x=(i>100); end;",
            "x=[st.x];")
        self.check(
            "for i=1:200; st(i).x=i+2i; end;",
            "x=[st.x];")
        self.check(
            BUILD + " st(1).x=NaN; st(2).x=-0; "
            "st(3).x=Inf; st(4).x=-Inf;", "x=[st.x];")

    def test_delegations(self):
        # small, mixed dtype, non-(1,1), string field,
        # missing field/var, unequal widths, dynamic
        # field, plain literal, empty struct
        self.check("for i=1:10; st(i).x=i; end;",
                   "x=[st.x];")
        self.check(
            "for i=1:200; st(i).x=i; "
            "st(i).y=int64(i); end;", "x=[st.x st.y];")
        self.check(BUILD + " st(5).x=[1 2];", "x=[st.x];")
        self.check(
            "for i=1:200; st(i).x='a'; end;", "x=[st.x];")
        self.check(BUILD, "x=[st.zzz];")
        self.check(BUILD, "x=[nope.x];")
        self.check(
            BUILD + " for i=1:100; st2(i).x=i; end;",
            "x=[st.x; st2.x];")
        self.check(BUILD, "x=[st.('x')];")
        self.check("", "x=[1 2; 3 4];")
        self.check("st=struct('x',{});", "x=[st.x];")
        self.check(BUILD, "x=[0 st.x];")

    def test_production_chain(self):
        mr.Interpreter.eval = PRODUCTION
        it = mr.Interpreter()
        it.run(mr.parse_source(BUILD + " x=[st.x];"))
        self.assertEqual(it.env["x"].shape, (1, 200))
        self.assertEqual(it.env["x"][0, 0], 1.0)
        self.assertEqual(it.env["x"][0, -1], 200.0)


if __name__ == "__main__":
    unittest.main()
