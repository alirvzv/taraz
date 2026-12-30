#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 261 guard (Lane 1): image defect classes D2-D15.

Witnesses: the step-258 catalogue (ext_fuzz258.py, seeded
differential fuzz vs scipy.ndimage and closed-form MathWorks
contracts), the MathWorks reference contracts for imhist
(bin locations are a function of the image class, centres
linspace over the class range, bins of width A/(n-1)),
histeq (64 bins, double output in [0,1], transformation
vector), fspecial (disk weights proportional to covered
pixel area; motion nearest-distance kernel, with the
documented fspecial('motion',3,45) values), imresize
(ceil(scale*size), bicubic default method form, Antialiasing
name-value), imgradient/imgradientxy method table,
imbinarize 'adaptive' (adaptthresh, Sensitivity 0.5,
ForegroundPolarity), regionprops (Perimeter is the distance
between adjoining boundary-pixel centres, Major/Minor axis
from normalised second central moments, PixelIdxList linear
indices), and scipy.ndimage correlate with mode='mirror'
for imfilter 'symmetric' (mirror without repeating the edge
pixel).  Before ext_compat261 every test here failed except
the pins of already-exact behaviour.
"""
import math
import unittest

import numpy as np
from scipy import ndimage as ndi

import mr


def val(src, var="x"):
    return np.asarray(mr.run_source(src).env[var], dtype=float)


class TestD2D3Labels(unittest.TestCase):
    def test_d2_bwboundaries_no_loop(self):
        np.testing.assert_allclose(
            val("[B,L,N,A]=bwboundaries([1 1 0 1;1 0 0 0;"
                "0 0 1 1]>0);x=B{2};"), [[3, 3], [3, 4]])
        # rectangle pin: 8 boundary pixels, first at (2,2)
        np.testing.assert_allclose(
            val("BW=zeros(5);BW(2:4,2:4)=1;"
                "[B,L,N,A]=bwboundaries(BW);"
                "x=[N size(B{1},1) B{1}(1,:)];"),
            [[1, 8, 2, 2]])

    def test_d3_bwlabel_column_major(self):
        np.testing.assert_allclose(
            val("x=bwlabel([0 0 1;1 0 0]);"), [[0, 0, 2], [1, 0, 0]])
        # checkerboard 4-conn: column scan order 1,2,3,4,5
        np.testing.assert_allclose(
            val("x=bwlabel([1 0 1;0 1 0;1 0 1],4);"),
            [[1, 0, 4], [0, 3, 0], [2, 0, 5]])
        np.testing.assert_allclose(
            val("x=bwlabeln([0 0 1;1 0 0]);"), [[0, 0, 2], [1, 0, 0]])

    def test_d3_bwconncomp_order(self):
        # first object in column-major scan is pixel (2,1) = idx 2
        np.testing.assert_allclose(
            val("CC=bwconncomp([0 0 1;1 0 0]);x=CC.PixelIdxList{1};"),
            [[2]])
        np.testing.assert_allclose(
            val("CC=bwconncomp([0 0 1;1 0 0]);x=CC.PixelIdxList{2};"),
            [[5]])


class TestD4D6D7Histogram(unittest.TestCase):
    def test_d4_imhist_class_bins(self):
        c, loc = val("[c,loc]=imhist([0 0 1 1],2);x=[c';loc'];")
        np.testing.assert_allclose(c, [2, 2])
        np.testing.assert_allclose(loc, [0, 1])
        x = val("[c,loc]=imhist(reshape(0.1:0.1:0.9,3,3));"
                "x=[loc(1) loc(end) sum(c)];")
        np.testing.assert_allclose(x, [[0, 1, 9]])
        # bin centres are linspace(0,1,n); 0.5 rounds to bin 3 of 4
        x = val("[c,loc]=imhist([0 0.5 1],4);x=[c';loc'];")
        np.testing.assert_allclose(x[0], [1, 0, 1, 1])
        np.testing.assert_allclose(x[1], [0, 1 / 3, 2 / 3, 1])
        # uint8: 256 bins centred on 0..255
        x = val("[c,loc]=imhist(uint8([0 128 255]));"
                "x=[loc(1) loc(end) c(1) c(129) c(256)];")
        np.testing.assert_allclose(x, [[0, 255, 1, 1, 1]])

    def test_d4_entropy_matches_entropyfilt(self):
        A = ("[0.041 0.0165 0.8133;0.5436 0.935 0.8158;"
             "0.5436 0.935 0.8158]")
        e = val(f"x=entropy({A});")[0, 0]
        f = val(f"J=entropyfilt({A},ones(3));x=J(2,2);")[0, 0]
        self.assertAlmostEqual(e, f, places=12)

    def test_d6_histeq_range(self):
        J = val("x=histeq(reshape(0.1:0.1:0.9,3,3));")
        self.assertGreater(J.max(), 0.95)
        self.assertLess(J.min(), 0.15)
        # transformation vector: 1x256, in [0,1], nondecreasing
        T = val("[J,T]=histeq(reshape(0.1:0.1:0.9,3,3));x=T;")
        self.assertEqual(T.shape, (1, 256))
        self.assertTrue(np.all(np.diff(T[0]) >= 0))
        self.assertGreaterEqual(T.min(), 0)
        self.assertLessEqual(T.max(), 1)

    def test_d7_imadjust_default(self):
        # reshape is column-major: endpoints map to 0 and 1
        np.testing.assert_allclose(
            val("x=imadjust(reshape(0.1:0.1:0.9,3,3));"),
            [[0, 0.375, 0.75], [0.125, 0.5, 0.875],
             [0.25, 0.625, 1]], atol=1e-12)
        # empty ranges take the documented defaults
        np.testing.assert_allclose(
            val("x=imadjust([0.1 0.5 0.9],[],[0 1]);"), [[0, 0.5, 1]],
            atol=1e-12)
        np.testing.assert_allclose(
            val("x=imadjust([0.1 0.5 0.9],[0.1 0.9],[]);"),
            [[0, 0.5, 1]], atol=1e-12)


class TestD5Fspeical(unittest.TestCase):
    def test_d5_disk_area_weights(self):
        h = val("x=fspecial('disk',2);")
        self.assertAlmostEqual(h.sum(), 1.0, places=12)
        # interior pixels fully covered: weight 1/(pi r^2)
        self.assertAlmostEqual(h[2, 2], 1 / (math.pi * 4), places=6)
        # boundary weights strictly fractional
        self.assertTrue(np.any((h > 0) & (h < h.max() * 0.999)))
        np.testing.assert_allclose(h, h.T, atol=1e-12)
        np.testing.assert_allclose(h, np.flipud(h), atol=1e-12)
        self.assertAlmostEqual(h[0, 2], 0.038115, places=5)

    def test_d5_motion(self):
        np.testing.assert_allclose(
            val("x=fspecial('motion',9,0);"), np.ones((1, 9)) / 9)
        np.testing.assert_allclose(
            val("x=fspecial('motion',9,90);"), np.ones((9, 1)) / 9)
        # documented MATLAB values for (3,45)
        np.testing.assert_allclose(
            val("x=fspecial('motion',3,45);"),
            [[0, 0.0754, 0.1883], [0.0754, 0.3215, 0.0754],
             [0.1883, 0.0754, 0]], atol=5e-5)
        h = val("x=fspecial('motion');")
        self.assertEqual(h.shape, (1, 9))


class TestD8Forms(unittest.TestCase):
    def test_d8_imbinarize_adaptive(self):
        bw = val("I=zeros(16);I(8,8)=0.9;"
                 "x=imbinarize(I,'adaptive');")
        self.assertEqual(bw[7, 7], 1)
        self.assertEqual(bw[1, 1], 0)
        # threshold matrix form
        np.testing.assert_allclose(
            val("x=imbinarize([0 0.2;0.8 1],[0.1 0.1;0.9 0.9]);"),
            [[0, 1], [0, 1]])

    def test_d8_gradient_methods(self):
        # intermediate: dI/dx = I(x+1)-I(x)
        x = val("[G,D]=imgradient([0 1 2;0 1 2;0 1 2],"
                "'intermediate');x=[G(2,2) D(2,2)];")
        np.testing.assert_allclose(x, [[1, 0]])
        x = val("[gx,gy]=imgradientxy([0 1 2;0 1 2;0 1 2],"
                "'centraldiff');x=[gx(2,2) gy(2,2)];")
        np.testing.assert_allclose(x, [[1, 0]])
        # roberts kernels [1 0;0 -1] and [0 1;-1 0]
        x = val("[gx,gy]=imgradientxy([0 1;2 3],'roberts');"
                "x=[gx(1,1) gy(1,1)];")
        np.testing.assert_allclose(x, [[-3, -1]])

    def test_d8_imgaussfilt_default_sigma(self):
        np.testing.assert_allclose(
            val("x=imgaussfilt([0 0 0;0 1 0;0 0 0]);"),
            val("x=imgaussfilt([0 0 0;0 1 0;0 0 0],0.5);"))

    def test_d8_imnoise_localvar(self):
        J = val("rng(7);x=imnoise(0.5*ones(20),"
                "'localvar',0.01*ones(20));")
        self.assertTrue(np.all((J >= 0) & (J <= 1)))
        self.assertAlmostEqual(J.std(), 0.1, delta=0.03)
        # zero variance leaves the image unchanged
        np.testing.assert_allclose(
            val("rng(7);x=imnoise(0.5*ones(3),'localvar',zeros(3));"),
            0.5)

    def test_d8_imresize_bicubic_antialiasing(self):
        np.testing.assert_allclose(
            val("x=imresize(ones(4),2,'bicubic');"), np.ones((8, 8)))
        # bicubic reproduces a linear ramp in the interior
        J = val("x=imresize([0 10 20 30],[1 8],'bicubic');")
        np.testing.assert_allclose(
            J[0, 3:5], [12.5, 17.5], atol=1e-9)
        x = val("x=size(imresize(ones(8),0.5,'Antialiasing',false));")
        np.testing.assert_allclose(x, [[4, 4]])


class TestD9D10D11D12(unittest.TestCase):
    def test_d9_imdivide_zero(self):
        x = val("x=imdivide([1 -1 0],[0 0 0]);")
        self.assertTrue(np.isinf(x[0, 0]) and x[0, 0] > 0)
        self.assertTrue(np.isinf(x[0, 1]) and x[0, 1] < 0)
        self.assertTrue(np.isnan(x[0, 2]))

    def test_d10_imfilter_symmetric_mirror(self):
        A = np.arange(25.).reshape(5, 5)
        np.testing.assert_allclose(
            val("x=imfilter(reshape(0:24,5,5)',ones(3)/9,"
                "'symmetric');"),
            ndi.correlate(A, np.ones((3, 3)) / 9, mode="reflect"),  # MATLAB symmetric repeats border (step1146)
            atol=1e-12)
        # conv form mirrors too
        h = np.array([[1., 2], [3, 4]])
        np.testing.assert_allclose(
            val("x=imfilter(reshape(0:24,5,5)',[1 2;3 4],"
                "'symmetric','conv');"),
            ndi.convolve(A, h, mode="reflect"), atol=1e-12)

    def test_d10_imfilter_nan_propagates(self):
        J = val("x=imfilter([1 nan;3 4],ones(3)/9);")
        self.assertTrue(np.all(np.isnan(J)))

    def test_d11_imresize_ceil_size(self):
        np.testing.assert_allclose(
            val("x=size(imresize(ones(1,5),0.5,'nearest'));"), [[1, 3]])
        np.testing.assert_allclose(
            val("x=size(imresize(ones(3),1.5,'nearest'));"), [[5, 5]])

    def test_d12_imrotate_crop(self):
        J = val("x=imrotate([0 1 2;3 4 5],90,'nearest','crop');")
        np.testing.assert_allclose(J, [[0, 2, 5], [0, 1, 4]])


class TestD13Thresholds(unittest.TestCase):
    def test_d13_otsuthresh_plateau(self):
        # plateau of maximisers t=0,1,2 averages to t=1 -> 1/3
        np.testing.assert_allclose(
            val("x=otsuthresh([10;0;0;10]);"), [[1 / 3]], atol=1e-12)
        # graythresh is otsuthresh(imhist(I)): they must agree
        x = val("a=graythresh([0 0 1 1]);"
                "b=otsuthresh(imhist([0 0 1 1]));x=[a b];")
        np.testing.assert_allclose(x, [[127 / 255, 127 / 255]],
                                   atol=1e-12)

    def test_d13_multithresh_on_unit_histogram(self):
        rng = np.random.default_rng(3)
        A = rng.random((6, 6))
        counts = np.bincount(
            np.clip(np.round(A * 255), 0, 255).astype(int).ravel(),
            minlength=256).astype(float)
        p = counts / counts.sum()
        omega, mu = np.cumsum(p), np.cumsum(p * np.arange(256))
        best, opts = -1, []
        for t1 in range(254):
            for t2 in range(t1 + 1, 255):
                w = [omega[t1], omega[t2] - omega[t1], 1 - omega[t2]]
                if min(w) <= 0:
                    continue
                m = [mu[t1], mu[t2] - mu[t1], mu[-1] - mu[t2]]
                v = sum(mm * mm / ww for mm, ww in zip(m, w))
                if v > best + 1e-12:
                    best, opts = v, [(t1, t2)]
                elif v >= best - 1e-12:
                    opts.append((t1, t2))
        arg = np.mean(opts, axis=0)
        src = "A=[" + ";".join(
            " ".join(repr(v) for v in row) for row in A) + "];"
        th = val(src + "x=multithresh(A,2);").ravel()
        np.testing.assert_allclose(th, np.array(arg) / 255,
                                   atol=1.5 / 255)


    def test_d13_multithresh_three_levels(self):
        th = val("x=multithresh([zeros(4) 0.5*ones(4) "
                 "ones(4)],3);").ravel()
        self.assertEqual(th.size, 3)
        self.assertTrue(np.all(np.diff(th) >= 0))
        self.assertTrue(np.all((th >= 0) & (th <= 1)))


class TestD14Regionprops(unittest.TestCase):
    def test_d14_perimeter_and_axes(self):
        np.testing.assert_allclose(
            val("s=regionprops([1 1 0;1 1 0;0 0 2]);"
                "x=[s(1).Perimeter s(2).Perimeter];"), [[4, 0]])
        np.testing.assert_allclose(
            val("s=regionprops([1]);x=s(1).MajorAxisLength;"), [[0]])
        # 2x6 rectangle: var(x)=35/12, var(y)=1/4, point moments
        np.testing.assert_allclose(
            val("s=regionprops(ones(2,6));"
                "x=[s(1).MajorAxisLength s(1).MinorAxisLength];"),
            [[4 * math.sqrt(35 / 12), 2.0]], atol=1e-12)

    def test_d14_pixel_lists_sorted(self):
        np.testing.assert_allclose(
            val("s=regionprops([1 1 0;1 1 0;0 0 2]);"
                "x=s(1).PixelIdxList;"), [[1], [2], [4], [5]])
        np.testing.assert_allclose(
            val("s=regionprops([1 1;0 1],'PixelList');"
                "x=s(1).PixelList;"),
            [[1, 1], [2, 1], [2, 2]])

    def test_d14_intensity_and_filled(self):
        np.testing.assert_allclose(
            val("s=regionprops([1 1;0 1],[10 20;30 40],"
                "'MeanIntensity','MaxIntensity','MinIntensity');"
                "x=[s(1).MeanIntensity s(1).MaxIntensity "
                "s(1).MinIntensity];"), [[70 / 3, 40, 10]])
        np.testing.assert_allclose(
            val("s=regionprops([1 1 1;1 0 1;1 1 1],"
                "'EulerNumber','FilledArea');"
                "x=[s(1).EulerNumber s(1).FilledArea];"), [[0, 9]])


class TestD15Wiener(unittest.TestCase):
    def test_d15_explicit_size_matches_default(self):
        np.testing.assert_allclose(
            val("[J,n]=wiener2(reshape(0:24,5,5)',[3 3]);x=n;"),
            [[12.71111111111111]], atol=1e-9)
        np.testing.assert_allclose(
            val("x=wiener2(reshape(0:24,5,5)',[3 3]);"),
            val("x=wiener2(reshape(0:24,5,5)');"), atol=1e-12)

    def test_d15_explicit_size_and_noise(self):
        # 5x5 neighbourhood of the ramp: centre mu=12, var=52
        x = val("[J,n]=wiener2(reshape(0:24,5,5)',[5 5],13);"
                "x=[n J(3,3)];")
        np.testing.assert_allclose(x, [[13, 12]], atol=1e-12)
        J = val("x=wiener2(reshape(0:24,5,5)',[5 5]);")
        self.assertFalse(np.allclose(
            J, val("x=wiener2(reshape(0:24,5,5)',[3 3]);")))


if __name__ == "__main__":
    unittest.main()
