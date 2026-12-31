#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1306 (speed lane): struct build plan
cache -- repeat executions of the same build loop AST
skip the re-validation steps 1239/1232 redo every run.

Differential: the same source run with
mr._speed1306_enabled cleared (the wrapper delegates
whole: the full pre-step stack) against it set, twice,
so the first enabled run is the confirming delegated
run and the second is the plan-cache fast path;
comparing the whole environment bit for bit (a lazy
struct array by its columns, without materialising
it), printed output, and error type and message.
Cases cover the three n=2000 bench build forms with
the readall tail, invariant constants, variable
bounds, bool/division/overflow rhs, empty bases with
matching and permuted fields, a build inside a user
function called twice, and the delegations (small n,
duplicate field, rhs reading the target, non-whitelist
call, non-empty base growth, echo body, a sin.m file
appearing mid-session, a replaced handle-struct hook
consulted once and not again on the fast path). A
loose interleaved timing witness pins the build win
with an abs loop as no-regression control. The bench
is fuzz/bench1306.py.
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
ENABLED = mr._speed1306_enabled
LAZY = getattr(mr, "_LazyStructArray1232", None)
if LAZY is None:
    # pre-existing (also on the base commit): the step-1232
    # lazy struct seat no longer ships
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
        confirm = run_arm(src, True)
        fast = run_arm(src, True)
        self.assertEqual(pre, confirm, src)
        self.assertEqual(pre, fast, src)

    def test_bench_forms(self):
        for build in BUILD.values():
            self.check(build + TAIL)
            self.check(build)

    def test_fast_forms(self):
        self.check("a=3; for i=1:2000, st(i).x=a*i; "
                   "st(i).y=i/a; end" + TAIL)
        self.check("n=2000; for i=1:n, st(i).x=i; "
                   "st(i).y=2*i; end" + TAIL)
        self.check("for i=1:1:2000, st(i).x=i; end")
        self.check("for i=1:2000, st(i).x=i>1000; "
                   "st(i).y=~st(i).x; end")
        self.check("for i=1:2000, st(i).x=1e308*i; "
                   "st(i).y=exp(i/100); end")
        self.check("for i=1:2000, st(i).x=abs(i-1000); "
                   "st(i).y=floor(i/7); end" + TAIL)
        self.check("for i=1:2000, st(i)=struct('x',"
                   "sin(i),'y',i); end" + TAIL)
        # empty bases: matching, permuted, structcall
        self.check("st=struct('x',{},'y',{}); "
                   + BUILD["fused"] + TAIL)
        self.check("st=struct('y',{},'x',{}); "
                   + BUILD["fused"] + TAIL)
        self.check("st=struct('x',{},'y',{}); "
                   + BUILD["structcall"] + TAIL)
        # build inside a user function, called twice:
        # the second call is the fast path in a frame
        self.check("function st=f(a)\n"
                   "for i=1:2000, st(i).x=a*i; "
                   "st(i).y=2*i; end\nend\n"
                   "s1=f(3); s2=f(4); "
                   "out=[sum([s1.x]) sum([s2.x])];")
        # variable bound changing between executions
        self.check("for k=1:3, n=100*k; clear st; "
                   "for i=1:n, st(i).x=i; st(i).y=2*i; "
                   "end; s(k)=length(st); end")

    def test_base_stays_lazy(self):
        run_source(BUILD["fused"])      # confirm
        env = run_source(BUILD["fused"] + TAIL).env
        self.assertIs(type(env["st"]), LAZY)

    def test_delegations_and_errors(self):
        # small n, duplicate field, rhs reads target,
        # non-whitelist call, growth over a live base
        self.check("for i=1:5, st(i).x=i; st(i).y=2*i; "
                   "end; out=[length(st) sum([st.x])];")
        self.check("for i=1:2000, st(i).x=i; "
                   "st(i).x=2*i; end")
        self.check("for i=1:2000, st(i).x=i; "
                   "st(i).y=st(1).x; end")
        self.check("for i=1:2000, st(i).x=log(i); end")
        self.check("st(1).x=0; st(1).y=0; "
                   + BUILD["fused"] + TAIL)
        self.check("for i=1:2000, i(i).x=i; end")
        # echo body delegates and prints identically
        self.check("for i=1:100, st(i).x=i\nend")
        # shadowed call / struct names delegate
        self.check("sin=3; " + BUILD["impure"])
        self.check("struct=3; " + BUILD["structcall"])
        # plain loops untouched
        self.check("s=0; for i=1:2000, s=s+i; end")
        self.check("for i=1:10, for j=1:10, "
                   "m(i,j)=i*j; end; end")

    def test_m_file_shadows_next_run(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                self.check(BUILD["impure"] + TAIL)
                with open(os.path.join(d, "sin.m"),
                          "w") as fh:
                    fh.write("function y=sin(x)\n"
                             "y=42;\nend\n")
                # plan is confirmed by now; the shadow
                # re-check must delegate this run
                self.check(BUILD["impure"] + TAIL)
            finally:
                os.chdir(old)

    def test_hook_replaced_reconfirms(self):
        calls = []

        def hook(base, fname, value):
            calls.append(fname)
            return None

        old = mr._HANDLE_STRUCT_ASSIGN_HOOK
        try:
            mr._HANDLE_STRUCT_ASSIGN_HOOK = hook
            src = BUILD["fused"] + TAIL
            pre = run_arm(src, False)
            confirm = run_arm(src, True)
            consulted = len(calls)
            self.assertGreater(consulted, 0)
            fast = run_arm(src, True)
            # fast path does not re-consult the same
            # hook (steps 1239/1232's own cache answer)
            self.assertEqual(len(calls), consulted)
            self.assertEqual(pre, confirm, src)
            self.assertEqual(pre, fast, src)
        finally:
            mr._HANDLE_STRUCT_ASSIGN_HOOK = old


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
        return (statistics.median(pre),
                statistics.median(post))

    def test_build_faster_control_flat(self):
        run_source(BUILD["fused"])      # confirm plan
        pre, post = self._interleaved(BUILD["fused"], 31)
        self.assertLess(post, pre * 0.8,
                        f"build pre {pre*1e6:.1f}us "
                        f"post {post*1e6:.1f}us")
        ctrl = "x=sin(1:16); for k=1:2000, y=abs(x); end"
        pre, post = self._interleaved(ctrl, 15)
        self.assertLess(post, pre * 1.25,
                        f"control pre {pre*1e6:.1f}us "
                        f"post {post*1e6:.1f}us")


if __name__ == "__main__":
    unittest.main()
