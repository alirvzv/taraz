#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 265 guard (Lane 1): arguments-block acceptance of the
step-257 validators + dense complex find.

Witnesses: MathWorks documented contracts -- validation functions
in arguments blocks ({mustBeFile}, {mustBeFolder},
{mustBeNonzeroLengthText}, {mustBeUnderlyingType(x, typenames)})
and find (nonzero = either part nonzero for complex X;
[r,c,v]=find returns the complex values).  Before this step every
validator case below raised "اعتبارسنج ... شناخته نیست" (7/7
probed live) and find([0+1i 2]) returned [2] with v=[2+0i],
discarding the imaginary part (ComplexWarning from mr.py).
"""
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def fn(validator, call):
    return run(
        "function y=f(p)\narguments\n p {%s}\nend\ny=1;\nend\n"
        "x=f(%s);" % (validator, call))


class TestArgumentsValidators265(unittest.TestCase):
    def test_must_be_file_accept(self):
        self.assertEqual(float(fn("mustBeFile", "'mr.py'")["x"]), 1.0)

    def test_must_be_file_reject(self):
        with self.assertRaises(Exception):
            fn("mustBeFile", "'no_such_file_xyz_265.txt'")

    def test_must_be_folder_accept(self):
        self.assertEqual(
            float(fn("mustBeFolder", "'samples'")["x"]), 1.0)

    def test_must_be_folder_reject(self):
        with self.assertRaises(Exception):
            fn("mustBeFolder", "'no_such_folder_xyz_265'")

    def test_must_be_folder_rejects_file(self):
        with self.assertRaises(Exception):
            fn("mustBeFolder", "'mr.py'")

    def test_nonzero_length_text_accept(self):
        self.assertEqual(
            float(fn("mustBeNonzeroLengthText", "'abc'")["x"]), 1.0)

    def test_nonzero_length_text_reject_empty(self):
        with self.assertRaises(Exception):
            fn("mustBeNonzeroLengthText", "''")

    def test_nonzero_length_text_reject_numeric(self):
        with self.assertRaises(Exception):
            fn("mustBeNonzeroLengthText", "3")

    def test_underlying_type_accept(self):
        self.assertEqual(float(fn(
            "mustBeUnderlyingType(p,'double')", "3")["x"]), 1.0)

    def test_underlying_type_reject(self):
        with self.assertRaises(Exception):
            fn("mustBeUnderlyingType(p,'double')", "'abc'")

    def test_underlying_type_cell_of_names(self):
        self.assertEqual(float(fn(
            "mustBeUnderlyingType(p,{'double','single'})",
            "3")["x"]), 1.0)

    def test_unknown_validator_still_named_error(self):
        with self.assertRaises(Exception) as cm:
            fn("mustBeNoSuchThing265", "3")
        self.assertIn("mustBeNoSuchThing265", str(cm.exception))

    def test_standalone_still_works(self):
        env = run("mustBeFile('mr.py'); x=1;")
        self.assertEqual(float(env["x"]), 1.0)


class TestComplexFind265(unittest.TestCase):
    def test_imaginary_only_is_nonzero(self):
        env = run("a=[0+1i 2]; i=find(a);")
        np.testing.assert_array_equal(
            np.asarray(env["i"], dtype=float), [[1.0, 2.0]])

    def test_values_keep_imaginary_part(self):
        env = run("a=[0+1i 2]; [r,c,v]=find(a);")
        # Gholam: جهت خروجی find از جهت ورودی می‌آید (گام ۱۰۳۵، اوراکل
        # Octave)؛ این تست قدیمی ستونی پین کرده بود و کهنه بود.
        np.testing.assert_array_equal(
            np.asarray(env["r"], dtype=float), [[1.0, 1.0]])
        np.testing.assert_array_equal(
            np.asarray(env["c"], dtype=float), [[1.0, 2.0]])
        np.testing.assert_array_equal(
            np.asarray(env["v"], dtype=complex),
            [[1j, 2 + 0j]])

    def test_complex_zero_excluded(self):
        env = run("a=[0+0i 0 3-4i]; i=find(a);")
        np.testing.assert_array_equal(
            np.asarray(env["i"], dtype=float), [[3.0]])

    def test_complex_matrix_column_major(self):
        env = run("a=[0 1i;2 0]; i=find(a); [r,c,v]=find(a);")
        np.testing.assert_array_equal(
            np.asarray(env["i"], dtype=float), [[2.0], [3.0]])
        np.testing.assert_array_equal(
            np.asarray(env["v"], dtype=complex), [[2 + 0j], [1j]])

    def test_real_find_unchanged(self):
        env = run("[r,c,v]=find([0 5;6 0]); i=find([0 5;6 0],1,'last');")
        np.testing.assert_array_equal(
            np.asarray(env["v"], dtype=float), [[6.0], [5.0]])
        np.testing.assert_array_equal(
            np.asarray(env["i"], dtype=float), [[3.0]])

    def test_nan_find_unchanged(self):
        env = run("i=find([NaN 0]);")
        np.testing.assert_array_equal(
            np.asarray(env["i"], dtype=float), [[1.0]])


if __name__ == "__main__":
    unittest.main()
