#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1040 guard: the six set-operation defect classes D1-D6
catalogued by step 1011 (fuzz/fuzz1011_setops.py, 1,085 cases,
22 mismatches) closed in mr.py; the same script now reads
22 -> 0.  Octave section (177 cases) not measured: no Octave
on this machine.

  D1 cellstr orientation follows the caller (row in, row out;
     empty result stays 0x0), char+cellstr and cellstr+string
     under the same rule.
  D2 setdiff orientation follows A alone; intersect/union/
     setxor need both inputs row.
  D3 numeric class preserved (single/int8/uint8/int16, 'rows'
     and complex single too) with integer saturation; a
     mixed-class pair widens to double (labelled remainder).
  D4 sparse operands densify; the result is full.
  D5 flag names exact ('Stable'/'Rows'/' stable ' raise);
     TreatMissingAsDistinct stays case-insensitive.
  D6 legacy union sources common elements from B: ia only
     A-only groups, ib every B group at its last occurrence,
     'rows' too; element-mode index vectors follow C.
"""
import unittest

import numpy as np

import mr


def env(src):
    return mr.run_source(src).env


def val(src, name="x"):
    return env(src)[name]


def size(src):
    return tuple(int(v) for v in
                 np.asarray(val(src + "; x=size(x);")).flatten())


class TestSetOps1040(unittest.TestCase):
    def test_d1_cellstr_row_orientation(self):
        self.assertEqual(size("x=unique({'b','a','b'})"), (1, 2))
        self.assertEqual(size("x=union({'b','a'},{'c','a'})"), (1, 3))
        self.assertEqual(size("x=intersect({'b','a','c'},{'a','c'})"),
                         (1, 2))
        self.assertEqual(size("x=setdiff({'b','a','c'},{'a'})"), (1, 2))
        self.assertEqual(size("x=setxor({'b','a'},{'a','c'})"), (1, 2))
        self.assertEqual(size("x=unique({'b','a'},'stable')"), (1, 2))
        # column in, column out; empty result stays 0x0
        self.assertEqual(size("x=unique({'b';'a';'b'})"), (2, 1))
        self.assertEqual(size("x=setdiff({'a'},{'a'})"), (0, 0))
        self.assertEqual(size("x=unique({})"), (0, 0))

    def test_d1_mixed_text_orientation(self):
        self.assertEqual(size("x=union('ba',{'c'})"), (1, 3))
        self.assertEqual(size("x=union({'c'},'ba')"), (1, 3))
        self.assertEqual(size("x=union({'b'},[\"c\",\"a\"])"), (1, 3))
        self.assertEqual(size("x=union([\"b\"],{'c','a'})"), (1, 3))
        # a column side pins the column (setdiff follows A)
        self.assertEqual(size("x=union({'b';'a'},[\"c\",\"a\"])"), (3, 1))
        self.assertEqual(size("x=setdiff({'b','a'},[\"a\";\"x\"])"),
                         (1, 1))

    def test_d2_setdiff_a_row_rule(self):
        got = val("x=setdiff([3 1 2],[2;9])")
        self.assertEqual(got.shape, (1, 2))
        self.assertEqual(got.tolist(), [[1.0, 3.0]])
        self.assertEqual(val("x=setdiff([1 2],[])").shape, (1, 2))
        self.assertEqual(
            val("x=setdiff([3 1 2],[2 9;8 7],'stable')").tolist(),
            [[3.0, 1.0]])
        # the other three binary ops still need both row
        self.assertEqual(val("x=union([3 1],[2;9])").shape, (4, 1))
        self.assertEqual(val("x=intersect([3 1],[1;9])").shape, (1, 1))
        self.assertEqual(val("x=setxor([3 1],[1;9])").shape, (2, 1))
        self.assertEqual(val("x=setdiff([3;1],[2 9])").shape, (2, 1))

    def test_d3_class_preserved(self):
        self.assertEqual(val("x=class(unique(int8([2 1 2])))"), "int8")
        self.assertEqual(val("x=class(unique(single([2 1])))"),
                         "single")
        self.assertEqual(val("x=class(union(single([1]),single([2])))"),
                         "single")
        self.assertEqual(
            val("x=class(intersect(uint8([1 2]),uint8([2])))"),
            "uint8")
        self.assertEqual(
            val("x=class(setdiff(int16([1 2]),int16([2])))"),
            "int16")
        self.assertEqual(val("x=class(setxor(single([1]),single([2])))"),
                         "single")
        # 'rows' and complex single keep the class too
        self.assertEqual(
            val("x=class(unique(int8([2 1;2 1]),'rows'))"), "int8")
        self.assertEqual(
            val("x=class(unique(single([1+2i 3 1+2i])))"), "single")
        # integer saturation, not wraparound, at the int64 edge
        got = val("x=unique([intmax('int64') intmax('int64')]);"
                  " x=double(x==intmax('int64'));")
        self.assertEqual(got.tolist(), [[1.0]])

    def test_d3_mixed_class_double_remainder(self):
        # Labelled remainder: a mixed-class pair widens to
        # double (MATLAB promotes some pairs instead).
        self.assertEqual(val("x=class(union(int8([1]),[2]))"),
                         "double")
        self.assertEqual(val("x=class(union(single([1]),[2]))"),
                         "double")
        self.assertEqual(val("x=class(unique([true false]))"),
                         "logical")

    def test_d4_sparse_densifies(self):
        self.assertEqual(val("x=unique(sparse([2 1 2]))").tolist(),
                         [[1.0, 2.0]])
        self.assertFalse(bool(np.asarray(
            val("x=issparse(unique(sparse([2 1 2])))")).flatten()[0]))
        self.assertEqual(
            val("x=intersect(sparse([1 2]),sparse([2]))").tolist(),
            [[2.0]])
        self.assertEqual(
            val("x=ismember(sparse([1 2]),[2])").tolist(),
            [[False, True]])
        self.assertEqual(
            val("x=unique(sparse([1 2;1 2]),'rows')").tolist(),
            [[1.0, 2.0]])

    def test_d5_flag_names_exact(self):
        for src in ("x=unique([2 1],'Stable')",
                    "x=unique([2 1],' stable ')",
                    "x=ismember([1],[1],'Rows')",
                    "x=union([1],[2],'LEGACY')",
                    "x=unique([2 1],'First')"):
            with self.assertRaises(Exception, msg=src):
                val(src)
        # TreatMissingAsDistinct stays case-insensitive
        got = val("x=unique([NaN 1 NaN],"
                  "'treatmissingasdistinct',false)")
        self.assertEqual(got.shape, (1, 2))
        got = val("x=ismember([NaN],[NaN],"
                  "'TREATMISSINGASDISTINCT',false)")
        self.assertEqual(got.tolist(), [[True]])

    def test_d6_legacy_union_sources_from_b(self):
        e = env("[x,ia,ib]=union([3 1 3],[2 1],'legacy')")
        self.assertEqual(e["x"].tolist(), [[1.0, 2.0, 3.0]])
        self.assertEqual(e["ia"].tolist(), [[3.0]])
        self.assertEqual(e["ib"].tolist(), [[2.0, 1.0]])
        e = env("[x,ia,ib]=union([9 9 1],[9 2],'legacy')")
        self.assertEqual(e["ia"].tolist(), [[3.0]])
        self.assertEqual(e["ib"].tolist(), [[2.0, 1.0]])
        # element-mode index vectors follow C's orientation
        e = env("[x,ia,ib]=union([3;1;3],[2;1],'legacy')")
        self.assertEqual(e["x"].shape, (3, 1))
        self.assertEqual(e["ia"].tolist(), [[3.0]])
        self.assertEqual(e["ib"].tolist(), [[2.0], [1.0]])

    def test_d6_legacy_union_rows_and_missing(self):
        e = env("[x,ia,ib]=union([1 2;1 2;3 4],[1 2],"
                "'rows','legacy')")
        self.assertEqual(e["x"].tolist(), [[1.0, 2.0], [3.0, 4.0]])
        self.assertEqual(e["ia"].tolist(), [[3.0]])
        self.assertEqual(e["ib"].tolist(), [[1.0]])
        # a shared NaN under TreatMissingAsDistinct=false is
        # sourced from B as well
        e = env("[x,ia,ib]=union([NaN NaN 1],[NaN],'legacy',"
                "TreatMissingAsDistinct=false)")
        self.assertEqual(e["ia"].tolist(), [[3.0]])
        self.assertEqual(e["ib"].tolist(), [[1.0]])


if __name__ == "__main__":
    unittest.main()
