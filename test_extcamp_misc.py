#!/usr/bin/env python3
"""Guard: partial output on error, regionprops varargs (wave 2).

fprintf output before a runtime error vanished from the CLI;
regionprops(L, 'Area', 'Centroid') was rejected although the
cellstr form worked.
"""
import unittest

import numpy as np

from mr import EvalError, run_source


class TestMisc(unittest.TestCase):
    def test_output_survives_error(self):
        with self.assertRaises(EvalError) as ctx:
            run_source("fprintf('before\\n');\n"
                       "x = undefinedfn(1);")
        self.assertTrue(
            any("before" in line
                for line in ctx.exception.output))

    def test_regionprops_varargs(self):
        e = run_source(
            "L = [1 1 0; 1 0 2; 0 2 2];"
            "s = regionprops(L, 'Area', 'Centroid');").env
        self.assertEqual(e["s"].fields, ["Area", "Centroid"])
        self.assertEqual(
            float(np.asarray(
                e["s"].data[0][0]["Area"]).ravel()[0]), 3.0)

    def test_regionprops_basic(self):
        e = run_source(
            "L = [1 0; 0 1]; s = regionprops(L, 'basic');").env
        self.assertEqual(
            e["s"].fields, ["Area", "Centroid", "BoundingBox"])


if __name__ == "__main__":
    unittest.main()
