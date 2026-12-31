#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1263 guard: JSON encode/decode family (Lane 2).

Witness: fuzz/fuzz1263.py (seed 12631263) -- 3,690 cases, 7,982
compared elements. Green with 0 mismatches (1,980 cases): S01 encode
numeric scalar/row/matrix and NaN/Inf-to-null; S02 logical/char/
string row and matrix forms incl. escapes and unicode; S03 cell row,
nested cell, cellstr; S04 struct scalar/vector/nested/2-D; S05 empty
forms, table with string variable, complex/sparse errors; S06 decode
scalars, objects, nested objects, lone null, duplicate keys; S07
decode array values (numeric/boolean/string/struct-array/mixed/
nested matrix); S08 decode escapes, makeValidName basics, invalid
JSON errors, big numbers, whitespace, null-in-numeric-array; S09
PrettyPrint semantics and two-space indent, encode/decode round-trip.
JSON interchange was never fuzzed before (zero hits for jsonencode/
jsondecode/base64 in notes/fuzz/ and fuzz/fuzz*.py, checked this run).
Defects (documented MATLAB semantics, MathWorks jsonencode/jsondecode
reference pages read this run):
  D01 integer-valued numbers encode with trailing .0 (240/240).
  D02 column vectors encode nested, not flat (200/200).
  D03 char matrix encodes only its first row (120/120).
  D04 2-D cell encodes nested rows, not column-major flattening
      (120/120).
  D05 ConvertInfAndNaN option rejected as unknown (80/80).
  D06 <missing> string encodes "NaN", not null (60/60).
  D07 categorical encode errors (90/90).
  D08 containers.Map encode errors (60/60).
  D09 datetime encodes ISO-like text, not documented string-method
      form (90/90).
  D10 jsondecode arrays are rows, not documented columns (240/240).
  D11 jsondecode nested boolean arrays return cell, not logical
      matrix (90/90).
  D12 makeValidName collisions yield duplicate struct fields and a
      lost value (60/60).
  D13 matlab.net.base64encode/base64decode absent (20/20).
  D14 table cellstr variable entries wrapped in one-element arrays
      (60/60).
Oracle-uncertain, not defects, not pinned here: exact non-integer
number text vs %.15g (O01, 32/40 differ), duration encode (O02),
3-D decode (O03), nested string-array decode (O04), bare NaN/Infinity
literal decode (O05), [null,null] type (O06, 0/20 differ), nested
empty-array decode (O07, 14/20 differ).
Defects were pinned here as expectedFailure at step 1263;
step 1270 closed D01-D14 (same script 1,530 -> 0) and the
coordinator flipped the pins at step 1275.
"""
import unittest

import numpy as np

import mr


def enc(expr):
    return mr.run_source(f"y=jsonencode({expr});").env["y"]


def arr(src, var="y"):
    return np.asarray(mr.run_source(src).env[var], dtype=float)


class TestJsonGreen1263(unittest.TestCase):
    def test_encode_semantics(self):
        self.assertEqual(enc("[1.5 2.5]"), "[1.5,2.5]")
        self.assertEqual(enc("struct('a',1.5,'b','x')"),
                         '{"a":1.5,"b":"x"}')
        self.assertEqual(enc("{'a',true,[2.5 3.5]}"), '["a",true,[2.5,3.5]]')
        self.assertEqual(enc("[]"), "[]")
        self.assertEqual(enc("''"), '""')
        self.assertEqual(enc("[1.5 nan inf]"), "[1.5,null,null]")

    def test_decode_values(self):
        np.testing.assert_allclose(
            arr("y=jsondecode('[[1,2],[3,4]]');"), [[1, 2], [3, 4]])
        env = mr.run_source(
            "s=jsondecode('{\"a-b\":1,\"list\":[1,null,3]}');"
            "y=s.a_b;v=s.list(:).';").env
        self.assertEqual(float(np.asarray(env["y"]).ravel()[0]), 1.0)
        np.testing.assert_allclose(
            np.asarray(env["v"], dtype=float).ravel(), [1, np.nan, 3],
            equal_nan=True)

    def test_pretty_and_errors(self):
        txt = mr.run_source(
            "y=jsonencode(struct('a',1.5),'PrettyPrint',true);").env["y"]
        self.assertEqual(txt, '{\n  "a": 1.5\n}')
        with self.assertRaises(Exception):
            mr.run_source("y=jsonencode(1+2i);")
        with self.assertRaises(Exception):
            mr.run_source("y=jsondecode('[1,2,]');")


class TestJsonDefects1263(unittest.TestCase):
    def test_d01_integer_text(self):
        self.assertEqual(enc("[1 2 3]"), "[1,2,3]")
        self.assertEqual(enc("int32(5)"), "5")
    def test_d02_column_vector_flat(self):
        self.assertEqual(enc("[1.5;2.5;3.5]"), "[1.5,2.5,3.5]")
    def test_d03_char_matrix(self):
        self.assertEqual(enc("['AC';'EG']"), '["AC","EG"]')
    def test_d04_cell2d_flatten(self):
        self.assertEqual(enc("{1.5 2.5;3.5 4.5}"), "[1.5,3.5,2.5,4.5]")
    def test_d05_convert_inf_nan(self):
        txt = mr.run_source(
            "y=jsonencode([1 NaN Inf -Inf],'ConvertInfAndNaN',false);"
        ).env["y"]
        self.assertEqual(txt, "[1,NaN,Infinity,-Infinity]")
    def test_d06_missing_null(self):
        self.assertEqual(enc("string(nan)"), "null")
    def test_d07_categorical(self):
        self.assertEqual(enc("categorical({'r';'g'})"), '["r","g"]')
    def test_d08_containers_map(self):
        self.assertEqual(
            enc("containers.Map({'Jan','Feb'},{327.5,368.5})"),
            '{"Feb":368.5,"Jan":327.5}')
    def test_d09_datetime_format(self):
        self.assertEqual(enc("datetime(2015,4,8)"), '"08-Apr-2015"')
    def test_d10_decode_column(self):
        np.testing.assert_allclose(
            arr("y=jsondecode('[1,2,3]');s=size(y);", "s"), [[3, 1]])
    def test_d11_decode_bool_matrix(self):
        env = mr.run_source(
            "y=jsondecode('[[true,false],[false,true]]');c=class(y);").env
        self.assertEqual(env["c"], "logical")
    def test_d12_validname_collision(self):
        env = mr.run_source(
            "s=jsondecode('{\"a b\":1,\"a_b\":2}');"
            "y=numel(unique(fieldnames(s)));").env
        self.assertEqual(float(np.asarray(env["y"]).ravel()[0]), 2.0)
    def test_d13_base64_absent(self):
        env = mr.run_source(
            "y=exist('matlab.net.base64encode');").env
        self.assertNotEqual(float(np.asarray(env["y"]).ravel()[0]), 0.0)
    def test_d14_table_cellstr(self):
        self.assertEqual(
            enc("table({'Jones';'Brown'},[40.5;49.5],"
                "'VariableNames',{'Name','Age'})"),
            '[{"Name":"Jones","Age":40.5},{"Name":"Brown","Age":49.5}]')


if __name__ == "__main__":
    unittest.main()
