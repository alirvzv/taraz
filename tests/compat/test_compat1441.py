#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Gap-fill batch guard (issues #8, #9, #16, #24, #48 subset):
imfinfo/vecnorm/sylvester/onenormest/findchangepts (ext_compat1441),
bundled demo data + fisheriris, and real MATLAB .mat loading."""
import os
import tempfile
import unittest

import numpy as np
from scipy.io import savemat

import mr


def val(src, name="x"):
    return mr.run_source(src).env[name]


class TestInTempDir(unittest.TestCase):
    def setUp(self):
        self._cwd = os.getcwd()
        self._tmp = tempfile.mkdtemp(prefix="taraz-compat1441-")
        os.chdir(self._tmp)

    def tearDown(self):
        os.chdir(self._cwd)


class TestDemoData1441(TestInTempDir):
    def test_bundled_shapes_from_empty_dir(self):
        for fname, shape in (("cameraman.tif", (256, 256)),
                             ("coins.png", (246, 300)),
                             ("pout.tif", (291, 240)),
                             ("rice.png", (256, 256))):
            img = val(f"x = imread('{fname}');")
            self.assertEqual(np.asarray(img).shape, shape, fname)

    def test_coins_segments_into_ten(self):
        n = val("I = imread('coins.png'); T = graythresh(I);"
                " BW = I > T * 255; L = bwlabel(BW);"
                " x = max(L(:));")
        self.assertEqual(n.ravel()[0], 10)

    def test_user_file_wins_over_substitute(self):
        mr.run_source("imwrite(ones(3, 4) * 7, 'coins.png');")
        img = val("x = imread('coins.png');")
        self.assertEqual(np.asarray(img).shape, (3, 4))

    def test_path_qualified_missing_still_errors(self):
        with self.assertRaises(mr.EvalError):
            mr.run_source("x = imread('data/coins.png');")

    def test_fisheriris(self):
        it = mr.run_source("load fisheriris;")
        meas, species = it.env["meas"], it.env["species"]
        self.assertEqual(np.asarray(meas).shape, (150, 4))
        self.assertTrue(np.allclose(np.asarray(meas)[0],
                                    [5.1, 3.5, 1.4, 0.2]))
        self.assertEqual(species.shape, (150, 1))
        self.assertEqual(species.data[0][0], "setosa")
        self.assertEqual(species.data[149][0], "virginica")


class TestRealMat(TestInTempDir):
    def test_scipy_written_mat_loads(self):
        savemat("real.mat", {
            "A": [[1, 2], [3, 4]], "v": [5, 6, 7], "s": "hello",
            "c": np.array([[1, 2], [3, 4]], dtype=object),
            "st": {"name": "x", "val": 42}})
        it = mr.run_source("load('real.mat');")
        self.assertTrue(np.allclose(it.env["A"], [[1, 2], [3, 4]]))
        self.assertTrue(np.allclose(it.env["v"], [[5, 6, 7]]))
        self.assertEqual(it.env["s"], "hello")
        self.assertEqual(type(it.env["c"]).__name__, "CellArray")
        self.assertEqual(it.env["c"].data[0][1].ravel()[0], 2)
        st = it.env["st"]
        self.assertEqual(st.data[0][0]["name"], "x")
        self.assertEqual(st.data[0][0]["val"].ravel()[0], 42)
        got = val("S = load('real.mat'); x = S.A(2, 2);")
        self.assertEqual(got.ravel()[0], 4)

    def test_hdf5_mat_is_named_unsupported(self):
        with open("v73.mat", "wb") as fh:
            fh.write(b"\x89HDF\r\n\x1a\n" + b"\x00" * 64)
        with self.assertRaises(mr.EvalError):
            mr.run_source("load('v73.mat');")


class TestImfinfo1441(TestInTempDir):
    def test_png_dimensions(self):
        mr.run_source("imwrite(ones(4, 5), 't.png');")
        info = val("x = imfinfo('t.png');").data[0][0]
        self.assertEqual(info["Format"], "png")
        self.assertEqual(info["Width"].ravel()[0], 5)
        self.assertEqual(info["Height"].ravel()[0], 4)

    def test_bare_demo_name_resolves(self):
        info = val("x = imfinfo('coins.png');").data[0][0]
        self.assertEqual(info["Width"].ravel()[0], 300)
        self.assertEqual(info["Height"].ravel()[0], 246)

    def test_tiff_info(self):
        info = val("x = imfinfo('cameraman.tif');").data[0][0]
        self.assertEqual(info["Format"], "tiff")
        self.assertEqual(info["Width"].ravel()[0], 256)

    def test_missing_file_errors(self):
        with self.assertRaises(mr.EvalError):
            mr.run_source("x = imfinfo('nope.png');")


class TestNorms1441(unittest.TestCase):
    def test_vecnorm(self):
        self.assertEqual(val("x = vecnorm([3 4]);").ravel()[0], 5)
        self.assertTrue(np.allclose(
            val("x = vecnorm([3 4; 0 0], 2, 1);"), [[3, 4]]))
        self.assertEqual(val("x = vecnorm([-2 5], Inf);").ravel()[0], 5)
        self.assertAlmostEqual(
            val("x = vecnorm([3 4; 0 0], 'frobenius');").ravel()[0], 5)

    def test_sylvester_residual(self):
        x = val("x = sylvester([1 0; 0 2], [1 0; 0 1], [1 2; 3 4]);")
        self.assertTrue(np.allclose(
            np.diag([1.0, 2.0]) @ x + x @ np.eye(2), [[1, 2], [3, 4]]))

    def test_onenormest(self):
        self.assertEqual(
            val("x = onenormest([1 -2; 3 4]);").ravel()[0], 6)


class TestFindchangepts1441(unittest.TestCase):
    def test_mean_clean(self):
        self.assertEqual(
            val("x = findchangepts([1 1 1 1 10 10 10 10]);").tolist(),
            [[4.0]])
        self.assertEqual(
            val("x = findchangepts([0 0 0 5 5 5 9 9 9]);").tolist(),
            [[3.0, 6.0]])
        self.assertEqual(
            val("x = findchangepts([2 2 2 2]);").size, 0)

    def test_threshold_method(self):
        self.assertEqual(
            val("x = findchangepts([1 1 9 9], 'Method', 'threshold',"
                " 'MinThreshold', 5);").tolist(), [[2.0]])

    def test_noisy_mean_step(self):
        rng = np.random.default_rng(1)
        noisy = np.concatenate([rng.standard_normal(40),
                                rng.standard_normal(40) + 5])
        src = ("v = [" + ";".join(f"{v:.6f}" for v in noisy)
               + "]; x = findchangepts(v);")
        pts = val(src)
        self.assertEqual(pts.size, 1)
        self.assertLessEqual(abs(pts.ravel()[0] - 40), 2)


if __name__ == "__main__":
    unittest.main()
