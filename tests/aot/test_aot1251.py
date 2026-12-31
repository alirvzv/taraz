#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1251 (speed lane): fast path for an
already-loaded lazy extension module in
mr._load_ext_module, above the step 1037/1042/1047
install/evict wrapper stack.

Differential: the same source run with
mr._load_ext_module seated to mr._speed1251_originals
(behaviour before this step: every captured _LazyBuiltin
chain hop resolves through the full wrapper stack)
against mr._speed1251_patched (already-loaded modules
answered from the lazy registry's loaded dict, everything
else delegated whole), comparing the whole environment
bit for bit, printed output, and error type and message.
Separate cases prove the fast path returns the identical
entries dict the predecessor returns, an unknown module
raises identically, a not-yet-loaded module still loads
through the patched wrapper and is then answered from
the dict, no stand-in is left seated in sys.modules by
either arm, and with _EXT_LAZY absent (eager mode) both
arms fail identically because the patched wrapper
delegates. A loose interleaved timing witness pins the
dispatch win with the build as no-regression control.
The bench is fuzz/bench1251.py.
"""
import contextlib
import gc
import io
import statistics
import sys
import time
import unittest

import numpy as np

import mr
from mr import run_source

mr.run_source("x=1;")  # ext load
PRE = mr._speed1251_originals["load"]
POST = mr._speed1251_patched["load"]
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


def run_arm(src, fn):
    old = mr._load_ext_module
    try:
        mr._load_ext_module = fn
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
        mr._load_ext_module = old


class Differential(unittest.TestCase):
    def check(self, src):
        pre = run_arm(src, PRE)
        post = run_arm(src, POST)
        self.assertEqual(pre, post, src)

    def test_dispatch_forms(self):
        self.check(BUILD + "out=[length(st) sum([st.x]) "
                           "sum([st.y])];")
        self.check(BUILD + "n=numel(st); f=fieldnames(st); "
                           "b=isfield(st,'x'); c=isfield(st,'zz');")
        self.check(BUILD + "s=sum([st.x])+sum([st.y]);")
        self.check(BUILD + "for k=1:50, n=length(st); "
                           "f=fieldnames(st); s=sum([st.x]); end")
        self.check(SIN_BUILD + "out=[length(st) sum([st.x])];")
        self.check(PURE_BUILD + "out=[length(st) sum([st.y])];")
        self.check("a=1:2000; s=sum(a); n=length(a); "
                   "m=numel(a);")
        self.check("x=sin(1); y=cos(2); z=sqrt(9);")
        self.check(BUILD)                        # build only

    def test_errors(self):
        self.check(BUILD + "n=length(st, st);")  # arity
        self.check("n=nosuchbuiltin1251(1);")    # undefined
        self.check(BUILD + "f=fieldnames(5);")   # wrong type
        self.check("s=sum();")                   # no args


class FastPathProof(unittest.TestCase):
    def test_loaded_returns_identical_dict(self):
        state = mr._EXT_LAZY
        self.assertIsNotNone(state)
        # warm a chained builtin so its owners are loaded
        run_arm(BUILD + "n=length(st); f=fieldnames(st);", POST)
        loaded = [m for m in state["loaded"]]
        self.assertTrue(loaded)
        for mod in loaded[:20]:
            self.assertIs(POST(mod), state["loaded"][mod], mod)
            self.assertIs(POST(mod), PRE(mod), mod)

    def test_unknown_module_raises_identically(self):
        # distinct names per arm: core _load_ext_module
        # leaves an unknown name in its loading set (the
        # midx lookup raises before the try/finally that
        # discards it), so a second call with the same
        # unknown name raises circular-load instead -- a
        # pre-existing core defect, identical in both arms,
        # recorded in notes/aot/aot1251-fa.md.
        errs = []
        for fn, name in ((PRE, "ext_no_such_module_1251a"),
                         (POST, "ext_no_such_module_1251b")):
            try:
                fn(name)
            except Exception as exc:  # noqa: BLE001
                errs.append((type(exc).__name__,
                             str(exc).replace(name, "NAME")))
            else:
                errs.append(None)
        self.assertIsNotNone(errs[0])
        self.assertEqual(errs[0], errs[1])

    def test_unloaded_module_still_loads(self):
        state = mr._EXT_LAZY
        self.assertIsNotNone(state)
        deferred = set(state.get("deferred") or ())
        todo = [m for m in state["mods"]
                if m not in state["loaded"]
                and m not in deferred
                and state["mod_names"].get(m)]
        if not todo:
            self.skipTest("every ext module already loaded")
        mod = todo[0]
        got = POST(mod)
        self.assertIn(mod, state["loaded"])
        self.assertIs(got, state["loaded"][mod])
        # and now the fast path answers it identically
        self.assertIs(POST(mod), PRE(mod))

    def test_no_standin_left_seated(self):
        targets = ("scipy", "scipy.linalg", "xml.sax",
                   "xml.sax.saxutils", "copy", "socket",
                   "sqlite3", "xml.etree",
                   "xml.etree.ElementTree")
        for fn in (PRE, POST):
            before = {t: sys.modules.get(t) for t in targets}
            run_arm(BUILD + "n=length(st); f=fieldnames(st); "
                            "s=sum([st.x]);", fn)
            after = {t: sys.modules.get(t) for t in targets}
            self.assertEqual(
                {t: id(v) for t, v in before.items()},
                {t: id(v) for t, v in after.items()}, fn)

    def test_eager_state_delegates_identically(self):
        # _EXT_LAZY absent is eager mode: no lazy
        # placeholders exist there, and the patched wrapper
        # must delegate so behaviour matches the
        # predecessor exactly, failure included.
        state = mr._EXT_LAZY
        errs = []
        try:
            mr._EXT_LAZY = None
            for fn in (PRE, POST):
                try:
                    fn("ext_speed1251")
                except Exception as exc:  # noqa: BLE001
                    errs.append((type(exc).__name__, str(exc)))
                else:
                    errs.append(None)
        finally:
            mr._EXT_LAZY = state
        self.assertEqual(errs[0], errs[1])


class TimingWitness(unittest.TestCase):
    def _median(self, src, fn, reps):
        old = mr._load_ext_module
        times = []
        try:
            mr._load_ext_module = fn
            run_source(src)  # warm
            for _ in range(reps):
                gc.collect()
                t0 = time.process_time()
                run_source(src)
                times.append(time.process_time() - t0)
        finally:
            mr._load_ext_module = old
        return statistics.median(times)

    def _interleaved(self, src, reps):
        pre, post = [], []
        for _ in range(reps):
            pre.append(self._median(src, PRE, 1))
            post.append(self._median(src, POST, 1))
        return statistics.median(pre), statistics.median(post)

    def test_dispatch_win_build_control(self):
        loop = (BUILD + "for k=1:100, n=length(st); "
                        "f=fieldnames(st); s=sum([st.x]); end")
        # Step 1258 fast dispatch sits above this layer and
        # speeds both arms, shrinking this step's ratio
        # below its bound; disable it so the witness
        # isolates step 1251's own slice.
        enabled = getattr(mr, "_speed1258_enabled", None)
        if enabled is not None:
            enabled[0] = False
        try:
            pre, post = self._interleaved(loop, 11)
        finally:
            if enabled is not None:
                enabled[0] = True
        self.assertLess(post, 0.65 * pre,
                        f"loop dispatch pre {pre*1e6:.0f} us "
                        f"post {post*1e6:.0f} us")
        pre, post = self._interleaved(BUILD, 21)
        self.assertLess(post, 1.35 * pre,
                        f"build control pre {pre*1e6:.0f} us "
                        f"post {post*1e6:.0f} us")


if __name__ == "__main__":
    unittest.main()
