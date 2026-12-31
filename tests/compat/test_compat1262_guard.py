#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1262 guard (Lane 1 compat): image-processing defect
classes D01-D15 from fuzz1257 (seed 12571257), adjudicated
against MathWorks documentation and fixed in
ext/compat/ext_compat1262.py. Witness: fuzz/fuzz1257.py
664 -> 50 defect mismatches (D02 2 monotonic-property cases at
extreme upscale, D03 31 fill-oracle cases, D05 17 exist-'file'/
bwgeodesic cases; see notes/compat/compat1262-fa.md).
"""
import unittest

import numpy as np

import mr


def arr(src, var="y"):
    return np.asarray(mr.run_source(src).env[var], dtype=float)


def cls(src, var="y"):
    return mr.run_source(src).env[var]


class TestGraydist1262(unittest.TestCase):
    def test_magic_example(self):
        # documented MathWorks example
        np.testing.assert_allclose(
            arr("A=magic(3);y=graydist(A,1,1)+graydist(A,3,3);"),
            [[10, 11, 17], [13, 10, 13], [17, 17, 10]], atol=1e-9)

    def test_mask_and_methods(self):
        np.testing.assert_allclose(
            arr("y=graydist([0 1 2],[1 0 0]);"), [[0, 0.5, 2]])
        np.testing.assert_allclose(
            arr("y=graydist(ones(3),2,2,'cityblock');"),
            [[2, 1, 2], [1, 0, 1], [2, 1, 2]])
        np.testing.assert_allclose(
            arr("y=graydist(ones(3),2,2,'quasi-euclidean');"),
            [[np.sqrt(2), 1, np.sqrt(2)], [1, 0, 1],
             [np.sqrt(2), 1, np.sqrt(2)]], atol=1e-9)


class TestImresize1262(unittest.TestCase):
    def test_bicubic_monotonic(self):
        y = arr("y=imresize([0 1],[1 8],'bicubic');").ravel()
        self.assertTrue(np.all(np.diff(y) >= -1e-9))

    def test_kernel_methods_and_green_forms(self):
        for method in ("cubic", "triangle", "lanczos2",
                       "lanczos3"):
            y = arr(f"y=imresize([0 1],[1 8],'{method}');").ravel()
            self.assertTrue(np.all(np.diff(y) >= -1e-9), method)
        np.testing.assert_allclose(
            arr("y=imresize([0 1],[1 8],'bilinear');"),
            [[0, 0, 0.125, 0.375, 0.625, 0.875, 1, 1]], atol=1e-9)
        np.testing.assert_allclose(
            arr("y=imresize([1 2 3 4],[1 6],'nearest');"),
            [[1, 1, 2, 3, 3, 4]])


class TestBwmorph1262(unittest.TestCase):
    def test_branchpoints_crossing_number(self):
        np.testing.assert_allclose(
            arr("BW=logical([0 1 0;1 1 1;0 1 0]);"
                "y=sum(sum(bwmorph(BW,'branchpoints')));"), [[1]])

    def test_skel_bothat_fill(self):
        # skel is a subset with at least one pixel
        np.testing.assert_allclose(
            arr("BW=false(9,9);BW(2:8,2:8)=true;"
                "S=bwmorph(BW,'skel',Inf);"
                "y=[sum(S(:)) sum(sum(S&~BW))];"),
            [[1, 0]])
        # bothat fills the enclosed hole of the block
        np.testing.assert_allclose(
            arr("BW=false(9,9);BW(3:7,3:7)=true;BW(5,5)=false;"
                "y=sum(sum(bwmorph(BW,'bothat')));"), [[1]])
        # fill: isolated interior pixel (4-connected dual of
        # 'remove'; bwmorph3 documents 6-connected fill)
        np.testing.assert_allclose(
            arr("BW=logical([1 1 1;1 0 1;1 1 1]);"
                "y=sum(sum(bwmorph(BW,'fill')));"), [[9]])
        np.testing.assert_allclose(
            arr("BW=logical([0 1 0;1 0 1;0 1 0]);"
                "y=bwmorph(BW,'fill');"),
            [[0, 1, 0], [1, 1, 1], [0, 1, 0]])


class TestStrel1262(unittest.TestCase):
    def test_periodicline_isflat_translate(self):
        np.testing.assert_allclose(
            arr("se=strel('periodicline',2,[1 1]);"
                "y=[sum(getnhood(se)(:)) isflat(se)];"), [[5, 1]])
        np.testing.assert_allclose(
            arr("se=translate(strel('square',3),[1 0]);"
                "y=getnhood(se);"),
            [[0, 0, 0], [1, 1, 1], [1, 1, 1], [1, 1, 1]])


class TestNewNames1262(unittest.TestCase):
    def test_exist(self):
        names = ("graycomatrix", "graycoprops", "isgray", "isrgb",
                 "isind", "isbw", "makecform", "applycform",
                 "imcontour", "bwferet", "bwulterode", "imdistline",
                 "randomCropWindow2d", "centerCropWindow3d",
                 "randomWindow2d")
        for name in names:
            np.testing.assert_allclose(
                arr(f"y=exist('{name}');"), [[5]], err_msg=name)
        # bwgeodesic is not a MATLAB function (documented name
        # is bwdistgeodesic); it must stay absent
        np.testing.assert_allclose(
            arr("y=exist('bwgeodesic');"), [[0]])

    def test_graycoprops_documented_example(self):
        np.testing.assert_allclose(
            arr("glcm=[0 1 2 3;1 1 2 3;1 0 2 0;0 0 0 3];"
                "s=graycoprops(glcm);"
                "y=[s.Contrast s.Correlation s.Energy "
                "s.Homogeneity];"),
            [[2.8947, 0.0783, 0.1191, 0.5658]], atol=1e-4)

    def test_predicates_and_cform(self):
        np.testing.assert_allclose(
            arr("y=[isgray([0 0.5]) isrgb(cat(3,1,0,0)) "
                "isbw(logical([1 0])) isind([1 2])];"),
            [[1, 1, 1, 1]])
        np.testing.assert_allclose(
            arr("c=makecform('srgb2lab');"
                "y=applycform(cat(3,1,0,0),c);"),
            [[[53.2329, 80.1093, 67.2201]]], atol=1e-3)

    def test_bwferet_ulterode_contour_windows(self):
        np.testing.assert_allclose(
            arr("BW=false(6,8);BW(2:3,3:6)=true;s=bwferet(BW);"
                "y=[s.MaxDiameter s.MinDiameter];"),
            [[np.hypot(4, 2), 2]], atol=1e-9)
        np.testing.assert_allclose(
            arr("BW=false(9,9);BW(2:8,2:8)=true;"
                "y=sum(sum(bwulterode(BW)));"), [[1]])
        y = arr("C=imcontour(peaks(20),3);y=size(C);").ravel()
        self.assertEqual(y[0], 2)
        self.assertGreater(y[1], 0)
        np.testing.assert_allclose(
            arr("w=centerCropWindow3d([100 120 80],[50 60 40]);"
                "y=[w.XLimits w.YLimits w.ZLimits];"),
            [[30.5, 89.5, 25.5, 74.5, 20.5, 59.5]], atol=1e-9)
        np.testing.assert_allclose(
            arr("w=randomCropWindow2d([100 120],[50 60]);"
                "y=[w.XLimits(2)-w.XLimits(1) "
                "w.YLimits(2)-w.YLimits(1)];"),
            [[59, 49]], atol=1e-9)


class TestHistmatchBoundariesEdge1262(unittest.TestCase):
    def test_imhistmatch_uint8(self):
        np.testing.assert_allclose(
            arr("A=uint8([0 0 255 255]);"
                "ref=uint8([100 100 200 200]);"
                "y=imhistmatch(A,ref);"),
            [[100, 100, 200, 200]], atol=2)

    def test_bwboundaries_hole_ring(self):
        np.testing.assert_allclose(
            arr("BW=logical([1 1 1 1 1;1 0 0 0 1;1 0 1 0 1;"
                "1 0 0 0 1;1 1 1 1 1]);B=bwboundaries(BW,'holes');"
                "y=[length(B) size(B{1},1) size(B{2},1) "
                "size(B{3},1)];"),
            # documented order: object boundaries first
            # (frame, centre), then the hole boundary
            [[3, 16, 1, 16]])
        np.testing.assert_allclose(
            arr("BW=false(6,8);BW(2:3,3:6)=true;"
                "B=bwboundaries(BW);"
                "y=[length(B) size(B{1},1) sum(B{1}(:,1)) "
                "sum(B{1}(:,2))];"),
            [[1, 8, 20, 36]])

    def test_edge_empty_threshold(self):
        for src in ("BW=edge(I,'canny',[],2);",
                    "BW=edge(I,'sobel',[]);",
                    "BW=edge(I,'log',[],1.5);"):
            y = arr("I=zeros(20);I(:,11:end)=1;" + src
                    + "y=sum(BW(:));")
            self.assertGreater(y.ravel()[0], 0, src)


class TestIndexed1262(unittest.TestCase):
    def test_rgb2ind_n_tol_class(self):
        np.testing.assert_allclose(
            arr("RGB=cat(3,[1 0;0 1],[0 1;0 1],[0 0;1 1]);"
                "[X,map]=rgb2ind(RGB,2);y=size(map,1);"), [[2]])
        y = arr("RGB=cat(3,[1 0;0 1],[0 1;0 1],[0 0;1 1]);"
                "[X,map]=rgb2ind(RGB,0.1);y=size(map,1);")
        self.assertGreaterEqual(y.ravel()[0], 1)
        self.assertEqual(
            cls("RGB=cat(3,[1 0;0 1],[0 1;0 1],[0 0;1 1]);"
                "[X,map]=rgb2ind(RGB,4);y=class(X);"), "uint8")

    def test_ind2rgb_integer_zero_based(self):
        np.testing.assert_allclose(
            arr("X=uint8([0 1]);map=[1 0 0;0 0 1];"
                "RGB=ind2rgb(X,map);y=[RGB(1,1,1) RGB(1,2,3)];"),
            [[1, 1]])
        np.testing.assert_allclose(
            arr("X=[1 2];map=[1 0 0;0 0 1];RGB=ind2rgb(X,map);"
                "y=[RGB(1,1,1) RGB(1,2,3)];"), [[1, 1]])
        self.assertEqual(
            cls("I=[0 0.5 1];[X,map]=gray2ind(I,4);y=class(X);"),
            "uint8")


class TestCropRegionpropsIradon1262(unittest.TestCase):
    def test_center_crop_window_and_imcrop(self):
        np.testing.assert_allclose(
            arr("w=centerCropWindow2d([100 120],[50 60]);"
                "y=[w.XLimits w.YLimits];"),
            [[30.5, 89.5, 25.5, 74.5]], atol=1e-9)
        np.testing.assert_allclose(
            arr("I=reshape(1:10000,100,100);"
                "w=centerCropWindow2d([100 100],[50 60]);"
                "J=imcrop(I,w);y=size(J);"), [[50, 60]])
        np.testing.assert_allclose(
            arr("I=reshape(1:100,10,10);J=imcrop(I,[2 3 3 4]);"
                "y=[size(J) J(1,1)];"), [[5, 4, 13]])

    def test_regionprops_feret_circularity(self):
        np.testing.assert_allclose(
            arr("BW=false(6,8);BW(2:3,3:6)=true;"
                "s=regionprops(BW,'MaxFeretProperties',"
                "'MinFeretProperties','Circularity');"
                "y=[s.MaxFeretDiameter s.MinFeretDiameter "
                "s.Circularity];"),
            [[np.hypot(4, 2), 2, 0.80985133]], atol=1e-6)
        np.testing.assert_allclose(
            arr("BW=false(6,8);BW(2:3,3:6)=true;"
                "s=regionprops(BW,'all');"
                "y=[s.MaxFeretDiameter s.Area];"),
            [[np.hypot(4, 2), 8]], atol=1e-9)

    def test_iradon_output_size(self):
        np.testing.assert_allclose(
            arr("I=zeros(21);I(11,11)=1;R=radon(I,0:179);"
                "J=iradon(R,0:179,'linear','Ram-Lak',1,11);"
                "y=size(J);"), [[11, 11]])

    def test_iradon_more_angles_than_projections(self):
        # issue #49 remaining probe: 18 angles against a
        # 10x5 sinogram used to index past the columns and
        # crash; the existing projections are back-projected
        # and the positional 64 reads as OutputSize
        np.testing.assert_allclose(
            arr("J=iradon(zeros(10,5),0:17,64);y=size(J);"),
            [[64, 64]])


class TestFilters1262(unittest.TestCase):
    def test_entropyfilt_double(self):
        self.assertEqual(
            cls("I=uint8([0 100 200;50 60 70;80 90 100]);"
                "J=entropyfilt(I,ones(3));y=class(J);"), "double")
        np.testing.assert_allclose(
            arr("I=[0 0.2 0.4;0.6 0.8 1;0.1 0.3 0.5];"
                "J=entropyfilt(I,ones(3));y=J(2,2);"),
            [[3.169925]], atol=1e-6)

    def test_symmetric_padding_repeats_border(self):
        np.testing.assert_allclose(
            arr("I=[1 2 3;4 5 6;7 8 9];"
                "y=imboxfilt(I,3,'Padding','symmetric');"),
            [[21 / 9, 3, 33 / 9], [39 / 9, 5, 51 / 9],
             [57 / 9, 7, 69 / 9]], atol=1e-9)
        y = arr("I=[1 2 3;4 5 6;7 8 9];"
                "y=imgaussfilt(I,1,'Padding','symmetric');")
        self.assertAlmostEqual(y[1, 1], 5.0, places=9)


if __name__ == "__main__":
    unittest.main()
