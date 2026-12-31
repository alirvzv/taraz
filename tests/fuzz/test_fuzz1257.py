#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1257 guard: image processing uncovered surface (Lane 2).

Witness: fuzz/fuzz1257.py (seed 12571257) -- 3,996 cases, 130,493
compared elements. Green with 0 mismatches (3,151 cases): S01
regionprops full shape/intensity property set; S02 regionprops3
boxes; S03 bwboundaries exterior/connectivity/labels; S04 bwmorph
dilate/erode/open/close/clean/majority/remove/endpoints/spur/tophat
and thin/skeleton/shrink properties; S05 strel shapes/methods and
strel morphology; S06 multithresh/otsuthresh/graythresh metric,
imquantize, adaptthresh consistency; S07 imgradientxy kernels,
imgradient, edge forms; S08 entropyfilt interior, rangefilt,
stdfilt, ordfilt2 interior, wiener2 identity, imboxfilt
replicate/circular, imgaussfilt, fspecial, imfilter numeric pad,
imsharpen constant; S09 saturating arithmetic and classes; S10
ind2rgb double, gray2ind, rgb2ntsc/ycbcr, im2gray, lab/xyz/hsv
roundtrips; S11 imresize bilinear upscale/box upscale/nearest/size
forms, imrotate, imcrop rect, imtranslate, fitgeotrans, imwarp,
imresize3/imrotate3/impyramid; S12 bwselect, imextendedmax/min,
imreconstruct, watershed/imimposemin, labelmatrix, bwlabeln,
bwarea, bwpack roundtrip, phantom, imsegkmeans, hough, radon/
iradon peak, deconvolution delta, imfuse, imhistmatchn, histeq,
imnoise moments. Image processing was last fuzzed at step 1140
(older than optimization 1147 and everything since).
Defects (documented MATLAB semantics):
  D01 graydist gradient cost, not gray-weighted geodesic time
      (37/37; constant image gives all zeros).
  D02 imresize kernel methods bicubic/cubic/lanczos2/lanczos3/
      triangle wrongly weighted, antialiased bilinear/box
      downscaling reflects edge indices (69/80).
  D03 bwmorph 'skel'/'bothat' unknown, 'branchpoints' neighbour
      count not crossing number, 'fill' 4-neighbourhood (91/120).
  D04 strel('periodicline',P,V) unknown; isflat/translate methods
      missing (36/36).
  D05 documented names absent: graycomatrix, graycoprops, isgray,
      isrgb, isind, isbw, makecform, applycform, imcontour,
      bwgeodesic, bwferet, bwulterode, imdistline,
      randomCropWindow2d, centerCropWindow3d, randomWindow2d
      (32/32).
  D06 imhistmatch uint8 near-constant 1s (24/24).
  D07 bwboundaries hole boundary a single point (24/24).
  D08 edge empty threshold [] rejected (24/24).
  D09 rgb2ind ignores n (always 8-row map), tol form rejected
      (32/48).
  D10 centerCropWindow2d imref2d-style fields, imcrop(I,window)
      errors (24/24).
  D11 regionprops MaxFeretProperties/MinFeretProperties/
      Circularity unknown (72/72).
  D12 iradon ignores outputSize (11/12; one size coincided).
  D13 entropyfilt returns input class, values rounded (24/24).
  D14 ind2rgb integer-class indexed images off by one; gray2ind/
      rgb2ind X class double not uint8 (120/120).
  D15 imboxfilt/imgaussfilt 'symmetric' and entropyfilt border
      padding reflect without border repetition (44/60).
Oracle-uncertain, not defects, not pinned here: ind2gray 0.9999
scaling (O01), labelmatrix class (O02), superpixels count (O03),
bwmorph thicken/shrink exact sets (O04), ordfilt2 border padding
(O05), adaptthresh constant level (O06).
Step 1262 (Lane 1 compat) fixed D01-D15 in
ext/compat/ext_compat1262.py; witness fuzz/fuzz1257.py
664 -> 50 defect mismatches. Remaining: D02 2 monotonic-
property cases at extreme upscale (documented cubic kernel
overshoot), D03 31 'fill' cases (fuzz oracle wants all 8
neighbours; documented fill is the 4-connected dual of
'remove', bwmorph3 fill is explicitly 6-connected), D05 17
cases (16 exist(name,'file')==2 expectations -- Taraz builtins
return 0 there -- plus bwgeodesic, which is not a MATLAB
function; the documented name is bwdistgeodesic). The D05 pin
below stays expectedFailure because it asserts bwgeodesic;
every other defect pin now passes and is unpinned. See
notes/compat/compat1262-fa.md.
"""
import unittest

import numpy as np

import mr


def arr(src, var="y"):
    return np.asarray(mr.run_source(src).env[var], dtype=float)


class TestImageGreen1257(unittest.TestCase):
    def test_regionprops(self):
        np.testing.assert_allclose(
            arr("BW=false(6,8);BW(2:3,3:6)=true;"
                "s=regionprops(BW,'Area','Centroid','BoundingBox',"
                "'MajorAxisLength','MinorAxisLength','Perimeter',"
                "'EulerNumber');"
                "y=[s.Area s.Centroid s.BoundingBox s.MajorAxisLength "
                "s.MinorAxisLength s.Perimeter s.EulerNumber];"),
            [[8, 4.5, 2.5, 2.5, 1.5, 4, 2, 4.47213595, 2, 8, 1]],
            atol=1e-8)
        np.testing.assert_allclose(
            arr("A=false(5,5,5);A(2:3,2:4,2:3)=true;"
                "s=regionprops3(A,'Volume','Centroid','SurfaceArea');"
                "y=[s.Volume s.Centroid s.SurfaceArea];"),
            [[12, 3, 2.5, 2.5, 32]], atol=1e-9)

    def test_boundaries_and_bwmorph(self):
        np.testing.assert_allclose(
            arr("BW=false(6,8);BW(2:3,3:6)=true;B=bwboundaries(BW);"
                "y=[length(B) size(B{1},1) sum(B{1}(:,1)) "
                "sum(B{1}(:,2))];"),
            [[1, 8, 20, 36]])
        np.testing.assert_allclose(
            arr("BW=logical([0 1 0;1 1 1;0 1 0]);"
                "y=sum(sum(bwmorph(BW,'majority')));"),
            [[1]])
        np.testing.assert_allclose(
            arr("BW=false(5,9);BW(3,2:8)=true;"
                "y=find(bwmorph(BW,'endpoints'))';"),
            [[8, 38]])

    def test_strel_and_threshold(self):
        np.testing.assert_allclose(
            arr("se=strel('diamond',2);y=getnhood(se);"),
            [[0, 0, 1, 0, 0], [0, 1, 1, 1, 0], [1, 1, 1, 1, 1],
             [0, 1, 1, 1, 0], [0, 0, 1, 0, 0]])
        np.testing.assert_allclose(
            arr("se=strel('octagon',3);y=sum(getnhood(se)(:));"),
            [[37]])
        np.testing.assert_allclose(
            arr("I=uint8([0 0 128 128 255 255]);"
                "[t,m]=multithresh(I,2);y=[t m];"),
            [[0.24901961, 0.74901961, 1]], atol=1e-8)

    def test_gradient_and_filters(self):
        np.testing.assert_allclose(
            arr("[Gx,Gy]=imgradientxy([0 0 0;0 1 2;0 3 4],'sobel');"
                "y=[Gx(2,2) Gy(2,2)];"),
            [[8, 10]])
        np.testing.assert_allclose(
            arr("I=[0 0.2 0.4;0.6 0.8 1;0.1 0.3 0.5];"
                "J=entropyfilt(I,ones(3));y=J(2,2);"),
            [[3.169925]], atol=1e-6)
        np.testing.assert_allclose(
            arr("y=fspecial('laplacian',0.2);"),
            [[1 / 6, 2 / 3, 1 / 6], [2 / 3, -10 / 3, 2 / 3],
             [1 / 6, 2 / 3, 1 / 6]], atol=1e-9)

    def test_arithmetic_and_colour(self):
        np.testing.assert_allclose(
            arr("y=[imadd(uint8(200),uint8(100)) "
                "imsubtract(uint8(10),uint8(20)) "
                "imcomplement(uint8(100))];"),
            [[255, 0, 155]])
        np.testing.assert_allclose(
            arr("X=[1 2];map=[1 0 0;0 0 1];RGB=ind2rgb(X,map);"
                "y=[RGB(1,1,1) RGB(1,2,3)];"),
            [[1, 1]])
        np.testing.assert_allclose(
            arr("RGB=cat(3,1,1,1);Y=rgb2ycbcr(RGB);"
                "y=[Y(1,1,1) Y(1,1,2) Y(1,1,3)];"),
            [[235 / 255, 128 / 255, 128 / 255]], atol=1e-6)

    def test_geometry(self):
        np.testing.assert_allclose(
            arr("y=imresize([0 1],[1 8],'bilinear');"),
            [[0, 0, 0.125, 0.375, 0.625, 0.875, 1, 1]], atol=1e-9)
        np.testing.assert_allclose(
            arr("y=imresize([1 2 3 4],[1 6],'nearest');"),
            [[1, 1, 2, 3, 3, 4]])
        np.testing.assert_allclose(
            arr("I=reshape(1:100,10,10);J=imcrop(I,[2 3 3 4]);"
                "y=[size(J) J(1,1)];"),
            [[5, 4, 13]])

    def test_segmentation_misc(self):
        np.testing.assert_allclose(
            arr("BW=false(12,12);BW(2:4,2:5)=true;BW(8:11,8:11)=true;"
                "y=sum(sum(bwselect(BW,2,2,8)));"),
            [[12]])
        np.testing.assert_allclose(
            arr("BW=logical([1 0 1;0 1 0;1 0 1]);"
                "y=isequal(bwunpack(bwpack(BW),3),BW);"),
            [[1]])
        np.testing.assert_allclose(
            arr("I=zeros(21);I(11,11)=1;[R,xp]=radon(I,0);"
                "y=[max(R) xp(R==max(R))];"),
            [[1, 0]])


class TestImageDefects1257(unittest.TestCase):
    def test_d01_graydist(self):
        np.testing.assert_allclose(
            arr("A=magic(3);y=graydist(A,1,1)+graydist(A,3,3);"),
            [[10, 11, 17], [13, 10, 13], [17, 17, 10]], atol=1e-9)

    def test_d02_imresize_bicubic(self):
        y = arr("y=imresize([0 1],[1 8],'bicubic');").ravel()
        self.assertTrue(np.all(np.diff(y) >= -1e-9))

    def test_d03_bwmorph_skel_branchpoints(self):
        y = arr("BW=logical([0 1 0;1 1 1;0 1 0]);"
                "y=sum(sum(bwmorph(BW,'branchpoints')));")
        np.testing.assert_allclose(y, [[1]])
        mr.run_source("BW=logical([0 1 0;1 1 1;0 1 0]);"
                      "y=bwmorph(BW,'skel',Inf);")

    def test_d04_strel_periodicline_isflat(self):
        np.testing.assert_allclose(
            arr("se=strel('periodicline',2,[1 1]);"
                "y=sum(getnhood(se)(:));"),
            [[5]])
        np.testing.assert_allclose(
            arr("se=strel('disk',2);y=isflat(se);"), [[1]])

    @unittest.expectedFailure
    def test_d05_absent_names(self):
        for name in ("graycomatrix", "isgray", "bwgeodesic",
                     "bwferet", "makecform", "imcontour"):
            np.testing.assert_allclose(
                arr(f"y=exist('{name}');"), [[5]])

    def test_d06_imhistmatch_uint8(self):
        np.testing.assert_allclose(
            arr("A=uint8([0 0 255 255]);ref=uint8([100 100 200 200]);"
                "y=imhistmatch(A,ref);"),
            [[100, 100, 200, 200]], atol=2)

    def test_d07_bwboundaries_hole(self):
        # documented order: first n cells are object boundaries
        # (frame, centre), remaining cells are hole boundaries,
        # so the hole ring is B{3} here (step1262 adjudication)
        y = arr("BW=logical([1 1 1 1 1;1 0 0 0 1;1 0 1 0 1;"
                "1 0 0 0 1;1 1 1 1 1]);B=bwboundaries(BW,'holes');"
                "y=[length(B) size(B{3},1)];").ravel()
        self.assertEqual(y[0], 3)
        self.assertGreater(y[1], 1)

    def test_d08_edge_empty_threshold(self):
        y = arr("I=zeros(20);I(:,11:end)=1;"
                "BW=edge(I,'canny',[],2);y=sum(BW(:));")
        self.assertGreater(y.ravel()[0], 0)

    def test_d09_rgb2ind_n(self):
        y = arr("RGB=cat(3,[1 0;0 1],[0 1;0 1],[0 0;1 1]);"
                "[X,map]=rgb2ind(RGB,2);y=size(map,1);")
        self.assertLessEqual(y.ravel()[0], 2)

    def test_d10_center_crop_window(self):
        np.testing.assert_allclose(
            arr("w=centerCropWindow2d([100 120],[50 60]);"
                "y=[w.XLimits w.YLimits];"),
            [[30.5, 89.5, 25.5, 74.5]], atol=1e-9)

    def test_d11_regionprops_feret(self):
        np.testing.assert_allclose(
            arr("BW=false(6,8);BW(2:3,3:6)=true;"
                "s=regionprops(BW,'MaxFeretProperties');"
                "y=s.MaxFeretDiameter;"),
            [[np.hypot(4, 2)]], atol=1e-6)

    def test_d12_iradon_output_size(self):
        np.testing.assert_allclose(
            arr("I=zeros(21);I(11,11)=1;R=radon(I,0:179);"
                "J=iradon(R,0:179,'linear','Ram-Lak',1,11);"
                "y=size(J);"),
            [[11, 11]])

    def test_d13_entropyfilt_class(self):
        env = mr.run_source(
            "I=uint8([0 100 200;50 60 70;80 90 100]);"
            "J=entropyfilt(I,ones(3));y=class(J);").env
        self.assertEqual(env["y"], "double")

    def test_d14_ind2rgb_uint8(self):
        np.testing.assert_allclose(
            arr("X=uint8([0 1]);map=[1 0 0;0 0 1];"
                "RGB=ind2rgb(X,map);y=[RGB(1,1,1) RGB(1,2,3)];"),
            [[1, 1]])

    def test_d15_symmetric_padding(self):
        np.testing.assert_allclose(
            arr("I=[1 2 3;4 5 6;7 8 9];"
                "y=imboxfilt(I,3,'Padding','symmetric');"),
            [[21 / 9, 3, 33 / 9], [39 / 9, 5, 51 / 9],
             [57 / 9, 7, 69 / 9]], atol=1e-9)


if __name__ == "__main__":
    unittest.main()
