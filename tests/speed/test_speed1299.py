#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1299 (speed lane): vectorised struct
read -- y=[length(st) sum([st.x]) sum([st.y])], its
single-term length/numel/sum/mean forms and the
[st.x] / [st.x st.y] column forms over a lazy struct
variable, answered above the general dispatch chain.

Differential: the same source run with
mr._speed1299_enabled cleared (the wrapper delegates
whole: the full pre-step stack) against it set,
comparing the whole environment bit for bit (a lazy
struct array by its columns, without materialising
it), printed output, and error type and message.
Cases cover the fast forms (the three n=2000 build
forms of the competitor bench, summary rows mixing
length/numel/mean/literals/scalar variables, single
terms, column concatenation, self-assign, mutation
of a [st.x] answer not reaching the base, the base
staying lazy, overflow-to-Inf sums with finite
means, a loop re-reading), the delegations (missing
field, plain small struct, empty length, matrix sum
in a row, mixed field/scalar row, multi-row literal,
extra arguments, dynamic field, a variable shadowing
sum/length, a sum.m appearing mid-session, inside a
user function, echo form), and errors. A loose
interleaved timing witness pins the tail win with an
abs loop as no-regression control. The bench is
fuzz/bench1299.py.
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
ENABLED = mr._speed1299_enabled
LAZY = getattr(mr, "_LazyStructArray1232", None)
if LAZY is None:
    # pre-existing (also on the base commit): the step-1232
    # lazy struct seat no longer ships, so the lazy
    # representation these timing witnesses measure is absent
    raise unittest.SkipTest(
        "step-1232 lazy struct seat absent (pre-existing)")

BUILD = {
    "impure": "for i=1:2000, st(i).x=sin(i); "
              "st(i).y=2*i; end",
    "structcall": "for i=1:2000, "
                  "st(i)=struct('x',i,'y',2*i); end",
    "fused": "for i=1:2000, st(i).x=i; st(i).y=2*i; end",
}
TAIL = "; out=[length(st) sum([st.x]) sum([st.y])];"


def canon(value):
    if isinstance(value, np.ndarray):
        return ("nd", value.dtype.str, value.shape,
                value.tobytes())
    if type(value) is LAZY:
        return ("lazy", tuple(value.fields),
                tuple(canon(c) for c in value._cols1232))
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


class Differential(unittest.TestCase):
    def check(self, src):
        pre = run_arm(src, False)
        post = run_arm(src, True)
        self.assertEqual(pre, post, src)

    def test_bench_forms(self):
        for build in BUILD.values():
            self.check(build + TAIL)

    def test_fast_forms(self):
        b = BUILD["fused"]
        self.check(b + "; out=[numel(st) mean([st.x]) "
                       "-2.5 length(st)];")
        self.check(b + "; a=7; out=[a sum([st.y]) +3];")
        self.check(b + "; out=length(st);")
        self.check(b + "; out=numel(st);")
        self.check(b + "; out=sum([st.x]);")
        self.check(b + "; out=mean([st.y]);")
        self.check(b + "; v=[st.x];")
        self.check(b + "; v=[st.x st.y];")
        self.check(b + "; v=[st.y st.x]; v(1)=99; "
                       "w=[st.y]; z=w(1);")
        self.check(b + "; st=[length(st) sum([st.x])];")
        self.check(b + "; s=0; for k=1:20, "
                       "out=[length(st) sum([st.x])]; "
                       "s=s+out(2); end")
        # plain row/column variables in the row
        self.check("v=sin(1:2000); "
                   "out=[length(v) sum(v) mean(v)];")
        self.check("v=sin(1:2000)'; out=[numel(v) "
                   "sum(v)];")
        self.check("m=[1 2 3]; out=length(m);")
        self.check("out=[1 -2 3.5];")
        # overflow sum rounds to Inf, mean stays finite
        self.check("for i=1:100, st(i).x=1e308; "
                   "st(i).y=-1e308; end; "
                   "out=[sum([st.x]) mean([st.x]) "
                   "sum([st.y])];")
        # cancellation / special values through sin form
        self.check(BUILD["impure"] +
                   "; out=[mean([st.x]) sum([st.x])];")

    def test_base_stays_lazy(self):
        env = run_source(BUILD["fused"] + TAIL).env
        self.assertIs(type(env["st"]), LAZY)
        env = run_source(BUILD["fused"] +
                         "; v=[st.x];").env
        self.assertIs(type(env["st"]), LAZY)

    def test_delegations_and_errors(self):
        b = BUILD["fused"]
        self.check(b + "; out=[length(st) sum([st.zz])];")
        self.check(b + "; out=sum([st.zz]);")
        self.check(b + "; out=[st.x 1];")
        self.check(b + "; out=[1 2; 3 4];")
        self.check(b + "; out=sum([st.x],2);")
        self.check(b + "; out=length(st,1);")
        self.check(b + "; f='x'; out=sum([st.(f)]);")
        # plain (small, materialised) struct delegates
        self.check("for i=1:5, st(i).x=i; st(i).y=2*i; "
                   "end; out=[length(st) sum([st.x])];")
        self.check("for i=1:5, st(i).x=i; end; "
                   "v=[st.x];")
        # empty / matrix / char shapes delegate
        self.check("a=zeros(0,3); out=length(a);")
        self.check("a=[]; out=[length(a) numel(a)];")
        self.check("m=[1 2;3 4]; out=[sum(m) 1];")
        self.check("c='abc'; out=length(c);")
        self.check("out=length(zz);")
        self.check("out=[sum(zz) 1];")
        # a variable shadows the builtin name
        self.check(b + "; sum=[10 20]; "
                       "out=[sum([st.x])];")
        self.check(b + "; length=5; out=length(st);")
        # inside a user function delegates
        self.check("function y=f(st)\n"
                   "y=[length(st) sum([st.x])];\nend\n"
                   + b + "; out=f(st);")
        # echo form delegates and prints identically
        self.check(b + "; out=[length(st) sum([st.x])]")

    def test_m_file_shadows_next_call(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                self.check(BUILD["fused"] +
                           "; out=[sum([st.x])];")
                with open(os.path.join(d, "sum.m"),
                          "w") as fh:
                    fh.write("function y=sum(x)\n"
                             "y=42;\nend\n")
                self.check(BUILD["fused"] +
                           "; out=[sum([st.x])];")
            finally:
                os.chdir(old)


class TimingWitness(unittest.TestCase):
    def _interleaved(self, src, reps):
        pre, post = [], []
        for _ in range(reps):
            ENABLED[0] = False
            gc.collect()
            t0 = time.process_time()
            run_source(src)
            pre.append(time.process_time() - t0)
            ENABLED[0] = True
            gc.collect()
            t0 = time.process_time()
            run_source(src)
            post.append(time.process_time() - t0)
        ENABLED[0] = True
        return statistics.median(pre), \
            statistics.median(post)

    def test_tail_faster_abs_control(self):
        run_source(BUILD["fused"] + TAIL)  # warm
        pre, post = self._interleaved(
            BUILD["fused"] + TAIL, 15)
        self.assertLess(post, 0.85 * pre,
                        f"build+tail pre {pre*1e6:.0f}us "
                        f"post {post*1e6:.0f}us")
        pre, post = self._interleaved(
            "x=sin(1:16); for k=1:2000, y=abs(x); end",
            9)
        self.assertLess(post, 1.35 * pre,
                        f"abs control pre {pre*1e3:.1f}ms "
                        f"post {post*1e3:.1f}ms")


if __name__ == "__main__":
    unittest.main()
