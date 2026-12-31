#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1285 (speed lane): top-level
y=abs(x)/real(x)/imag(x)/conj(x) on an exact 2-D
float64/complex128 variable answered above the general
dispatch chain, mirroring step 1206's fft gate.

Differential: the same source run with
mr._speed1285_enabled cleared (the wrapper delegates
whole: the full pre-step stack) against it set,
comparing the whole environment bit for bit, printed
output, and error type and message. Cases cover the
fast shapes (real/complex, row/column/matrix/scalar/
empty, -0/Inf/NaN/subnormal components, self-assign,
mutation of the answer not reaching the input, a loop),
the delegations (single/integer/logical/char input,
extra arguments, expression argument, multi-output
request, a variable shadowing the builtin name, an
abs.m appearing mid-session, inside a user function),
and errors. A loose interleaved timing witness pins
the dispatch win with an fft loop as no-regression
control. The bench is fuzz/bench1285.py.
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
ENABLED = mr._speed1285_enabled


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
        for name in ("abs", "real", "imag", "conj"):
            self.check(f"x=[1 -2 3.5]; y={name}(x);")
            self.check(f"x=[1;-2;3.5]; y={name}(x);")
            self.check(f"x=[1 2;3 4]; y={name}(x);")
            self.check(f"x=-2.5; y={name}(x);")
            self.check(f"x=[]; y={name}(x);")
            self.check(f"x=[1+2i -3-4i]; y={name}(x);")
            self.check(f"x=[1+2i;-3-4i]; y={name}(x);")
            # -0, Inf, NaN, subnormal components
            self.check("x=[-0 inf -inf nan 5e-324]; "
                       f"y={name}(x);")
            self.check("x=[inf+nani nan+infi -0-0i "
                       "5e-324+5e-324i]; "
                       f"y={name}(x);")
            # self-assign and loop form
            self.check(f"x=[1 -2]; x={name}(x);")
            self.check("x=sin(1:16); s=0; "
                       f"for k=1:50, y={name}(x); "
                       "s=s+y(1); end")
            # mutation of the answer cannot reach input
            self.check(f"x=[1 -2 3]; y={name}(x); "
                       "y(1)=99; z=x(1);")
            self.check(f"x=[1+2i 3+4i]; y={name}(x); "
                       "y(1)=99; z=x(1);")

    def test_delegations_and_errors(self):
        # non-double input delegates whole
        self.check("x=single([1 -2]); y=abs(x);")
        self.check("x=single([1+2i]); y=real(x);")
        self.check("x=int32([1 -2]); y=abs(x);")
        self.check("x=[true false]; y=abs(x);")
        self.check("x='hi'; y=abs(x);")
        self.check("x={1,2}; y=abs(x);")
        self.check("s.x=1; y=abs(s);")
        # wider call shapes delegate
        self.check("x=[1 -2]; y=abs(x,1);")
        self.check("x=[1 -2]; y=abs(x+1);")
        self.check("x=[1 -2]; y=abs();")
        self.check("x=[1 -2]; [a,b]=abs(x);")
        self.check("x=[1 -2]; y=abs(zz);")
        # a variable shadows the builtin name
        self.check("abs=[10 20]; x=[1 -2]; y=abs(x);")
        self.check("real=[10 20]; x=[1 -2]; y=real(x);")
        # inside a user function delegates
        self.check("function y=f(x)\ny=abs(x);\nend\n"
                   "out=f([1 -2]);")
        # echo form delegates and prints identically
        self.check("x=[1 -2]; y=abs(x)")

    def test_m_file_shadows_next_call(self):
        # an abs.m appearing mid-session takes effect on
        # the next call exactly as before the step
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                self.check("x=[1 -2]; y=abs(x);")
                with open(os.path.join(d, "abs.m"),
                          "w") as fh:
                    fh.write("function y=abs(x)\n"
                             "y=42;\nend\n")
                self.check("x=[1 -2]; y=abs(x);")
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

    def test_abs_loop_faster_fft_control(self):
        run_source("x=randn(1,16); y=abs(x);")  # warm
        pre, post = self._interleaved(
            "x=randn(1,16); for k=1:2000, y=abs(x); end",
            9)
        self.assertLess(post, 0.35 * pre,
                        f"abs loop pre {pre*1e3:.1f}ms "
                        f"post {post*1e3:.1f}ms")
        pre, post = self._interleaved(
            "x=randn(1,16); for k=1:2000, y=fft(x); end",
            9)
        self.assertLess(post, 1.35 * pre,
                        f"fft control pre {pre*1e3:.1f}ms "
                        f"post {post*1e3:.1f}ms")


if __name__ == "__main__":
    unittest.main()
