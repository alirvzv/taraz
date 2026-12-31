#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 329 guard (Lane 1): image defects D1-D11 from
fuzz326-fa.md, closed in ext_compat329.py -- except D8, whose
catalogue claim contradicts the documented MathWorks imwarp
behaviour (default view contains the transformed image and
RB carries the shifted limits; a pure translation therefore
keeps its size), so D8 is pinned here as preserved, not
"fixed" into a union view.

Witnesses are the documented contracts and minimal
reproductions in fuzz326-fa.md, checked against closed forms
and scipy.ndimage references in this file.  Every D1-D7 and
D9-D11 test below was red before ext_compat329 (the same
assertions are the expectedFailure pins in test_fuzz326.py,
plus the seeded extensions here).
"""
import math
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
    return np.asarray(env(src)[var])


def fval(src, var="x"):
    return np.asarray(env(src)[var], dtype=float)


def mat_literal(m):
    return "[" + "; ".join(
        " ".join(repr(float(t)) for t in row)
        for row in np.atleast_2d(m)) + "]"


class TestD1IntegerClasses(unittest.TestCase):
    def test_minimal_reproductions(self):
        np.testing.assert_allclose(
            fval("x=im2double(uint8([0 128 255]));"),
            [[0, 128 / 255, 1]], atol=1e-12)
        np.testing.assert_array_equal(
            fval("x=imcomplement(uint8([0 128 255]));"),
            [[255, 127, 0]])
        self.assertEqual(
            fval("x=imadd(uint8(200),uint8(100));")[0, 0], 255)
        self.assertEqual(
            fval("x=rgb2gray(uint8(cat(3,255,0,0)));")[0, 0], 76)
        np.testing.assert_allclose(
            fval("x=stretchlim(uint8([0 128 255]),0);"),
            [[0], [1]], atol=1e-12)

    def test_seeded_conversions(self):
        rng = np.random.default_rng(329)
        u8 = rng.integers(0, 256, (6, 7)).astype(np.uint8)
        u16 = rng.integers(0, 65536, (6, 7)).astype(np.uint16)
        i16 = rng.integers(-32768, 32768, (6, 7)).astype(np.int16)
        lit = lambda a, cls: f"{cls}({mat_literal(a)})"  # noqa: E731
        np.testing.assert_allclose(
            fval(f"x=im2double({lit(u16, 'uint16')});"),
            u16 / 65535.0, atol=1e-12)
        np.testing.assert_allclose(
            fval(f"x=im2double({lit(i16, 'int16')});"),
            (i16.astype(float) + 32768) / 65535.0, atol=1e-12)
        np.testing.assert_allclose(
            fval(f"x=im2single({lit(u8, 'uint8')});"),
            u8 / 255.0, atol=1e-12)
        np.testing.assert_array_equal(
            fval(f"x=im2uint8({lit(u8, 'uint8')});"),
            u8.astype(float))
        np.testing.assert_array_equal(
            fval(f"x=im2uint8({lit(u16, 'uint16')});"),
            np.floor(u16 / 257.0 + 0.5))
        np.testing.assert_array_equal(
            fval(f"x=im2uint8({lit(i16, 'int16')});"),
            np.floor((i16.astype(float) + 32768) / 257.0 + 0.5))
        np.testing.assert_array_equal(
            fval(f"x=im2uint16({lit(u8, 'uint8')});"),
            u8.astype(float) * 257)
        # class is preserved where MATLAB preserves it
        self.assertEqual(
            env("x=imadd(uint8(200),uint8(100));")["x"].dtype,
            np.uint8)
        self.assertEqual(
            env("x=rgb2gray(uint8(cat(3,255,0,0)));")["x"].dtype,
            np.uint8)

    def test_seeded_arithmetic_saturates(self):
        rng = np.random.default_rng(326)
        u8 = rng.integers(0, 256, (6, 7)).astype(np.uint8)
        u8b = rng.integers(0, 256, (6, 7)).astype(np.uint8)
        a = f"uint8({mat_literal(u8)})"
        b = f"uint8({mat_literal(u8b)})"
        np.testing.assert_array_equal(
            fval(f"x=imcomplement({a});"), 255.0 - u8)
        np.testing.assert_array_equal(
            fval(f"x=imadd({a},{b});"),
            np.minimum(u8.astype(float) + u8b, 255))
        np.testing.assert_array_equal(
            fval(f"x=imsubtract({a},{b});"),
            np.maximum(u8.astype(float) - u8b, 0))
        np.testing.assert_array_equal(
            fval(f"x=immultiply({a},{b});"),
            np.minimum(u8.astype(float) * u8b, 255))
        np.testing.assert_array_equal(
            fval(f"x=imabsdiff({a},{b});"),
            np.abs(u8.astype(float) - u8b))
        # scalar double operand saturates in the integer class
        self.assertEqual(
            fval("x=imsubtract(uint8(10),50);")[0, 0], 0)
        self.assertEqual(
            fval("x=immultiply(uint8(20),20);")[0, 0], 255)

    def test_rgb_adjust_noise_stretchlim(self):
        rng = np.random.default_rng(7)
        rgb = rng.integers(0, 256, (5, 6, 3)).astype(np.uint8)
        src = "A=uint8(cat(3," + ",".join(
            mat_literal(rgb[:, :, k]) for k in range(3)) + "));"
        np.testing.assert_array_equal(
            fval(src + "x=rgb2gray(A);"),
            np.floor(rgb @ np.array([0.2989, 0.5870, 0.1140])
                     + 0.5))
        u8 = rng.integers(0, 256, (6, 7)).astype(np.uint8)
        a = f"uint8({mat_literal(u8)})"
        np.testing.assert_array_equal(
            fval(f"x=imadjust({a},[0.25 0.75],[0 1]);"),
            np.floor(np.clip((u8 / 255.0 - 0.25) / 0.5, 0, 1)
                     * 255 + 0.5))
        np.testing.assert_array_equal(
            fval(f"x=imnoise({a},'gaussian',0,0);"),
            u8.astype(float))
        np.testing.assert_allclose(
            fval(f"x=stretchlim({a},0);"),
            [[u8.min() / 255.0], [u8.max() / 255.0]], atol=1e-12)

    def test_double_forms_preserved(self):
        np.testing.assert_allclose(
            fval("x=im2double([0 0.5 1]);"), [[0, 0.5, 1]])
        np.testing.assert_array_equal(
            fval("x=im2uint8([0 0.5 1]);"), [[0, 128, 255]])
        np.testing.assert_allclose(
            fval("x=imcomplement([0 0.25 1]);"), [[1, 0.75, 0]])
        np.testing.assert_allclose(
            fval("x=imadd([0.2 0.9],0.3);"), [[0.5, 1.2]])
        np.testing.assert_allclose(
            fval("x=rgb2gray(cat(3,1,1,1));"), [[0.9999]],
            atol=1e-12)


class TestD2Edge(unittest.TestCase):
    def test_constant_image_has_no_edges(self):
        for method in ("sobel", "prewitt", "roberts", "canny",
                       "log", "zerocross", "approxcanny"):
            for v in ("0", "0.5", "1", "50"):
                x = fval(f"x=edge({v}*ones(8,9),'{method}');")
                np.testing.assert_array_equal(
                    x, np.zeros((8, 9)),
                    err_msg=f"{method} v={v}")

    def test_approxcanny_step_localisation(self):
        rng = np.random.default_rng(329)
        for _ in range(3):
            a = np.zeros((10, 12))
            a[:, 6:] = 1
            a = a + rng.normal(0, 0.01, a.shape)
            bw = fval(f"x=edge({mat_literal(a)},'approxcanny');")
            cols = np.where(bw.any(axis=0))[0]
            self.assertTrue(len(cols))
            self.assertTrue(np.all(np.abs(cols - 5.5) <= 1.5))
            self.assertGreaterEqual(bw.sum(), 5)
        x = fval("x=edge([0 0 1 1;0 0 1 1],'approxcanny');")
        self.assertGreater(x.sum(), 0)

    def test_step_and_threshold_preserved(self):
        x = fval("x=edge([zeros(4,4) ones(4,4)],'sobel');")
        cols = np.where(x.any(axis=0))[0]
        self.assertTrue(np.all(np.abs(cols - 3.5) <= 1.5))
        e = env("[b,t]=edge(ones(5),'prewitt'); x=t;")
        np.testing.assert_array_equal(
            np.asarray(e["b"], dtype=float), np.zeros((5, 5)))
        self.assertEqual(np.asarray(e["x"]).shape, (1, 1))


class TestD3Fspecial(unittest.TestCase):
    def ref(self, kind, sz, sigma):
        ys = np.arange(sz[0]) - (sz[0] - 1) / 2.0
        xs = np.arange(sz[1]) - (sz[1] - 1) / 2.0
        x, y = np.meshgrid(xs, ys)
        if kind == "gaussian":
            h = np.exp(-(x ** 2 + y ** 2) / (2 * sigma ** 2))
            h[h < np.finfo(float).eps * h.max()] = 0
            return h / h.sum()
        arg = (x ** 2 + y ** 2) / (2 * sigma ** 2)
        h = -np.exp(-arg) * (1 - arg) / (np.pi * sigma ** 4)
        h[np.exp(-arg) < np.finfo(float).eps] = 0
        return h - h.sum() / h.size

    def test_even_sizes_centred_between_pixels(self):
        np.testing.assert_allclose(
            fval("x=fspecial('gaussian',[2 2],1);"), 0.25,
            atol=1e-12)
        for sz, sig in (((2, 2), 1.0), ((4, 4), 1.0),
                        ((2, 4), 0.7), ((4, 6), 1.3),
                        ((3, 4), 0.9)):
            np.testing.assert_allclose(
                fval(f"x=fspecial('gaussian',[{sz[0]} {sz[1]}],"
                     f"{sig});"),
                self.ref("gaussian", sz, sig), atol=1e-12)
        np.testing.assert_allclose(
            fval("x=fspecial('log',[4 4],1);"),
            self.ref("log", (4, 4), 1.0), atol=1e-12)

    def test_unsharp_closed_alpha_interval(self):
        for alpha in (0.0, 1.0):
            ref = (1.0 / (alpha + 1)) * np.array(
                [[-alpha, alpha - 1, -alpha],
                 [alpha - 1, alpha + 5, alpha - 1],
                 [-alpha, alpha - 1, -alpha]])
            np.testing.assert_allclose(
                fval(f"x=fspecial('unsharp',{alpha});"), ref,
                atol=1e-12)
        with self.assertRaises(mr.EvalError):
            env("x=fspecial('unsharp',1.5);")

    def test_odd_sizes_preserved(self):
        np.testing.assert_allclose(
            fval("x=fspecial('gaussian',[5 5],1);"),
            self.ref("gaussian", (5, 5), 1.0), atol=1e-12)
        self.assertAlmostEqual(
            fval("h=fspecial('gaussian',5,1); x=sum(h(:));")[0, 0],
            1.0, places=12)


class TestD4Strel(unittest.TestCase):
    def test_cube_sphere_matrix_forms(self):
        x = fval("x=getnhood(strel('cube',3));")
        self.assertEqual(x.shape, (3, 3, 3))
        np.testing.assert_array_equal(x, np.ones((3, 3, 3)))
        zz, yy, xx = np.mgrid[-2:3, -2:3, -2:3]
        np.testing.assert_array_equal(
            fval("x=getnhood(strel('sphere',2));"),
            (xx ** 2 + yy ** 2 + zz ** 2 <= 4).astype(float))
        np.testing.assert_array_equal(
            fval("x=getnhood(strel([1 0;0 1]));"),
            [[1, 0], [0, 1]])
        self.assertEqual(
            fval("s=strel('cube',3); x=s.Dimensionality;")[0, 0], 3)

    def test_disk_n_approximation_honoured(self):
        exact = fval("x=getnhood(strel('disk',5,0));")
        self.assertEqual(exact.shape, (11, 11))
        self.assertEqual(exact.sum(), 81)
        for n in (4, 8):
            nh = fval(f"x=getnhood(strel('disk',5,{n}));")
            # documented approximation differs from the exact
            # disk and is symmetric; r=5, n=4 has 69 neighbours
            # in a 9x9 neighbourhood (MathWorks blog example)
            self.assertNotEqual(nh.sum(), 81)
            np.testing.assert_array_equal(nh, nh.T)
            np.testing.assert_array_equal(nh, nh[::-1, ::-1])
        nh4 = fval("x=getnhood(strel('disk',5,4));")
        self.assertEqual(nh4.shape, (9, 9))
        self.assertEqual(nh4.sum(), 69)
        # default n is 4, so the default is the approximation
        np.testing.assert_array_equal(
            fval("x=getnhood(strel('disk',5));"), nh4)

    def test_existing_forms_preserved(self):
        np.testing.assert_array_equal(
            fval("x=getnhood(strel('diamond',1));"),
            [[0, 1, 0], [1, 1, 1], [0, 1, 0]])
        np.testing.assert_array_equal(
            fval("x=getnhood(strel('square',3));"), np.ones((3, 3)))


def kernel_weights(u, scale, method, aa):
    if method in ("bilinear", "linear", "triangle"):
        width, kern = 1.0, lambda t: np.maximum(0, 1 - np.abs(t))  # noqa: E731
    elif method in ("bicubic", "cubic"):
        width = 2.0

        def kern(t):
            a = -0.5
            t = np.abs(t)
            return np.where(
                t <= 1, (a + 2) * t ** 3 - (a + 3) * t ** 2 + 1,
                np.where(t < 2,
                         a * t ** 3 - 5 * a * t ** 2 + 8 * a * t
                         - 4 * a, 0))
    elif method == "box":
        width = 0.5
        kern = lambda t: (np.abs(t) < 0.5).astype(float) \
            + 0.5 * (np.abs(t) == 0.5)  # noqa: E731
    else:
        width = 2.0 if method == "lanczos2" else 3.0

        def kern(t, w=width):
            t = np.asarray(t, float)
            out = np.sinc(t) * np.sinc(t / w)
            out[np.abs(t) >= w] = 0
            return out
    if scale < 1 and aa:
        wdt = width / scale
        idx = np.arange(math.floor(u - wdt) + 1,
                        math.floor(u + wdt) + 1).astype(int)
        w = kern((u - idx) * scale)
    else:
        idx = np.arange(math.floor(u - width) + 1,
                        math.floor(u + width) + 1).astype(int)
        w = kern(u - idx)
    if w.sum() == 0:
        w = np.ones_like(w)
    return idx, w / w.sum()


def mirror_idx(i, n):
    if n == 1:
        return 0
    p = 2 * n - 2
    j = i % p
    return j if j < n else p - j


def resize_ref(a, out_shape, method, aa=True):
    a = np.asarray(a, float)

    def axis(m, out_n, ax):
        in_n = m.shape[ax]
        scale = out_n / in_n
        m = np.moveaxis(m, ax, 0)
        rest = m.shape[1:]
        m2 = m.reshape(in_n, -1)
        out = np.zeros((out_n, m2.shape[1]))
        for j in range(out_n):
            u = (j + 0.5) / scale - 0.5
            if method == "nearest":
                ii = min(max(int(math.floor(u + 0.5)), 0),
                         in_n - 1)
                out[j] = m2[ii]
            else:
                idx, w = kernel_weights(u, scale, method, aa)
                # documented imresize boundary: out-of-edge
                # indices clip to the edge pixel (replicate),
                # they do not mirror/reflect
                ii = np.clip(idx, 0, in_n - 1)
                out[j] = w @ m2[ii]
        return np.moveaxis(out.reshape((out_n,) + rest), 0, ax)

    return axis(axis(a, out_shape[0], 0), out_shape[1], 1)


class TestD5Imresize(unittest.TestCase):
    def test_antialiasing_default_on_when_shrinking(self):
        np.testing.assert_allclose(
            fval("x=imresize([1 2 3 4 5 6],0.5,'bilinear');"),
            [[1.625, 3.5, 5.375]], atol=1e-12)
        rng = np.random.default_rng(329)
        for shape in ((6, 7), (8, 9)):
            a = rng.random(shape)
            out = tuple(max(1, math.ceil(s * 0.5)) for s in shape)
            for method in ("bilinear", "bicubic"):
                np.testing.assert_allclose(
                    fval(f"x=imresize({mat_literal(a)},0.5,"
                         f"'{method}');"),
                    resize_ref(a, out, method, aa=True),
                    atol=1e-9, err_msg=method)
                np.testing.assert_allclose(
                    fval(f"x=imresize({mat_literal(a)},0.5,"
                         f"'{method}','Antialiasing',false);"),
                    resize_ref(a, out, method, aa=False),
                    atol=1e-9, err_msg=method + " aa off")

    def test_named_kernels(self):
        rng = np.random.default_rng(5)
        a = rng.random((5, 6))
        for method in ("box", "triangle", "linear",
                       "lanczos2", "lanczos3"):
            np.testing.assert_allclose(
                fval(f"x=imresize({mat_literal(a)},2,"
                     f"'{method}');"),
                resize_ref(a, (10, 12), method), atol=1e-9,
                err_msg=method)
            # shrinking with a named kernel antialiases too
            np.testing.assert_allclose(
                fval(f"x=imresize({mat_literal(a)},0.5,"
                     f"'{method}');"),
                resize_ref(a, (3, 3), method, aa=True),
                atol=1e-9, err_msg=method + " down")

    def test_upscale_and_nearest_preserved(self):
        # documented default method is bicubic, not bilinear
        np.testing.assert_allclose(
            fval("x=imresize([1 2;3 4],2);"),
            resize_ref(np.array([[1., 2.], [3., 4.]]), (4, 4),
                       "bicubic"),
            atol=1e-9)
        np.testing.assert_allclose(
            fval("x=imresize([1 2;3 4],2,'bilinear');"),
            resize_ref(np.array([[1., 2.], [3., 4.]]), (4, 4),
                       "bilinear"),
            atol=1e-9)
        np.testing.assert_array_equal(
            fval("x=imresize([1 2 3 4],0.5,'nearest');"),
            [[1, 3]])
        with self.assertRaises(mr.EvalError):
            env("x=imresize([1 2;3 4],2,'nosuch');")


def sample_ref(a, y, x, method):
    h, w = a.shape
    if method == "nearest":
        ii, jj = int(math.floor(y + 0.5)), int(math.floor(x + 0.5))
        return a[ii, jj] if 0 <= ii < h and 0 <= jj < w else 0.0
    if method == "bilinear":
        y0, x0 = math.floor(y), math.floor(x)
        fy, fx = y - y0, x - x0
        s = 0.0
        for dy in (0, 1):
            for dx in (0, 1):
                ii, jj = y0 + dy, x0 + dx
                v = a[ii, jj] if 0 <= ii < h and 0 <= jj < w else 0.0
                s += v * (fy if dy else 1 - fy) \
                    * (fx if dx else 1 - fx)
        return s

    def kern(t):
        a_ = -0.5
        t = abs(t)
        if t <= 1:
            return (a_ + 2) * t ** 3 - (a_ + 3) * t ** 2 + 1
        if t < 2:
            return a_ * t ** 3 - 5 * a_ * t ** 2 + 8 * a_ * t \
                - 4 * a_
        return 0.0

    s = 0.0
    for ii in range(math.floor(y) - 1, math.floor(y) + 3):
        for jj in range(math.floor(x) - 1, math.floor(x) + 3):
            v = a[ii, jj] if 0 <= ii < h and 0 <= jj < w else 0.0
            s += v * kern(y - ii) * kern(x - jj)
    return s


def rotate_ref(a, ang, method):
    a = np.asarray(a, float)
    th = math.radians(ang)
    h, w = a.shape
    corners = np.array([[0.5, 0.5], [w + 0.5, 0.5],
                        [0.5, h + 0.5], [w + 0.5, h + 0.5]])
    c_in = np.array([(w + 1) / 2.0, (h + 1) / 2.0])
    rot_m = np.array([[math.cos(th), math.sin(th)],
                      [-math.sin(th), math.cos(th)]])
    rot = (corners - c_in) @ rot_m.T + c_in
    ow = int(math.ceil(rot[:, 0].max() - rot[:, 0].min()))
    oh = int(math.ceil(rot[:, 1].max() - rot[:, 1].min()))
    c_out = np.array([(ow + 1) / 2.0, (oh + 1) / 2.0])
    out = np.zeros((oh, ow))
    for i in range(oh):
        for j in range(ow):
            p = np.array([j + 1.0, i + 1.0]) - c_out
            q = rot_m.T @ p + c_in
            out[i, j] = sample_ref(a, q[1] - 1, q[0] - 1, method)
    return out


class TestD6Imrotate(unittest.TestCase):
    def test_default_method_is_nearest(self):
        x = fval("x=imrotate([1 2;3 4],30);")
        self.assertTrue(np.all(np.isin(x, [0, 1, 2, 3, 4])))
        rng = np.random.default_rng(329)
        a = rng.random((6, 7))
        np.testing.assert_array_equal(
            fval(f"x=imrotate({mat_literal(a)},31);"),
            rotate_ref(a, 31, "nearest"))

    def test_bicubic(self):
        rng = np.random.default_rng(11)
        a = rng.random((6, 7))
        for ang in (31.0, -19.0):
            np.testing.assert_allclose(
                fval(f"x=imrotate({mat_literal(a)},{ang},"
                     "'bicubic');"),
                rotate_ref(a, ang, "bicubic"), atol=1e-9)
        x = fval("x=imrotate([1 2;3 4],30,'bicubic','crop');")
        self.assertEqual(x.shape, (2, 2))

    def test_explicit_methods_preserved(self):
        np.testing.assert_array_equal(
            fval("x=imrotate([1 2;3 4],90,'nearest');"),
            [[2, 4], [1, 3]])
        rng = np.random.default_rng(3)
        a = rng.random((5, 6))
        np.testing.assert_allclose(
            fval(f"x=imrotate({mat_literal(a)},31,'bilinear');"),
            rotate_ref(a, 31, "bilinear"), atol=1e-9)


class TestD7Imtranslate(unittest.TestCase):
    def test_positional_method(self):
        np.testing.assert_array_equal(
            fval("x=imtranslate([1 2;3 4],[1 0],'nearest');"),
            [[0, 1], [0, 3]])
        np.testing.assert_array_equal(
            fval("x=imtranslate([1 2;3 4],[1 0],'nearest',"
                 "'FillValues',9);"),
            [[9, 1], [9, 3]])

    def test_cubic(self):
        rng = np.random.default_rng(329)
        a = rng.random((6, 7))
        for dx, dy in ((0.5, 0.25), (-0.3, 0.7)):
            ref = np.zeros_like(a)
            for i in range(a.shape[0]):
                for j in range(a.shape[1]):
                    ref[i, j] = sample_ref(a, i - dy, j - dx,
                                           "bicubic")
            for call in (f"imtranslate({mat_literal(a)},"
                         f"[{dx} {dy}],'cubic')",
                         f"imtranslate({mat_literal(a)},"
                         f"[{dx} {dy}],'Method','cubic')"):
                np.testing.assert_allclose(
                    fval(f"x={call};"), ref, atol=1e-9)

    def test_default_linear_preserved(self):
        np.testing.assert_array_equal(
            fval("x=imtranslate([1 2;3 4],[1 0]);"),
            [[0, 1], [0, 3]])
        with self.assertRaises(mr.EvalError):
            env("x=imtranslate([1 2;3 4],[1 0],'nosuch');")


class TestD8ImwarpPreserved(unittest.TestCase):
    """Catalogue D8 rejected: MathWorks documents that the
    default view is just large enough to contain the
    transformed image, with RB carrying the shifted limits;
    including the origin needs an explicit OutputView."""

    def test_translation_keeps_size_shifts_limits(self):
        e = env("[b,rb]=imwarp([1 2 3;4 5 6],"
                "affine2d([1 0 0;0 1 0;1 0 1])); x=b;")
        np.testing.assert_array_equal(
            np.asarray(e["x"], dtype=float), [[1, 2, 3], [4, 5, 6]])
        rb = e["rb"]
        limits = np.asarray(
            rb.data[0][0]["XWorldLimits"], dtype=float)
        np.testing.assert_allclose(limits, [[1.5, 4.5]],
                                   atol=1e-12)


def medfilt_even_ref(a, sz, cval=0.0):
    m, n = sz
    pads = (((m + 1) // 2 - 1, m - (m + 1) // 2),
            ((n + 1) // 2 - 1, n - (n + 1) // 2))
    p = np.pad(a, pads, mode="constant", constant_values=cval)
    out = np.zeros_like(a)
    for i in range(a.shape[0]):
        for j in range(a.shape[1]):
            w = np.sort(p[i:i + m, j:j + n].ravel())
            k = len(w)
            out[i, j] = w[k // 2] if k % 2 else \
                0.5 * (w[k // 2 - 1] + w[k // 2])
    return out


class TestD9Medfilt2(unittest.TestCase):
    def test_even_neighbourhood(self):
        rng = np.random.default_rng(329)
        for shape in ((6, 7), (5, 5)):
            a = rng.random(shape)
            for sz in ((2, 2), (2, 3), (4, 4)):
                np.testing.assert_allclose(
                    fval(f"x=medfilt2({mat_literal(a)},"
                         f"[{sz[0]} {sz[1]}]);"),
                    medfilt_even_ref(a, sz), atol=1e-12,
                    err_msg=f"{shape} {sz}")

    def test_indexed_form(self):
        rng = np.random.default_rng(4)
        a = rng.random((6, 7))
        ref = ndi.median_filter(a, size=(3, 3), mode="constant",
                                cval=1.0)
        np.testing.assert_allclose(
            fval(f"x=medfilt2({mat_literal(a)},'indexed');"),
            ref, atol=1e-12)
        np.testing.assert_allclose(
            fval(f"x=medfilt2({mat_literal(a)},[3 3],"
                 "'indexed');"),
            ref, atol=1e-12)

    def test_odd_preserved(self):
        rng = np.random.default_rng(9)
        a = rng.random((6, 7))
        np.testing.assert_allclose(
            fval(f"x=medfilt2({mat_literal(a)},[3 3]);"),
            ndi.median_filter(a, size=(3, 3), mode="constant"),
            atol=1e-12)
        np.testing.assert_allclose(
            fval(f"x=medfilt2({mat_literal(a)},[3 3],"
                 "'symmetric');"),
            ndi.median_filter(a, size=(3, 3), mode="reflect"),  # MATLAB symmetric repeats border (step1146)
            atol=1e-12)


class TestD10Checkerboard(unittest.TestCase):
    def test_documented_default(self):
        x = fval("x=checkerboard();")
        self.assertEqual(x.shape, (80, 80))
        self.assertEqual(x[0, 0], 1)
        self.assertEqual(x[0, 10], 0)
        self.assertEqual(x[10, 0], 0)
        np.testing.assert_array_equal(
            x, fval("x=checkerboard(10,8,8);"))

    def test_explicit_preserved(self):
        np.testing.assert_array_equal(
            fval("x=checkerboard(2,2,2);"),
            [[1, 1, 0, 0], [1, 1, 0, 0],
             [0, 0, 1, 1], [0, 0, 1, 1]])


class TestD11InvalidInputs(unittest.TestCase):
    def test_four_catalogued_cases(self):
        for src in ("x=strel('square',2);",
                    "x=strel('disk',3,7);",
                    "x=wiener2(ones(3),[3 3],-1);",
                    "x=imboxfilt([1 2;3 4],2);",
                    "x=imboxfilt([1 2;3 4],[3 2]);"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)

    def test_valid_neighbours_preserved(self):
        self.assertEqual(
            fval("x=getnhood(strel('square',3));").sum(), 9)
        np.testing.assert_allclose(
            fval("x=wiener2(ones(3),[3 3],0);"), np.ones((3, 3)))
        np.testing.assert_allclose(
            fval("x=imboxfilt([1 2;3 4],3);"),
            ndi.uniform_filter(np.array([[1., 2], [3, 4]]),
                               size=3, mode="nearest"),
            atol=1e-12)


if __name__ == "__main__":
    unittest.main()
