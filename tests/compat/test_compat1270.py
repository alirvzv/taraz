#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1270 guard: JSON defect classes D01-D14 from fuzz1263.

Witness, same script and seed (fuzz/fuzz1263.py, seed 12631263,
3,690 cases): defect mismatches 1,530 -> 0 (D01 240->0, D02
200->0, D03 120->0, D04 120->0, D05 80->0, D06 60->0, D07 90->0,
D08 60->0, D09 90->0, D10 240->0, D11 90->0, D12 60->0, D13
20->0, D14 60->0); total 1,676 -> 146, the remainder being the
oracle-uncertain O01-O07 classes only; green S01-S09 stay 0.
Implementation is in the core (mr.py) because jsonencode/
jsondecode and the dotted matlab.net.* call path live there; an
ext module cannot intercept a dotted package call.
"""
import unittest

import numpy as np

import mr


def val(src):
    return mr.run_source(src).env["y"]


def enc(expr, options=""):
    return val(f"y=jsonencode({expr}{options});")


class TestCompat1270Json(unittest.TestCase):
    def test_d01_integer_text(self):
        self.assertEqual(enc("[1 2 3]"), "[1,2,3]")
        self.assertEqual(enc("eye(2)"), "[[1,0],[0,1]]")
        self.assertEqual(enc("int32(5)"), "5")
        self.assertEqual(enc("-0"), "-0")
        self.assertEqual(enc("2^53"), "9007199254740992")
        self.assertEqual(enc("1.5"), "1.5")
        self.assertEqual(enc("struct('Width',800)"), '{"Width":800}')

    def test_d02_column_vectors_flat(self):
        self.assertEqual(enc("[1.5;2.5]"), "[1.5,2.5]")
        self.assertEqual(enc("logical([1;0])"), "[true,false]")
        self.assertEqual(enc('["a";"b"]'), '["a","b"]')
        self.assertEqual(enc("{'a';'b'}"), '["a","b"]')

    def test_d03_char_matrix_rows(self):
        self.assertEqual(enc("['AC';'EG']"), '["AC","EG"]')
        self.assertEqual(enc("'AC'"), '"AC"')

    def test_d04_cell_2d_column_major(self):
        self.assertEqual(enc("{1 2;3 4}"), "[1,3,2,4]")

    def test_d05_convert_inf_and_nan(self):
        self.assertEqual(
            enc("[1 NaN Inf -Inf]", ",'ConvertInfAndNaN',false"),
            "[1,NaN,Infinity,-Infinity]")
        self.assertEqual(
            enc("[1 NaN Inf]", ",'ConvertInfAndNaN',true"),
            "[1,null,null]")
        self.assertEqual(enc("[1 NaN Inf]"), "[1,null,null]")

    def test_d06_missing_string_null(self):
        self.assertEqual(enc("string(nan)"), "null")
        self.assertEqual(enc('["a" string(nan)]'), '["a",null]')
        self.assertEqual(enc('"NaN"'), '"NaN"')
        self.assertTrue(bool(np.asarray(
            val("y=ismissing(string(nan));")).ravel()[0]))

    def test_d07_categorical(self):
        self.assertEqual(enc("categorical({'r'})"), '"r"')
        self.assertEqual(enc("categorical({'r';'g'})"), '["r","g"]')
        self.assertEqual(enc("categorical({'r','g';'b','r'})"),
                         '[["r","g"],["b","r"]]')

    def test_d08_containers_map(self):
        self.assertEqual(
            enc("containers.Map({'Jan','Feb','Mar'},{327,368,197})"),
            '{"Feb":368,"Jan":327,"Mar":197}')

    def test_d09_datetime_string_form(self):
        self.assertEqual(enc("datetime(2015,4,8)"), '"08-Apr-2015"')
        self.assertEqual(enc("datetime(2015,4,8,1,2,3)"),
                         '"08-Apr-2015 01:02:03"')
        self.assertEqual(
            enc("[datetime(2015,4,8),datetime(2015,4,8)]"),
            '["08-Apr-2015","08-Apr-2015"]')

    def test_d10_decode_columns(self):
        for txt, n in [("[1,2,3]", 3), ("[true,false]", 2),
                       ('["a","b","c"]', 3),
                       ('[{"a":1},{"a":2}]', 2),
                       ('[1,"s",true,null]', 4)]:
            size = val(f"y=jsondecode('{txt}');y=size(y);")
            self.assertEqual(list(np.asarray(size).ravel()), [n, 1],
                             txt)

    def test_d11_decode_bool_matrix(self):
        cls = val("y=jsondecode('[[true,false],[false,true]]');"
                  "y=class(y);")
        self.assertEqual(cls, "logical")
        size = val("y=jsondecode('[[true,false],[false,true]]');"
                   "y=size(y);")
        self.assertEqual(list(np.asarray(size).ravel()), [2, 2])

    def test_d12_valid_name_collision(self):
        fields = val('s=jsondecode(\'{"a-b":1,"a_b":2}\');'
                     "y=fieldnames(s);")
        names = [row[0] for row in fields.data]
        self.assertEqual(len(set(names)), 2)
        total = val('s=jsondecode(\'{"a-b":1,"a_b":2}\');'
                    "y=sum(cell2mat(struct2cell(s)));")
        self.assertEqual(float(np.asarray(total).ravel()[0]), 3.0)

    def test_d13_base64_package(self):
        for name in ("matlab.net.base64encode",
                     "matlab.net.base64decode"):
            code = val(f"y=exist('{name}');")
            self.assertNotEqual(float(np.asarray(code).ravel()[0]), 0,
                                name)
        text = val("y=matlab.net.base64encode('hello');")
        self.assertEqual(text.data[0][0], "aGVsbG8=")
        raw = val("y=matlab.net.base64decode('aGVsbG8=');")
        self.assertEqual(raw.dtype, np.uint8)
        self.assertEqual(list(raw.ravel()), list(b"hello"))
        round_trip = val(
            "y=char(matlab.net.base64decode("
            "matlab.net.base64encode(uint8('Taraz'))));")
        self.assertEqual(round_trip, "Taraz")

    def test_d14_table_cellstr(self):
        self.assertEqual(
            enc("table({'Jones';'Smith'},[1;2],"
                "'VariableNames',{'Name','Age'})"),
            '[{"Name":"Jones","Age":1},{"Name":"Smith","Age":2}]')

    def test_strjoin_decoded_column(self):
        # consequence of D10: a decoded string array is a column
        # cellstr and must stay joinable
        self.assertEqual(
            val("y=strjoin(jsondecode('[\"a\",\"b\"]'),'|');"), "a|b")


if __name__ == "__main__":
    unittest.main()
