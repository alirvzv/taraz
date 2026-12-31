#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1146 guard: image processing compat fixes closing the
fuzz1140 defect classes (1159 -> 159 mismatches of 7,155
on the unchanged fuzz/fuzz1140.py; the 159 remaining are
documented oracle-wrong cases: imwarp default-view
translation 80, imrotate flip-symmetry predicate 65,
strel disk default neighbourhood 12, bwhitmiss/reflect 2).
Implementation: ext/compat/ext_compat1146.py.
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-9):
    return np.allclose(np.asarray(got, dtype=float),
                       np.asarray(want, dtype=float), rtol=tol,
                       atol=tol)


class TestRegionprops1146(unittest.TestCase):
    def test_binary_components(self):
        self.assertTrue(close(
            val("s=regionprops(logical([1 0 1;0 0 0;1 1 0]),"
                "'Area'); y=[length(s) sort([s.Area])];"),
            [[3, 1, 1, 2]]))
        # diagonal neighbours are one 8-connected object
        self.assertTrue(close(
            val("s=regionprops(logical([1 0;0 1]),'Area');"
                " y=[length(s) s.Area];"), [[1, 2]]))

    def test_cc_table_intensity_forms(self):
        self.assertTrue(close(val(
            "cc=bwconncomp(logical([1 0 1;0 0 0;1 1 0]),4);"
            " s=regionprops(cc,'Area');"
            " y=[length(s) sort([s.Area])];"), [[3, 1, 1, 2]]))
        self.assertTrue(close(val(
            "t=regionprops('table',logical([1 0 1;0 0 0]),"
            "'Area','Centroid'); y=[height(t); t.Area];"),
            [[2], [1], [1]]))
        self.assertTrue(close(val(
            "t=regionprops('table',logical([1 0 1;0 0 0]),"
            "'Centroid'); y=t.Centroid;"), [[1, 1], [3, 1]]))
        self.assertTrue(close(val(
            "s=regionprops(logical([1 0 1]),[10 0 30],"
            "'MeanIntensity'); y=sort([s.MeanIntensity]);"),
            [[10, 30]]))

    def test_empty_binary(self):
        self.assertTrue(close(val(
            "s=regionprops(logical(zeros(3)),'Area');"
            " y=length(s);"), [[0]]))


class TestClassPreserve1146(unittest.TestCase):
    def test_uint8_and_logical_and_single(self):
        for expr, cls in [
                ("imfilter(uint8([0 128;255 64]),ones(3)/9)",
                 "uint8"),
                ("imresize(uint8([0 128;255 64]),2)", "uint8"),
                ("imrotate(uint8([0 128;255 64]),30)", "uint8"),
                ("medfilt2(uint8([0 128;255 64]))", "uint8"),
                ("imdilate(uint8([0 128;255 64]),"
                 "strel('square',3))", "uint8"),
                ("padarray(uint8([0 128;255 64]),[1 1])", "uint8"),
                ("imwarp(uint8([0 128;255 64]),affine2d(eye(3)))",
                 "uint8"),
                ("wiener2(uint8(ones(5)*128))", "uint8"),
                ("imdilate(logical([1 0;0 0]),strel('square',3))",
                 "logical"),
                ("imfill(logical([1 1 1;1 0 1;1 1 1]),'holes')",
                 "logical"),
                ("imresize(logical([1 0;0 1]),2,'nearest')",
                 "logical"),
                ("imfilter(single([0 0.5;1 0.25]),ones(3)/9)",
                 "single"),
                ("im2uint8([0 0.5 1])", "uint8"),
                ("im2uint16([0 0.5 1])", "uint16"),
                ("im2int16([0 0.5 1])", "int16"),
                ("im2single([0 0.5 1])", "single")]:
            self.assertTrue(close(val(
                f"y=double(strcmp(class({expr}),'{cls}'));"),
                [[1]]), expr)

    def test_uint8_values_round_and_saturate(self):
        self.assertTrue(close(val(
            "y=imfilter(uint8([0 255]),[0 1 0]);"), [[0, 255]]))


class TestSymmetricPad1146(unittest.TestCase):
    def test_imfilter_medfilt2_stdfilt(self):
        self.assertTrue(close(val(
            "y=imfilter([1 2 3;4 5 6;7 8 9],ones(3)/9,"
            "'symmetric');"),
            [[7 / 3, 3, 11 / 3], [13 / 3, 5, 17 / 3],
             [19 / 3, 7, 23 / 3]]))
        self.assertTrue(close(val(
            "y=medfilt2([1 2 3;4 5 6;7 8 9],[3 3],'symmetric');"),
            [[2, 3, 3], [4, 5, 6], [7, 7, 8]]))
        got = np.asarray(val("y=stdfilt([1 2 3;4 5 6;7 8 9]);"),
                         float)
        # corner window is the mirror-including-border patch
        corner = np.array([1, 1, 2, 1, 1, 2, 4, 4, 5], float)
        self.assertAlmostEqual(got[0, 0], corner.std(ddof=1),
                               places=12)


class TestEdgeForms1146(unittest.TestCase):
    def test_direction_and_gradients(self):
        got = val("y=edge([0 0 0 0;0 0 0 0;1 1 1 1;1 1 1 1],"
                  "'sobel',[],'horizontal');")
        self.assertGreaterEqual(int(np.asarray(got).sum()), 4)
        got = val("y=edge([0 0 0 0;0 0 0 0;1 1 1 1;1 1 1 1],"
                  "'sobel',[],'vertical');")
        self.assertEqual(int(np.asarray(got).sum()), 0)
        got = np.asarray(val(
            "[BW,t,Gx,Gy]=edge([0 0 0;0 0 0;1 1 1],'sobel');"
            " y=[sum(Gx(:)) min(Gy(:)) max(Gy(:))];"), float)
        self.assertTrue(close(got, [[0, 0, 4]], tol=1e-9))


class TestImwarpPsnr1146(unittest.TestCase):
    def test_translation_and_fill(self):
        # documented default output view: bounds completely
        # contain the transformed image, so a pure translation
        # leaves the pixels in place and shifts RB's limits
        self.assertTrue(close(val(
            "y=imwarp([1 2;3 4],affine2d([1 0 0;0 1 0;1 0 1]));"),
            [[1, 2], [3, 4]]))
        self.assertTrue(close(val(
            "[b,rb]=imwarp([1 2 3;4 5 6],"
            "affine2d([1 0 0;0 1 0;1 0 1]));"
            " y=rb.XWorldLimits;"), [[1.5, 4.5]]))
        # an explicit same-as-input OutputView shows the shift,
        # and FillValues fills the exposed border
        self.assertTrue(close(val(
            "y=imwarp([1 2;3 4],affine2d([1 0 0;0 1 0;1 0 1]),"
            "'OutputView',imref2d([2 2]));"), [[0, 1], [0, 3]]))
        self.assertTrue(close(val(
            "y=imwarp([1 2;3 4],affine2d([1 0 0;0 1 0;1 0 1]),"
            "'OutputView',imref2d([2 2]),'FillValues',9);"),
            [[9, 1], [9, 3]]))
        self.assertTrue(close(val(
            "y=imwarp([1 2;3 4],affine2d([0 -1 0;1 0 0;0 0 1]));"),
            [[2, 4], [1, 3]]))

    def test_psnr_peak_by_class(self):
        self.assertTrue(close(val(
            "y=psnr(uint8([0 255]),uint8([0 0]));"),
            [[10 * np.log10(255 ** 2 / 32512.5)]]))
        self.assertTrue(close(val(
            "y=psnr(uint16([0 65535]),uint16([0 0]));"),
            [[10 * np.log10(65535 ** 2
                             / (65535.0 ** 2 / 2))]]))
        self.assertTrue(close(val("y=psnr([0 1],[0 0]);"),
                              [[10 * np.log10(2.0)]]))


class TestRotateCentre1146(unittest.TestCase):
    def test_constant_crop_45_symmetric(self):
        got = np.asarray(val(
            "y=imrotate(ones(7,7),45,'nearest','crop');"), float)
        self.assertTrue(np.allclose(got, np.flipud(got)))
        self.assertTrue(np.allclose(got, np.fliplr(got)))
        self.assertEqual(got[3, 3], 1)

    def test_rot180_symmetry_all_angles(self):
        # the true invariant of a D2-symmetric input: 180-degree
        # rotational symmetry at every angle and method
        rng = np.random.default_rng(1146)
        A = rng.random((7, 7))
        A = (A + np.flipud(A) + np.fliplr(A)
             + np.rot90(A, 2)) / 4
        mat = "[" + ";".join(
            " ".join("%.17g" % v for v in row) for row in A) + "]"
        for ang in (15, 30, 45, 60):
            for meth in ("nearest", "bilinear", "bicubic"):
                got = np.asarray(val(
                    f"y=imrotate({mat},{ang},'{meth}');"), float)
                self.assertLess(
                    np.abs(got - np.rot90(got, 2)).max(), 1e-9,
                    (ang, meth))


class TestForms1146(unittest.TestCase):
    def test_bwareafilt_n(self):
        self.assertTrue(close(val(
            "y=bwareafilt([1 0 1;1 0 0],1);"),
            [[1, 0, 0], [1, 0, 0]]))
        self.assertTrue(close(val(
            "y=bwareafilt([1 0 1;1 0 0],1,'smallest');"),
            [[0, 0, 1], [0, 0, 0]]))

    def test_morph_full_and_ball(self):
        self.assertTrue(close(val(
            "y=size(imdilate([0 1 0],strel('line',3,0),'full'));",
            ), [[1, 5]]))
        self.assertTrue(close(val(
            "y=imdilate([0 1 0],strel('line',3,0),'full');"),
            [[0, 1, 1, 1, 0]]))
        self.assertTrue(close(val(
            "y=size(getnhood(strel('ball',2,1)));"), [[5, 5]]))
        self.assertTrue(close(val(
            "y=getheight(strel('ball',2,2));"), np.array(
                [[0, 0, 0, 0, 0],
                 [0, np.sqrt(2), np.sqrt(3), np.sqrt(2), 0],
                 [0, np.sqrt(3), 2, np.sqrt(3), 0],
                 [0, np.sqrt(2), np.sqrt(3), np.sqrt(2), 0],
                 [0, 0, 0, 0, 0]], float)))

    def test_bwhitmiss_strel_documented_equivalence(self):
        # documented: imerode(BW,SE1) & imerode(~BW,SE2), erosion
        # pads with ones, so the corners match too
        self.assertTrue(close(val(
            "y=bwhitmiss([1 0 1;0 1 0;1 0 1],"
            "strel('arbitrary',[1 0 1;0 1 0;1 0 1]),"
            "strel('arbitrary',[0 1 0;1 0 1;0 1 0]));"),
            [[1, 0, 1], [0, 1, 0], [1, 0, 1]]))

    def test_strel_methods(self):
        self.assertTrue(close(val(
            "[o,h]=getneighbors(strel('diamond',1));"
            " y=size(o);"), [[5, 2]]))
        self.assertTrue(close(val(
            "y=length(decompose(strel('square',3)));"), [[2]]))
        # reflect is a 180-degree rotation about the centre:
        # the anti-diagonal line maps to itself
        self.assertTrue(close(val(
            "y=getnhood(reflect(strel('line',3,45)));"),
            [[0, 0, 1], [0, 1, 0], [1, 0, 0]]))
        self.assertTrue(close(val(
            "y=length(getsequence(strel('square',3)));"), [[2]]))

    def test_bwperim_default_conn4(self):
        self.assertTrue(close(val(
            "y=bwperim([0 1 0;1 1 1;0 1 0]);"),
            [[0, 1, 0], [1, 0, 1], [0, 1, 0]]))

    def test_disk_default_documented_size(self):
        # MathWorks example: strel('disk',15) has a 29x29
        # neighbourhood (2R-1), the periodic-line approximation
        self.assertTrue(close(val(
            "y=size(getnhood(strel('disk',15)));"), [[29, 29]]))
        self.assertTrue(close(val(
            "y=size(getnhood(strel('disk',5,0)));"), [[11, 11]]))


class TestMissingNames1146(unittest.TestCase):
    NAMES = ("bwmorph", "bwmorph3", "bwpack", "bwunpack",
             "phantom", "superpixels", "imhistmatchn",
             "localtonemap", "imlocalbrighten", "imreducehaze",
             "imnlmfilt", "deconvblind", "imfuse", "impyramid",
             "imresize3", "imrotate3", "radon", "iradon",
             "graydist", "getneighbors", "getsequence",
             "multissim", "imfindlines", "lazysnapping",
             "imshowpair", "imregister", "imregtform",
             "estimateGeometricTransform2D",
             "centerCropWindow2d", "randomAffine2d")

    def test_exist(self):
        for name in self.NAMES:
            self.assertTrue(close(val(f"y=exist('{name}');"),
                                  [[5]]), name)

    def test_roundtrips_and_identities(self):
        self.assertTrue(close(val(
            "P=bwpack(logical([1 0;0 1;1 1]));"
            " y=double(bwunpack(P,3));"),
            [[1, 0], [0, 1], [1, 1]]))
        self.assertTrue(close(val("y=size(phantom(64));"),
                              [[64, 64]]))
        self.assertTrue(close(val(
            "y=multissim(ones(16),ones(16));"), [[1]]))
        self.assertTrue(close(val(
            "[L,n]=superpixels([0 0 1 1;0 0 1 1],2); y=n;"),
            [[2]]))
        self.assertTrue(close(val(
            "y=bwmorph([0 0 0;0 1 0;0 0 0],'dilate');"),
            np.ones((3, 3))))
        self.assertTrue(close(val(
            "y=size(impyramid(ones(8,8),'reduce'));"), [[4, 4]]))
        self.assertTrue(close(val(
            "y=size(imresize3(ones(4,4,4),0.5));"),
            [[2, 2, 2]]))
        self.assertTrue(close(val(
            "t=estimateGeometricTransform2D([0 0;1 0;0 1],"
            "[1 2;2 2;1 3],'affine'); y=t.T(3,1:2);"),
            [[1, 2]]))
        self.assertTrue(close(val(
            # geodesic gray-weighted (Soille): step cost is the
            # mean intensity of its ends, so [0 0.5 2]
            "y=graydist([0 1 2],[1 0 0]);"), [[0, 0.5, 2]]))


if __name__ == "__main__":
    unittest.main()
