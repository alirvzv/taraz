#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1477 guard: exploratory statistical plots (hist3,
gscatter, scatterhist, andrewsplot, glyphplot, gplotmatrix,
normspec).

Oracles independent of the implementation path: hand-counted
hist3 bins (clamping ctrs vs dropping edges), grouped order by
hand, Scott bin count from its formula, Gaussian KDE summed by
hand at bin centres, the Andrews Fourier series written out in
the test, min-max standardisation by hand, pdf-normalised
diagonal histograms, and normspec from erf / scipy norm.cdf.
"""
import math
import unittest

import numpy as np

import mr


def run(src):
    return mr.run_source(src).env


def arr(env, name):
    return np.asarray(env[name], dtype=float)


def col(env, name):
    return arr(env, name).ravel()


class Test1477(unittest.TestCase):
    def test_hist3_nbins_ctrs_edges(self):
        env = run("[N,c]=hist3([0 0;0 1;1 0;1 1;1 1],[2 2])")
        self.assertTrue(np.allclose(arr(env, "N"),
                                    [[1, 1], [1, 2]]))
        centers = env["c"].data[0]
        self.assertTrue(np.allclose(centers[0], [[0.25, 0.75]]))
        self.assertTrue(np.allclose(centers[1], [[0.25, 0.75]]))
        # Gholam: پیش‌فرض 10-by-10 و NaN حذف می‌شود
        env = run("[N,c]=hist3([0 0;1 1;nan 5])")
        self.assertEqual(arr(env, "N").shape, (10, 10))
        self.assertEqual(arr(env, "N").sum(), 2)
        # Gholam: ctrs بیرون شبکه را می‌چسباند، edges حذف می‌کند
        env = run("[N,c]=hist3([-9 0;9 0;0.4 0],{[0 1],[0]})")
        self.assertTrue(np.allclose(arr(env, "N"), [[2], [1]]))
        env = run("[N,c]=hist3([-9 0;9 0;0.4 0],"
                  "'Edges',{[0 1 2],[-1 1]})")
        self.assertTrue(np.allclose(arr(env, "N"), [[1], [0]]))
        self.assertTrue(np.allclose(env["c"].data[0][0],
                                    [[0.5, 1.5]]))
        # Gholam: لبهٔ آخر بسته است و Inf با لبهٔ Inf شمرده می‌شود
        env = run("[N,c]=hist3([2 0;inf 0],'Edges',"
                  "{[0 1 inf],[-1 1]})")
        self.assertTrue(np.allclose(arr(env, "N"), [[0], [2]]))

    def test_gscatter_grouping(self):
        env = run("[xg,yg,gidx,labels]=gscatter("
                  "[10 20 30 40],[1 2 3 4],{'b','a','b','a'},"
                  "'rb','ox',6,'off','X','Y','filled')")
        self.assertTrue(np.allclose(col(env, "xg"),
                                    [20, 40, 10, 30]))
        self.assertTrue(np.allclose(col(env, "yg"), [2, 4, 1, 3]))
        self.assertTrue(np.allclose(col(env, "gidx"),
                                    [1, 1, 2, 2]))
        self.assertEqual(env["labels"].data, [["a"], ["b"]])
        # Gholam: سل چند متغیر گروه‌بندی ترکیب می‌سازد
        env = run("[xg,yg,gidx,labels]=gscatter([1 2 3],[4 5 6],"
                  "{[1 1 2]',[5 6 5]'})")
        self.assertEqual(len(env["labels"].data), 3)
        # Gholam: NaN در داده یا گروه حذف می‌شود
        env = run("[xg,yg,gidx]=gscatter([1 nan 3],[4 5 6],"
                  "[1 1 nan]')")
        self.assertTrue(np.allclose(col(env, "xg"), [1]))

    def test_scatterhist_marginals(self):
        env = run("[xs,ys,xh,xe,yh,ye]=scatterhist("
                  "[0 1 2 3],[0 1 1 3],'NBins',2)")
        self.assertTrue(np.allclose(arr(env, "xh"), [[2, 2]]))
        self.assertTrue(np.allclose(arr(env, "xe"), [[0, 1.5, 3]]))
        self.assertTrue(np.allclose(arr(env, "yh"), [[3, 1]]))
        # Gholam: NaN نامتقارن مستند: حاشیهٔ x نقطهٔ y=NaN را نگه
        # می‌دارد ولی اسکتر سطرش را حذف می‌کند
        env = run("[xs,ys,xh,xe,yh,ye]=scatterhist("
                  "[0 1 2 3],[0 1 nan 3],'NBins',2)")
        self.assertEqual(col(env, "xs").size, 3)
        self.assertEqual(arr(env, "xh").sum(), 4)
        self.assertEqual(arr(env, "yh").sum(), 3)
        # Gholam: NBins پیش‌فرض Scott از فرمولش
        rng = np.random.default_rng(11)
        x = rng.standard_normal(500)
        y = rng.standard_normal(500)
        src = ("[xs,ys,xh,xe]=scatterhist(["
               + " ".join(repr(float(v)) for v in x) + "],["
               + " ".join(repr(float(v)) for v in y) + "])")
        env = run(src)
        width = 3.5 * x.std(ddof=1) * 500 ** (-1 / 3)
        want = max(1, math.ceil((x.max() - x.min()) / width))
        self.assertEqual(arr(env, "xh").shape[1], want)
        # Gholam: حاشیهٔ گروهی و هسته با پهنای باند داده‌شده
        env = run("[xs,ys,xh,xe,yh,ye]=scatterhist("
                  "[0 1 2 3],[0 1 2 3],'NBins',2,"
                  "'Group',[1 1 2 2]')")
        self.assertTrue(np.allclose(arr(env, "xh"),
                                    [[2, 0], [0, 2]]))
        env = run("[xs,ys,xh,xe]=scatterhist([0 1],[0 1],"
                  "'NBins',2,'Kernel','on',"
                  "'Bandwidth',[0.5;0.5])")
        centers = np.array([0.25, 0.75])
        want = np.array([
            sum(math.exp(-0.5 * ((c - v) / 0.5) ** 2)
                for v in (0.0, 1.0))
            / (2 * 0.5 * math.sqrt(2 * math.pi))
            for c in centers])
        self.assertTrue(np.allclose(arr(env, "xh")[0], want))

    def test_andrewsplot_series_and_quantile(self):
        env = run("[t,curves,gidx,labels]=andrewsplot("
                  "[2 3 4 5 6])")
        t = col(env, "t")
        self.assertEqual(t.size, 101)
        want = (2 / math.sqrt(2) + 3 * np.sin(2 * math.pi * t)
                + 4 * np.cos(2 * math.pi * t)
                + 5 * np.sin(4 * math.pi * t)
                + 6 * np.cos(4 * math.pi * t))
        self.assertTrue(np.allclose(arr(env, "curves")[0], want,
                                    atol=1e-12))
        # Gholam: سطر NaN حذف و Standardize='on' میانگین صفر
        env = run("[t,curves]=andrewsplot([1 2;nan 3;3 4],"
                  "'Standardize','on')")
        self.assertEqual(arr(env, "curves").shape, (2, 101))
        # Gholam: چندک هر گروه سه منحنی: میانه و alpha و 1-alpha
        env = run("[t,curves,gidx,labels]=andrewsplot("
                  "[0;1;2;10],'Group',[1 1 1 2]',"
                  "'Quantile',0.25)")
        curves = arr(env, "curves")
        self.assertEqual(curves.shape, (6, 101))
        # Gholam: تک‌متغیر یعنی منحنی ثابت x/sqrt(2)
        self.assertTrue(np.allclose(curves[0], 1 / math.sqrt(2)))
        self.assertTrue(np.allclose(curves[1], 0.5 / math.sqrt(2)))
        self.assertTrue(np.allclose(curves[2], 1.5 / math.sqrt(2)))
        self.assertTrue(np.allclose(col(env, "gidx"),
                                    [1, 1, 1, 2, 2, 2]))
        env = run("[t,curves]=andrewsplot([1 2;3 5;4 9],"
                  "'Standardize','pca')")
        self.assertEqual(arr(env, "curves").shape, (3, 101))

    def test_glyphplot_star_face(self):
        env = run("[vals,angles,centers,kept]=glyphplot("
                  "[0 10;5 20;10 30])")
        self.assertTrue(np.allclose(arr(env, "vals"),
                                    [[0, 0], [0.5, 0.5], [1, 1]]))
        self.assertTrue(np.allclose(
            arr(env, "angles"),
            [[math.pi / 2, math.pi / 2 - math.pi]]))
        self.assertTrue(np.allclose(col(env, "kept"), [1, 2, 3]))
        # Gholam: مشاهدهٔ NaN‌دار حذف و kept شماره‌اش را می‌گوید
        env = run("[vals,angles,centers,kept]=glyphplot("
                  "[0 1;nan 2;1 3],'Standardize','matrix')")
        self.assertTrue(np.allclose(col(env, "kept"), [1, 3]))
        self.assertTrue(np.allclose(arr(env, "vals"),
                                    [[0, 1 / 3], [1 / 3, 1]]))
        # Gholam: face با Features و حذف با صفر
        env = run("[vals,feat]=glyphplot([0 5 9;1 6 10],"
                  "'Glyph','face','Features',[3 0 17])")
        self.assertTrue(np.allclose(arr(env, "feat"),
                                    [[3, 0, 17]]))
        self.assertTrue(np.isnan(arr(env, "vals")[0, 1]))
        env = run("[vals,angles,centers]=glyphplot([1 2;3 4],"
                  "'Grid',[1 2])")
        self.assertTrue(np.allclose(arr(env, "centers"),
                                    [[0, 0], [1, 0]]))

    def test_gplotmatrix_diagonal(self):
        env = run("[gidx,labels,dc,de]=gplotmatrix("
                  "[0 10;1 11;2 12;3 13],[],[1 1 2 2]')")
        self.assertTrue(np.allclose(col(env, "gidx"),
                                    [1, 1, 2, 2]))
        counts = env["dc"].data
        self.assertEqual(len(counts), 2)
        # Gholam: قطر pdfنرمال: مساحت هر سطر گروه یک است
        for cell in counts:
            mat = np.asarray(cell[0], dtype=float)
            self.assertEqual(mat.shape[0], 2)
        edges = np.asarray(env["de"].data[0][0], dtype=float)
        width = edges[0, 1] - edges[0, 0]
        mat = np.asarray(counts[0][0], dtype=float)
        self.assertTrue(np.allclose(mat.sum(axis=1) * width,
                                    [1, 1]))
        # Gholam: با Y قطر خالی و dispopt و نام‌ها اعتبارسنجی
        env = run("[gidx,labels,dc,de]=gplotmatrix("
                  "[1 2;3 4],[5;6],[1 2]','rb','ox',6,'off',"
                  "[],{'a','b'},{'c'})")
        self.assertEqual(env["dc"].data, [])
        env = run("[gidx,labels,dc,de]=gplotmatrix("
                  "[1 2;3 4],[],[1 2]',[],[],[],[],'none')")
        self.assertEqual(env["dc"].data, [])

    def test_normspec_probability(self):
        from scipy.stats import norm
        env = run("[p,x,y]=normspec([-1 1])")
        self.assertAlmostEqual(col(env, "p")[0],
                               norm.cdf(1) - norm.cdf(-1), places=14)
        self.assertAlmostEqual(col(env, "p")[0], 0.6826894921,
                               places=9)
        env = run("p=normspec([0 inf],1,2,'outside')")
        self.assertAlmostEqual(col(env, "p")[0],
                               norm.cdf((0 - 1) / 2), places=14)
        env = run("[p,x,y]=normspec([-inf 0])")
        self.assertAlmostEqual(col(env, "p")[0], 0.5, places=14)
        # Gholam: منحنی چگالی نرمال استاندارد در صفر
        env = run("[p,x,y]=normspec([-1 1],0,1)")
        xc, yc = col(env, "x"), col(env, "y")
        k = int(np.argmin(np.abs(xc)))
        self.assertAlmostEqual(
            yc[k], math.exp(-0.5 * xc[k] ** 2)
            / math.sqrt(2 * math.pi), places=12)

    def test_errors(self):
        for src in ("[N,c]=hist3([1 2 3])",
                    "[N,c]=hist3([1 2],[0 2])",
                    "[N,c]=hist3([1 2],{[1 0],[0]})",
                    "[x,y,g]=gscatter([1 2],[1],[1 2])",
                    "[x,y,g]=gscatter([1 2],[1 2],[1 2],'z')",
                    "[x,y,g]=gscatter([1 2],[1 2],[1 2],[],'q')",
                    "scatterhist([1 2],[1 2],'NBins',1)",
                    "scatterhist([1 2],[1 2],'Kernel','maybe')",
                    "scatterhist([1 2],[1 2],'Nope',1)",
                    "andrewsplot([1 2],'Quantile',1)",
                    "andrewsplot([1 2],'Standardize','z')",
                    "glyphplot([1 2],'Glyph','face',"
                    "'Features',[1 18])",
                    "glyphplot([1 2],'Grid',[1 1],'Centers',[0 0])",
                    "gplotmatrix([1 2],[3 4],[1 2]')",
                    "gplotmatrix([1 2],[],[1 2]',[],[],[],[],"
                    "'variable')",
                    "p=normspec([-inf inf])",
                    "p=normspec([2 1])",
                    "p=normspec([-1 1],0,0)",
                    "p=normspec([-1 1],0,1,'sideways')"):
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
