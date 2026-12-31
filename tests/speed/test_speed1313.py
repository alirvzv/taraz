#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1313 (speed lane): [C{:}] cell comma-list
assembly without MultiOut + isinstance scans + hstack
over thousands of (1,1)s.

Differential: the same source run with
mr._speed1313_enabled cleared (the wrapper delegates
whole: the full pre-step stack) against it set, comparing
the whole environment bit for bit, printed output, and
error type and message. Cases cover the n=2000 bench
forms (concat, concat+sum, two segments, two rows),
column-major order on MxN and Mx1 cells, bool / complex /
single / int64 contents, NaN and -0.0 bit patterns, use
inside a user function, and the delegations (small n,
[] and string and nested-cell and struct contents, mixed
dtypes, a (1,2) content, c{1:3} and [c{:} 5] forms,
unequal row widths, undefined and non-cell bases, empty
cell). A loose interleaved timing witness pins the
concat win with a scalar loop as no-regression control.
The bench is fuzz/bench1313.py.
"""
import contextlib
import io
import statistics
import time
import unittest

import numpy as np

import mr
from mr import run_source

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1313_enabled


def canon(value):
    if isinstance(value, np.ndarray):
        return ("nd", value.dtype.str, value.shape,
                value.tobytes())
    if isinstance(value, mr.CellArray):
        return ("cell", value.shape,
                tuple(tuple(canon(el) for el in row)
                      for row in value.data))
    if isinstance(value, mr.StructArray):
        return ("struct", tuple(value.fields),
                tuple(tuple(canon(el) for el in row)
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
        setup = ("c=cell(1,2000); for i=1:2000; c{i}=i; "
                 "end; d=num2cell(2001:4000); ")
        self.check(setup + "v=[c{:}]; out=[length(v) "
                           "sum(v)];")
        self.check(setup + "s2=sum([c{:}]);")
        self.check(setup + "v=[c{:} d{:}]; "
                           "out=[length(v) sum(v)];")
        self.check(setup + "v=[c{:}; d{:}]; "
                           "out=[numel(v) sum(sum(v))];")
        self.check(setup + "v=[c{:} c{:}; d{:} d{:}];")

    def test_order_and_dtypes(self):
        # column-major expansion order, MxN and Mx1
        self.check("c=num2cell(reshape(1:2000,40,50)); "
                   "v=[c{:}];")
        self.check("c=num2cell((1:2000)'); v=[c{:}];")
        self.check("c=cell(1,100); for i=1:100; "
                   "c{i}=i>50; end; v=[c{:}];")
        self.check("c=cell(1,100); for i=1:100; "
                   "c{i}=i+1i; end; v=[c{:}]; s=sum(v);")
        self.check("c=cell(1,100); for i=1:100; "
                   "c{i}=single(i)/3; end; v=[c{:}];")
        self.check("c=cell(1,100); for i=1:100; "
                   "c{i}=int64(i)*1000000007; end; "
                   "v=[c{:}];")
        # NaN / -0.0 / Inf bit patterns survive .item()
        self.check("c=num2cell(1:100); c{1}=NaN; "
                   "c{2}=-0; c{3}=Inf; c{4}=-Inf; "
                   "v=[c{:}];")
        # inside a user function, called twice
        self.check("function s=f(c)\n"
                   "s=sum([c{:}]);\nend\n"
                   "c=num2cell(1:500); "
                   "out=[f(c) f(c)];")

    def test_delegations_and_errors(self):
        self.check("c=num2cell(1:10); v=[c{:}];")  # small
        self.check("c=num2cell(1:100); c{50}=[]; "
                   "v=[c{:}];")  # [] dropped by core
        self.check("c=cell(1,100); for i=1:100; "
                   "c{i}='a'; end; v=[c{:}];")
        self.check("c=cell(1,100); for i=1:100; "
                   "c{i}={i}; end; v=[c{:}];")
        self.check("c=cell(1,100); for i=1:100; "
                   "c{i}=struct('x',i); end; v=[c{:}];")
        self.check("c=num2cell(1:100); "
                   "c{50}=single(1); v=[c{:}];")  # mixed
        self.check("c=num2cell(1:100); c{50}=[1 2]; "
                   "v=[c{:}];")  # (1,2) content
        self.check("c=num2cell(1:100); v=[c{1:3}];")
        self.check("c=num2cell(1:100); v=[c{:} 5];")
        self.check("c=num2cell(1:100); w={c{:}};")
        self.check("c=num2cell(1:100); d=num2cell(1:50); "
                   "v=[c{:}; d{:}];")  # unequal widths
        self.check("v=[qq{:}];")  # undefined base
        self.check("x=5; v=[x{:}];")  # non-cell base
        self.check("c=cell(1,0); v=[c{:}];")  # empty
        self.check("v=[1 2; 3 4];")  # ordinary literal

    def test_timing_witness(self):
        it = mr.Interpreter()
        # c{1}=1 materialises the step-1331 lazy cell so
        # this witness still measures the 1313 layer itself
        it.run(mr.parse_source(
            "c=cell(1,2000); for i=1:2000; c{i}=i; end; "
            "c{1}=1;"))
        forms = {"concat_sum":
                 mr.parse_source("s2=sum([c{:}]);"),
                 "scalar_ctrl":
                 mr.parse_source(
                     "s=0; for i=1:20000; s=s+i; end;")}
        raw = {k: {True: [], False: []} for k in forms}
        for r in range(21):
            for name, ast in forms.items():
                for en in ((False, True) if r % 2 == 0
                           else (True, False)):
                    ENABLED[0] = en
                    # steps 1325/1331 sit above 1313 on this
                    # form; toggle them with it so the
                    # witness still measures the 1313 layer
                    mr._speed1325_enabled[0] = en
                    mr._speed1325_dispatch[0] = en
                    mr._speed1331_enabled[0] = en
                    t0 = time.process_time()
                    it.run(ast)
                    raw[name][en].append(
                        time.process_time() - t0)
        ENABLED[0] = True
        mr._speed1325_enabled[0] = True
        mr._speed1325_dispatch[0] = True
        mr._speed1331_enabled[0] = True
        med = {k: {en: statistics.median(v)
                   for en, v in arms.items()}
               for k, arms in raw.items()}
        self.assertLess(med["concat_sum"][True],
                        med["concat_sum"][False] * 0.5)
        self.assertLess(med["scalar_ctrl"][True],
                        med["scalar_ctrl"][False] * 1.5)


if __name__ == "__main__":
    unittest.main()
