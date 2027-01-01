#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1514 guard: anovan general regression engine.

Witnesses are the MathWorks three-way example values and
hand/SciPy-computed values for unbalanced, continuous,
nested, random and full models (each stated beside its
test). The engine must not be a balanced-SS patch: cell
groups, name-value options, a column p, the fourth terms
output, Singular? in tbl, and stats coeffs/coeffnames/
vars/resid/df/s (plus ems/denom/rtnames/varest/varci with
random effects) are all pinned here.
"""
import unittest

import numpy as np
from scipy import stats as st

import mr


def run(src):
    return mr.run_source(src).env


def tbl_rows(env):
    # غلام (گام ۱۵۱۴): سطرهای tbl به دیکشنری نام->مقادیر
    # عددی بدل می‌شوند تا چک‌ها خوانا بمانند.
    data = env["tbl"].data
    rows = {}
    for row in data[1:]:
        rows[row[0]] = [float(c[0, 0]) if isinstance(c, np.ndarray)
                        else c for c in row[1:]]
    return data[0], rows


BASE = ("y=[52.7;57.5;45.9;44.5;53.0;57.0;45.9;44.0]; "
        "g1=[1;2;1;2;1;2;1;2]; g2=[1;1;2;2;1;1;2;2]; "
        "g3=[1;1;1;1;2;2;2;2]; ")


class Test1514(unittest.TestCase):
    def test_default_linear_mathworks(self):
        # غلام: پیش‌فرض linear است، p ستونی؛ عددها مثال
        # MathWorks و محاسبهٔ مستقل رگرسیونی‌اند.
        env = run(BASE + "[p,tbl,st,tm]=anovan(y,{g1,g2,g3});")
        self.assertEqual(env["p"].shape, (3, 1))
        np.testing.assert_allclose(
            env["p"].ravel(),
            [0.41742806042375397, 0.0028036581866034533,
             0.9140086935079145], rtol=1e-9, atol=1e-12)
        header, rows = tbl_rows(env)
        self.assertEqual(header, ["Source", "SS", "df", "MS",
                                  "Singular?", "F", "Prob>F"])
        self.assertAlmostEqual(rows["Error"][0], 18.535,
                               places=9)
        self.assertEqual(rows["Error"][1], 4)
        np.testing.assert_array_equal(
            env["tm"], [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
        stats = env["st"].data[0][0]
        # غلام: ضرایب کدگذاری اثر؛ سطح آخر اثرش منفی جمع
        # بقیه است و g3 مرتب‌شده june پیش از may می‌آید،
        # این‌جا g3 عددی است پس ستون سطح ۱ است.
        np.testing.assert_allclose(
            stats["coeffs"].ravel(),
            [50.0625, -0.6875, 4.9875, 0.0875], atol=1e-12)
        self.assertEqual(
            [r[0] for r in stats["coeffnames"].data],
            ["Intercept", "X1=1", "X2=1", "X3=1"])
        np.testing.assert_allclose(
            stats["vars"],
            [[1, 1, 1], [2, 1, 1], [1, 2, 1], [2, 2, 1],
             [1, 1, 2], [2, 1, 2], [1, 2, 2], [2, 2, 2]])
        self.assertAlmostEqual(
            float(np.sum(stats["resid"] ** 2)), 18.535,
            places=9)
        self.assertEqual(float(stats["df"][0, 0]), 4)
        self.assertAlmostEqual(float(stats["s"][0, 0]),
                               np.sqrt(18.535 / 4), places=12)

    def test_string_cell_factors_and_varnames(self):
        # غلام: عامل رشته‌ای/سلولی و varnames و display؛
        # همان عددهای مثال MathWorks باید برگردد.
        env = run(
            "y=[52.7;57.5;45.9;44.5;53.0;57.0;45.9;44.0]; "
            "g1=[1;2;1;2;1;2;1;2]; "
            "g2={'hi';'hi';'lo';'lo';'hi';'hi';'lo';'lo'}; "
            "g3=[\"may\";\"may\";\"may\";\"may\";"
            "\"june\";\"june\";\"june\";\"june\"]; "
            "[p,tbl,st]=anovan(y,{g1,g2,g3},'display','off',"
            "'varnames',{'g1','g2','g3'});")
        np.testing.assert_allclose(
            env["p"].ravel(),
            [0.41742806042375397, 0.0028036581866034533,
             0.9140086935079145], rtol=1e-9, atol=1e-12)
        self.assertEqual([r[0] for r in env["tbl"].data[1:]],
                         ["g1", "g2", "g3", "Error", "Total"])

    def test_interaction_and_terms_matrix(self):
        # غلام: interaction شش جمله و terms ماتریسی سه جمله؛
        # SSE و df از محاسبهٔ مستقل شاهدند.
        env = run(BASE + "[p,tbl,st,tm]=anovan(y,{g1,g2,g3},"
                  "'model','interaction');")
        np.testing.assert_allclose(
            env["p"].ravel(),
            [0.034690338467950395, 0.00478652463342893,
             0.2577621168182985, 0.015780728293321864,
             0.1443846310212869, 0.5], rtol=1e-8, atol=1e-12)
        _header, rows = tbl_rows(env)
        self.assertAlmostEqual(rows["Error"][0], 0.01125,
                               places=10)
        self.assertEqual(rows["Error"][1], 1)
        self.assertEqual(
            [r[0] for r in env["tbl"].data[1:-2]],
            ["X1", "X2", "X3", "X1*X2", "X1*X3", "X2*X3"])
        env = run(BASE + "[p,tbl,st,tm]=anovan(y,{g1,g2,g3},"
                  "'model',[0 1 0;0 0 1;0 1 1]);")
        np.testing.assert_allclose(
            env["p"].ravel(),
            [0.00394508792038603, 0.9215756191990107,
             0.966326835904198], rtol=1e-8, atol=1e-12)
        _header, rows = tbl_rows(env)
        self.assertAlmostEqual(rows["Error"][0], 22.305,
                               places=9)
        self.assertEqual(rows["Error"][1], 4)
        np.testing.assert_array_equal(
            env["tm"], [[0, 1, 0], [0, 0, 1], [0, 1, 1]])
        # غلام: model عددی ۲ همان interaction است.
        env2 = run(BASE + "[p,tbl]=anovan(y,{g1,g2,g3},"
                   "'model',2);")
        env3 = run(BASE + "[p,tbl]=anovan(y,{g1,g2,g3},"
                   "'model','interaction');")
        np.testing.assert_allclose(env2["p"], env3["p"],
                                   rtol=1e-12, atol=1e-15)

    def test_unbalanced_and_sstype(self):
        # غلام: طرح نامتوازن Type III شاهد دارد؛ Type I
        # ترتیبی و Type II تنظیم‌شده با RSSهای دستی چک می‌شوند.
        src = ("y=[1;2;3;10;11;20]; "
               "G=[1 1;1 1;1 2;2 1;2 2;2 2]; ")
        env = run(src + "[p,tbl]=anovan(y,G);")
        np.testing.assert_allclose(
            env["p"].ravel(),
            [0.053919067503204694, 0.37943514007508544],
            rtol=1e-9, atol=1e-12)
        env = run(src + "[p,tbl]=anovan(y,G,"
                  "'model','interaction');")
        np.testing.assert_allclose(
            env["p"].ravel(),
            [0.11574048288015512, 0.46625500383588375,
             0.6607244281280115], rtol=1e-9, atol=1e-12)
        _header, rows = tbl_rows(env)
        self.assertAlmostEqual(rows["Error"][0], 41.0,
                               places=9)
        self.assertEqual(rows["Error"][1], 2)
        # غلام: SS نوع ۱ از RSS مدل‌های ترتیبی دستی:
        # RSS(0)=266.833، RSS(A)=62.667، RSS(A,B)=46.333،
        # RSS(full)=41 و MSE=20.5.
        env = run(src + "[p,tbl]=anovan(y,G,"
                  "'model','interaction','sstype',1);")
        _header, rows = tbl_rows(env)
        np.testing.assert_allclose(
            [rows["X1"][0], rows["X2"][0], rows["X1*X2"][0]],
            [204.16666666666666, 16.333333333333336,
             5.333333333333329], rtol=1e-10, atol=1e-10)
        np.testing.assert_allclose(
            env["p"].ravel(),
            st.f.sf(np.array([204.16666666666666,
                              16.333333333333336,
                              5.333333333333329]) / 20.5, 1, 2),
            rtol=1e-9, atol=1e-12)
        for sstype in ("2", "'h'"):
            env = run(src + "[p,tbl]=anovan(y,G,"
                      f"'model','interaction','sstype',{sstype});")
            _header, rows = tbl_rows(env)
            np.testing.assert_allclose(
                [rows["X1"][0], rows["X2"][0]],
                [147.0, 16.333333333333343],
                rtol=1e-10, atol=1e-10)

    def test_continuous(self):
        # غلام: پیوسته مرکز‌شده است؛ شیب ۲ و عرض از مبدأ در
        # میانگین x، و p و RSS شاهدند.
        env = run(
            "y=[1.1;2.9;5.1;6.9;3.9;6.1;7.9;10.1]; "
            "A=[1;1;1;1;2;2;2;2]; x=[0;1;2;3;0;1;2;3]; "
            "[p,tbl,st]=anovan(y,{A,x},'continuous',2,"
            "'varnames',{'A','x'});")
        np.testing.assert_allclose(
            env["p"].ravel(),
            [4.4288940538280106e-07, 6.047757626601218e-08],
            rtol=1e-8, atol=0)
        _header, rows = tbl_rows(env)
        self.assertAlmostEqual(rows["Error"][0], 0.08,
                               places=10)
        self.assertEqual(rows["Error"][1], 5)
        stats = env["st"].data[0][0]
        np.testing.assert_allclose(
            stats["coeffs"].ravel(), [5.5, -1.5, 2.0],
            atol=1e-12)
        self.assertEqual(
            [r[0] for r in stats["coeffnames"].data],
            ["Intercept", "A=1", "x"])

    def test_continuous_sstype_h_vs_2(self):
        # غلام: در sstype=2 جملهٔ صرفاً پیوسته با متقابلش هم
        # تنظیم می‌شود و در 'h' فقط با پایین‌ترها؛ هر دو SS
        # از RSS رگرسیون صریح این‌جا بازساخته می‌شوند.
        y = np.array([1.1, 2.9, 5.1, 6.9, 3.9, 6.1, 10.1])
        a = np.array([1, 1, 1, 1, -1, -1, -1], dtype=float)
        x = np.array([0, 1, 2, 3, 0, 1, 3], dtype=float)
        xc = x - x.mean()

        def rss(cols):
            X = np.column_stack([np.ones(len(y))] + cols)
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
            return float(np.sum((y - X @ beta) ** 2))

        ss_h = rss([a]) - rss([a, xc])
        ss_2 = rss([a, a * xc]) - rss([a, xc, a * xc])
        self.assertGreater(abs(ss_h - ss_2), 1e-3)
        src = ("y=[1.1;2.9;5.1;6.9;3.9;6.1;10.1]; "
               "A=[1;1;1;1;2;2;2]; x=[0;1;2;3;0;1;3]; ")
        for sstype, want in (("'h'", ss_h), ("2", ss_2)):
            env = run(src + "[p,tbl]=anovan(y,{A,x},"
                      "'continuous',2,'model','interaction',"
                      f"'sstype',{sstype});")
            _header, rows = tbl_rows(env)
            self.assertAlmostEqual(rows["X2"][0], want,
                                   places=9)

    def test_nested(self):
        # غلام: School درون District درجهٔ آزادی ۲ دارد،
        # نه ۳؛ SSها ۲۴۳ و ۳۰ و خطا ۸ با df ۸ شاهدند.
        env = run(
            "y=[9;10;11;13;14;15;19;20;21;21;22;23]; "
            "D=[1;1;1;1;1;1;2;2;2;2;2;2]; "
            "S=[1;1;1;2;2;2;3;3;3;4;4;4]; "
            "[p,tbl,st]=anovan(y,{D,S},'nested',[0 0;1 0],"
            "'varnames',{'District','School'});")
        np.testing.assert_allclose(
            env["p"].ravel(),
            [2.8584881453633355e-07, 0.001964380261047719],
            rtol=1e-8, atol=0)
        _header, rows = tbl_rows(env)
        self.assertAlmostEqual(rows["District"][0], 243.0,
                               places=9)
        self.assertAlmostEqual(
            rows["School(District)"][0], 30.0, places=9)
        self.assertEqual(rows["School(District)"][1], 2)
        self.assertAlmostEqual(rows["Error"][0], 8.0,
                               places=9)
        self.assertEqual(rows["Error"][1], 8)
        stats = env["st"].data[0][0]
        np.testing.assert_allclose(
            stats["coeffs"].ravel(), [16.5, -4.5, -2.0, -1.0],
            atol=1e-12)
        self.assertEqual(
            [r[0] for r in stats["coeffnames"].data],
            ["Intercept", "District=1",
             "School=1(District=1)", "School=3(District=2)"])

    def test_random(self):
        # غلام: مخرج F اثر A و B میانگین مربع متقابل است،
        # نه خطا؛ varest و بازهٔ واریانس خطا شاهدند.
        src = ("y=[9;10;11;11;12;13;13;14;15;14;15;16;"
               "19;20;21;23;24;25]; "
               "A=[1;1;1;1;1;1;2;2;2;2;2;2;3;3;3;3;3;3]; "
               "B=[1;1;1;2;2;2;1;1;1;2;2;2;1;1;1;2;2;2]; ")
        env = run(src + "[p,tbl,st]=anovan(y,{A,B},"
                  "'model','interaction','random',1);")
        np.testing.assert_allclose(
            env["p"].ravel(),
            [0.018134715025906735, 0.1180828965829865,
             0.06346961596914329], rtol=1e-8, atol=1e-12)
        header, rows = tbl_rows(env)
        self.assertEqual(
            header[7:], ["Type", "Expected MS", "MS denom",
                         "d.f. denom", "Denom. defn.",
                         "Var. est.", "Var. lower bnd",
                         "Var. upper bnd"])
        self.assertEqual(rows["X1"][6], "random")
        self.assertEqual(rows["X2"][6], "fixed")
        stats = env["st"].data[0][0]
        np.testing.assert_allclose(
            stats["ems"],
            [[6, 0, 3, 1], [0, 9, 3, 1], [0, 0, 3, 1],
             [0, 0, 0, 1]], atol=1e-10)
        np.testing.assert_allclose(
            stats["denom"], [[0, 1, 0], [0, 1, 0], [0, 0, 1]],
            atol=1e-10)
        self.assertEqual([r[0] for r in stats["rtnames"].data],
                         ["X1", "X1:X2", "Error"])
        self.assertEqual(
            [r[0] for r in stats["txtems"].data],
            ["6*V(X1)+3*V(X1:X2)+V(Error)",
             "9*Q(X2)+3*V(X1:X2)+V(Error)",
             "3*V(X1:X2)+V(Error)", "V(Error)"])
        self.assertEqual(
            [r[0] for r in stats["txtdenom"].data],
            ["MS(X1:X2)", "MS(X1:X2)", "MS(Error)"])
        np.testing.assert_allclose(
            stats["varest"].ravel(), [31.0, 5.0 / 6.0, 1.0],
            rtol=1e-10, atol=1e-12)
        np.testing.assert_allclose(
            stats["varci"][2], [0.5142123106551396,
                                2.7249264993029017],
            rtol=1e-9, atol=1e-12)
        env = run(src + "[p,tbl,st]=anovan(y,{A,B},"
                  "'model','interaction','random',1,"
                  "'alpha',0.01);")
        stats = env["st"].data[0][0]
        np.testing.assert_allclose(
            stats["varci"][2], [0.4240354783223983,
                                3.903932499998313],
            rtol=1e-9, atol=1e-12)

    def test_full_replicated(self):
        # غلام: full روی دادهٔ تکرارشده هفت جمله دارد؛
        # pها و SSE=4 و df=8 شاهدند.
        env = run(BASE + "y2=[y+0.5;y-0.5]; "
                  "[p,tbl,st]=anovan(y2,{[g1;g1],[g2;g2],"
                  "[g3;g3]},'model','full');")
        np.testing.assert_allclose(
            env["p"].ravel(),
            [0.00461516987396759, 2.691032244092786e-09,
             0.6339246470955514, 2.683872994279282e-05,
             0.38484905872058334, 0.8373090404542198,
             0.8373090404542103], rtol=1e-8, atol=1e-12)
        _header, rows = tbl_rows(env)
        self.assertAlmostEqual(rows["Error"][0], 4.0,
                               places=9)
        self.assertEqual(rows["Error"][1], 8)

    def test_singular_empty_cell_and_saturated(self):
        # غلام: خانهٔ خالی در Type III هر سه جمله را تکین
        # می‌کند (df صفر و p ناموجود) و مدل اشباع df خطای
        # صفر با p ناموجود می‌دهد، نه خطا.
        env = run("y=[1;2;3;4;5;6]; A=[1;1;1;2;2;2]; "
                  "B=[1;1;2;1;1;1]; [p,tbl]=anovan(y,{A,B},"
                  "'model','interaction');")
        self.assertTrue(np.all(np.isnan(env["p"])))
        _header, rows = tbl_rows(env)
        for name in ("X1", "X2", "X1*X2"):
            self.assertEqual(rows[name][1], 0)
            self.assertEqual(rows[name][3], 1)
        env = run("[p,tbl,st]=anovan([1;2;3;4],"
                  "{[1;1;2;2],[1;2;1;2]},'model','full');")
        self.assertTrue(np.all(np.isnan(env["p"])))
        _header, rows = tbl_rows(env)
        self.assertEqual(rows["Error"][1], 0)

    def test_nan_dropped_and_matrix_form(self):
        # غلام: NaN مشاهده را حذف می‌کند و صورت ماتریس عددی
        # موجود همان جواب سلولی را می‌دهد.
        env = run("[p,tbl,st]=anovan([1;2;nan;4;5;6],"
                  "{[1;1;2;2;1;2]});")
        self.assertEqual(env["st"].data[0][0]["vars"].shape,
                         (5, 1))
        env_cell = run(BASE + "[p,tbl]=anovan(y,{g1,g2,g3});")
        env_mat = run(BASE + "[p,tbl]=anovan(y,[g1 g2 g3]);")
        np.testing.assert_allclose(env_cell["p"], env_mat["p"],
                                   rtol=1e-12, atol=1e-15)

    def test_anova1_anova2_tbl_unchanged(self):
        # غلام: ستون Singular? فقط مال anovan است؛ جدول
        # anova1 و anova2 شش‌ستونی می‌ماند.
        for src in ("[p,tbl]=anova1([5 8 3;6 9 4;7 7 5;6 8 4]);",
                    "[p,tbl]=anova2([5 8 3;6 9 4;7 7 5;6 8 4]);"):
            env = run(src)
            self.assertEqual(env["tbl"].data[0],
                             ["Source", "SS", "df", "MS", "F",
                              "Prob>F"])

    def test_errors(self):
        # غلام: ورودی بد صریح رد می‌شود، نه با عدد ساختگی.
        bad = [
            "[p]=anovan([1;2;3],{[1;2]});",
            "[p]=anovan([1;2;3;4],{[1;1;2;2]},'model','bogus');",
            "[p]=anovan([1;2;3;4],{[1;1;2;2]},'model',[2]);",
            "[p]=anovan([1;2;3;4],{[1;1;2;2]},'sstype',4);",
            "[p]=anovan([1;2;3;4],{[1;1;2;2]},'alpha',2);",
            "[p]=anovan([1;2;3;4],{[1;1;2;2]},'random',2);",
            "[p]=anovan([1;2;3;4],{[1;1;2;2],[1;2;1;2]},"
            "'varnames',{'A'});",
            "[p]=anovan([1;2;3;4],{[1;1;2;2],[1;2;1;2]},"
            "'nested',[0 1;1 0]);",
            "[p]=anovan([1;2;3;4],{[1;1;2;2],[0;1;2;3]},"
            "'continuous',2,'nested',[0 0;1 0]);",
            "[p]=anovan([1;2;3;4],{[1;1;2;2]},'display','x');",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    unittest.main()
