#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1125 (speed lane): struct-array field
assignment.

ext_speed1125 wraps exec_lassign so the form
name(index).field = expr; (one or two subscripts) on an
absent/empty/exact-StructArray base with a pure scalar
subscript is answered in one layer, with the handle-struct
hook's plain verdict cached per (hook, fields, field) for
inert elements only. Everything else delegates whole, before
the right side to the captured predecessor or after it to
_assign_path, so evaluation order and errors stand.

Every case is differential: the same source run with
exec_lassign seated to mr._speed1125_originals against
mr._speed1125_patched, comparing the whole environment
(shape, fields, dtype and raw bytes recursively), printed
output, and error type and message where the source
errors. The bench is fuzz/bench1125.py.
"""
import unittest

import numpy as np

import mr

ORIGINALS = mr._speed1125_originals
PATCHED = mr._speed1125_patched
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
                tuple(snap(x) for row in v.data for x in row))
    if isinstance(v, mr.ClassObject):
        return ("object", v.cls.name, v.shape,
                tuple(tuple(sorted(
                    (k, snap(x)) for k, x in d.items()))
                    for row in v.data for d in row))
    if isinstance(v, str):
        return ("str", v)
    return ("other", type(v).__name__, repr(v))


class Speed1125Guard(unittest.TestCase):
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

    def test_bench_form_and_growth(self):
        self.assert_same(
            "clear st; for i=1:50; st(i).x=i; st(i).y=2*i; "
            "end; disp(size(st)); disp(st(50).y);")
        self.assert_same("st(5).x=1; st(2).x=2; disp(size(st));")
        self.assert_same("st(2,3).x=1; st(1,1).x=2;")
        self.assert_same("st=[]; st(3).x=1;")
        self.assert_same("st=struct('x',{}); st(2).x=1;")
        self.assert_same(
            "st=repmat(struct('x',1),2,0); st(3).x=9; "
            "disp(size(st));")
        self.assert_same(
            "st=struct('x',{1,2;3,4}); st(5).x=9; "
            "st(6).x=10; disp(size(st));")
        self.assert_same(
            "st=struct('x',{1;2}); st(4).x=9; disp(size(st));")
        self.assert_same(
            "st=struct('x',{1,2,3}); st(2).x=9; st(5).x=10;")
        self.assert_same("st(100).x=1; disp(size(st));")
        self.assert_same(
            "st(3).x=1; st(3)=[]; st(5).x=2; disp(size(st));")

    def test_new_and_existing_fields(self):
        self.assert_same(
            "st(1).x=1; st(2).y=2; st(3).x=3; "
            "disp(fieldnames(st));")
        self.assert_same(
            "for i=1:20; st(i).x=i; end; st(1).z=9; "
            "disp(st(20).z); disp(fieldnames(st));")
        self.assert_same(
            "st=struct('b',1,'a',2); st(2).a=3; st(1).c=4; "
            "disp(fieldnames(st));")
        self.assert_same("st(1).x=1; st(1).x=2; disp(st(1).x);")

    def test_alias_value_semantics(self):
        self.assert_same(
            "a=struct('x',1); b=a; b(2).x=9; b(1).x=8; "
            "disp(size(a)); disp(a(1).x); disp(b(2).x);")
        self.assert_same(
            "a(1).x=1; a(2).x=2; b=a; b(1).y=9; "
            "disp(fieldnames(a)); disp(fieldnames(b));")

    def test_value_types(self):
        self.assert_same(
            "a=single(3); st(1).x=a; st(2).x=2*a; "
            "st(3).x=-a; st(4).x=a';")
        self.assert_same(
            "b=int32(7); st(1).x=b; st(2).x=2*b; "
            "st(3).x=int32(9);")
        self.assert_same(
            "st(1).x=true; c=true; st(2).x=c; st(3).x=1<2; "
            "st(4).x=1&0; st(5).x=~0; st(6).x=1&&1;")
        self.assert_same(
            "st(1).x='hi'; st(2).x=[1 2;3 4]; st(3).x=[]; "
            "st(4).x=1+2i; st(5).x={1,'a'};")
        self.assert_same(
            "st(1).x=struct('q',5); st(2).x=@sin; "
            "disp(st(1).x.q);")
        self.assert_same(
            "st(1).x=7/2; st(2).x=2^3; st(3).x=mod(7,3); "
            "st(4).x=1/0; st(5).x=0/0;")
        self.assert_same("c={1,2}; st(1).x=c{:};")
        self.assert_same("st(1).x=deal(1,2);")

    def test_index_forms_and_errors(self):
        for src in (
                "st(0).x=1;", "st(-1).x=1;", "st(1.5).x=1;",
                "st(inf).x=1;", "st(nan).x=1;",
                "st(true).x=1;", "st([1 2]).x=1;",
                "st(:).x=1;", "st(1,0).x=1;",
                "st(1,1,1).x=1; disp(size(st));",
                "st(1,1,2).x=1;",
                "st(end+1).x=1; st(end+1).x=2; disp(size(st));",
                "i=2; st(i+1).x=1; st(2*i).x=2; disp(size(st));",
                "st(nope).x=1;", "st(1).x=nope;",
                "st(0).x=nope;", "x=5; x(0).y=nope;",
                "x=5; x(1).y=1;", "st='abc'; st(1).x=1;",
                "C={1}; C(1).x=1;",
                "st(1).x.y=1; disp(st(1).x.y);",
                "st(1).x(2)=5; disp(st(1).x);",
                "st(1).('x')=1; disp(st(1).x);",
                "st(1)." + "a" * 64 + "=1;",
                "st(1).x=1",  # echo, no semicolon
        ):
            self.assert_same(src)

    def test_hook_markers_delegate(self):
        # string marker: handle-struct identification must
        # reach the hook chain, error included
        self.assert_same(
            "s=struct('KinematicsClass',"
            "'bicycleKinematics','WheelBase',1); "
            "s(1).WheelBase=2;")
        # signature field set (audioFeatureExtractor)
        self.assert_same(
            "s=struct('Window',1,'OverlapLength',0,"
            "'SampleRate',16000,'FFTLength',512,"
            "'SpectralDescriptorInput','linearSpectrum',"
            "'FeatureVectorLength',1,'mfcc',true,"
            "'shortTimeEnergy',true,'ExtractorParameters',"
            "struct()); s(1).SampleRate=8000; "
            "disp(s.SampleRate);")
        # registry-id field: never cache-served
        self.assert_same(
            "st=struct('ID',1,'x',2); st(1).x=3; "
            "disp(st(1).x);")
        self.assert_same(
            "st=struct('InstrId',1,'InstrClass','visa',"
            "'x',2); st(1).x=3;")
        # cache poisoning: plain numeric x/y first (populates
        # the verdict), then a string-valued element with the
        # same fields must still delegate
        self.assert_same(
            "a(1).x=1; a(1).y=2; b(1).x='hi'; b(1).y=3; "
            "disp(b(1).x); disp(b(1).y);")
        self.assert_same(
            "a(1).x=1; b=struct('x','hi','y',2); "
            "b(2).y=3; disp(b(1).x); disp(b(2).y);")

    def test_shadow_variable_and_function(self):
        self.assert_same(
            "function y=st(x)\n y=x+1;\nend\n"
            "st(1).x=1; disp(st(1).x);")
        self.assert_same(
            "struct=5; st(1).x=struct; disp(st(1).x);")
        self.assert_same(
            "classdef Point\n properties\n  x = 0\n end\nend\n"
            "p=Point(); p(1).x=3; disp(p.x);")
        self.assert_same(
            "classdef Point\n properties\n  x = 0\n end\nend\n"
            "Point(1).x=3;")

    def test_rhs_side_effects_and_order(self):
        self.assert_same(
            "st(1).x=1; st(2).x=st(1).x+1; disp(st(2).x);")
        self.assert_same(
            "global g; g=1; st(1).x=g; disp(st(1).x);")
        self.assert_same(
            "i=1; st(i).x=i; i=2; st(i).x=i; "
            "disp(st(1).x); disp(st(2).x);")


if __name__ == "__main__":
    unittest.main()
