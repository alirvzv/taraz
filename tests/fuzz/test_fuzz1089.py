#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1089 guard: containers.Map / dictionary family.

Witness: fuzz/fuzz1089.py (seed 10891089) -- 4,618 cases, 30
mismatches in 12 defect classes D01-D12 below; the rest had 0
mismatches, including 200 random op sequences (~4,500 ops) against
Python models of the documented semantics (char Map sorted keys,
string dictionary insertion order, double dictionary, double Map:
insert/update/remove/isKey/Count/numEntries/keys/values all matched).
Oracle: documented MATLAB semantics (MathWorks containers.Map and
dictionary pages).  Not asserted: remove of missing key (silent in
Taraz), shape of d(keyArray)/isKey(d,keyArray), string-array keys
into containers.Map, duplicate constructor keys (last wins in
Taraz), m.keys/d.keys dot access.  See fuzz/fuzz1089.py header.

TestMapDictGreen pins correct behaviour.
Step 1093 closed D03/D04/D07/D09/D10/D11/D12 in mr.py and showed
D01/D02/D05/D06/D08 were oracle errors against the official
MathWorks documentation; TestMapDictClosed1093 pins the documented
behaviour for all twelve classes (the original D01-D12 list:
  D01 dictionary missing-key lookup errors instead of returning the
      missing value (NaN / <missing> / false).
  D02 d(key)=missing errors (double values) or silently does
      nothing (string values) instead of removing the entry.
  D03 dictionary pairs syntax dictionary(k1,v1,k2,v2) rejected.
  D04 char key in dictionary('a',1) not converted to string;
      keys(d) is cell, not string.
  D05 containers.Map cell values infer ValueType 'double' instead
      of documented default 'any'; heterogeneous insert rejected.
  D06 'UniformValues',true values() returns cell, not an array of
      the value type.
  D07 Map KeyType single/int32/int64/uint32/uint64 unsupported
      (only char/double).
  D08 invented lookup() exists (exist=5; MATLAB has no such
      function) and dictionary error messages point users to it.
  D09 isequal of equal dictionaries is false.
  D10 dictionary logical keys coerced to double; d(true) errors.
  D11 dictionary single keys/values coerced to double.
  D12 categorical values rejected by dictionary constructor.)
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


def num(src):
    return float(np.asarray(val(src), dtype=float).ravel()[0])


class TestMapDictGreen(unittest.TestCase):
    def test_map_sorted_keys_values(self):
        self.assertEqual(val("m=containers.Map({'b','A','a'},{1,2,3});"
                             " y=keys(m);").data, [["A", "a", "b"]])
        self.assertEqual(val("m=containers.Map({'a10','a2','a1'},{1,2,3});"
                             " y=keys(m);").data, [["a1", "a10", "a2"]])
        self.assertEqual(val("m=containers.Map([3 1],{'c','a'});"
                             " y=keys(m);").data, [[1.0, 3.0]])
        self.assertEqual(num("m=containers.Map({'a','b'},{1,2});"
                             " y=values(m,{'b','a'}){1};"), 2)

    def test_map_handle_and_props(self):
        self.assertEqual(num("m=containers.Map({'a','b'},{1,2}); m2=m;"
                             " m2('c')=3; y=m.Count;"), 3)
        self.assertEqual(num("m=containers.Map({'a','b'},{1,2});"
                             " remove(m,{'a','b'}); y=m.Count;"), 0)
        self.assertEqual(val("m=containers.Map(); y=m.ValueType;"), "any")
        self.assertEqual(num("m=containers.Map(); m('a')=1; m('b')='x';"
                             " y=m.Count;"), 2)
        self.assertEqual(val("m=containers.Map({'a','b'},{1,2});"
                             " y=class(isKey(m,'a'));"), "logical")
        with self.assertRaises(mr.EvalError):
            mr.run_source("m=containers.Map({'a','b'},{1,2}); y=m('zz');")
        with self.assertRaises(mr.EvalError):
            mr.run_source("m=containers.Map([NaN 1],{10,20});")

    def test_dictionary_order_and_value_semantics(self):
        self.assertEqual(val('d=dictionary(["b";"a"],[2;1]); d("b")=20;'
                             ' y=keys(d);').data, [["b"], ["a"]])
        self.assertEqual(val('d=dictionary(["b";"a"],[2;1]);'
                             ' d=remove(d,"b"); d("b")=5; y=keys(d);').data,
                         [["a"], ["b"]])
        self.assertEqual(num('d=dictionary(["a";"b"],[1;2]); d2=d;'
                             ' d2("c")=3; y=numEntries(d);'), 2)
        self.assertEqual(val('d=dictionary(["a";"b"],[1;2]);'
                             ' e=entries(d); y=e.Key;').data,
                         [["a"], ["b"]])

    def test_dictionary_types(self):
        self.assertEqual(num("d=dictionary(datetime(2024,1,[1;2]),"
                             "[10;20]); y=d(datetime(2024,1,2));"), 20)
        self.assertEqual(num("d=dictionary(categorical({'a';'b'}),[1;2]);"
                             " y=d(categorical({'b'}));"), 2)
        self.assertEqual(val('d=configureDictionary("string","double");'
                             ' y=isConfigured(d);').tolist(), [[True]])
        with self.assertRaises(mr.EvalError):
            mr.run_source('d=dictionary([NaN;1],[10;20]);')


class TestMapDictClosed1093(unittest.TestCase):
    """Step 1093: D03/D04/D07/D09/D10/D11/D12 fixed in mr.py;
    D01/D02/D05/D06/D08 were oracle errors against the official
    MathWorks documentation, so these pin the documented MATLAB
    behaviour instead (see notes/compat/compat1093-fa.md)."""

    def test_d01_missing_key_lookup_errors(self):
        # dictionary lookup of a missing key errors (MathWorks
        # dictionary/lookup pages); it does not return missing.
        for src in ('d=dictionary(["a";"b"],[1;2]); y=d("zz");',
                    'd=dictionary([1;2],[10;20]); y=d(9);',
                    'd=dictionary(["a";"b"],["x";"y"]); y=d("zz");',
                    'd=dictionary(["a";"b"],[true;false]);'
                    ' y=d("zz");'):
            with self.assertRaises(mr.EvalError):
                mr.run_source(src)
        self.assertEqual(num('d=dictionary(["a";"b"],[1;2]);'
                             ' y=lookup(d,"zz",FallbackValue=-1);'),
                         -1)

    def test_d02_assign_missing_stores_standard_missing(self):
        # Assigning missing stores NaN / <missing>; removal is
        # d(key) = [] (MathWorks dictionary and missing pages).
        self.assertTrue(val('d=dictionary(["a";"b"],[1;2]);'
                            ' d("a")=missing;'
                            ' y=isnan(d("a"));').tolist()[0][0])
        self.assertEqual(num('d=dictionary(["a";"b"],[1;2]);'
                             ' d("a")=missing; y=numEntries(d);'), 2)
        self.assertTrue(val('d=dictionary(["a";"b"],["x";"y"]);'
                            ' d("a")=missing;'
                            ' y=ismissing(d("a"));').tolist()[0][0])
        self.assertEqual(num('d=dictionary(["a";"b"],[1;2]);'
                             ' d("a")=[]; y=numEntries(d);'), 1)

    def test_d03_pairs_syntax(self):
        self.assertEqual(num('d=dictionary("a",1,"b",2);'
                             ' y=numEntries(d);'), 2)
        self.assertEqual(num("d=dictionary('a',1,'b',2); y=d(\"b\");"), 2)
        self.assertEqual(val('d=dictionary(1,"x",2,"y"); y=d(2);').data,
                         [["y"]])

    def test_d04_char_key_becomes_string(self):
        self.assertEqual(val("d=dictionary('a',1); y=class(keys(d));"),
                         "string")
        self.assertEqual(val("d=dictionary('a',1); y=keys(d);").data,
                         [["a"]])

    def test_d05_map_uniform_value_type_inferred(self):
        # UniformValues defaults to true and ValueType is
        # determined by valueSet (MathWorks containers.Map page).
        self.assertEqual(val("m=containers.Map({'a','b'},{1,2});"
                             " y=m.ValueType;"), "double")
        with self.assertRaises(mr.EvalError):
            mr.run_source("m=containers.Map({'a','b'},{1,2});"
                          " m('c')='text';")
        self.assertEqual(val("m=containers.Map({'a','b'},{'x','y'});"
                             " y=m.ValueType;"), "char")
        self.assertEqual(val("m=containers.Map({'a','b'},{1,2},"
                             "'UniformValues',false);"
                             " y=m.ValueType;"), "any")

    def test_d06_uniform_values_still_cell(self):
        # values(M) returns a cell array (MathWorks values page),
        # even when ValueType is double/logical.
        self.assertEqual(val("m=containers.Map({'a','b'},[1 2],"
                             "'UniformValues',true);"
                             " y=class(values(m));"), "cell")
        self.assertEqual(val("m=containers.Map({'a','b'},"
                             "{true,false},'UniformValues',true);"
                             " y=class(values(m));"), "cell")

    def test_d07_integer_key_types(self):
        for kt in ("single", "int32", "int64", "uint32", "uint64"):
            self.assertEqual(
                val(f"m=containers.Map('KeyType','{kt}',"
                    f"'ValueType','double'); y=m.KeyType;"), kt)

    def test_d08_lookup_is_a_real_function(self):
        # lookup(d,key,FallbackValue=...) since R2023b.
        self.assertEqual(num("y=exist('lookup');"), 5)
        self.assertEqual(num('d=dictionary(["a"],[1]);'
                             ' y=lookup(d,"a");'), 1)
        with self.assertRaises(mr.EvalError):
            mr.run_source('d=dictionary(["a"],[1]);'
                          ' y=lookup(d,"z");')

    def test_d09_isequal_dictionaries(self):
        self.assertTrue(val('d1=dictionary(["a"],[1]);'
                            ' d2=dictionary(["a"],[1]);'
                            ' y=isequal(d1,d2);').tolist()[0][0])
        self.assertTrue(val('d1=dictionary(["a";"b"],[1;2]);'
                            ' d2=dictionary(["b";"a"],[2;1]);'
                            ' y=isequal(d1,d2);').tolist()[0][0])

    def test_d10_logical_keys(self):
        self.assertEqual(val('d=dictionary([true;false],[1;2]);'
                             ' y=class(keys(d));'), "logical")
        self.assertEqual(num('d=dictionary([true;false],[1;2]);'
                             ' y=d(true);'), 1)

    def test_d11_single_preserved(self):
        self.assertEqual(val('d=dictionary(single([1;2]),[10;20]);'
                             ' y=class(keys(d));'), "single")
        self.assertEqual(val('d=dictionary([1;2],single([10;20]));'
                             ' y=class(values(d));'), "single")

    def test_d12_categorical_values(self):
        self.assertEqual(num("d=dictionary([\"a\";\"b\"],"
                             "categorical({'x';'y'}));"
                             " y=numEntries(d);"), 2)


if __name__ == "__main__":
    unittest.main()
