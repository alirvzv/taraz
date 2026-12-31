#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1289 (speed lane): the whole scalar
accumulation loop for i=a:b, s=s+st(i).x; end taken at
the _exec seat above step 1285.

Differential: the same source run with
mr._speed1289_enabled cleared (the wrapper delegates
whole: the full pre-step stack) against it set,
comparing the whole environment bit for bit (lazy
struct columns compared as column bytes, without
materializing), printed output, and error type and
message. Cases cover the fast shapes (lazy struct() /
pure / sin builds, plain grid, 2x2 column-major,
descending and stepped and variable-bound ranges,
order-sensitive / Inf / NaN / -0 / subnormal values,
pre-loop aliases of s, i and st, nesting in if and in
a multi-statement outer for), the delegations (empty /
non-integer / zero-step ranges, out-of-bounds and
missing-field errors with partial effects caught by
try/catch, undefined or non-(1,1)-float64 accumulator,
logical / complex / hole field values, 1x1 and
fit-field bases, dynamic field, two-index and computed
subscripts, wider and echo bodies, name collisions,
expression bounds, inside a user function), and an
st.m shadow file present both with st a struct variable
(indexing wins, as core) and with st undefined (the
.m function is called, as core). A loose interleaved
timing witness pins the win with an s=s+i loop as
no-regression control. The bench is fuzz/bench1289.py.
"""
import contextlib
import gc
import io
import os
import statistics
import tempfile
import time
import unittest

import numpy as np

import mr
from mr import run_source

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1289_enabled
# Step 1366 seats above 1289 on this form; toggle it with
# 1289 so the differential and timing witness still
# measure the 1289 layer (test_speed1313's pattern).
ENABLED1366 = getattr(mr, "_speed1366_enabled", None)
LAZY = getattr(mr, "_LazyStructArray1232", None)


def canon(value):
    if LAZY is not None and type(value) is LAZY:
        return ("lazy", tuple(value.fields), value.shape,
                tuple((c.dtype.str, c.shape, c.tobytes())
                      for c in value._cols1232))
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
    try:
        ENABLED[0] = flag
        if ENABLED1366 is not None:
            ENABLED1366[0] = flag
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
        if ENABLED1366 is not None:
            ENABLED1366[0] = True


BUILD = "for i=1:50, st(i)=struct('x',i,'y',2*i); end; "
PURE = "for i=1:50, st(i).x=i; st(i).y=2*i; end; "


class Differential(unittest.TestCase):
    def check(self, src):
        pre = run_arm(src, False)
        post = run_arm(src, True)
        self.assertEqual(pre, post, src)

    def test_fast_shapes(self):
        self.check(BUILD + "s=0; for i=1:50, s=s+st(i).x; end")
        self.check(PURE + "s=0; for i=1:50, s=s+st(i).x; end")
        self.check("for i=1:50, st(i).x=sin(i); end; "
                   "s=0; for i=1:50, s=s+st(i).x; end")
        self.check(BUILD + "s=0; for i=1:50, s=s+st(i).y; end")
        # plain grid and 2x2 column-major linear order
        self.check("st=struct('x',{1,2,3}); s=0; "
                   "for i=1:3, s=s+st(i).x; end")
        self.check("st(2,2).x=4; st(1,1).x=1; st(2,1).x=2; "
                   "st(1,2).x=3; s=0; "
                   "for i=1:4, s=s+st(i).x; end")
        # ranges: descending, stepped, subrange, var bounds
        self.check(BUILD + "s=0; for i=50:-1:1, s=s+st(i).x; end")
        self.check(BUILD + "s=0; for i=1:2:50, s=s+st(i).x; end")
        self.check(BUILD + "s=0; for i=10:20, s=s+st(i).x; end")
        self.check(BUILD + "n=50; s=0; for i=1:n, s=s+st(i).x; end")
        self.check(BUILD + "n=50; m=2; s=0; "
                   "for i=1:m:n, s=s+st(i).x; end")
        self.check(BUILD + "n=50; s=0; "
                   "for i=n:-1:1, s=s+st(i).x; end")
        # other names; nonzero and -0 accumulator
        self.check(BUILD + "total=100; "
                   "for k=1:50, total=total+st(k).x; end")
        self.check(BUILD + "s=-0; for i=1:50, s=s+st(i).x; end")
        # order-sensitive and special values, bit for bit
        self.check("st=struct('x',{1e16,1,-1e16,1}); s=0; "
                   "for i=1:4, s=s+st(i).x; end")
        self.check("st=struct('x',{inf,-inf,nan,-0,5e-324}); "
                   "s=0; for i=1:5, s=s+st(i).x; end")
        self.check("for i=1:5, st(i).x=(-1)^i*1e15+i; end; "
                   "s=0; for i=1:5, s=s+st(i).x; end")
        # pre-loop aliases keep their values; base untouched
        self.check(BUILD + "s=7; t=s; "
                   "for i=1:50, s=s+st(i).x; end")
        self.check(BUILD + "s=7; i=s; "
                   "for i=1:50, s=s+st(i).x; end")
        self.check(BUILD + "u=st; s=0; "
                   "for i=1:50, s=s+st(i).x; end; "
                   "w=sum([u.x]);")
        # nesting: in if, and in a multi-statement outer for
        self.check(BUILD + "s=0; if 1, "
                   "for i=1:50, s=s+st(i).x; end; end")
        self.check(BUILD + "s=0; for r=1:2, q=r; "
                   "for i=1:50, s=s+st(i).x; end; end")

    def test_delegations_and_errors(self):
        # ranges that delegate whole
        self.check(BUILD + "i=99; s=5; "
                   "for i=1:0, s=s+st(i).x; end")
        self.check(BUILD + "s=0; for i=1.5:4, s=s+st(i).x; end")
        self.check(BUILD + "s=0; for i=1:0:50, s=s+st(i).x; end")
        self.check(BUILD + "s=0; for i=1:50-1, s=s+st(i).x; end")
        self.check(BUILD + "n=[1 50]; s=0; "
                   "for i=1:n, s=s+st(i).x; end")
        # errors, partial effects observed through try/catch
        self.check(BUILD + "s=0; try, "
                   "for i=1:60, s=s+st(i).x; end; "
                   "catch, end")
        self.check(BUILD + "s=0; try, "
                   "for i=1:50, s=s+st(i).zz; end; "
                   "catch, end")
        self.check(BUILD + "try, "
                   "for i=1:50, s=s+st(i).x; end; "
                   "catch, end")
        self.check("s=0; try, for i=1:3, s=s+st(i).x; end; "
                   "catch, end")
        # accumulator shapes that delegate
        self.check(BUILD + "s=1+1i; "
                   "for i=1:50, s=s+st(i).x; end")
        self.check(BUILD + "s=true; "
                   "for i=1:50, s=s+st(i).x; end")
        self.check(BUILD + "s=[0 0]; "
                   "for i=1:50, s=s+st(i).x; end")
        # field value shapes that delegate
        self.check("st=struct('x',true); "
                   "st(2)=struct('x',true); s=0; "
                   "for i=1:2, s=s+st(i).x; end")
        self.check("st=struct('x',1+2i); "
                   "st(2)=struct('x',3); s=0; "
                   "for i=1:2, s=s+st(i).x; end")
        self.check("st(3).x=3; s=0; "
                   "for i=1:3, s=s+st(i).x; end")
        # 1x1 and fit-field bases delegate (hook territory)
        self.check("st=struct('x',5); s=0; "
                   "for i=1:1, s=s+st(i).x; end")
        self.check("for i=1:3, st(i)=struct('type',1,"
                   "'category',2,'formula',3,'coeffnames',4,"
                   "'independent',5,'dependent',6,"
                   "'problem',7,'x',i); end; s=0; "
                   "for i=1:3, s=s+st(i).x; end")
        # wider body / subscript / field shapes delegate
        self.check(BUILD + "s=0; for i=1:50, s=s+st(i).x; "
                   "q=i; end")
        self.check(BUILD + "s=0; for i=1:50, s=s+st(1,i).x; end")
        self.check(BUILD + "s=0; for i=1:50, s=s+st(i+0).x; end")
        self.check(BUILD + "f='x'; s=0; "
                   "for i=1:50, s=s+st(i).(f); end")
        self.check(BUILD + "s=0; for i=1:50, s=st(i).x+s; end")
        self.check(BUILD + "s=0; for i=1:50, s=s-st(i).x; end")
        # echo body prints identically
        self.check(BUILD + "s=0; for i=1:3, s=s+st(i).x end")
        # name collisions delegate
        self.check(BUILD + "s=0; for s=1:50, s=s+st(s).x; end")
        self.check(BUILD + "for i=1:3, st=st+st(i).x; end")
        # base not a struct delegates
        self.check("st=[10 20 30]; s=0; try, "
                   "for i=1:3, s=s+st(i).x; end; catch, end")
        # inside a user function delegates
        self.check("function s=f(st)\ns=0;\n"
                   "for i=1:3, s=s+st(i).x; end\nend\n"
                   "st=struct('x',{1,2,3}); out=f(st);")

    def test_m_file_shadow(self):
        # st.m present: a struct variable still indexes
        # (core resolution); st undefined still calls the
        # .m function. Both arms must agree bit for bit.
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                with open(os.path.join(d, "st.m"),
                          "w") as fh:
                    fh.write("function y=st(x)\n"
                             "y=struct('x',42);\nend\n")
                self.check(BUILD + "s=0; "
                           "for i=1:50, s=s+st(i).x; end")
                self.check("s=0; for i=1:3, s=s+st(i).x; end")
            finally:
                os.chdir(old)


class TimingWitness(unittest.TestCase):
    def _interleaved(self, src, reps):
        pre, post = [], []
        for _ in range(reps):
            ENABLED[0] = False
            if ENABLED1366 is not None:
                ENABLED1366[0] = False
            gc.collect()
            t0 = time.process_time()
            run_source(src)
            pre.append(time.process_time() - t0)
            ENABLED[0] = True
            if ENABLED1366 is not None:
                ENABLED1366[0] = True
            gc.collect()
            t0 = time.process_time()
            run_source(src)
            post.append(time.process_time() - t0)
        ENABLED[0] = True
        if ENABLED1366 is not None:
            ENABLED1366[0] = True
        return statistics.median(pre), \
            statistics.median(post)

    def test_accum_loop_faster_scalar_control(self):
        src = ("for i=1:2000, st(i)=struct('x',i,'y',2*i); "
               "end; s=0; for i=1:2000, s=s+st(i).x; end")
        run_source(src)  # warm
        pre, post = self._interleaved(src, 9)
        self.assertLess(post, 0.25 * pre,
                        f"accum pre {pre*1e3:.1f}ms "
                        f"post {post*1e3:.1f}ms")
        pre, post = self._interleaved(
            "s=0; for i=1:2000, s=s+i; end", 9)
        self.assertLess(post, 1.35 * pre,
                        f"s=s+i control pre {pre*1e3:.2f}ms "
                        f"post {post*1e3:.2f}ms")


if __name__ == "__main__":
    unittest.main()
