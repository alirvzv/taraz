#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1272 (speed lane): scalar struct
element and field reads (st(i), st(i).x, st(i,j).x)
answered directly from the lazy column or plain grid,
above the eval wrapper chain, with the step-1058
_simple_scalar_value seat for (1,1) float64/bool
field values.

Differential: the same source run with
mr._speed1272_enabled cleared (both wrappers delegate
whole: the full pre-step stack) against it set,
comparing the whole environment bit for bit, printed
output, and error type and message. Cases cover the
fast shapes (lazy float64/bool columns from all three
build forms, plain and 2-D grids, two subscripts, end
and end-1, compound and nested subscripts, element
reads and their mutation semantics, a struct variable
shadowing a builtin name), the delegations (missing
and dynamic field, vector/mask/colon subscripts,
multi-output requests, char/cell field values,
fit-object and waveform-generator shaped bases the
struct-call hook may claim), and errors (zero,
negative, fractional, out-of-bounds). Separate cases
prove the base stays lazy after scalar reads and the
readall arm still answers afterwards, the fast shape
agrees inside a user function, and a loose interleaved
timing witness pins the scalar-loop win with the build
as no-regression control. The bench is
fuzz/bench1272.py.
"""
import contextlib
import gc
import io
import os
import statistics
import time
import unittest

import numpy as np

import mr
from mr import run_source

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1272_enabled
ENABLED1289 = mr._speed1289_enabled
BUILD = ("for i=1:100, st(i)=struct('x',i,'y',2*i); "
         "end; ")
SIN_BUILD = ("for i=1:100, st(i).x=sin(i); "
             "st(i).y=2*i; end; ")
PURE_BUILD = ("for i=1:100, st(i).x=i; st(i).y=2*i; "
              "end; ")
BIG_BUILD = ("for i=1:2000, st(i)=struct('x',i,"
             "'y',2*i); end; ")


def canon(value):
    if isinstance(value, np.ndarray):
        return ("nd", value.dtype.str, value.shape,
                value.tobytes())
    if isinstance(value, mr.StructArray):
        return ("struct", tuple(value.fields),
                tuple(tuple(canon(el) for el in row)
                      for row in value.data))
    if isinstance(value, mr.CellArray):
        return ("cell", tuple(tuple(canon(el) for el in
                                    row)
                              for row in value.data))
    if isinstance(value, dict):
        return ("dict", tuple((k, canon(v))
                              for k, v in value.items()))
    if isinstance(value, (list, tuple)):
        return ("seq", tuple(canon(v) for v in value))
    return ("other", type(value).__name__, repr(value))


def run_arm(src, flag):
    old = ENABLED[0]
    old1289 = ENABLED1289[0]
    try:
        ENABLED[0] = flag
        ENABLED1289[0] = flag
        buf = io.StringIO()
        err = None
        env = None
        with contextlib.redirect_stdout(buf):
            try:
                env = run_source(src).env
            except Exception as exc:  # noqa: BLE001
                err = (type(exc).__name__, str(exc))
        return (None if env is None else
                {k: canon(v) for k, v in env.items()},
                buf.getvalue(), err)
    finally:
        ENABLED[0] = old
        ENABLED1289[0] = old1289


class Differential(unittest.TestCase):
    def check(self, src):
        pre = run_arm(src, False)
        post = run_arm(src, True)
        self.assertEqual(pre, post, src)

    def test_fast_shapes(self):
        self.check(BUILD + "a=st(3).x; b=st(100).y;")
        self.check(SIN_BUILD + "a=st(3).x;")
        self.check(PURE_BUILD + "a=st(3).y;")
        self.check(BUILD + "s=0; for i=1:100, "
                           "s=s+st(i).x; end")
        self.check(BUILD + "s=0; for i=1:100, "
                           "s=s+st(1,i).x; end")
        self.check(BUILD + "a=st(end).x; b=st(end-1).y;")
        self.check(BUILD + "i=3; a=st(i+1).x; "
                           "b=st(2*i).y;")
        self.check(BUILD + "a=st(st(1).x+2).x;")
        self.check(BUILD + "a=st(3); b=a.x; c=a.y;")
        self.check(BUILD + "s=0; for i=1:100, a=st(i); "
                           "s=s+a.x; end")
        # mutation of the answer cannot reach the base
        self.check(BUILD + "a=st(3).x; a(1)=99; "
                           "b=st(3).x;")
        self.check(BUILD + "a=st(3); a.x=99; b=st(3).x;")
        # bool column keeps bool dtype
        self.check("for i=1:100, st(i).x=i>50; "
                   "st(i).y=2*i; end; a=st(3).x; "
                   "b=st(75).x; c=st(75);")
        # plain grids: scalar struct, 2-D, unwritten
        self.check("s.x=5; s.y=6; a=s(1).x; b=s(1);")
        self.check("st(2,3).x=7; a=st(2,3).x; b=st(6).x; "
                   "c=st(5).x; d=st(2,3);")
        # a struct variable shadows a builtin name
        self.check("length(1).x=5; length(2).x=6; "
                   "a=length(2).x; b=length(1);")
        # scalar read then readall: values unchanged
        self.check(BUILD + "a=st(3).x; "
                           "s=sum([st.x])+sum([st.y]); "
                           "n=length(st);")

    def test_delegations_and_errors(self):
        # index errors keep the core message exactly
        self.check(BUILD + "a=st(0).x;")
        self.check(BUILD + "a=st(-1).x;")
        self.check(BUILD + "a=st(1.5).x;")
        self.check(BUILD + "a=st(101).x;")
        self.check(BUILD + "a=st(2,1).x;")
        self.check(BUILD + "a=st(nan).x;")
        self.check(BUILD + "a=st(inf).x;")
        # missing and dynamic field delegate
        self.check(BUILD + "a=st(1).z;")
        self.check(BUILD + "a=st(1).('x');")
        # vector, mask and colon subscripts delegate
        self.check(BUILD + "i=[1 2]; a=st(i).x;")
        self.check(BUILD + "a=st(true).x;")
        self.check(BUILD + "a=st(:).x;")
        self.check(BUILD + "a=st([1 2]);")
        # multi-output requests delegate
        self.check(BUILD + "[a,b]=st(1).x;")
        self.check(BUILD + "[a,b]=st(1);")
        # non-scalar field values delegate in the
        # simple seat and answer whole in eval
        self.check("st(1).x='hi'; st(2).x='yo'; "
                   "a=st(2).x;")
        self.check("st(1).x={1,2}; a=st(1).x;")
        self.check("st(1).x=[1 2 3]; st(2).x=[4 5]; "
                   "a=st(1).x; s=sum(a);")
        # bases the struct-call hook may claim delegate:
        # fit-object field set, waveform generator 1x1
        self.check("st=struct('type','poly1',"
                   "'category','poly','formula','',"
                   "'coeffnames',{{}},'independent',{{}},"
                   "'dependent',{{}},'problem',{{}}); "
                   "a=st(1);")
        self.check("st=struct('WaveformGeneratorType',"
                   "'dvbs2'); a=st(1).WaveformGeneratorType;")
        # empty struct array delegates
        self.check("st=struct('x',{}); a=st(1).x;")

    def test_base_stays_lazy(self):
        env = run_source(
            BIG_BUILD + "s=0; for i=1:2000, "
                        "s=s+st(i).x; end; a=st(3);"
            ).env
        st = env["st"]
        self.assertEqual(type(st).__name__,
                         "_LazyStructArray")
        self.assertEqual(
            float(np.asarray(env["s"]).ravel()[0]),
            2001000.0)
        # materialization afterwards is unchanged
        self.check(BUILD + "a=st(3).x; b=st(100).y; "
                           "s=sum([st.x]);")

    def test_inside_user_function(self):
        self.check(
            "function s=rd(st)\n"
            "s=0; for i=1:100, s=s+st(i).x; end\n"
            "end\n" + BUILD + "out=rd(st);")


class TimingWitness(unittest.TestCase):
    def _interleaved(self, src, reps):
        pre, post = [], []
        for _ in range(reps):
            ENABLED[0] = False
            ENABLED1289[0] = False
            gc.collect()
            t0 = time.process_time()
            run_source(src)
            pre.append(time.process_time() - t0)
            ENABLED[0] = True
            ENABLED1289[0] = True
            gc.collect()
            t0 = time.process_time()
            run_source(src)
            post.append(time.process_time() - t0)
        ENABLED[0] = True
        ENABLED1289[0] = True
        return statistics.median(pre), \
            statistics.median(post)

    def test_scalar_loop_faster_build_control(self):
        run_source(BIG_BUILD + "a=st(1).x;")  # warm
        pre, post = self._interleaved(
            BIG_BUILD + "s=0; for i=1:2000, "
                        "s=s+st(i).x; end", 7)
        self.assertLess(post, 0.35 * pre,
                        f"scalar loop pre {pre*1e3:.1f}ms "
                        f"post {post*1e3:.1f}ms")
        pre, post = self._interleaved(
            BIG_BUILD.rstrip("; "), 21)
        self.assertLess(post, 1.35 * pre,
                        f"build control pre "
                        f"{pre*1e6:.0f}us post "
                        f"{post*1e6:.0f}us")


if __name__ == "__main__":
    unittest.main()
