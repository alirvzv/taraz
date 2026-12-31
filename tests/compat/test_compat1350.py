#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1350 guard (Lane 1 compat): adjudication of the image
vertical 1349 pinned classes D01/D02/D03 against documented
MATLAB semantics (notes/compat/compat1350-fa.md).

D01 was an oracle error: strel('disk',r) defaults to N=4, the
periodic-line approximation whose neighbourhood is
(2r-1)x(2r-1) (MathWorks example strel('disk',15) has a 29x29
Neighbourhood; strel('disk',5) is 9x9 with 69 neighbours).  The
exact (2r+1) disk is N=0 only.  D02 was a real defect:
im2int16 mapped [0,1] to [0,32767] instead of the documented
full int16 range [-32768,32767], breaking the im2double round
trip; fixed in mr.py (double/logical path) and
ext/compat/ext_compat329.py (integer-input path).  Siblings
im2uint8/im2uint16/im2double already matched the documented
ranges; MATLAB has no im2int8.  D03 was an oracle error:
nearest imresize assigns the pixel the sample point falls
within (box kernel, antialiasing off by default for nearest),
so 4x4->2x2 takes [1 3;9 11], as test_compat329 already pinned.
"""
import unittest

import numpy as np

import mr


def arr(src, var="y"):
    v = mr.run_source(src).env[var]
    return np.asarray(getattr(v, "data", v), dtype=float)


class TestStrelDiskDefault1350(unittest.TestCase):
    def test_default_disk_is_2r_minus_1(self):
        np.testing.assert_array_equal(
            arr("y=getnhood(strel('disk',1))"), [[1]])
        np.testing.assert_array_equal(
            arr("y=getnhood(strel('disk',2))"), np.ones((3, 3)))
        np.testing.assert_array_equal(
            arr("y=size(getnhood(strel('disk',3)))"), [[5, 5]])
        np.testing.assert_array_equal(
            arr("y=size(getnhood(strel('disk',15)))"), [[29, 29]])
        np.testing.assert_array_equal(
            arr("y=sum(getnhood(strel('disk',5))(:))"), [[69]])

    def test_exact_disk_n0(self):
        np.testing.assert_array_equal(
            arr("y=getnhood(strel('disk',1,0))"),
            [[0, 1, 0], [1, 1, 1], [0, 1, 0]])
        np.testing.assert_array_equal(
            arr("y=getnhood(strel('disk',2,0))"),
            [[0, 0, 1, 0, 0], [0, 1, 1, 1, 0],
             [1, 1, 1, 1, 1], [0, 1, 1, 1, 0],
             [0, 0, 1, 0, 0]])

    def test_morphology_with_default_disk(self):
        # disk(1) default is the 1x1 identity neighbourhood
        np.testing.assert_array_equal(
            arr("A=zeros(5); A(3,3)=1; "
                "y=imdilate(A,strel('disk',1))"),
            [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0],
             [0, 0, 1, 0, 0], [0, 0, 0, 0, 0],
             [0, 0, 0, 0, 0]])
        # disk(2) default is the solid 3x3 square
        np.testing.assert_array_equal(
            arr("y=imerode([1 2 3;4 5 6;7 8 9],"
                "strel('disk',2))"),
            arr("y=imerode([1 2 3;4 5 6;7 8 9],"
                "strel('square',3))"))


class TestIm2Int16_1350(unittest.TestCase):
    def test_double_full_range(self):
        np.testing.assert_array_equal(
            arr("y=im2int16([0 0.5 1])"), [[-32768, 0, 32767]])
        np.testing.assert_array_equal(
            arr("y=im2int16([-0.5 2])"), [[-32768, 32767]])

    def test_logical_endpoints(self):
        np.testing.assert_array_equal(
            arr("y=im2int16([true false])"), [[32767, -32768]])

    def test_integer_inputs_rescale(self):
        np.testing.assert_array_equal(
            arr("y=im2int16(uint8([0 128 255]))"),
            [[-32768, 128, 32767]])
        np.testing.assert_array_equal(
            arr("y=im2int16(uint16([0 32768 65535]))"),
            [[-32768, 0, 32767]])
        np.testing.assert_array_equal(
            arr("y=im2int16(int16([-32768 0 32767]))"),
            [[-32768, 0, 32767]])

    def test_roundtrip_and_siblings(self):
        np.testing.assert_allclose(
            arr("y=im2double(im2int16([0 1]))"), [[0, 1]],
            atol=1e-12)
        np.testing.assert_array_equal(
            arr("y=im2uint8([0 0.5 1])"), [[0, 128, 255]])
        np.testing.assert_array_equal(
            arr("y=im2uint16([0 0.5 1])"), [[0, 32768, 65535]])
        np.testing.assert_allclose(
            arr("y=im2double(int16([-32768 32767]))"), [[0, 1]],
            atol=1e-12)
        np.testing.assert_allclose(
            arr("y=im2double(uint8([0 255]))"), [[0, 1]],
            atol=1e-12)


class TestImresizeNearest1350(unittest.TestCase):
    def test_downscale_takes_pixel_point_falls_within(self):
        np.testing.assert_array_equal(
            arr("y=imresize([1 2 3 4;5 6 7 8;9 10 11 12;"
                "13 14 15 16],[2 2],'nearest')"),
            [[1, 3], [9, 11]])
        np.testing.assert_array_equal(
            arr("y=imresize([1 2 3 4],0.5,'nearest')"), [[1, 3]])

    def test_upscale_unchanged(self):
        np.testing.assert_array_equal(
            arr("y=imresize([1 2;3 4],[4 4],'nearest')"),
            [[1, 1, 2, 2], [1, 1, 2, 2],
             [3, 3, 4, 4], [3, 3, 4, 4]])


if __name__ == "__main__":
    unittest.main()
