#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1292 (speed lane): top-level
y=sum(x)/mean(x)/prod(x)/min(x)/max(x) on an exact 2-D
float64 variable answered above the general dispatch
chain, mirroring step 1285's gate.

Differential: the same source run with
mr._speed1292_enabled cleared (the wrapper delegates
whole: the full pre-step stack) against it set,
comparing the whole environment bit for bit, printed
output, and error type and message. Cases cover the
fast shapes (row/column/matrix/scalar, NaN/Inf/-0/
subnormal components, all-NaN slices, zero-sign extrema,
prod overflow/underflow cancellation, mean/sum at the
overflow and cancellation edges, the size caps, self-
assign, mutation of the answer not reaching the input,
a loop), the delegations (single/integer/logical/char/
complex/empty input, dim/'all'/elementwise/weights
extra arguments, expression argument, multi-output
request, non-finite prod, past-cap sizes, a variable
shadowing the builtin name, a max.m appearing
mid-session, inside a user function, echo form), and
errors. A loose interleaved timing witness pins the
dispatch win with an abs loop as no-regression control.
The bench is fuzz/bench1292.py.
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
ENABLED = mr._speed1292_enabled
NAMES = ("sum", "mean", "prod", "min", "max")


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

    def test_fast_shapes(self):
        for name in NAMES:
            self.check(f"x=[3 -1 4 1 5]; y={name}(x);")
            self.check(f"x=[3;-1;4;1;5]; y={name}(x);")
            self.check(f"x=[3 -1;4 1;5 -9]; y={name}(x);")
            self.check(f"x=-2.5; y={name}(x);")
            self.check(f"x=[1 2]; x={name}(x);")
            self.check("x=sin(1:16); s=0; "
                       f"for k=1:50, y={name}(x); "
                       "s=s+y(1); end")
            self.check(f"x=[3 -1 4]; y={name}(x); "
                       "y(1)=99; z=x(1);")
            # deterministic wider shapes at the caps
            self.check(f"x=sin(1:256); y={name}(x);")
            self.check("x=reshape(sin(1:4096),64,64); "
                       f"y={name}(x);")

    def test_special_values(self):
        for name in NAMES:
            self.check("x=[-0 inf -inf nan 5e-324]; "
                       f"y={name}(x);")
            self.check("x=[nan nan;1 nan]; "
                       f"y={name}(x);")
            self.check("x=[nan nan nan]; "
                       f"y={name}(x);")
        # zero-sign extrema keep the first occurrence
        for src in ("x=[0 -0];", "x=[-0 0];",
                    "x=[0;-0];", "x=[-0;0];",
                    "x=[0 -0; -0 0];"):
            self.check(src + " y=max(x);")
            self.check(src + " y=min(x);")
        # prod exponent-carried exactness (core step 34)
        self.check("x=[1e200 1e200 1e-200]; y=prod(x);")
        self.check("x=[1e-200 1e-200 1e200]; y=prod(x);")
        self.check("x=[0 1e200 1e200]; y=prod(x);")
        self.check("x=[-0 3 -4]; y=prod(x);")
        self.check("x=1+sin(1:512)/10; y=prod(x);")
        self.check("x=1+sin(1:1024)/10; y=prod(x);")
        self.check("x=sin(1:1024); y=max(x);")
        # sum/mean long-double edges (core step 27)
        self.check("x=[1e308 1e308]; y=mean(x);")
        self.check("x=[1e16 ones(1,100) -1e16]; y=sum(x);")
        self.check("x=[1e16 ones(1,100) -1e16]; y=mean(x);")

    def test_delegations_and_errors(self):
        # non-double / empty / complex input delegates
        self.check("x=single([1 -2]); y=sum(x);")
        self.check("x=int32([1 -2]); y=max(x);")
        self.check("x=[true false]; y=sum(x);")
        self.check("x='hi'; y=max(x);")
        self.check("x={1,2}; y=sum(x);")
        self.check("s.x=1; y=sum(s);")
        self.check("x=[1+2i -3]; y=sum(x);")
        self.check("x=[1+2i -3]; y=max(x);")
        self.check("x=[]; y=sum(x);")
        self.check("x=[]; y=max(x);")
        self.check("x=zeros(0,3); y=sum(x);")
        self.check("x=zeros(0,3); y=min(x);")
        # wider call shapes delegate
        self.check("x=[1 2;3 4]; y=sum(x,2);")
        self.check("x=[1 2;3 4]; y=sum(x,'all');")
        self.check("x=[1 2;3 4]; y=max(x,[],2);")
        self.check("x=[1 2]; y=max(x,0);")
        self.check("x=[1 2]; y=mean(x,[1 3]);")
        self.check("x=[1 2]; y=sum(x+1);")
        self.check("x=[1 2]; y=sum();")
        self.check("x=[1 2]; [a,b]=max(x);")
        self.check("x=[1 2]; y=sum(zz);")
        # non-finite prod and past-cap sizes delegate
        self.check("x=[0 inf]; y=prod(x);")
        self.check("x=[nan 2]; y=prod(x);")
        self.check("x=sin(1:2048); y=max(x);")
        # a variable shadows the builtin name
        self.check("sum=[10 20]; x=[1 2]; y=sum(x);")
        self.check("max=[10 20]; x=[1 2]; y=max(x);")
        # inside a user function delegates
        self.check("function y=f(x)\ny=max(x);\nend\n"
                   "out=f([1 -2]);")
        # echo form delegates and prints identically
        self.check("x=[1 -2]; y=max(x)")

    def test_m_file_shadows_next_call(self):
        # a max.m appearing mid-session takes effect on
        # the next call exactly as before the step
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                self.check("x=[1 -2]; y=max(x);")
                with open(os.path.join(d, "max.m"),
                          "w") as fh:
                    fh.write("function y=max(x)\n"
                             "y=42;\nend\n")
                self.check("x=[1 -2]; y=max(x);")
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

    def test_max_loop_faster_abs_control(self):
        run_source("x=sin(1:16); y=max(x);")  # warm
        pre, post = self._interleaved(
            "x=sin(1:16); for k=1:2000, y=max(x); end",
            9)
        self.assertLess(post, 0.35 * pre,
                        f"max loop pre {pre*1e3:.1f}ms "
                        f"post {post*1e3:.1f}ms")
        pre, post = self._interleaved(
            "x=sin(1:16); for k=1:2000, y=abs(x); end",
            9)
        self.assertLess(post, 1.35 * pre,
                        f"abs control pre {pre*1e3:.1f}ms "
                        f"post {post*1e3:.1f}ms")


if __name__ == "__main__":
    unittest.main()
