#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1131 (speed lane): cell build/read.

ext_speed1131 wraps _exec, eval_call and _exec_for so
name=cell(dims); / cell(dims) with pure scalar dimensions
constructs with one shared empty 0x0 object per cell
array, a one-statement c{i}=rhs; range loop on an
existing cell writes in one Python pass, and a
one-statement s=rhs-with-c{i}; range loop reduces
sequentially after one validated extraction. Everything
else delegates whole to the captured predecessors, so
evaluation order, growth, class preservation and errors
stand.

Every case is differential: the same source run with the
three methods seated to mr._speed1131_originals against
mr._speed1131_patched, comparing the whole environment
(shape, dtype and raw bytes recursively), printed output,
and error type and message where the source errors. The
bench is fuzz/bench1131.py.
"""
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1131_originals
PATCHED = mr._speed1131_patched
SEEDS = {"true", "false", "pi", "inf", "nan", "i", "j",
         "eps", "ans"}


def seat(methods):
    for name, fn in methods.items():
        setattr(mr.Interpreter, name, fn)


def snap(v):
    if type(v) is np.ndarray:
        return ("nd", v.shape, str(v.dtype), v.tobytes())
    if isinstance(v, mr.StructArray):
        return ("struct", type(v).__name__, v.shape,
                tuple(v.fields),
                tuple(tuple(snap(d[f]) for f in v.fields)
                      for row in v.data for d in row))
    if isinstance(v, mr.CellArray):
        return ("cell", v.shape,
                tuple(snap(x) for row in v.data for x in row),
                tuple(snap(x) for x in v._nd_flat)
                if v._nd_flat is not None else None)
    if isinstance(v, mr.ClassObject):
        return ("object", v.cls.name, v.shape,
                tuple(tuple(sorted(
                    (k, snap(x)) for k, x in d.items()))
                    for row in v.data for d in row))
    if isinstance(v, str):
        return ("str", v)
    return ("other", type(v).__name__, repr(v))


class Speed1131Guard(unittest.TestCase):
    def setUp(self):
        seat(PATCHED)

    def tearDown(self):
        seat(PATCHED)

    def both(self, source):
        out = []
        for methods in (ORIGINALS, PATCHED):
            seat(methods)
            it = mr.Interpreter()
            try:
                it.run(mr.parse_source(source))
                got = ("ok", tuple(sorted(
                    (k, snap(v)) for k, v in it.env.items()
                    if k not in SEEDS)))
            except Exception as e:  # noqa: BLE001 - compared
                got = ("error", type(e).__name__, str(e),
                       tuple(sorted(
                           (k, snap(v))
                           for k, v in it.env.items()
                           if k not in SEEDS)))
            out.append((got, list(it.output)))
        seat(PATCHED)
        return out

    def assert_same(self, source):
        pre, post = self.both(source)
        self.assertEqual(pre, post, source)
        return post

    def test_cell_construction(self):
        for src in (
                "c=cell(3); disp(size(c));",
                "c=cell(2,3); disp(size(c)); disp(size(c{2,3}));",
                "c=cell(0,3); disp(size(c));",
                "c=cell(3,0); disp(size(c));",
                "c=cell(0,0); disp(size(c));",
                "c=cell(2,3,1); disp(size(c));",
                "c=cell(2,3,2); disp(size(c));",
                "c=cell(1,200); disp(numel(c));",
                "n=4; c=cell(1,n); disp(size(c));",
                "c=cell(1+2,2*2); disp(size(c));",
                "c=cell([2 3]); disp(size(c));",
                "c=cell(-1,3);",
                "c=cell(1.5,3);",
                "c=cell(true,3);",
                "c=cell(1,inf);",
                "c=cell(nope,3);",
                "disp(size(cell(2,3)));",
                "x={cell(1,2),cell(3,1)}; disp(size(x{2}));",
                "c=cell(1,3); c=cell(1,5); disp(size(c));",
                "cell=5; c=cell(1,2);",
                "c=cell(1,2)",  # echo, no semicolon
        ):
            self.assert_same(src)

    def test_shared_empty_semantics(self):
        self.assert_same(
            "c=cell(1,5); x=c{1}; x(1)=5; disp(x); "
            "disp(size(c{1})); disp(size(c{2}));")
        self.assert_same(
            "c=cell(1,5); x=c{1}; x(end+1)=7; disp(x); "
            "disp(size(c{1}));")
        self.assert_same(
            "c=cell(2,3); b=c; b{1}=9; disp(size(c{1})); "
            "disp(b{1}); disp(size(c{2}));")
        self.assert_same(
            "c=cell(1,5); c{3}=[]; x=c{3}; x(1)=1; "
            "disp(size(c{3})); disp(size(c{4}));")

    def test_write_loop(self):
        for src in (
                "c=cell(1,200); for i=1:200; c{i}=i; end; "
                "disp(c{200}); disp(i);",
                "c=cell(1,200); for i=1:200; c{i}=2*i+1; end; "
                "disp(c{200});",
                "c=cell(1,200); for i=1:200; c{i}=i/2; end;",
                "c=cell(1,200); for i=1:200; c{i}=i^2; end;",
                "c=cell(1,200); for i=1:200; c{i}=i>100; end; "
                "disp(class(c{150})); disp(c{150});",
                "c=cell(1,200); for i=1:200; c{i}=i+2i; end;",
                "k=3; c=cell(1,200); for i=1:200; c{i}=k*i; "
                "end; disp(c{200});",
                "b=true; c=cell(1,200); for i=1:200; c{i}=b; "
                "end; disp(class(c{1}));",
                "c=cell(1,200); for i=200:-1:1; c{i}=i; end; "
                "disp(c{1}); disp(i);",
                "c=cell(1,200); for i=1:2:200; c{i}=i; end; "
                "disp(size(c{2})); disp(c{199});",
                "c=cell(1,200); for i=1:200; c{1,i}=i; end;",
                "c=cell(200,1); for i=1:200; c{i,1}=i; end;",
                "c=cell(200,1); for i=1:200; c{i}=i; end;",
                "c=cell(20,10); for i=1:200; c{i}=i; end; "
                "disp(c{20,10}); disp(c{1,2});",
                "c=cell(1,200); b=c; for i=1:200; c{i}=i; "
                "end; disp(size(b{1})); disp(c{200});",
                "c=cell(1,10); for i=1:200; c{i}=i; end; "
                "disp(size(c));",
                "c=cell(1,200); for i=1:10; c{i}=i; end; "
                "disp(size(c{11}));",
                "k=int32(3); c=cell(1,200); for i=1:200; "
                "c{i}=k*i; end; disp(class(c{2}));",
                "k=single(3); c=cell(1,200); for i=1:200; "
                "c{i}=k; end; disp(class(c{2}));",
                "c=cell(1,200); for i=1:200; c{i}=sin(i); "
                "end; disp(c{1});",
                "c=cell(1,200); for i=1:200; c{i}=c{i}+1; end;",
                "c=cell(1,200); for i=1:200; c{i}=nope; end;",
                "for i=1:200; c{i}=i; end; disp(size(c));",
                "c=cell(1,200); for i=1:200; c{i}=1/i; end;",
                "c=cell(1,200); for i=1:200; c{i}=mod(i,7); "
                "end;",
        ):
            self.assert_same(src)

    def test_read_loop(self):
        build = "c=cell(1,200); for i=1:200; c{i}=i; end; "
        for src in (
                build + "s=0; for i=1:200; s=s+c{i}; end; "
                        "disp(s); disp(i);",
                build + "s=0; for i=1:200; s=s-c{i}; end; "
                        "disp(s);",
                build + "s=0; for i=1:200; s=c{i}-s; end; "
                        "disp(s);",
                build + "s=1; for i=1:200; s=s*c{i}; end;",
                build + "s=0; for i=1:200; s=s+2*c{i}; end; "
                        "disp(s);",
                build + "s=0; for i=1:200; s=s+c{i}*i; end; "
                        "disp(s);",
                build + "s=0; for i=200:-1:1; s=s+c{i}; end; "
                        "disp(s);",
                build + "s=0; for i=1:2:200; s=s+c{i}; end; "
                        "disp(s);",
                "c=cell(200,1); for i=1:200; c{i}=i; end; "
                "s=0; for i=1:200; s=s+c{i}; end; disp(s);",
                "c=cell(20,10); for i=1:200; c{i}=i; end; "
                "s=0; for i=1:200; s=s+c{i}; end; disp(s);",
                "c=cell(1,200); for i=1:200; c{i}=i+1i; end; "
                "s=0; for i=1:200; s=s+c{i}; end; disp(s);",
                "c=cell(1,200); for i=1:200; c{i}=i>100; end; "
                "s=0; for i=1:200; s=s+c{i}; end; disp(s);",
                "c=cell(1,200); for i=1:200; "
                "c{i}=single(i)/single(3); end; "
                "s=0; for i=1:200; s=s+c{i}; end; disp(s);",
                "c=cell(1,200); for i=1:200; c{i}=int32(i); "
                "end; s=0; for i=1:200; s=s+c{i}; end; "
                "disp(s); disp(class(s));",
                "c=cell(1,200); for i=1:200; c{i}='x'; end; "
                "s=0; for i=1:200; s=s+c{i}; end;",
                "c=cell(1,200); for i=1:200; c{i}=[i i]; end; "
                "s=0; for i=1:200; s=s+c{i}; end;",
                "c=cell(1,200); s=0; for i=1:200; s=s+c{i}; "
                "end;",
                build + "s=true; for i=1:200; s=s+c{i}; end; "
                        "disp(class(s));",
                build + "for i=1:200; s=s+c{i}; end;",
                build + "s=0; for i=1:200; s=s+c{i}/i; end; "
                        "disp(s);",
        ):
            self.assert_same(src)

    def test_function_and_global_context(self):
        self.assert_same(
            "function s=buildsum(n)\n"
            " c=cell(1,n);\n"
            " for i=1:n; c{i}=i; end;\n"
            " s=0;\n"
            " for i=1:n; s=s+c{i}; end;\n"
            "end\n"
            "disp(buildsum(200));")
        self.assert_same(
            "global g; g=cell(1,200); "
            "for i=1:200; g{i}=i; end; disp(g{200});")
        self.assert_same(
            "function y=cell(x)\n y=x+1;\nend\n"
            "c=cell(41); disp(c);")


if __name__ == "__main__":
    unittest.main()
