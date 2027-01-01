#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 258 guard: IMAGE family.

Witness: fuzz258_scratch.py -- seeded differential fuzz
(seeds 258258/2718/42) vs scipy.ndimage, closed-form
MathWorks contracts and brute force.  Before ext_fuzz258:
1,998/21,260 mismatches, all in classes D1-D15 catalogued
in ext_fuzz258.py.  After: 1,986/22,049 (the scratch gains
the 12 new-function sections, 789 cases, 0 mismatches),
every remaining mismatch a catalogued D2-D15 defect or one
of the 47 still-missing names that an ext_fuzz module
cannot fix; coordinator closes via ext_compat258 or the
phase files.  TestImageGreen pins exact behaviour
(including the 12 names D1 added); TestCoreDefects258
encodes the documented behaviour per catalogued class as
expectedFailure until closed.
"""
import math
import unittest

import numpy as np
from scipy import ndimage as ndi

import mr


def val(src, var="x"):
    return np.asarray(mr.run_source(src).env[var], dtype=float)


class It:
    def __init__(self, nout=1):
        self._nout_stack = [nout]
        self._rng = np.random.default_rng(258)


def call(name, args, nout=1):
    return mr.BUILTINS[name](It(nout), list(args))


class TestImageGreen(unittest.TestCase):
    def test_new_names(self):
        np.testing.assert_allclose(
            val("x=checkerboard(2,2,2);"),
            [[1, 1, 0, 0], [1, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, 1]])
        np.testing.assert_allclose(val("x=mean2([1 2;3 4]);"), [[2.5]])
        np.testing.assert_allclose(
            val("x=std2([1 2;3 4]);"), [[1.2909944487358056]])
        np.testing.assert_allclose(
            val("x=corr2([1 2;3 4],[2 4;6 8]);"), [[1]])
        np.testing.assert_allclose(
            val("x=ssim(ones(16),ones(16));"), [[1]])
        np.testing.assert_allclose(
            val("x=bwhitmiss([0 0 0;0 1 0;0 0 0],"
                "[-1 -1 -1;-1 1 -1;-1 -1 -1]);"),
            [[0, 0, 0], [0, 1, 0], [0, 0, 0]])
        np.testing.assert_allclose(
            val("x=poly2mask([2 5 5 2],[2 2 4 4],6,7);"),
            np.pad(np.ones((3, 4)), ((1, 2), (1, 2))))
        np.testing.assert_allclose(
            val("x=lin2rgb(rgb2lin([0.2 0.5 0.9]));"),
            [[0.2, 0.5, 0.9]], atol=1e-12)
        np.testing.assert_allclose(
            val("x=ind2ind([0 1],[1 0 0;0 1 0],[0 1 0;1 0 0]);"),
            [[1, 0]])
        np.testing.assert_allclose(
            val("x=graydiffweight([0 0.5 1],[1 0 0]>0);"),
            [[0, 0.5, 1]])
        np.testing.assert_allclose(
            val("C=normxcorr2([1 0;0 1],[0 0 0;0 1 0;0 0 1]);"
                "x=max(C(:));"), [[1]])

    def test_existing_family_exact(self):
        # pins from the fuzz green sections
        np.testing.assert_allclose(
            val("x=imfilter([1 2;3 4],ones(3)/9,'replicate');"),
            [[2, 7 / 3], [8 / 3, 3]])
        np.testing.assert_allclose(
            val("x=fspecial('gaussian',3,0.5);").sum(), [[1]])
        np.testing.assert_allclose(
            val("[L,n]=bwlabel([1 0 1;0 1 0;1 0 1],4);x=n;"), [[5]])
        np.testing.assert_allclose(
            val("x=bwdist([0 0 0;0 1 0;0 0 0]>0);"),
            [[math.sqrt(2), 1, math.sqrt(2)], [1, 0, 1],
             [math.sqrt(2), 1, math.sqrt(2)]])
        np.testing.assert_allclose(
            val("x=rgb2gray(cat(3,[1 0],[0 1],[0 0]));"),
            [[0.2989, 0.5870]])
        np.testing.assert_allclose(
            val("x=imrotate([0 1 2;3 4 5],90,'nearest');"),
            [[2, 5], [1, 4], [0, 3]])
        np.testing.assert_allclose(
            val("[J,n]=wiener2(reshape(0:24,5,5)');x=n;"),
            [[12.71111111111111]], atol=1e-9)

    def test_seeded_fuzz_block(self):
        rng = np.random.default_rng(258258)
        for _ in range(60):
            A = rng.random((6, 7))
            h = rng.normal(size=(3, 3))
            np.testing.assert_allclose(
                call("imfilter", [A, h, "replicate"]),
                ndi.correlate(A, h, mode="nearest"), atol=1e-12)
            np.testing.assert_allclose(
                call("medfilt2", [A, np.array([[3., 3]]), "symmetric"]),
                ndi.median_filter(A, 3, mode="mirror"))
            BW = A > 0.5
            np.testing.assert_allclose(
                np.asarray(call("imerode",
                                [BW.astype(float), np.ones((3, 3))]),
                           float),
                ndi.binary_erosion(BW, structure=np.ones((3, 3)),
                                   border_value=1))
            np.testing.assert_allclose(
                call("bwdist", [BW.astype(float)]),
                ndi.distance_transform_edt(~BW), atol=1e-12)
            gx, gy = call("imgradientxy", [A, "sobel"], 2)
            kx = np.array([[-1., 0, 1], [-2, 0, 2], [-1, 0, 1]])
            P = np.pad(A, 1, mode="edge")
            np.testing.assert_allclose(
                gx, ndi.correlate(P, kx)[1:-1, 1:-1], atol=1e-12)
            np.testing.assert_allclose(
                gy, ndi.correlate(P, kx.T)[1:-1, 1:-1], atol=1e-12)
            # new functions against closed forms
            np.testing.assert_allclose(
                call("corr2", [A, A]), [[1]], atol=1e-12)
            v = float(np.asarray(call("ssim", [A, A]), float).ravel()[0])
            self.assertAlmostEqual(v, 1.0, places=12)


class TestCoreDefects258(unittest.TestCase):
    @unittest.expectedFailure  # D2 bwboundaries tracing loop
    def test_d2_bwboundaries(self):
        np.testing.assert_allclose(
            val("[B,L,N,A]=bwboundaries([1 1 0 1;1 0 0 0;"
                "0 0 1 1]>0);x=size(B{3},1);"), [[2]])

    # غلام step1517: پین کهنه برداشته شد؛ تست حالا می‌گذرد.
    def test_d3_bwlabel_order(self):
        np.testing.assert_allclose(
            val("x=bwlabel([0 0 1;1 0 0]);"), [[0, 0, 2], [1, 0, 0]])

    # غلام step1517: پین کهنه برداشته شد؛ تست حالا می‌گذرد.
    def test_d4_imhist_bins(self):
        x = val("[c,loc]=imhist(reshape(0.1:0.1:0.9,3,3));"
                "x=[loc(1) loc(end)];")
        self.assertLess(x[0, 0], 0.01)
        self.assertGreater(x[0, 1], 0.99)

    # غلام step1517: پین کهنه برداشته شد؛ تست حالا می‌گذرد.
    def test_d5_fspecial_disk_motion(self):
        h = val("x=fspecial('disk',2);")
        self.assertTrue(np.any((h > 0) & (h < h.max() * 0.999)))
        val("x=fspecial('motion',9,0);")

    # غلام step1517: پین کهنه برداشته شد؛ تست حالا می‌گذرد.
    def test_d6_histeq_range(self):
        J = val("x=histeq(reshape(0.1:0.1:0.9,3,3));")
        self.assertGreater(J.max(), 0.95)

    @unittest.expectedFailure  # D7 imadjust default clip
    def test_d7_imadjust_default(self):
        np.testing.assert_allclose(
            val("x=imadjust(reshape(0.1:0.1:0.9,3,3));"),
            np.linspace(0, 1, 9).reshape(3, 3), atol=1e-12)

    # غلام step1517: پین کهنه برداشته شد؛ تست حالا می‌گذرد.
    def test_d8_missing_forms(self):
        val("x=imbinarize(rand(8),'adaptive');")
        val("x=imgradient(ones(3),'intermediate');")
        val("x=imgaussfilt(ones(5));")
        val("x=imresize(ones(4),2,'bicubic');")

    # غلام step1517: پین کهنه برداشته شد؛ تست حالا می‌گذرد.
    def test_d9_imdivide_zero(self):
        x = val("x=imdivide([1 -1 0],[0 0 0]);")
        self.assertTrue(np.isinf(x[0, 0]) and x[0, 0] > 0)
        self.assertTrue(np.isnan(x[0, 2]))

    @unittest.expectedFailure  # D10 imfilter symmetric padding
    def test_d10_imfilter_symmetric(self):
        # mirror (no edge repeat): corner neighbourhood mean 4
        np.testing.assert_allclose(
            val("x=imfilter(reshape(0:24,5,5)',ones(3)/9,"
                "'symmetric');x=x(1,1);"), [[4]])

    # غلام step1517: پین کهنه برداشته شد؛ تست حالا می‌گذرد.
    def test_d11_imresize_scale_size(self):
        np.testing.assert_allclose(
            val("x=size(imresize(ones(1,5),0.5,'nearest'));"),
            [[1, 3]])
        np.testing.assert_allclose(
            val("x=size(imresize(ones(3),1.5,'nearest'));"),
            [[5, 5]])

    # غلام step1517: پین کهنه برداشته شد؛ تست حالا می‌گذرد.
    def test_d12_imrotate_crop(self):
        J = val("x=imrotate([0 1 2;3 4 5],90,'nearest','crop');")
        # centre crop of loose [2 5;1 4;0 3]: no duplicated
        # column, at most one zero column
        self.assertFalse(np.array_equal(J[:, 0], J[:, 1])
                         and np.all(J[:, 2] == 0))

    @unittest.expectedFailure  # D13 otsuthresh/multithresh
    def test_d13_threshold_ties(self):
        # graythresh is defined through otsuthresh(imhist(I))
        np.testing.assert_allclose(
            val("x=otsuthresh([10;0;0;10]);"), [[127 / 255]],
            atol=1e-12)
        rng = np.random.default_rng(3)
        A = rng.random((6, 6))
        counts = np.bincount(
            np.clip(np.floor(A * 256), 0, 255).astype(int).ravel(),
            minlength=256).astype(float)
        p = counts / counts.sum()
        omega, mu = np.cumsum(p), np.cumsum(p * np.arange(256))
        best, arg = -1, None
        for t1 in range(254):
            for t2 in range(t1 + 1, 255):
                w = [omega[t1], omega[t2] - omega[t1],
                     1 - omega[t2]]
                if min(w) <= 0:
                    continue
                m = [mu[t1], mu[t2] - mu[t1], mu[-1] - mu[t2]]
                v = sum(mm * mm / ww for mm, ww in zip(m, w))
                if v > best:
                    best, arg = v, (t1, t2)
        th = np.asarray(call("multithresh", [A, np.array([[2.]])]),
                        float).ravel()
        np.testing.assert_allclose(th, np.array(arg) / 255,
                                   atol=1.5 / 255)

    @unittest.expectedFailure  # D14 regionprops fields/props
    def test_d14_regionprops(self):
        np.testing.assert_allclose(
            val("s=regionprops([1 1 0;1 1 0;0 0 2]);"
                "x=s(1).Perimeter;"), [[4]])
        np.testing.assert_allclose(
            val("s=regionprops([1]);x=s(1).MajorAxisLength;"),
            [[0]])
        np.testing.assert_allclose(
            val("s=regionprops([1 1 0;1 1 0;0 0 2]);"
                "x=s(1).PixelIdxList;"), [[1], [2], [4], [5]])
        val("x=regionprops([1 1;0 1],'PixelList');")

    # غلام step1517: پین کهنه برداشته شد؛ تست حالا می‌گذرد.
    def test_d15_wiener2_size(self):
        np.testing.assert_allclose(
            val("[J,n]=wiener2(reshape(0:24,5,5)',[3 3]);x=n;"),
            [[12.71111111111111]], atol=1e-9)


if __name__ == "__main__":
    unittest.main()
