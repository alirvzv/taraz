#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1093 guard: containers.Map / dictionary defect classes
from fuzz1089 (4,618 cases, 30 mismatches in 12 classes).

Seven classes were real defects, fixed in mr.py: D03 dictionary
pairs syntax, D04 char keys/values become string, D07 Map
single/int32/int64/uint32/uint64 KeyType, D09 isequal of equal
dictionaries, D10 logical dictionary keys, D11 single keys/values
kept, D12 categorical (and datetime/duration) dictionary values.
The same fuzz1089 script then reports 13 mismatches, all in the
five classes whose oracle contradicted the official MathWorks
documentation: D01 missing-key dictionary lookup errors (it does
not return the missing value), D02 assigning missing stores the
standard missing value (removal is d(key) = []), D05 UniformValues
defaults to true and ValueType is determined by valueSet, D06
values(M) returns a cell array, D08 lookup(d,key,FallbackValue=..)
is a real function since R2023b.  Those documented behaviours are
pinned here and in tests/fuzz/test_fuzz1089.py; see
notes/compat/compat1093-fa.md for the documentation evidence.
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


def num(src):
    return float(np.asarray(val(src), dtype=float).ravel()[0])


class TestDictionary1093(unittest.TestCase):
    def test_pairs_syntax(self):
        self.assertEqual(num('d=dictionary("a",1,"b",2,"c",3);'
                             ' y=numEntries(d);'), 3)
        self.assertEqual(val('d=dictionary("a",1,"b",2);'
                             ' y=keys(d);').data, [["a"], ["b"]])
        self.assertEqual(num('d=dictionary(["a";"b"],[1;2],"c",3);'
                             ' y=d("c");'), 3)
        with self.assertRaises(mr.EvalError):
            mr.run_source('d=dictionary("a",1,"b");')

    def test_char_becomes_string(self):
        self.assertEqual(val("d=dictionary('a','x');"
                             " y=class(keys(d));"), "string")
        self.assertEqual(val("d=dictionary('a','x'); y=d('a');").data,
                         [["x"]])
        self.assertEqual(val("d=configureDictionary('char','char');"
                             " d('a')='x'; y=class(values(d));"),
                         "string")

    def test_missing_key_errors_and_lookup_fallback(self):
        with self.assertRaises(mr.EvalError):
            mr.run_source('d=dictionary(["a"],[1]); y=d("z");')
        with self.assertRaises(mr.EvalError):
            mr.run_source('d=dictionary(["a"],[1]); y=lookup(d,"z");')
        self.assertEqual(num('d=dictionary(["a"],[1]);'
                             ' y=lookup(d,"z",FallbackValue=-1);'), -1)
        self.assertEqual(num("y=exist('lookup');"), 5)

    def test_assign_missing_stores_standard_missing(self):
        self.assertTrue(val('d=dictionary(["a";"b"],[1;2]);'
                            ' d("a")=missing;'
                            ' y=isnan(d("a"));').tolist()[0][0])
        self.assertTrue(val('d=dictionary(["a";"b"],["x";"y"]);'
                            ' d("a")=missing;'
                            ' y=ismissing(d("a"));').tolist()[0][0])
        self.assertEqual(num('d=dictionary(["a";"b"],[1;2]);'
                             ' d("a")=[]; y=numEntries(d);'), 1)

    def test_typed_keys_and_values_kept(self):
        self.assertEqual(val('d=dictionary([true;false],[1;2]);'
                             ' y=class(keys(d));'), "logical")
        self.assertEqual(num('d=dictionary([true;false],[1;2]);'
                             ' y=d(true);'), 1)
        self.assertEqual(val('d=dictionary(single([1;2]),[10;20]);'
                             ' y=class(keys(d));'), "single")
        self.assertEqual(val('d=dictionary([1;2],single([10;20]));'
                             ' y=class(values(d));'), "single")
        self.assertEqual(val('d=dictionary(int32([1;2]),[10;20]);'
                             ' y=class(keys(d));'), "int32")
        self.assertEqual(num('d=dictionary(int32([1;2]),[10;20]);'
                             ' y=d(int32(2));'), 20)

    def test_categorical_datetime_values(self):
        self.assertEqual(num("d=dictionary([\"a\";\"b\"],"
                             "categorical({'x';'y'}));"
                             " y=numEntries(d);"), 2)
        self.assertEqual(val("d=dictionary([\"a\";\"b\"],"
                             "categorical({'x';'y'}));"
                             " y=class(values(d));"), "categorical")
        self.assertEqual(val('d=dictionary(["a";"b"],'
                             'datetime(2024,1,[1;2]));'
                             ' y=class(values(d));'), "datetime")

    def test_isequal_and_eq(self):
        self.assertTrue(val('d1=dictionary(["a";"b"],[1;2]);'
                            ' d2=dictionary(["b";"a"],[2;1]);'
                            ' y=isequal(d1,d2);').tolist()[0][0])
        self.assertFalse(val('d1=dictionary(["a"],[1]);'
                             ' d2=dictionary(["a"],[2]);'
                             ' y=isequal(d1,d2);').tolist()[0][0])
        self.assertTrue(val('d1=dictionary(["a";"b"],[1;2]);'
                            ' d2=dictionary(["b";"a"],[2;1]);'
                            ' y=(d1==d2);').tolist()[0][0])

    def test_entry_conversion(self):
        # MATLAB converts new entries to the configured types.
        self.assertEqual(num('d=dictionary(["a";"b"],[1;2]);'
                             ' d("c")="8"; y=d("c");'), 8)
        with self.assertRaises(mr.EvalError):
            mr.run_source('d=dictionary(["a";"b"],[1;2]);'
                          ' d("c")="text";')
        self.assertEqual(val('d=dictionary([1;2],single([10;20]));'
                             ' d(3)=30; y=class(values(d));'),
                         "single")


class TestMap1093(unittest.TestCase):
    def test_numeric_key_types(self):
        for kt in ("single", "int32", "int64", "uint32", "uint64"):
            self.assertEqual(
                val(f"m=containers.Map('KeyType','{kt}',"
                    f"'ValueType','double'); y=m.KeyType;"), kt)
        self.assertEqual(num("m=containers.Map('KeyType','int32',"
                             "'ValueType','double'); m(2)=20;"
                             " m(1)=10; y=m(2);"), 20)
        self.assertEqual(val("m=containers.Map('KeyType','int32',"
                             "'ValueType','double'); m(2)=20;"
                             " k=keys(m); y=class(k{1});"), "int32")
        self.assertEqual(val("m=containers.Map(int32([2 1]),{20,10});"
                             " y=m.KeyType;"), "int32")
        with self.assertRaises(mr.EvalError):
            mr.run_source("m=containers.Map('KeyType','int8');")

    def test_uniform_values_documented(self):
        # Default UniformValues is true: ValueType comes from
        # valueSet; values(M) is always a cell array.
        self.assertEqual(val("m=containers.Map({'a','b'},{1,2});"
                             " y=m.ValueType;"), "double")
        self.assertEqual(val("m=containers.Map({'a','b'},{'x','yy'});"
                             " y=m.ValueType;"), "char")
        self.assertEqual(val("m=containers.Map({'a','b'},"
                             "{[1 2],[3 4]}); y=m.ValueType;"), "any")
        self.assertEqual(val("m=containers.Map({'a','b'},[1 2],"
                             "'UniformValues',true);"
                             " y=class(values(m));"), "cell")
        self.assertEqual(val("m=containers.Map({'a','b'},{1,2},"
                             "'UniformValues',false);"
                             " m('c')='text'; y=m('c');"), "text")
        with self.assertRaises(mr.EvalError):
            mr.run_source("m=containers.Map({'a','b'},{1,'x'},"
                          "'UniformValues',true);")


if __name__ == "__main__":
    unittest.main()
