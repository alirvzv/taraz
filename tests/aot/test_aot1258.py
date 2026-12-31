#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1258 (speed lane): fast dispatch for
length/numel/fieldnames/isfield/sum in narrow pure
argument shapes, above the eval_call wrapper chain.

Differential: the same source run with
mr._speed1258_enabled cleared (the wrapper delegates
whole: the full pre-step eval_call/call_named stack)
against it set, comparing the whole environment bit
for bit, printed output, and error type and message.
Cases cover the fast shapes (lazy struct shape/read,
plain struct, numeric vector, matrix-literal field
reads), the delegations (shadowed name, computed
argument, wrong type, missing field, ragged matrix,
multi-output request, cell/string arguments), and
errors. Separate cases prove the base stays lazy after
shape queries and sum (no materialization is forced or
skipped observably), fieldnames returns a fresh cell
whose mutation cannot reach the base, a shadowing .m
file still wins over the fast path, and the fast shapes
agree inside a user function (the frames gate). A loose
interleaved timing witness pins the dispatch win with
the build as no-regression control. The bench is
fuzz/bench1258.py.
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
ENABLED = mr._speed1258_enabled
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
        self.check(BUILD + "out=[length(st) sum([st.x]) "
                           "sum([st.y])];")
        self.check(BUILD + "n=numel(st); f=fieldnames(st); "
                           "b=isfield(st,'x'); "
                           "c=isfield(st,'zz');")
        self.check(BUILD + "s=sum([st.x])+sum([st.y]);")
        self.check(BUILD + "s=sum([st.x st.y]);")
        self.check(BUILD + "s=sum([st.x; st.y]);")
        self.check(BUILD + "for k=1:50, n=length(st); "
                           "f=fieldnames(st); "
                           "s=sum([st.x]); end")
        self.check(SIN_BUILD + "out=[length(st) "
                               "sum([st.x])];")
        self.check(PURE_BUILD + "n=numel(st); "
                                "f=fieldnames(st);")
        self.check("a=1:2000; s=sum(a); n=length(a); "
                   "m=numel(a);")
        self.check("a=[3 1 2; 4 5 6]; n=length(a); "
                   "m=numel(a); s=sum(a);")
        self.check("a=zeros(0,3); n=length(a); m=numel(a);")
        self.check("a=[]; n=length(a); m=numel(a); s=sum(a);")
        self.check("st=struct('x',1,'y',2); n=length(st); "
                   "m=numel(st); f=fieldnames(st); "
                   "b=isfield(st,'y');")
        self.check("st=struct('x',{}); n=length(st); "
                   "f=fieldnames(st);")
        self.check("st=struct(); n=length(st); "
                   "f=fieldnames(st); b=isfield(st,'x');")
        self.check(BUILD)  # build only, control shape

    def test_delegations_and_errors(self):
        # shadowed name: variable wins, indexing not call
        self.check("length=[10 20 30]; y=length(2);")
        self.check(BUILD + "sum=5; y=sum;")
        # computed arguments delegate
        self.check(BUILD + "n=length(st(1:10));")
        self.check("a=1:10; s=sum(a+1); n=length(a(1:3));")
        # wrong types and arity keep core errors
        self.check(BUILD + "f=fieldnames(5);")
        self.check("a=[1 2]; f=fieldnames(a);")
        self.check("a=[1 2]; b=isfield(a,'x');")
        self.check(BUILD + "n=length(st, st);")
        self.check("s=sum();")
        self.check(BUILD + "b=isfield(st);")
        # missing field / ragged matrix keep core errors
        self.check(BUILD + "s=sum([st.zz]);")
        self.check(BUILD + "s=sum([st.x; st.x st.y]);")
        # multi-output request delegates
        self.check(BUILD + "[n,m]=length(st);")
        # cell and string arguments delegate
        self.check("c={1,2,3}; n=length(c);")
        self.check("t='abc'; n=length(t);")
        self.check(BUILD + "b=isfield(st,\"x\");")
        # sum with dimension argument delegates
        self.check("a=[1 2;3 4]; s=sum(a,2);")
        self.check(BUILD + "s=sum([st.x],'all');")


class FastPathProof(unittest.TestCase):
    def test_base_stays_lazy(self):
        src = (BUILD + "n=length(st); m=numel(st); "
               "f=fieldnames(st); b=isfield(st,'x'); "
               "s=sum([st.x]);")
        env = run_source(src).env
        self.assertEqual(type(env["st"]).__name__,
                         "_LazyStructArray")
        # element access afterwards materializes the
        # identical grid and values
        env2 = run_source(src + " v=st(2000).y;").env
        self.assertEqual(float(np.asarray(env2["v"])[0, 0]),
                         4000.0)

    def test_fieldnames_fresh_cell(self):
        env = run_source(
            BUILD + "f=fieldnames(st); f{1}='zz'; "
                    "g=fieldnames(st);").env
        self.assertEqual(env["g"].data, [["x"], ["y"]])
        self.assertEqual(env["st"].fields, ["x", "y"])

    def test_shadowing_m_file_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "length.m"), "w",
                      encoding="utf-8") as fh:
                fh.write("function y = length(a)\n"
                         "y = 4242;\nend\n")
            old = os.getcwd()
            try:
                os.chdir(tmp)
                env = run_source(
                    "for i=1:100, st(i)=struct('x',i); "
                    "end; n=length(st);").env
            finally:
                os.chdir(old)
        self.assertEqual(float(np.asarray(env["n"])[0, 0]),
                         4242.0)

    def test_inside_user_function(self):
        # the frames gate: nested/local/static checks run
        # and the fast shapes still agree inside a user
        # function, where env is the local workspace
        with tempfile.TemporaryDirectory() as tmp:
            with open(os.path.join(tmp, "probe1258.m"), "w",
                      encoding="utf-8") as fh:
                fh.write(
                    "function out = probe1258()\n"
                    "for i=1:2000, st(i)=struct('x',i,"
                    "'y',2*i); end\n"
                    "out=[length(st) numel(st) "
                    "sum([st.x]) isfield(st,'y')];\n"
                    "end\n")
            old = os.getcwd()
            try:
                os.chdir(tmp)
                pre = run_arm("out=probe1258();", False)
                post = run_arm("out=probe1258();", True)
            finally:
                os.chdir(old)
        self.assertEqual(pre, post)

    def test_timing_witness(self):
        def interleaved(src, reps):
            pre, post = [], []
            for _ in range(reps):
                for flag, acc in ((False, pre), (True, post)):
                    ENABLED[0] = flag
                    gc.collect()
                    t0 = time.process_time()
                    run_source(src)
                    acc.append(time.process_time() - t0)
            ENABLED[0] = True
            return (statistics.median(pre),
                    statistics.median(post))

        loop = (BUILD + "for k=1:100, n=length(st); "
                        "f=fieldnames(st); "
                        "s=sum([st.x]); end")
        pre, post = interleaved(loop, 11)
        self.assertLess(post, 0.65 * pre,
                        f"loop dispatch pre {pre*1e6:.0f} us "
                        f"post {post*1e6:.0f} us")
        pre, post = interleaved(BUILD, 21)
        self.assertLess(post, 1.35 * pre,
                        f"build control pre {pre*1e6:.0f} us "
                        f"post {post*1e6:.0f} us")


if __name__ == "__main__":
    unittest.main()
