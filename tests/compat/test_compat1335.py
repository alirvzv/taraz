#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1335 guard (Lane 1, corpus/compatibility): corpus was
143/143 before the change; the new external-style script
samples/external/ie/production_report_dynamic_format.m
(production-shift report with runtime column width/decimals)
exposed that the documented sprintf asterisk operators were
rejected as an invalid format: %*d, %.*f and %*.*f take the
field width and/or precision from the argument list, as
pairs/triplets when recycling over an array. A period with
no digits (%.f) also used the default precision six instead
of zero. Both sprintf engines (mr.py core and the
ext_compat1088 override) now resolve the asterisk values
before the formatted value; a negative width left-justifies
and a negative precision is the default. Expected values are
the documented MathWorks examples and values computed
independently in Python; no MATLAB code copied.
"""
import unittest

import mr


def raw(src):
    return mr.run_source(src).env["y"]


class TestSprintfAsterisk1335(unittest.TestCase):
    def test_documented_examples(self):
        # Formatting Text: width/precision from arguments.
        self.assertEqual(
            raw("y=sprintf('%*f   %.*f   %*.*f',15,123.45678,"
                "3,16.42837,6,4,pi);"),
            "     123.456780   16.428   3.1416")
        # sprintf reference: width/value pairs in one array.
        self.assertEqual(raw("y=sprintf('%*d',[2 10 5 100]);"),
                         "10  100")
        self.assertEqual(
            raw("y=sprintf('%*d',2,10,5,100);"), "10  100")
        # ('%.4f',pi) is equivalent to ('%.*f',4,pi).
        self.assertEqual(raw("y=sprintf('%.*f',4,pi);"),
                         "3.1416")

    def test_width_and_precision_forms(self):
        self.assertEqual(raw("y=sprintf('%*d',5,42);"), "   42")
        self.assertEqual(raw("y=sprintf('%.*f',2,3.14159);"),
                         "3.14")
        self.assertEqual(raw("y=sprintf('%*.*f',8,2,0.8734);"),
                         "    0.87")
        self.assertEqual(raw("y=sprintf('%0*d',5,42);"),
                         "00042")
        self.assertEqual(raw("y=sprintf('%-*d|',5,42);"),
                         "42   |")
        self.assertEqual(raw("y=sprintf('%*s|',10,'Press');"),
                         "     Press|")
        self.assertEqual(raw("y=sprintf('%.*s',4,'defect');"),
                         "defe")
        self.assertEqual(raw("y=sprintf('%*c|',3,'A');"),
                         "  A|")
        self.assertEqual(raw("y=sprintf('%.*e',2,12345);"),
                         "1.23e+04")

    def test_recycling_pairs_and_triplets(self):
        self.assertEqual(
            raw("y=sprintf('%*d',[3 42 6 1234]);"),
            " 42  1234")
        self.assertEqual(
            raw("y=sprintf('%.*f|',[1 98.76 3 98.76]);"),
            "98.8|98.760|")
        self.assertEqual(
            raw("y=sprintf('%*.*f|',[8 2 0.8734 6 1 0.9125]);"),
            "    0.87|   0.9|")
        # Partial final recycle stops at the missing value,
        # as with plain specs (step 1088 D05).
        self.assertEqual(
            raw("y=sprintf('%*d %*d',[3 42 6]);"), " 42 ")

    def test_negative_width_and_precision(self):
        self.assertEqual(raw("y=sprintf('%*d|',-6,42);"),
                         "42    |")
        self.assertEqual(raw("y=sprintf('%.*f',-1,3.14159);"),
                         "3.141590")

    def test_empty_precision_is_zero(self):
        self.assertEqual(raw("y=sprintf('%.f',3.14159);"), "3")
        self.assertEqual(raw("y=sprintf('%.s|','hi');"), "|")
        self.assertEqual(raw("y=sprintf('%5.f|',3.14159);"),
                         "    3|")

    def test_subtype_with_asterisk_width(self):
        self.assertEqual(raw("y=sprintf('%*bx|',20,1.5);"),
                         "    3ff8000000000000|")

    def test_core_engine_agrees(self):
        # mr._sprintf serves internal callers (num2str with a
        # format, error messages); it resolves asterisks too.
        self.assertEqual(mr._sprintf("%*.*f", [8, 2, 0.8734]),
                         "    0.87")
        self.assertEqual(mr._sprintf("%.f", [3.14159]), "3")

    def test_invalid_asterisk_uses_still_error(self):
        with self.assertRaises(Exception):
            raw("y=sprintf('%*d',Inf,42);")
        with self.assertRaises(Exception):
            raw("y=sprintf('%2$*d',5,42);")


if __name__ == "__main__":
    unittest.main()
