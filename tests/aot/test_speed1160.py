#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1160 (speed lane): buffer-backed scalar
cell contents.

ext_speed1160 wraps _exec_for above ext_speed1154 and
takes the step-1131 cell write form (range loop, one
c{i}=rhs; / c{1,i}=rhs; / c{i,1}=rhs; on an existing
exact 2-D CellArray, >=64 iterations, indices in bounds,
pure scalar rhs) when every produced value is one wrap
class, seating (1,1) views into one buffer instead of
owning 1x1 arrays. Mixed wrap classes and everything
else delegate whole to the captured predecessor.

Every case is differential: the same source run with
_exec_for seated to mr._speed1160_originals (behaviour
before this step, step 1131 included) against
mr._speed1160_patched, comparing the whole environment
bit for bit (shape, dtype, raw bytes), printed output,
and error type and message. Representation is asserted
only where the point is that the taken path fired (views
with a shared buffer root) or did not (mixed classes).
One test runs the production chain as loaded. The bench
is fuzz/bench1160.py.
"""
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1160_originals
PATCHED = mr._speed1160_patched
PRODUCTION = mr.Interpreter._exec_for
SEEDS = {"true", "false", "pi", "inf", "Inf", "nan", "NaN",
         "i", "j", "eps", "ans"}


def snap(v):
    if type(v) is np.ndarray:
        return ("nd", v.shape, str(v.dtype), v.tobytes())
    if isinstance(v, mr.CellArray):
        return ("cell", v.shape,
                tuple(snap(x) for row in v.data for x in row))
    if isinstance(v, mr.StructArray):
        return ("struct", v.shape, tuple(v.fields),
                tuple(tuple(snap(d[f]) for f in v.fields)
                      for row in v.data for d in row))
    return (type(v).__name__, repr(v))


def run_case(src, seat):
    it = mr.Interpreter()
    mr.Interpreter._exec_for = seat
    try:
        it.run(mr.parse_source(src))
        err = None
    except Exception as e:  # differential: type + message
        err = (type(e).__name__, str(e))
    finally:
        mr.Interpreter._exec_for = PRODUCTION
    env = {k: snap(v) for k, v in it.env.items()
           if k not in SEEDS}
    return env, list(it.output), err


class Speed1160Guard(unittest.TestCase):
    def check(self, src):
        pre = run_case(src, ORIGINALS["_exec_for"])
        post = run_case(src, PATCHED["_exec_for"])
        self.assertEqual(pre, post, src)
        return post

    def test_build_forms(self):
        for src in (
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;",
                "c=cell(2000,1); for i=1:2000; c{i}=i; end;",
                "c=cell(1,2000); for i=1:2000; c{1,i}=i; end;",
                "c=cell(2000,1); for i=1:2000; c{i,1}=i; end;",
                "c=cell(40,50); for i=1:2000; c{i}=i; end;",
                "c=cell(1,2000); for i=2000:-1:1; c{i}=i; end;",
                "c=cell(1,2000); for i=1:2:2000; c{i}=i; end;",
                "c=cell(1,2000); for i=2000:-2:1; c{i}=i; end;",
                "c=cell(1,2000); for i=501:1500; c{i}=i; end;",
                "c=cell(1,2000); for i=1:2000; c{i}=i*1.5+2; end;",
                "c=cell(1,2000); k=3; for i=1:2000; c{i}=i/k; end;",
                "c=cell(1,2000); for i=1:2000; c{i}=1/(i-1000); end;",
                "c=cell(1,2000); for i=1:2000; c{i}=i>1000; end;",
                "c=cell(1,2000); k=1i; for i=1:2000; c{i}=i*k; end;",
                # mixed wrap classes delegate whole
                "c=cell(1,2000); for i=1:2000; c{i}=(-1)^(i/2); end;",
                # below threshold / growth / rhs reads the cell
                "c=cell(1,10); for i=1:10; c{i}=i; end;",
                "c=cell(1,10); for i=1:100; c{i}=i; end;",
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
                "for i=1:2000; c{i}=c{i}+1; end;",
                "c=cell(0,0); for i=1:100; c{i}=i; end;",
        ):
            self.check(src)

    def test_untouched_and_alias(self):
        for src in (
                # untouched slots keep mixed contents
                "c=cell(1,2000); c{1}='x'; c{2}=[1 2;3 4];"
                "c{3}={9}; c{4}=int32(7);"
                "for i=101:2000; c{i}=i; end;",
                # pre-loop alias keeps its value
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
                "b=c; for i=1:2000; c{i}=2*i; end; x=b{7}; y=c{7};",
                # extraction then indexed write must not
                # reach the cell or a sibling extraction
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
                "x=c{1}; y=c{2}; x(1)=99; a=c{1}; b=c{2};",
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
                "x=c{1}; clear c; x(1)=99;",
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
                "x=c{1}; x(end+1)=7; a=c{1};",
                "c=cell(1,2000); for i=1:2000; c{i}=i>1000; end;"
                "x=c{1}; x(1)=true; a=c{1};",
                # slot rewrite after a buffer-backed build
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
                "c{1}=42; c{2}='s'; a=c{1}; b=c{3};",
                # read back, class/size/isequal surfaces
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
                "s=0; for i=1:2000; s=s+c{i}; end;"
                "m=cell2mat(c); n=numel(c);"
                "disp(class(c{1})); disp(size(c{1}));",
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
                "d=cell(1,2000); for i=1:2000; d{i}=i; end;"
                "e=isequal(c,d);",
        ):
            self.check(src)

    def test_errors(self):
        for src in (
                "c=cell(1,2000); for i=1:2000; c{i}=qq+i; end;",
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
                "x=c{2001};",
                "for i=1:2000; c{i}=i; end;",
        ):
            self.check(src)

    def test_taken_path_is_buffer_backed(self):
        it = mr.Interpreter()
        mr.Interpreter._exec_for = PATCHED["_exec_for"]
        try:
            it.run(mr.parse_source(
                "c=cell(1,2000); for i=1:2000; c{i}=i; end;"))
        finally:
            mr.Interpreter._exec_for = PRODUCTION
        row = it.env["c"].data[0]
        self.assertTrue(all(x.shape == (1, 1) for x in row))
        self.assertTrue(all(x.base is not None for x in row))
        roots = {id(x.base) for x in row}
        self.assertEqual(len(roots), 1)
        self.assertEqual(len({id(x) for x in row}), 2000)

    def test_production_chain(self):
        it = mr.Interpreter()
        it.run(mr.parse_source(
            "c=cell(1,2000); for i=1:2000; c{i}=i; end;"
            "s=0; for i=1:2000; s=s+c{i}; end;"))
        self.assertEqual(float(it.env["s"][0, 0]), 2001000.0)
        self.assertEqual(float(it.env["c"].data[0][-1][0, 0]),
                         2000.0)


if __name__ == "__main__":
    unittest.main()
