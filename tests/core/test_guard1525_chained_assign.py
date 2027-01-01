#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1525 guard: chained assignment C{1}(2) = 99 and family.

Found by the step-1524 differential probe: C{1}(2)=99 raised
ParseError.  Root cause was the statement parser taking the
lassign path only when the chain held a field step, so pure
cell/index chains fell through; _assign_path already walked
them (multiple assignment to C{1}(1) worked before the fix).

Oracle: GNU Octave 8.4.0, run 2027-01-01.  Values below are
Octave's: C={[1 2 3]}; C{1}(2)=99 -> [1 99 3]; C{1}(4)=99 on
[1] -> [1 0 0 99]; fresh C{1}(2)=99 -> [0 99]; fresh
C{3}{2}=9 -> 1x3 cell, C{3}{2}=9; fresh S(2).x=7 -> 1x2
struct, S(1).x empty, S(2).x=7; aliasing is value semantics
(T=S; S.x(2)=7 leaves T.x=[1 2], likewise cells); A(1)(2)=9
and C(1).x=9 are errors in Octave too.
"""
import unittest

import numpy as np

import mr
from mr import EvalError


def run(src):
    return mr.run_source(src).env


def arr(env, name="r"):
    return np.asarray(env[name], dtype=float)


class TestGuard1525(unittest.TestCase):
    def test_cell_then_index(self):
        # Gholam: فرم اصلی پروب ۱۵۲۴ که ParseError می‌داد.
        env = run("C={[1 2 3]}; C{1}(2)=99; r=C{1}")
        np.testing.assert_array_equal(arr(env), [[1, 99, 3]])
        env = run("C={[1 2],[3 4]}; C{2}(1)=30; r=C{2}")
        np.testing.assert_array_equal(arr(env), [[30, 4]])
        env = run("C={[1 2;3 4]}; C{1}(2,2)=99; r=C{1}")
        np.testing.assert_array_equal(arr(env), [[1, 2], [3, 99]])
        env = run("C={[1 2]}; C{1}(end+1)=9; r=C{1}")
        np.testing.assert_array_equal(arr(env), [[1, 2, 9]])
        env = run("C={'abc'}; C{1}(2)='z'; r=C{1}")
        self.assertEqual(env["r"], "azc")

    def test_cell_then_cell_and_deeper(self):
        env = run("C={{1,2}}; C{1}{2}=9; r=C{1}{2}")
        np.testing.assert_array_equal(arr(env), [[9]])
        env = run("C={{[1 2]}}; C{1}{1}(2)=9; r=C{1}{1}")
        np.testing.assert_array_equal(arr(env), [[1, 9]])
        env = run("S=struct('c',{{[1 2]}}); S.c{1}(2)=9; r=S.c{1}")
        np.testing.assert_array_equal(arr(env), [[1, 9]])

    def test_field_forms_unchanged(self):
        # Gholam: فرم‌های فیلدی که پیش‌تر کار می‌کردند سر جایشان.
        cases = [
            ("C={struct()}; C{1}.x=5; r=C{1}.x", [[5]]),
            ("S=struct('x',[1 2]); S.x(2)=7; r=S.x", [[1, 7]]),
            ("S=struct('x',1); S(2).x=7; r=[S.x]", [[1, 7]]),
            ("S=struct('x',[1 2]); S(1).x(2)=7; r=S.x", [[1, 7]]),
            ("S=struct('x',struct('y',[1 2])); S.x.y(2)=7; r=S.x.y",
             [[1, 7]]),
            ("S=struct('c',{{1,2}}); S.c{2}=9; r=S.c{2}", [[9]]),
            ("C{1}.x(3)=7; r=C{1}.x", [[0, 0, 7]]),
            ("S.x{2}=9; r=S.x{2}", [[9]]),
        ]
        for src, want in cases:
            with self.subTest(src=src):
                np.testing.assert_array_equal(arr(run(src)), want)

    def test_growth_and_fresh_base(self):
        env = run("C={[1]}; C{1}(4)=99; r=C{1}")
        np.testing.assert_array_equal(arr(env), [[1, 0, 0, 99]])
        env = run("C{1}(2)=99; r=C{1}")
        np.testing.assert_array_equal(arr(env), [[0, 99]])
        env = run("C{3}{2}=9; r=C{3}{2}; s=size(C); e=isempty(C{1})")
        np.testing.assert_array_equal(arr(env), [[9]])
        np.testing.assert_array_equal(arr(env, "s"), [[1, 3]])
        np.testing.assert_array_equal(arr(env, "e"), [[1]])
        env = run("C{3}(2)=99; r=C{3}")
        np.testing.assert_array_equal(arr(env), [[0, 99]])
        env = run("S(2).x=7; r=S(2).x; s=size(S); e=isempty(S(1).x)")
        np.testing.assert_array_equal(arr(env), [[7]])
        np.testing.assert_array_equal(arr(env, "s"), [[1, 2]])
        np.testing.assert_array_equal(arr(env, "e"), [[1]])

    def test_deletion_and_slice_rhs(self):
        env = run("C={[1 2]}; C{1}(2)=[]; r=C{1}")
        np.testing.assert_array_equal(arr(env), [[1]])
        env = run("C={[1 2]}; C{1}(:)=[9;8]; r=C{1}")
        np.testing.assert_array_equal(arr(env), [[9, 8]])
        env = run("C={[1 2]}; C{1}(2)=C{1}(1)+10; r=C{1}")
        np.testing.assert_array_equal(arr(env), [[1, 11]])

    def test_value_semantics_no_aliasing(self):
        # Gholam: t=s بعد s.x(2)=.. نباید t را عوض کند (متلب).
        env = run("S=struct('x',[1 2]); T=S; S.x(2)=7; r=T.x; q=S.x")
        np.testing.assert_array_equal(arr(env), [[1, 2]])
        np.testing.assert_array_equal(arr(env, "q"), [[1, 7]])
        env = run("C={[1 2]}; D=C; C{1}(2)=99; r=D{1}; q=C{1}")
        np.testing.assert_array_equal(arr(env), [[1, 2]])
        np.testing.assert_array_equal(arr(env, "q"), [[1, 99]])
        env = run("C={{1,2}}; D=C; C{1}{2}=9; r=D{1}{2}")
        np.testing.assert_array_equal(arr(env), [[2]])

    def test_simple_and_multiple_assignment_unaffected(self):
        env = run("A=[1 2]; A(2)=9; r=A")
        np.testing.assert_array_equal(arr(env), [[1, 9]])
        env = run("C={1,2}; C{2}=9; r=C{2}")
        np.testing.assert_array_equal(arr(env), [[9]])
        env = run("[a,b]=deal(1,2); r=[a b]")
        np.testing.assert_array_equal(arr(env), [[1, 2]])
        env = run("C={[0]}; [C{1}(1),b]=deal(5,6); r=[C{1} b]")
        np.testing.assert_array_equal(arr(env), [[5, 6]])
        # Expression statements starting with a chain still parse
        # as expressions, not assignments.
        env = run("C={[1 2]}; r=C{1}(2)==2")
        self.assertTrue(bool(arr(env)[0, 0]))

    def test_invalid_chains_error_not_parse(self):
        # Gholam: این‌ها در Octave هم خطااند؛ باید EvalError
        # بدهند نه ParseError و نه کرش.
        for src in ("A=[1 2 3]; A(1)(2)=9",
                    "C={struct('x',1)}; C(1).x=9",
                    "C={[1 2],[3 4]}; C{1:2}(1)=9",
                    "S=struct('x',{1,2}); S(1:2).x=9"):
            with self.subTest(src=src):
                with self.assertRaises(EvalError):
                    run(src)


if __name__ == "__main__":
    unittest.main()
