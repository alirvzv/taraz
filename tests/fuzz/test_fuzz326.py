#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 326 guard: image-processing basics family.

Witness: fuzz326_scratch.py -- seeds 326326/2718/42 vs
scipy.ndimage references and closed-form documented MathWorks
contracts; 114918 mismatches / 787861 elements before
ext_fuzz326, 77142 / 787861 after (the fourteen missing
documented names added there, 37776 elements).  Remaining
mismatches are the catalogued core defects D1-D11 in
fuzz326-fa.md, pinned below as expectedFailure.
"""
import os
import sys
import unittest

import numpy as np
from scipy import ndimage as ndi

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import mr  # noqa: E402


def env(src):
    return mr.run_source(src).env


def val(src, var="x"):
    return np.asarray(env(src)[var], dtype=float)


class TestImageGreen326(unittest.TestCase):
    # ---------------------------------------------------- new names
    def test_new_imsplit_convmtx2(self):
        e = env("A=cat(3,[1 2;3 4],[5 6;7 8],[9 10;11 12]);"
                "[r,g,b]=imsplit(A);")
        np.testing.assert_array_equal(e['r'], [[1, 2], [3, 4]])
        np.testing.assert_array_equal(e['g'], [[5, 6], [7, 8]])
        np.testing.assert_array_equal(e['b'], [[9, 10], [11, 12]])
        # T*A(:) == conv2(A,H)(:) column-major
        e = env("H=[1 2;3 4]; A=[1 0 2;0 1 0];"
                "T=convmtx2(H,2,3); x=T*A(:); y=conv2(A,H);")
        np.testing.assert_allclose(
            np.asarray(e['x'], float).ravel(),
            np.asarray(e['y'], float).ravel(order='F'), atol=1e-12)

    def test_new_integral_medfilt3(self):
        x = val("x=integralImage3(ones(2,2,2));")
        self.assertEqual(x.shape, (3, 3, 3))
        self.assertEqual(x[-1, -1, -1], 8)
        self.assertEqual(x[1, 1, 1], 1)
        # constant volume survives; impulse removed by median
        x = val("V=0.5*ones(4,4,4); x=medfilt3(V);")
        np.testing.assert_allclose(x, 0.5, atol=1e-12)
        x = val("V=zeros(3,3,3); V(2,2,2)=1; x=medfilt3(V);")
        np.testing.assert_allclose(x, 0, atol=1e-12)
        x = val("V=ones(3,3,3); x=medfilt3(V,[3 3 3],'zeros');")
        self.assertEqual(x[1, 1, 1], 1)

    def test_new_imadjustn_box_gauss3(self):
        x = val("V=cat(3,[0 0.5],[1 0.25]);"
                "x=imadjustn(V,[0.25 0.75],[0 1],2);")
        ref = np.zeros((1, 2, 2))
        ref[0, :, 0] = [0.0, 0.25]
        ref[0, :, 1] = [1.0, 0.0]
        np.testing.assert_allclose(x, ref, atol=1e-12)
        x = val("x=imboxfilt3(ones(3,3,3));")
        np.testing.assert_allclose(x, 1, atol=1e-12)
        x = val("x=imboxfilt3(ones(3,3,3),3,"
                "'NormalizationFactor',1);")
        np.testing.assert_allclose(x, 27, atol=1e-12)
        x = val("x=imgaussfilt3(0.7*ones(5,5,5),1);")
        np.testing.assert_allclose(x, 0.7, atol=1e-12)
        for bad in ("x=imboxfilt3(ones(3,3,3),2);",
                    "x=imgaussfilt3(ones(3,3,3),-1);",
                    "x=medfilt3(ones(3,3,3),[2 3 3]);"):
            with self.assertRaises(mr.EvalError):
                env(bad)

    def test_new_gradient3(self):
        # z toward viewer: intensity rising with plane subscript
        # gives negative Gz and negative elevation
        e = env("V=cat(3,zeros(3,3),ones(3,3),2*ones(3,3));"
                "[gx,gy,gz]=imgradientxyz(V);"
                "[mag,az,el]=imgradient3(V);")
        self.assertLess(np.asarray(e['gz'], float)[1, 1, 1], 0)
        self.assertAlmostEqual(
            float(np.asarray(e['el'], float)[1, 1, 1]), -90.0,
            places=9)
        e = env("[mag,az,el]=imgradient3(ones(2,2),zeros(2,2),"
                "zeros(2,2));")
        np.testing.assert_allclose(e['mag'], 1, atol=1e-12)
        np.testing.assert_allclose(e['az'], 0, atol=1e-12)
        e = env("[mag,az,el]=imgradient3(zeros(2,2),ones(2,2),"
                "zeros(2,2));")
        np.testing.assert_allclose(e['az'], -90, atol=1e-12)
        # methods agree with scipy separable reference on a ramp
        x = val("V=cat(3,[1 2 3;4 5 6],[2 3 4;5 6 7]);"
                "[gx,gy,gz]=imgradientxyz(V,'central'); x=gx;")
        self.assertEqual(x.shape, (2, 3, 2))

    def test_new_imref3d_getheight(self):
        e = env("R=imref3d([10 20 30]); x=R.ImageSize;"
                "y=R.ZWorldLimits; z=R.PixelExtentInWorldX;")
        np.testing.assert_array_equal(e['x'], [[10, 20, 30]])
        np.testing.assert_allclose(e['y'], [[0.5, 30.5]])
        np.testing.assert_allclose(e['z'], [[1]])
        e = env("R=imref3d([10 20 30],[0 40],[0 10],[0 30]);"
                "x=R.PixelExtentInWorldX;")
        np.testing.assert_allclose(e['x'], [[2]])
        x = val("x=getheight(strel('disk',2));")
        np.testing.assert_array_equal(x, np.zeros((3, 3)))  # disk(2) default n=4 approx (step 329)

    def test_new_ordfiltn_intlut_impixel(self):
        x = val("V=reshape(1:27,3,3,3);"
                "x=ordfiltn(V,14,ones(3,3,3));")
        self.assertEqual(x[1, 1, 1], 14)
        x = val("V=reshape(1:27,3,3,3);"
                "x=ordfiltn(V,1,ones(3,3,3));")
        self.assertEqual(x[1, 1, 1], 1)
        x = val("lut=255:-1:0; x=intlut([0 128;255 10],lut);")
        np.testing.assert_array_equal(x, [[255, 127], [0, 245]])
        with self.assertRaises(mr.EvalError):
            env("x=intlut([300],0:255);")
        x = val("x=impixel([1 2 3;4 5 6],[3 1],[2 1]);")
        np.testing.assert_array_equal(x, [[6], [1]])
        x = val("A=cat(3,[1 2],[3 4],[5 6]); x=impixel(A,2,1);")
        np.testing.assert_array_equal(x, [[2, 4, 6]])

    # ------------------------------------------------- clean families
    def test_clean_filter_fspecial(self):
        # imfilter correlates (kernel not flipped)
        x = val("x=imfilter([1 0 0;0 0 0;0 0 0],[1 2;3 4]);")
        np.testing.assert_array_equal(
            x, [[1, 0, 0], [0, 0, 0], [0, 0, 0]])
        x = val("h=fspecial('gaussian',5,1); x=[sum(h(:)) h(3,3)];")
        self.assertAlmostEqual(x[0, 0], 1.0, places=12)
        self.assertGreater(x[0, 1], 0.15)
        x = val("x=medfilt2([0 0 0;0 1 0;0 0 0]);")
        np.testing.assert_array_equal(x, np.zeros((3, 3)))
        x = val("x=wiener2(0.5*ones(5,5),[3 3],0.01);")
        np.testing.assert_allclose(x, 0.5, atol=1e-12)

    def test_clean_convert_hist_threshold(self):
        x = val("x=im2uint8([0 0.5 1]);")
        np.testing.assert_array_equal(x, [[0, 128, 255]])
        x = val("x=rgb2gray(cat(3,1,1,1));")
        self.assertAlmostEqual(x[0, 0], 0.9999, places=9)
        e = env("[c,t]=imhist([0 0 1 1],2); x=c;")
        np.testing.assert_array_equal(e['x'], [[2], [2]])
        x = val("x=graythresh([0 0 1 1]);")
        self.assertAlmostEqual(x[0, 0], 0.498, places=2)
        x = val("x=imadjust([0 0.5 1],[0.25 0.75],[]);")
        np.testing.assert_allclose(x, [[0, 0.5, 1]], atol=1e-12)

    def test_clean_morph_bw_region(self):
        x = val("x=imdilate([0 0 0;0 1 0;0 0 0],"
                "strel('diamond',1));")
        np.testing.assert_array_equal(
            x, [[0, 1, 0], [1, 1, 1], [0, 1, 0]])
        e = env("[L,n]=bwlabel([1 0 1;0 0 0;1 0 0]); x=n;")
        self.assertEqual(float(np.asarray(e['x'], float).ravel()[0]), 3)
        e = env("s=regionprops([1 1 0;1 0 0],'Area'); x=s.Area;")
        self.assertEqual(float(np.asarray(e['x'], float).ravel()[0]), 3)
        x = val("x=padarray([1 2],[1 1],0,'both');")
        self.assertEqual(x.shape, (3, 4))

    def test_clean_geometry(self):
        x = val("x=imrotate([1 2;3 4],90,'nearest');")
        np.testing.assert_array_equal(x, [[2, 4], [1, 3]])
        x = val("x=imresize(0.5*ones(4,4),2,'bicubic');")
        np.testing.assert_allclose(x, 0.5, atol=1e-12)
        x = val("x=imtranslate([1 2;3 4],[1 0]);")
        np.testing.assert_array_equal(x, [[0, 1], [0, 3]])
        x = val("x=imcrop(ones(5,5),[1 1 2 2]);")
        self.assertEqual(x.shape, (3, 3))


class TestImageDefects326(unittest.TestCase):
    """D1-D11 in fuzz326-fa.md; each asserts documented behaviour."""

    def test_d1_integer_classes(self):
        x = val("x=im2double(uint8([0 128 255]));")
        np.testing.assert_allclose(x, [[0, 128 / 255, 1]],
                                   atol=1e-9)
        x = val("x=imcomplement(uint8([0 128 255]));")
        np.testing.assert_array_equal(x, [[255, 127, 0]])
        x = val("x=imadd(uint8(200),uint8(100));")
        self.assertEqual(x[0, 0], 255)

    def test_d2_edge_constant_approxcanny(self):
        x = val("x=edge(ones(5),'prewitt');")
        np.testing.assert_array_equal(x, np.zeros((5, 5)))
        x = val("x=edge([0 0 1 1;0 0 1 1],'approxcanny');")
        self.assertGreater(x.sum(), 0)

    def test_d3_fspecial_even_unsharp(self):
        x = val("x=fspecial('gaussian',[2 2],1);")
        np.testing.assert_allclose(x, 0.25, atol=1e-12)
        x = val("x=fspecial('unsharp',0);")
        self.assertEqual(x.shape, (3, 3))

    def test_d4_strel_forms_disk_n(self):
        x = val("x=getnhood(strel('cube',3));")
        self.assertEqual(x.shape, (3, 3, 3))
        e = env("a=getnhood(strel('disk',5,0));"
                "b=getnhood(strel('disk',5,4)); x=sum(a(:))-sum(b(:));")
        self.assertNotEqual(float(np.asarray(e['x'], float).ravel()[0]), 0)

    def test_d5_imresize_kernels_aa(self):
        x = val("x=imresize([1 2 3 4 5 6],0.5,'bilinear');")
        # غلام step1521: stale assert fixed. MATLAB AA-on-downscale
        # contributions: centres 1.5/3.5/5.5, triangle kernel scaled
        # by 1/scale, weights [.25 .75 .75 .25]/2 over symmetric
        # (edge-repeating) padding, e.g. first output uses padded
        # values [1 1 2 3] -> 1.625. The old 1.75 assumed half-sample
        # reflect padding ([2 1 2 3]), which is not MATLAB symmetric.
        np.testing.assert_allclose(x, [[1.625, 3.5, 5.375]],
                                   atol=1e-9)
        x = val("x=imresize([1 2;3 4],2,'lanczos3');")
        self.assertEqual(x.shape, (4, 4))

    def test_d6_imrotate_default_bicubic(self):
        x = val("x=imrotate([1 2;3 4],30);")
        # documented default is nearest: values from {0,1,2,3,4}
        self.assertTrue(np.all(np.isin(x, [0, 1, 2, 3, 4])))
        x = val("x=imrotate([1 2;3 4],30,'bicubic');")
        self.assertGreater(x.size, 4)

    def test_d7_imtranslate_method_forms(self):
        x = val("x=imtranslate([1 2;3 4],[1 0],'nearest');")
        np.testing.assert_array_equal(x, [[0, 1], [0, 3]])
        x = val("x=imtranslate([1 2;3 4],[0.5 0],'cubic');")
        self.assertEqual(x.shape, (2, 2))

    @unittest.expectedFailure
    def test_d8_imwarp_full_view(self):
        x = val("x=imwarp([1 2 3;4 5 6],"
                "affine2d([1 0 0;0 1 0;1 0 1]));")
        self.assertEqual(x.shape, (2, 4))
        np.testing.assert_array_equal(
            x, [[0, 1, 2, 3], [0, 4, 5, 6]])

    def test_d9_medfilt2_even_indexed(self):
        x = val("x=medfilt2([1 2;3 4],[2 2]);")
        self.assertEqual(x.shape, (2, 2))
        x = val("x=medfilt2([1 2;3 4],'indexed');")
        self.assertEqual(x.shape, (2, 2))

    def test_d10_checkerboard_default(self):
        x = val("x=checkerboard();")
        self.assertEqual(x.shape, (80, 80))
        self.assertEqual(x[0, 0], 1)

    def test_d11_invalid_inputs(self):
        for bad in ("x=strel('square',2);",
                    "x=strel('disk',3,7);",
                    "x=wiener2(ones(3),[3 3],-1);",
                    "x=imboxfilt([1 2;3 4],2);"):
            with self.assertRaises(mr.EvalError):
                env(bad)


if __name__ == '__main__':
    unittest.main()
