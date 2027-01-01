#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1523 guard: scalar struct-field locals inline into
the hot-loop JIT (mr.py _jit_compile struct_slots).

Witness: s.x=0; for i=1:20000, s.x=s.x+1; end ran
interpreted at a median 3.86 s (JIT off) against Octave
8.4's 82 ms on the same script (~47x slower), checksum
20000 both, because the lassign statement was outside the
compiled subset. After: median 1.24 ms, compiled.

Only a proved subset compiles: a static field of a plain
variable holding an existing 1x1 StructArray whose field
already exists and holds a 1x1 double/complex scalar.
Dynamic fields, nested structs, struct arrays, non-scalar /
char / logical / integer-class fields, field or struct
creation in the loop, and whole-struct reassignment stay
interpreted. Every case is checked differentially, JIT on
vs JIT off (mr._JIT_ENABLED), on a normalised snapshot of
the whole workspace. Loops use 2100 iterations, above the
2048 JIT threshold.
"""
import unittest

import numpy as np

import mr


def norm(v):
    if type(v) is mr.StructArray:
        return ("struct", tuple(v.fields), tuple(
            tuple(tuple((f, norm(d[f])) for f in v.fields)
                  for d in row)
            for row in v.data))
    if type(v) is np.ndarray:
        def scalar(x):
            # NaN != NaN would fail every snapshot (the env
            # carries nan/NaN constants); mark it textually.
            if type(x) is float and x != x:
                return "nan"
            if type(x) is complex:
                return (scalar(x.real), scalar(x.imag))
            return x
        return ("arr", v.shape, v.dtype.str,
                tuple(scalar(x) for x in v.reshape(-1).tolist()))
    if type(v) is mr.CellArray:
        return ("cell", tuple(
            tuple(norm(c) for c in row) for row in v.data))
    return (type(v).__name__, v)


def run_both(src):
    out = []
    for enabled in (True, False):
        old = mr._JIT_ENABLED
        mr._JIT_ENABLED = enabled
        try:
            env = mr.run_source(src).env
            out.append({k: norm(v) for k, v in env.items()})
        finally:
            mr._JIT_ENABLED = old
    return out


class Test1523StructFieldJit(unittest.TestCase):
    def assert_same(self, src):
        jit, interp = run_both(src)
        self.assertEqual(jit, interp, src)
        return jit

    def assert_taken(self, src):
        before = mr._JIT_STATS["executed"]
        out = self.assert_same(src)
        self.assertGreater(mr._JIT_STATS["executed"], before, src)
        return out

    def assert_not_taken(self, src):
        before = mr._JIT_STATS["executed"]
        out = self.assert_same(src)
        self.assertEqual(mr._JIT_STATS["executed"], before, src)
        return out

    def test_witness_shape_taken(self):
        out = self.assert_taken(
            "s.x=0;\nfor i=1:2100\n s.x=s.x+1;\nend\n")
        self.assertEqual(out["s"][2][0][0][0],
                         ("x", ("arr", (1, 1), "<f8", (2100.0,))))

    def test_two_fields_second_struct_alias_untouched(self):
        out = self.assert_taken(
            "s.x=0;\ns.y=10;\ns.keep=[1 2];\nu.z=3;\nt=s;\n"
            "for i=1:2100\n s.x=s.x+1;\n s.y=s.y+u.z;\nend\n")
        # alias t keeps the pre-loop value (copy-on-write)
        self.assertIn(("x", ("arr", (1, 1), "<f8", (0.0,))),
                      out["t"][2][0][0])
        self.assertIn(("y", ("arr", (1, 1), "<f8", (6310.0,))),
                      out["s"][2][0][0])

    def test_read_only_field_and_index_by_field(self):
        self.assert_taken(
            "A=[10 20 30 40 50];\ns.x=3;\nt=0;\n"
            "for i=1:2100\n t=t+A(s.x);\n"
            " s.x=mod(s.x,5)+1;\nend\n")
        self.assert_taken(
            "s.x=3;\nt=0;\nfor i=1:2100\n t=t+s.x;\nend\n")

    def test_untaken_branch_and_break(self):
        out = self.assert_taken(
            "s.x=7;\nfor i=1:2100\n if i>99999\n  s.x=99;\n"
            " end\n if i==5\n  break;\n end\nend\n")
        self.assertIn(("x", ("arr", (1, 1), "<f8", (7.0,))),
                      out["s"][2][0][0])
        self.assert_taken(
            "s.x=0;\nfor i=1:2100\n s.x=s.x+2;\n"
            " if i==10\n  break;\n end\nend\n")

    def test_complex_and_bool_rhs_and_field_named_length(self):
        self.assert_taken(
            "s.x=1+2i;\nfor i=1:2100\n s.x=s.x+0.5i;\nend\n")
        self.assert_taken(
            "s.x=0;\nfor i=1:2100\n s.x=sqrt(-1)+i;\nend\n")
        # (a bool RHS that does not read the field is taken by
        # an ext fast path before the JIT tier; reading the
        # field routes it here, where the bool slot must
        # commit as a logical)
        out = self.assert_taken(
            "s.x=0;\nfor i=1:2100\n"
            " s.x=(i>1000)|(s.x>0);\nend\n")
        self.assertIn(("x", ("arr", (1, 1), "|b1", (True,))),
                      out["s"][2][0][0])
        # logical slot then arithmetic commits back as double
        self.assert_taken(
            "s.x=0;\nfor i=1:2100\n"
            " s.x=(i>1000)|(s.x>0);\n s.x=s.x+1;\nend\n")
        self.assert_taken(
            "s.length=0;\nfor i=1:2100\n"
            " s.length=s.length+1;\nend\n")

    def test_sprintf_arg_and_nested_loop(self):
        out = self.assert_taken(
            "s.x=0;\nt='';\nfor i=1:2100\n s.x=s.x+1;\n"
            " t=sprintf('%d',s.x);\nend\n")
        self.assertEqual(out["t"], ("str", "2100"))
        self.assert_taken(
            "s.x=0;\nfor i=1:700\n for j=1:3\n"
            "  s.x=s.x+1;\n end\nend\n")

    def test_dynamic_and_nested_fall_back(self):
        self.assert_not_taken(
            "f='x';\ns.x=0;\nfor i=1:2100\n"
            " s.(f)=s.(f)+1;\nend\n")
        self.assert_not_taken(
            "s.a.b=0;\nfor i=1:2100\n s.a.b=s.a.b+1;\nend\n")

    def test_nonscalar_char_logical_integer_fields_fall_back(self):
        self.assert_not_taken(
            "s.x=[1 2];\nfor i=1:2100\n s.x=s.x+1;\nend\n")
        self.assert_not_taken(
            "s.x='ab';\nn=0;\nfor i=1:2100\n"
            " n=n+length(s.x);\nend\n")
        self.assert_not_taken(
            "s.x=true;\nfor i=1:2100\n s.x=s.x+1;\nend\n")
        self.assert_not_taken(
            "s.x=int32(0);\nfor i=1:2100\n s.x=s.x+1;\nend\n")

    def test_struct_array_and_creation_fall_back(self):
        self.assert_not_taken(
            "s(1).x=0;\ns(2).x=0;\nfor i=1:2100\n"
            " s(1).x=s(1).x+1;\nend\n")
        self.assert_not_taken(
            "s.x=0;\nfor i=1:2100\n s.y=i;\nend\n")
        self.assert_not_taken(
            "for i=1:2100\n s.x=i;\nend\n")

    def test_whole_struct_reassign_and_string_rhs_fall_back(self):
        self.assert_not_taken(
            "s.x=0;\nfor i=1:2100\n s.x=s.x+1;\n"
            " if i==2100\n  s=struct('x',-1);\n end\nend\n")
        self.assert_not_taken(
            "s.x=0;\nfor i=1:2100\n s.x=sprintf('%d',i);\nend\n")

    def test_errors_preserved(self):
        for src in (
                "s.x=0;\nfor i=1:2100\n"
                " s.x=s.x+undefinedvar;\nend\n",
                "s.x=0;\nt=0;\nfor i=1:2100\n"
                " t=t+s.zzz;\nend\n"):
            for enabled in (True, False):
                old = mr._JIT_ENABLED
                mr._JIT_ENABLED = enabled
                try:
                    with self.assertRaises(Exception, msg=src):
                        mr.run_source(src)
                finally:
                    mr._JIT_ENABLED = old


if __name__ == "__main__":
    unittest.main()
