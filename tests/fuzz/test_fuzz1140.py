#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1140 guard: image processing family, first dedicated fuzz pass
since step 326 (recent lanes: geometry 1135, categorical 1130, table
1126, optimization 1120, signal 1115, graph 1110, datetime 1105,
sparse 1099).

Witness: fuzz/fuzz1140.py (seed 11401140) -- 7,155 cases, 218,449
compared elements, 1,159 mismatches in 12 defect classes D01-D12;
everything else 0 mismatches, including saturating uint8 arithmetic,
im2uint8/im2double/mat2gray values, rgb2gray/hsv/lab/xyz/ycbcr
roundtrips, gray2ind/imquantize, imadjust gamma and inversion,
imbinarize/im2bw thresholds, Otsu valley, imhist/entropy/immse,
double psnr, fspecial gaussian/average/laplacian/unsharp/sobel/
prewitt/disk/motion, imfilter replicate/circular/conv/default,
filter2/conv2, medfilt2 zero-pad, imboxfilt, imgaussfilt, imsharpen,
rangefilt, ordfilt2, padarray all modes/directions, imcrop,
imtranslate, imrotate multiples of 90 and loose/crop sizes, imresize
nearest/bilinear upscale, morphology dilate/erode/open/close/
tophat/bothat vs hand oracle (incl. rectangle origin and disk N=0),
imreconstruct/imhmax/imhmin, imfill holes, bwareaopen, imclearborder,
bwperim explicit conn 4 and 8, bwareafilt range form, bwpropfilt,
bwlabel/bwconncomp partitions and counts, bwdist three metrics,
bweuler, regionprops on a label matrix (Area/Centroid), imgradientxy
sobel/prewitt and imgradient magnitude/direction, integralImage,
checkerboard, im2col/col2im, imnoise zero-variance identity, hough
peak, bwskel/bwconvhull/imsegkmeans invariants, adaptive-threshold
imbinarize/adaptthresh consistency, deconvolution identity for a
centred delta PSF, psf2otf/otf2psf centring, and documented error
cases.  Oracle: SciPy ndimage plus hand models of documented MATLAB
semantics read live this run from MathWorks (regionprops, imfilter/
imresize class rule, strel disk/ball, morphology padding, edge,
bwareafilt, psnr, psf2otf, imwarp, adaptthresh, bwperim).
Not asserted: display, exact error text, adaptthresh exact formula,
histeq/adapthisteq exact binning, label2rgb colours, imfindcircles
quality, stochastic imnoise beyond moments.

TestImageGreen1140 pins correct behaviour.
TestImageDefects1140 pins D01-D06 as expectedFailure:
  D01 regionprops(logical BW) merges all foreground into one object
      instead of one struct per 8-connected component (238, heaviest).
  D02 output class not preserved: imfilter/imresize/imrotate/
      medfilt2/imgaussfilt/imboxfilt/imdilate/imerode/imopen/imclose/
      padarray/imtranslate/imcrop/imsharpen/imhistmatch/adapthisteq/
      imwarp/wiener2/ordfilt2 on uint8 and imdilate/imerode/imopen/
      imclose/imfill/imclearborder/imresize on logical all return
      double; im2uint8/im2uint16/im2int16/im2single return double
      values (186).
  D03 'symmetric' padding is reflect-style (border pixel not
      repeated) in imfilter, medfilt2 and stdfilt, instead of mirror
      reflection including the border (145).
  D04 edge direction argument ('horizontal'/'vertical') rejected and
      [BW,thresh,Gx,Gy] gradient outputs missing (120).
  D05 regionprops forms missing: bwconncomp CC struct input,
      'table' output format, intensity-image MeanIntensity per
      component (120).
  D06 imwarp ignores affine translation T(3,1:2) and FillValues (80).
  D06 psnr peak value is 1 regardless of class, not 255/65535 (80).
  D06 imrotate at non-multiple angles breaks symmetry of symmetric
      (even constant) images (79).
  D06 documented forms missing: bwareafilt(BW,n) largest-by-default,
      imdilate/imerode 'full' PADOPT, strel('ball',R,H),
      bwhitmiss with strel objects, getneighbors/decompose/reflect
      strel methods (65).
  D06 documented IPT names missing: bwmorph, bwmorph3, bwpack,
      bwunpack, phantom, superpixels, imhistmatchn, localtonemap,
      imlocalbrighten, imreducehaze, imnlmfilt, deconvblind, imfuse,
      impyramid, imresize3, imrotate3, radon, iradon, graydist,
      getneighbors, getsequence, multissim, imfindlines,
      lazysnapping, imshowpair, imregister, imregtform,
      estimateGeometricTransform2D, centerCropWindow2d,
      randomAffine2d (30).
  D06 strel('disk',R) default neighbourhood is (2R-1)-wide, radius
      R-1 in effect, instead of 2R+1 (12).
  D06 bwperim default connectivity is 8, documented default is 4 (4).
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-9):
    return np.allclose(np.asarray(got, dtype=float),
                       np.asarray(want, dtype=float), rtol=tol, atol=tol)


class TestImageGreen1140(unittest.TestCase):
    def test_arithmetic_saturating(self):
        self.assertTrue(close(val("y=imadd(uint8([200 10]),uint8([100 20]));"),
                              [[255, 30]]))
        self.assertTrue(close(val("y=imsubtract(uint8([10 200]),"
                                  "uint8([100 20]));"), [[0, 180]]))
        self.assertTrue(close(val("y=imcomplement(uint8([0 100 255]));"),
                              [[255, 155, 0]]))

    def test_filter_and_morphology(self):
        self.assertTrue(close(
            val("y=imfilter([1 2 3;4 5 6;7 8 9],ones(3)/9,'replicate');"),
            [[7 / 3, 3, 11 / 3], [13 / 3, 5, 17 / 3], [19 / 3, 7, 23 / 3]]))
        self.assertTrue(close(
            val("y=imdilate([0 0 0;0 1 0;0 0 0],strel('diamond',1));"),
            [[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
        self.assertTrue(close(
            val("y=imerode(ones(3),strel('square',3));"), np.ones((3, 3))))
        self.assertTrue(close(
            val("y=bwperim([0 1 0;1 1 1;0 1 0],4);"),
            [[0, 1, 0], [1, 0, 1], [0, 1, 0]]))

    def test_label_and_regionprops_label_matrix(self):
        self.assertTrue(close(
            val("[L,n]=bwlabel([1 0 1;0 0 0;1 1 0],8); y=n;"), [[3]]))
        self.assertTrue(close(
            val("s=regionprops([1 0 2;1 1 0],'Area');"
                " y=[length(s) sort([s.Area])];"), [[2, 1, 3]]))
        self.assertTrue(close(
            val("y=bwdist([1 0;0 0],'cityblock');"), [[0, 1], [1, 2]]))

    def test_convert_adjust_resize(self):
        self.assertTrue(close(val("y=rgb2gray(cat(3,1,0,0));"), [[0.2989]],
                              tol=1e-4))
        self.assertTrue(close(
            val("y=imadjust([0 0.25 0.5 0.75 1],[0.25 0.75],[0 1]);"),
            [[0, 0, 0.5, 1, 1]]))
        self.assertTrue(close(
            val("y=imresize([1 2;3 4],[4 4],'nearest');"),
            [[1, 1, 2, 2], [1, 1, 2, 2], [3, 3, 4, 4], [3, 3, 4, 4]]))
        self.assertTrue(close(
            val("y=padarray([1 2;3 4],[1 1],'symmetric','both');"),
            [[1, 1, 2, 2], [1, 1, 2, 2], [3, 3, 4, 4], [3, 3, 4, 4]]))

    def test_deconv_identity_and_adaptive_consistency(self):
        self.assertTrue(close(
            val("y=deconvwnr([1 2 3;4 5 6;7 8 9],[0 0 0;0 1 0;0 0 0],0);"),
            [[1, 2, 3], [4, 5, 6], [7, 8, 9]], tol=1e-6))
        got = val("I=[0.1 0.9;0.9 0.1];"
                  " BW=imbinarize(I,'adaptive','Sensitivity',0.5);"
                  " T=adaptthresh(I,0.5); y=double(BW==(I>T));")
        self.assertTrue(np.all(np.asarray(got) == 1))


class TestImageDefects1140(unittest.TestCase):
    @unittest.expectedFailure
    def test_d01_regionprops_binary(self):
        self.assertTrue(close(
            val("s=regionprops(logical([1 0 1;0 0 0;1 1 0]),'Area');"
                " y=[length(s) sort([s.Area])];"), [[3, 1, 1, 2]]))

    @unittest.expectedFailure
    def test_d02_class_preserve(self):
        self.assertTrue(close(val(
            "y=double(strcmp(class(imfilter(uint8([0 128;255 64]),"
            "ones(3)/9)),'uint8'));"), [[1]]))
        self.assertTrue(close(val(
            "y=double(strcmp(class(imdilate(logical([1 0;0 0]),"
            "strel('square',3))),'logical'));"), [[1]]))
        self.assertTrue(close(val(
            "y=double(strcmp(class(im2uint8([0 0.5 1])),'uint8'));"),
            [[1]]))

    @unittest.expectedFailure
    def test_d03_symmetric_pad(self):
        self.assertTrue(close(val(
            "y=imfilter([1 2 3;4 5 6;7 8 9],ones(3)/9,'symmetric');"),
            [[7 / 3, 3, 11 / 3], [13 / 3, 5, 17 / 3], [19 / 3, 7, 23 / 3]]))
        self.assertTrue(close(val(
            "y=medfilt2([1 2 3;4 5 6;7 8 9],[3 3],'symmetric');"),
            [[2, 3, 3], [4, 5, 6], [7, 7, 8]]))

    @unittest.expectedFailure
    def test_d04_edge_forms(self):
        got = val("y=edge([0 0 0 0;0 0 0 0;1 1 1 1;1 1 1 1],"
                  "'sobel',[],'horizontal');")
        self.assertGreaterEqual(int(np.asarray(got).sum()), 4)
        got = np.asarray(val(
            "[BW,t,Gx,Gy]=edge([0 0 0;0 0 0;1 1 1],'sobel');"
            " y=[sum(Gx(:)) min(Gy(:)) max(Gy(:))];"), dtype=float)
        self.assertTrue(close(got[0, :2], [0, 0], tol=1e-6))
        self.assertGreater(got[0, 2], 0)

    @unittest.expectedFailure
    def test_d05_regionprops_forms(self):
        self.assertTrue(close(val(
            "cc=bwconncomp(logical([1 0 1;0 0 0;1 1 0]),4);"
            " s=regionprops(cc,'Area'); y=[length(s) sort([s.Area])];"),
            [[3, 1, 1, 2]]))
        self.assertTrue(close(val(
            "t=regionprops('table',logical([1 0 1;0 0 0]),'Area');"
            " y=height(t);"), [[2]]))
        self.assertTrue(close(val(
            "s=regionprops(logical([1 0 1]),[10 0 30],'MeanIntensity');"
            " y=sort([s.MeanIntensity]);"), [[10, 30]]))

    @unittest.expectedFailure
    def test_d06_imwarp_translation(self):
        self.assertTrue(close(
            val("y=imwarp([1 2;3 4],affine2d([1 0 0;0 1 0;1 0 1]));"),
            [[0, 1], [0, 3]]))
        self.assertTrue(close(
            val("y=imwarp([1 2;3 4],affine2d([1 0 0;0 1 0;1 0 1]),"
                "'FillValues',9);"), [[9, 1], [9, 3]]))

    @unittest.expectedFailure
    def test_d06_psnr_peak(self):
        self.assertTrue(close(
            val("y=psnr(uint8([0 255]),uint8([0 0]));"),
            [[10 * np.log10(255 ** 2 / 32512.5)]]))

    @unittest.expectedFailure
    def test_d06_rotate_symmetry(self):
        got = np.asarray(val("y=imrotate(ones(7,7),45,'nearest','crop');"),
                         dtype=float)
        self.assertTrue(np.allclose(got, np.flipud(got)))
        self.assertTrue(np.allclose(got, np.fliplr(got)))

    @unittest.expectedFailure
    def test_d06_forms(self):
        self.assertTrue(close(
            val("y=bwareafilt([1 0 1;1 0 0],1);"),
            [[1, 0, 0], [1, 0, 0]]))
        self.assertTrue(close(
            val("y=size(imdilate([0 1 0],strel('line',3,0),'full'));"),
            [[1, 5]]))
        self.assertTrue(close(
            val("y=size(getnhood(strel('ball',2,1)));"), [[5, 5]]))
        self.assertTrue(close(val(
            "y=bwhitmiss([1 0 1;0 1 0;1 0 1],"
            "strel('arbitrary',[1 0 1;0 1 0;1 0 1]),"
            "strel('arbitrary',[0 1 0;1 0 1;0 1 0]));"),
            [[0, 0, 0], [0, 1, 0], [0, 0, 0]]))

    @unittest.expectedFailure
    def test_d06_missing_names(self):
        for name in ("bwmorph", "superpixels", "phantom", "radon",
                     "impyramid", "imfuse"):
            self.assertTrue(close(val(f"y=exist('{name}');"), [[5]]),
                            name)

    @unittest.expectedFailure
    def test_d06_strel_disk(self):
        self.assertTrue(close(val("y=size(getnhood(strel('disk',1)));"),
                              [[3, 3]]))
        self.assertTrue(close(val("y=size(getnhood(strel('disk',2)));"),
                              [[5, 5]]))

    @unittest.expectedFailure
    def test_d06_bwperim_default_conn(self):
        self.assertTrue(close(
            val("y=bwperim([0 1 0;1 1 1;0 1 0]);"),
            [[0, 1, 0], [1, 0, 1], [0, 1, 0]]))


if __name__ == "__main__":
    unittest.main()
