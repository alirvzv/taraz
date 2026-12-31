#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1264 (speed lane): sum/mean of a
single lazy struct field read answered directly from
the column buffer, above the eval_call wrapper chain.

Differential: the same source run with
mr._speed1264_enabled cleared (the wrapper delegates
whole: the full pre-step stack, step 1258 included)
against it set, comparing the whole environment bit
for bit, printed output, and error type and message.
Cases cover the fast shape (sum/mean over lazy float64
columns from all three build forms, cancellation and
non-finite data, n=2), the delegations (dim and
omitnan arguments, multi-cell and multi-row matrices,
missing field, shadowed name, n=1, empty, computed
argument, plain struct base), and errors. Separate
cases prove the base stays lazy after sum/mean, a
shadowing .m file still wins over the fast path, the
fast shape agrees inside a user function (the frames
gate), and the direct formula is bit-identical to
core _accurate_sum on adversarial data. A loose
interleaved timing witness pins the read-path win
with the build as no-regression control. The bench is
fuzz/bench1264.py.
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
ENABLED = mr._speed1264_enabled
BUILD = ("for i=1:2000, st(i)=struct('x',i,'y',2*i); "
         "end; ")
SIN_BUILD = "for i=1:2000, st(i).x=sin(i); st(i).y=2*i; end; "
PURE_BUILD = "for i=1:2000, st(i).x=i; st(i).y=2*i; end; "


def canon(value):
    if isinstance(value, np.ndarray):
        return ("nd", value.dtype.str, value.shape,
                value.tobytes())
    if isinstance(value, mr.StructArray):
        return ("struct", tuple(value.fields),
                tuple(tuple(canon(el) for el in row)
                      for row in value.data))
    if isinstance(value, mr.CellArray):
        return ("cell", tuple(tuple(canon(el) for el in row)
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
        self.check(BUILD + "s=sum([st.x])+sum([st.y]);")
        self.check(BUILD + "m=mean([st.x])+mean([st.y]);")
        self.check(BUILD + "out=[length(st) sum([st.x]) "
                           "mean([st.y])];")
        self.check(SIN_BUILD + "s=sum([st.x]); "
                               "m=mean([st.x]);")
        self.check(PURE_BUILD + "s=sum([st.y]); "
                                "m=mean([st.y]);")
        self.check(BUILD + "for k=1:50, s=sum([st.x]); "
                           "m=mean([st.y]); end")
        # cancellation: small terms beside a large one
        # (step 27 accuracy contract, long double)
        self.check("for i=1:2000, st(i).x=1; end; "
                   "st(1).x=1e16; st(2000).x=-1e16; "
                   "s=sum([st.x]); m=mean([st.x]);")
        # non-finite propagation
        self.check("for i=1:100, st(i).x=i; end; "
                   "st(50).x=Inf; s=sum([st.x]); "
                   "m=mean([st.x]);")
        self.check("for i=1:100, st(i).x=i; end; "
                   "st(50).x=NaN; s=sum([st.x]); "
                   "m=mean([st.x]);")
        # smallest fast shape, n=2
        self.check("for i=1:2, st(i)=struct('x',i); end; "
                   "s=sum([st.x]); m=mean([st.x]);")

    def test_delegations_and_errors(self):
        # dim / omitnan arguments delegate
        self.check(BUILD + "s=sum([st.x],2);")
        self.check(BUILD + "s=sum([st.x],'omitnan');")
        self.check(BUILD + "m=mean([st.x],2);")
        # multi-cell and multi-row matrices delegate
        self.check(BUILD + "s=sum([st.x st.y]);")
        self.check(BUILD + "s=sum([st.x; st.y]);")
        self.check(BUILD + "m=mean([st.x st.y]);")
        # missing field keeps the core error
        self.check(BUILD + "s=sum([st.zz]);")
        self.check(BUILD + "m=mean([st.zz]);")
        # shadowed name: variable wins
        self.check(BUILD + "sum=5; y=sum;")
        self.check("mean=[10 20 30]; y=mean(2);")
        # n=1 and empty delegate (core returns a copy)
        self.check("st=struct('x',7); s=sum([st.x]); "
                   "m=mean([st.x]);")
        self.check("for i=1:1, st(i)=struct('x',7); end; "
                   "s=sum([st.x]); m=mean([st.x]);")
        self.check("st=struct('x',{}); s=sum([st.x]);")
        # computed argument and plain struct base
        self.check(BUILD + "s=sum([st.x]+1);")
        self.check("a=1:2000; s=sum(a); m=mean(a);")
        self.check("s=sum();")
        self.check("s=sum([1 2 3]); m=mean([1 2 3]);")

    def test_base_stays_lazy(self):
        env = run_source(
            BUILD + "s=sum([st.x]); m=mean([st.y]);").env
        st = env["st"]
        self.assertEqual(type(st).__name__,
                         "_LazyStructArray")
        # materialization afterwards is unchanged
        self.check(BUILD + "s=sum([st.x]); a=st(3).x; "
                           "b=st(2000).y;")

    def test_formula_bit_identical(self):
        # The direct computation is _accurate_sum on the
        # assembled 1xn row, bit for bit, on adversarial
        # cancellation data.
        rng = np.random.default_rng(1264)
        for _ in range(50):
            x = rng.standard_normal(2000) * \
                10.0 ** rng.integers(-8, 9, 2000)
            x[0] = 1e16
            x[-1] = -1e16
            want = mr._accurate_sum(x.reshape(1, -1), (1,))
            with np.errstate(all="ignore"):
                got = np.sum(x.reshape(1, -1), axis=(1,),
                             keepdims=True,
                             dtype=np.longdouble).astype(float)
            self.assertEqual(want.tobytes(), got.tobytes())
            want_m = mr._accurate_sum(x.reshape(1, -1),
                                      (1,), divide=2000)
            with np.errstate(all="ignore"):
                got_m = (np.sum(x.reshape(1, -1), axis=(1,),
                                keepdims=True,
                                dtype=np.longdouble)
                         / 2000).astype(float)
            self.assertEqual(want_m.tobytes(),
                             got_m.tobytes())

    def test_shadowing_m_file_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "sum.m"), "w") as fh:
                fh.write("function y=sum(a)\n"
                         "y=424242;\nend\n")
            old = os.getcwd()
            try:
                os.chdir(tmp)
                env = run_source(
                    BUILD + "s=sum([st.x]);").env
            finally:
                os.chdir(old)
        self.assertEqual(float(np.asarray(env["s"]).ravel()[0]),
                         424242.0)

    def test_inside_user_function(self):
        self.check(
            "function s=rd(st)\n"
            "s=sum([st.x])+mean([st.y]);\nend\n"
            + BUILD + "out=rd(st);")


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
        return statistics.median(pre), statistics.median(post)

    def test_read_path_faster_build_control(self):
        run_source(BUILD + "s=sum([st.x]);")  # warm
        pre, post = self._interleaved(
            BUILD + "for k=1:200, s=sum([st.x])"
                    "+sum([st.y]); end", 11)
        self.assertLess(post, 0.85 * pre,
                        f"loop readall pre {pre*1e3:.1f}ms "
                        f"post {post*1e3:.1f}ms")
        pre, post = self._interleaved(BUILD.rstrip("; "), 21)
        self.assertLess(post, 1.35 * pre,
                        f"build control pre {pre*1e6:.0f}us "
                        f"post {post*1e6:.0f}us")


if __name__ == "__main__":
    unittest.main()
