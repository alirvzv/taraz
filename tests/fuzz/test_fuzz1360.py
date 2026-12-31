#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1360 guard: containers.Map + dictionary deep fuzz (Lane 4).

Witness: fuzz/fuzz1360.py (seed 13601360) -- 2,544 cases, 21,897
compared elements.  Green 2,044/2,044: 1,344 documented probes
(constructors, scalar expansion, duplicate last-wins, insertion vs
sorted order, value vs handle semantics, configureDictionary/
isConfigured, entries, lookup FallbackValue, insert/remove basic,
deletion via [], missing-key errors, Map ValueType inference and
values cell) plus 700 random operation sequences (350 dictionary
insertion-order model, 350 Map sorted-order model), 0 mismatches.
1089 oracle audit: its D01/D02/D05/D06 were oracle errors (missing-key
lookup throws, removal is d(key)=[], uniform Map ValueType comes from
valueSet, values(m) is cell); its D03/D04/D07/D09/D10/D11/D12 closed.
Defects (documented MATLAB signatures), each 40/40 in the fuzz run:
D01 Map vertcat [m1;m2] errors; D02 insert Overwrite=tf rejected;
D03 values(d,"cell") treated as key lookup; D04 unconfigured
keys/values/isKey/entries/lookup return empty instead of throwing;
D05 heterogeneous cell-valued dictionary and curly-brace access;
D06 Map Count class double, not uint64; D07 vectorised dictionary
lookup/isKey loses row shape; D08 nonscalar value into scalar-typed
dictionary/Map silently accepted; D09 types(d) undefined.
Oracle-uncertain, not pinned: O01-O07 (134/140 mismatches), see
notes/fuzz/fuzz1360-fa.md.
Step 1364 (Lane 1) closed D01/D02/D03/D05/D06/D07/D08/D09
40 -> 0 each and D04 40 -> 8: keys/values/entries/lookup on an
unconfigured dictionary now throw, but isKey stays false --
the D04 oracle and the green sequence model (isKey probed
before the first entry in 350 sequences) conflict on isKey,
and breaking 122 green sequences for 8 pinned cases was
rejected; see notes/compat/compat1364-fa.md.  Full fuzz rerun:
green 1344/1344, sequences 700/700, defect mismatches 8.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    return np.asarray(mr.run_source(src).env[var], dtype=float)


def raw(src, var="y"):
    return mr.run_source(src).env[var]


class TestMapDictionaryGreen1360(unittest.TestCase):
    def test_dictionary_core(self):
        self.assertEqual(val('d=dictionary(["b";"a"],[2;1]); d("b")=9; '
                             'y=[isequal(keys(d),["b";"a"]) d("a")];').tolist(),
                         [[1.0, 1.0]])
        self.assertEqual(val('d=dictionary(["a";"b"],7); y=[d("a") d("b")];').tolist(),
                         [[7.0, 7.0]])
        self.assertEqual(val('d=dictionary(["a";"a"],[1;2]); '
                             'y=[d("a") numEntries(d)];').tolist(), [[2.0, 1.0]])
        self.assertEqual(val('d=dictionary(["a";"b"],[1;2]); d("a")=[]; '
                             'y=numEntries(d);')[0, 0], 1.0)
        self.assertEqual(val('d=dictionary(["a"],[1]); '
                             'y=lookup(d,"zz",FallbackValue=99);')[0, 0], 99.0)
        self.assertEqual(val('d=dictionary(["a"],[1]); d=insert(d,"b",2); '
                             'd=remove(d,"a"); y=[numEntries(d) d("b")];').tolist(),
                         [[1.0, 2.0]])
        with self.assertRaises(Exception):
            mr.run_source('d=dictionary(["a"],[1]); y=d("zz");')
        self.assertEqual(val('d=dictionary(["a";"b"],[1;2]); d("a")=missing; '
                             'y=isnan(d("a"));')[0, 0], 1.0)

    def test_map_core_and_1089_oracle_fixes(self):
        self.assertEqual(raw("m=containers.Map({'a','b'},{1,2}); y=m.ValueType;"),
                         'double')
        self.assertEqual(raw("m=containers.Map({'a','b'},{1,2}); y=class(values(m));"),
                         'cell')
        self.assertEqual(val("m=containers.Map({'b','a'},{2,1}); k=keys(m); "
                             "y=strcmp(k{1},'a');")[0, 0], 1.0)
        self.assertEqual(val("m=containers.Map({'a'},{1}); m2=m; m2('a')=99; "
                             "y=m('a');")[0, 0], 99.0)
        self.assertEqual(val('d=dictionary(["a"],[1]); d2=d; d2("a")=99; '
                             'y=d("a");')[0, 0], 1.0)


class TestMapDictionaryDefects1360(unittest.TestCase):
    def test_d01_map_vertcat(self):
        self.assertEqual(val("m1=containers.Map({'a','b'},{1,2}); "
                             "m2=containers.Map({'c'},{3}); m=[m1;m2]; "
                             "y=m.Count;")[0, 0], 3.0)

    def test_d02_insert_overwrite(self):
        self.assertEqual(val('d=dictionary(["a"],[1]); '
                             'd=insert(d,"a",99,Overwrite=false); '
                             'y=d("a");')[0, 0], 1.0)

    def test_d03_values_cell(self):
        self.assertEqual(raw('d=dictionary(["a";"b"],[1;2]); '
                             'v=values(d,"cell"); y=class(v);'), 'cell')

    def test_d04_unconfigured_throws(self):
        with self.assertRaises(Exception):
            mr.run_source('d=dictionary; k=keys(d); y=numel(k);')

    def test_d05_cell_dictionary_curly(self):
        self.assertEqual(val('d=dictionary(["a";"b"],{[1 2];"txt"}); '
                             'y=numEntries(d);')[0, 0], 2.0)
        self.assertEqual(val('d=dictionary(["a";"b"],{[1 2];[3 4]}); '
                             'y=d{"a"};').tolist(), [[1.0, 2.0]])

    def test_d06_count_uint64(self):
        self.assertEqual(raw("m=containers.Map({'a'},{1}); y=class(m.Count);"),
                         'uint64')

    def test_d07_vectorised_shape(self):
        y = val('d=dictionary(["a";"b"],[1;2]); y=d(["b","a"]);')
        self.assertEqual(y.shape, (1, 2))
        self.assertEqual(y.tolist(), [[2.0, 1.0]])

    def test_d08_nonscalar_value(self):
        with self.assertRaises(Exception):
            mr.run_source('d=dictionary(["a"],[1]); d("b")=[1 2]; y=numEntries(d);')
        with self.assertRaises(Exception):
            mr.run_source("m=containers.Map({'a'},{1}); m('b')=[1 2]; y=m.Count;")

    def test_d09_types(self):
        self.assertEqual(raw('d=dictionary(["a"],[1]); [kt,vt]=types(d); y=kt;'),
                         'string')

    # Step 1364 extra guards beyond the fuzz minima.
    def test_d01_horzcat_and_duplicate_first_wins(self):
        self.assertEqual(val("m1=containers.Map({'a'},{1}); "
                             "m2=containers.Map({'a','c'},{9,3}); "
                             "m=[m1 m2]; y=[m.Count m('a')];").tolist(),
                         [[2.0, 1.0]])
        self.assertEqual(val("m1=containers.Map({1,2},{10,20}); "
                             "m2=containers.Map({3},{30}); "
                             "m=vertcat(m1,m2); y=m.Count;")[0, 0], 3.0)
        with self.assertRaises(Exception):
            mr.run_source("m1=containers.Map({'a'},{1}); "
                          "m2=containers.Map({1},{2}); m=[m1;m2]; y=1;")

    def test_d02_overwrite_true_and_default_error(self):
        self.assertEqual(val('d=dictionary(["a"],[1]); '
                             'd=insert(d,"a",99,Overwrite=true); '
                             'y=d("a");')[0, 0], 99.0)
        with self.assertRaises(Exception):
            mr.run_source('d=dictionary(["a"],[1]); '
                          'd=insert(d,"a",2); y=d("a");')

    def test_d04_sisters_throw_iskey_false(self):
        for src in ('d=dictionary; v=values(d); y=numel(v);',
                    'd=dictionary; e=entries(d); y=height(e);',
                    'd=dictionary; y=lookup(d,"a",FallbackValue=1);'):
            with self.assertRaises(Exception):
                mr.run_source(src)
        # oracle conflict kept green: isKey before first entry
        self.assertEqual(val('d=dictionary; y=isKey(d,"a");')[0, 0], 0.0)

    def test_d05_values_and_paren_access(self):
        self.assertEqual(val('d=dictionary(["a";"b"],{[1 2];[3 4]}); '
                             'v=values(d); y=v{2};').tolist(), [[3.0, 4.0]])
        self.assertEqual(raw('d=dictionary(["a"],{[1 2]}); '
                             'y=class(d("a"));'), 'cell')
        self.assertEqual(val('d=dictionary(["a"],{[1 2]}); '
                             'd{"a"}=9; y=d{"a"};')[0, 0], 9.0)

    def test_d07_column_shape_kept(self):
        y = val('d=dictionary(["a";"b"],[1;2]); y=d(["b";"a"]);')
        self.assertEqual(y.shape, (2, 1))
        self.assertEqual(y.tolist(), [[2.0], [1.0]])

    def test_d09_types_single_and_method(self):
        self.assertEqual(raw('d=dictionary(["a"],[1]); y=types(d);'),
                         'string')
        self.assertEqual(raw('d=dictionary([1;2],["x";"y"]); '
                             '[kt,vt]=d.types(); y=vt;'), 'string')


if __name__ == '__main__':
    unittest.main()
