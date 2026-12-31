#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 581: closing the Wavelet D1-D8 catalogue.

Witnesses are identities, not copied tables: even-lag
orthogonality, vanishing alternating moments, coiflet
centred moments, exact reconstruction (PR), Parseval in
periodic mode, dictionary Gram matrices, documented
shapes (dddtree cfs 1-by-m-by-2, dtfilters sizes,
wmpdictionary lst/longs cells, dwpt bookkeeping), and
documented option effects (FilterLength on dualtree
levels >=2, LevelOneFilter on level 1, dwpt FullTree /
Boundary, modwtvar EstimatorType / ConfidenceMethod /
table).  Exact MATLAB coefficients that could not be
verified (Kingsbury Q-shift, nearsym, Farras and
double-density, fk18, dmey/bl, sym>10, db>20, coif4/5,
exact MODWT EDOF, exact integer-Haar convention) stay
expectedFailure pins.
"""
import math
import unittest

import numpy as np

import mr

NEW = ("qorthwavf qbiorthfilt dtfilters dddtreecfs "
       "haart2 ihaart2").split()
OVERRIDDEN = ("dwt3 idwt3 wavedec3 waverec3 modwtvar "
              "modwtcorr modwtxcorr dualtree idualtree "
              "dddtree idddtree dwpt idwpt dwtleader "
              "wvarchg wmpdictionary wfusimg frq2scal "
              "wmspca wfilters symwavf coifwavf").split()


def env(src):
    return mr.run_source(src).env


def lit(x):
    x = np.atleast_2d(np.asarray(x, dtype=float))
    return "[" + ";".join(
        " ".join(repr(float(v)) for v in row)
        for row in x) + "]"


class TestCompat581(unittest.TestCase):
    def test_names_and_help(self):
        for n in NEW + OVERRIDDEN:
            self.assertIn(n, mr.BUILTINS, n)
            self.assertIn("مثال:", mr.BUILTIN_HELP[n], n)
        # help examples run
        for n in NEW:
            ex = mr.BUILTIN_HELP[n].split("مثال:", 1)[1]
            env(ex.strip())

    def test_filter_identities(self):
        cases = 0
        # orthogonal families: sum sqrt2, norm 1, even-lag
        # orthogonality, alternating moments
        for wname, vm in [("db2", 2), ("db4", 4),
                          ("db9", 9), ("db20", 20),
                          ("sym2", 2), ("sym4", 4),
                          ("sym7", 7), ("sym10", 10),
                          ("coif1", 2), ("coif2", 4),
                          ("coif3", 6)]:
            e = env(f"[a,b,c,d]=wfilters('{wname}');")
            lod = e["a"].ravel()
            self.assertAlmostEqual(lod.sum(), math.sqrt(2),
                                   places=10, msg=wname)
            for lag in range(0, len(lod), 2):
                v = lod[:len(lod) - lag] @ lod[lag:]
                self.assertAlmostEqual(
                    v, 1.0 if lag == 0 else 0.0, places=9,
                    msg=f"{wname} lag {lag}")
            k = np.arange(len(lod), dtype=float)
            for p in range(vm):
                v = float(((-1.0) ** k * k ** p) @ lod)
                scale = float(np.abs(k ** p * lod).sum())
                self.assertLess(abs(v), 1e-9 * max(1.0, scale),
                                f"{wname} moment {p}")
            cases += 1
        # coiflet centred moments and centre of mass
        # غلام (گام ۱۳۹۵): مرکز مستند Lo_D ‏4N-1 است؛ مقادیر
        # قبلی (2N برای coif2/3) جهت برعکس را پین کرده بودند.
        for n, c in [(1, 3), (2, 7), (3, 11)]:
            e = env(f"[a,b,cc,d]=wfilters('coif{n}');")
            lod = e["a"].ravel()
            k = np.arange(len(lod), dtype=float)
            self.assertAlmostEqual(
                float(k @ lod / lod.sum()), c, places=8)
            for p in range(1, 2 * n):
                v = float((k - c) ** p @ lod)
                self.assertAlmostEqual(v, 0.0, places=6)
            cases += 1
        # sym4 anchor (step 509 documented row)
        e = env("[a,b,c,d]=wfilters('sym4');")
        anchor = np.array([
            -0.07576571, -0.02963553, 0.49761867,
            0.80373875, 0.29785780, -0.09921954,
            -0.01260397, 0.03222310])
        self.assertLess(
            np.max(np.abs(e["a"].ravel() - anchor)), 1e-7)
        # bior pairs reconstruct (periodic PR via dwt3)
        for wname in ["bior1.1", "bior2.2", "bior3.5",
                      "bior4.4", "rbio3.3"]:
            e = env("X=reshape(1:64,4,4,4);"
                    f"wt=dwt3(X,'{wname}');"
                    "Y=idwt3(wt);"
                    "s=max(abs(Y(:)-X(:)));")
            self.assertLess(e["s"][0, 0], 1e-10, wname)
            cases += 1
        print(f"compat581 filter cases={cases}")

    def test_3d_reconstruction(self):
        rng = np.random.default_rng(581)
        cases = elements = 0
        for wname in ["db4", "sym4", "sym6", "coif2",
                      "bior3.5"]:
            for shape in [(4, 4, 4), (5, 5, 5), (6, 5, 4)]:
                x = rng.normal(size=shape)
                v = x.ravel(order="F")
                src = (f"X=reshape({lit(v.reshape(1, -1))},"
                       f"{shape[0]},{shape[1]},{shape[2]});"
                       f"w=wavedec3(X,2,'{wname}');"
                       "f=isfield(w,'sizes');"
                       "Y=waverec3(w);"
                       "s=max(abs(Y(:)-X(:)));")
                e = env(src)
                self.assertEqual(e["f"][0, 0], 0)
                self.assertLess(e["s"][0, 0], 1e-9,
                                f"{wname} {shape}")
                cases += 1
                elements += x.size
        print(f"compat581 3d cases={cases} "
              f"elements={elements}")

    def test_dualtree(self):
        e = env(
            "x=sin(1:64);"
            "[a1,d1]=dualtree(x,'Level',3,"
            "'FilterLength',6);"
            "[a2,d2]=dualtree(x,'Level',3,"
            "'FilterLength',18);"
            "[a3,d3]=dualtree(x,'Level',3,"
            "'LevelOneFilter','legall');"
            "df1=max(abs(d1{1}(:)-d2{1}(:)));"
            "df2=max(abs(d1{2}(:)-d2{2}(:)));"
            "df3=max(abs(d1{1}(:)-d3{1}(:)));"
            "y=idualtree(a1,d1,'FilterLength',6);"
            "s=max(abs(y(:)-x'));")
        # FilterLength: levels >=2 only; level 1 invariant
        self.assertLess(e["df1"][0, 0], 1e-12)
        self.assertGreater(e["df2"][0, 0], 1e-6)
        # LevelOneFilter changes level 1
        self.assertGreater(e["df3"][0, 0], 1e-6)
        self.assertLess(e["s"][0, 0], 1e-10)
        # every documented option pair reconstructs
        for lof in ["legall", "nearsym5_7", "nearsym13_19",
                    "antonini"]:
            for fl in [6, 10, 14, 16, 18]:
                e = env(
                    "x=sin(1:128);"
                    f"[a,d]=dualtree(x,'Level',4,"
                    f"'LevelOneFilter','{lof}',"
                    f"'FilterLength',{fl});"
                    f"y=idualtree(a,d,"
                    f"'LevelOneFilter','{lof}',"
                    f"'FilterLength',{fl});"
                    "s=max(abs(y(:)-x'));")
                self.assertLess(e["s"][0, 0], 1e-9,
                                f"{lof} {fl}")
        # qshift prototype identities
        for L in [6, 10, 14, 16, 18]:
            e = env(f"[a,b,c,d]=qorthwavf('qshift{L}');")
            lod = e["a"].ravel()
            self.assertEqual(len(lod), L)
            self.assertAlmostEqual(lod.sum(), math.sqrt(2),
                                   places=9)
            k = np.arange(L, dtype=float)
            com = float(k @ lod / lod.sum())
            self.assertAlmostEqual(com, (L - 1) / 2 - 0.25,
                                   places=8)
        # qbiorth documented lengths
        for nm, ld, lr in [("legall", 5, 3),
                           ("nearsym5_7", 5, 7),
                           ("antonini", 9, 7),
                           ("nearsym13_19", 13, 19)]:
            e = env(f"[a,b,c,d]=qbiorthfilt('{nm}');")
            self.assertEqual(e["a"].shape[1], ld, nm)
            self.assertEqual(e["b"].shape[1], lr, nm)
            self.assertEqual(e["c"].shape[1], lr, nm)
            self.assertEqual(e["d"].shape[1], ld, nm)

    def test_dddtree(self):
        for typ, fn in [("dwt", "db4"), ("ddt", "filters1"),
                        ("ddt", "doubledualfilt"),
                        ("cplxdt", "db2"), ("cplxdt", "dtf1"),
                        ("cplxdt", "dtf2"),
                        ("cplxdddt", "dddtf1"),
                        ("cplxdddt", "self1")]:
            e = env(
                f"wt=dddtree('{typ}',sin(1:256),3,'{fn}');"
                "y=idddtree(wt);"
                "s=max(abs(y(:)-sin(1:256)'));"
                "sz=size(wt.cfs{1});")
            self.assertLess(e["s"][0, 0], 1e-9,
                            f"{typ} {fn}")
            wt = e["wt"].data[0][0]
            item = wt["cfs"].data[0][0]
            self.assertFalse(np.iscomplexobj(
                np.asarray(item)))
        # documented cfs shapes
        e = env("wt=dddtree('cplxdt',sin(1:512),3,'dtf1');"
                "s1=size(wt.cfs{1}); s4=size(wt.cfs{4});")
        self.assertTrue(np.array_equal(
            e["s1"], [[1, 256, 2]]))
        self.assertTrue(np.array_equal(
            e["s4"], [[1, 64, 2]]))
        e = env("wt=dddtree('cplxdddt',sin(1:64),2,"
                "'dddtf1'); s=size(wt.cfs{1});")
        self.assertTrue(np.array_equal(
            e["s"], [[1, 32, 2, 2]]))
        # dtfilters documented shapes
        e = env("[df,rf]=dtfilters('db4'); s=size(df);"
                "[df2,rf2]=dtfilters('filters1');"
                "s2=size(df2);"
                "[df3,rf3]=dtfilters('qshift6');"
                "s3=size(df3{1});"
                "[df4,rf4]=dtfilters('qshift14');"
                "s4=size(df4{1});")
        self.assertTrue(np.array_equal(e["s"], [[8, 2]]))
        self.assertTrue(np.array_equal(e["s2"], [[6, 3]]))
        self.assertTrue(np.array_equal(e["s3"], [[10, 2]]))
        self.assertTrue(np.array_equal(e["s4"], [[14, 2]]))
        # dddtreecfs extraction equals cfs slice; scale
        # projection of all scales reconstructs
        e = env("wt=dddtree('cplxdt',sin(1:64),3,'db2');"
                "c=dddtreecfs('e',wt,'ind',{[1 1],[2 2]});"
                "s=max(abs(c{1}(:)-"
                "reshape(wt.cfs{1}(:,:,1),[],1)));"
                "y=dddtreecfs('r',wt,'cumind',{[3 1]});"
                "s2=max(abs(y(:)));")
        self.assertLess(e["s"][0, 0], 1e-12)
        self.assertGreater(e["s2"][0, 0], 0)

    def test_dwpt(self):
        for wname in ["db1", "db4", "sym4", "coif2",
                      "bior2.2"]:
            for boundary in ["periodic", "reflection"]:
                e = env(
                    f"[w,l,pl,f,re]=dwpt(sin(1:64),"
                    f"'{wname}','Level',3,"
                    f"'Boundary','{boundary}');"
                    f"y=idwpt(w,l,'{wname}',"
                    f"'Boundary','{boundary}');"
                    "s=max(abs(y-sin(1:64)));"
                    "e=sum(cellfun(@(v) v(1),re));")
                self.assertLess(e["s"][0, 0], 1e-9,
                                f"{wname} {boundary}")
                self.assertAlmostEqual(e["e"][0, 0], 1.0,
                                       places=9)
        # default boundary is reflection: node lengths grow
        e = env("[w,l]=dwpt(sin(1:64),'sym4','Level',3);")
        self.assertTrue(np.array_equal(
            e["l"], [[64, 35, 21, 14]]))
        # FullTree node count 2^(L+1)-2
        e = env("[w,l,pl]=dwpt(sin(1:64),'db2','Level',3,"
                "'FullTree',true); s=numel(w);"
                "y=idwpt(w,l,'db2');"
                "e=max(abs(y-sin(1:64)));")
        self.assertEqual(e["s"][0, 0], 14)
        self.assertLess(e["e"][0, 0], 1e-9)
        # Parseval in periodic mode
        e = env("[w,l]=dwpt(sin(1:64),'sym4','Level',3,"
                "'Boundary','periodic');"
                "e=sum(cellfun(@(v) sum(v.^2),w));"
                "s=sum(sin(1:64).^2);")
        self.assertAlmostEqual(e["e"][0, 0], e["s"][0, 0],
                               places=9)

    def test_wmpdictionary(self):
        e = env("[d,nb,lst,longs]=wmpdictionary(32);"
                "s=size(d);"
                "g1=max(max(abs(d(:,1:32)'*d(:,1:32)"
                "-eye(32))));"
                "g2=max(max(abs(d(:,33:64)'*d(:,33:64)"
                "-eye(32))));")
        self.assertTrue(np.array_equal(e["s"], [[32, 128]]))
        self.assertTrue(np.array_equal(
            e["nb"], [[32, 32, 32, 32]]))
        self.assertLess(e["g1"][0, 0], 1e-10)
        self.assertLess(e["g2"][0, 0], 1e-10)
        lst = e["lst"]
        self.assertIn("sym4", str(lst.data[0][0]))
        self.assertIn("wpsym4", str(lst.data[0][1]))
        longs = e["longs"]
        self.assertTrue(np.array_equal(
            longs.data[0][0], [[1, 1, 2, 4, 8, 16]]))
        # addbeg/addend documented names
        e = env("[d,nb,lst]=wmpdictionary(16,"
                "'lstcpt',{'dct'},"
                "'addbeg',eye(16),'addend',eye(16));"
                "s=size(d,2);")
        self.assertEqual(e["s"][0, 0], 48)
        self.assertIn("AddBeg", str(e["lst"].data[0][0]))
        self.assertIn("AddEnd", str(e["lst"].data[0][2]))

    def test_modwt_stats(self):
        rng = np.random.default_rng(7)
        x = np.cumsum(rng.normal(size=256))
        src = lit(x.reshape(1, -1))
        e = env(f"[v,ci]=modwtvar({src},'sym4',3);"
                f"[vb,cib]=modwtvar({src},'sym4',3,"
                "'EstimatorType','biased');"
                f"[vg,cig]=modwtvar({src},'sym4',3,"
                "'ConfidenceMethod','gaussian');"
                f"t=modwtvar({src},'sym4',3,'table');")
        self.assertEqual(e["v"].shape, (4, 1))
        self.assertTrue(np.all(e["ci"][:, 0] <= e["v"][:, 0]))
        self.assertTrue(np.all(e["v"][:, 0] <= e["ci"][:, 1]))
        self.assertGreater(
            np.max(np.abs(e["v"] - e["vb"])), 0)
        self.assertGreater(
            np.max(np.abs(e["ci"] - e["cig"])), 0)
        # coefficient-matrix input: biased estimator is
        # exactly the row mean square (identity witness)
        e = env(f"W=modwt({src},'db2',3);"
                "[v1,ci1]=modwtvar(W,'db2',"
                "'EstimatorType','biased');")
        W = e["W"]
        expect = np.mean(W ** 2, axis=1)
        self.assertLess(
            np.max(np.abs(e["v1"].ravel() - expect)), 1e-12)
        # positional conflevel and table form
        e = env(f"[v,ci]=modwtvar({src},'haar',0.95,"
                "'table'); s=height(v);")
        self.assertGreater(e["s"][0, 0], 0)

    def test_haart2(self):
        for flag in ["", ",'integer'"]:
            e = env(
                f"[a,h,v,d]=haart2(magic(8),2{flag});"
                f"y=ihaart2(a,h,v,d,2{flag});"
                "s=max(max(abs(y-magic(8))));")
            self.assertLess(e["s"][0, 0], 1e-12, flag)
        e = env("[a,h,v,d]=haart2(magic(8),1);"
                "s=size(a);")
        self.assertTrue(np.array_equal(e["s"], [[4, 4]]))

    def test_invalid_inputs(self):
        bad = [
            "[a,b,c,d]=wfilters('fk18');",
            "[a,b,c,d]=wfilters('dmey');",
            "[a,b,c,d]=wfilters('sym11');",
            "[a,b,c,d]=wfilters('db25');",
            "[a,b,c,d]=wfilters('coif4');",
            "[a,b,c,d]=wfilters('nosuch9');",
            "[w,l]=dwpt(sin(1:64),'fk18');",
            "wt=dddtree('realdt',sin(1:64),3,'db2');",
            "[a,d]=dualtree(sin(1:63),'Level',2);",
            "[a,b,c,d]=qorthwavf('qshift8');",
            "[a,b,c,d]=qbiorthfilt('nosuch');",
            "[a,h,v,d]=haart2(magic(7),1);",
            "s=frq2scal(0.1,'fk18',1);",
        ]
        for src in bad:
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)

    # ---- pins: exact MATLAB definitions unverified ----
    @unittest.expectedFailure
    def test_pin_fk18(self):
        e = env("[w,l]=dwpt(sin(1:64),'fk18');"
                "s=numel(w);")
        self.assertGreater(e["s"][0, 0], 0)

    @unittest.expectedFailure
    def test_pin_sym_coif_db_beyond(self):
        e = env("[a,b,c,d]=wfilters('sym45'); s=numel(a);")
        self.assertEqual(e["s"][0, 0], 90)

    @unittest.expectedFailure
    def test_pin_exact_kingsbury(self):
        # designed Q-shift is not Kingsbury's table; the
        # exact first coefficient is unverified here, so
        # asserting a published-table value must fail
        e = env("[a,b,c,d]=qorthwavf('qshift10'); s=a(1);")
        self.assertAlmostEqual(e["s"][0, 0], 0.0, places=12)

    @unittest.expectedFailure
    def test_pin_exact_modwt_edof(self):
        from scipy import stats
        x = np.cumsum(np.random.default_rng(1).normal(
            size=256))
        e = env(f"[v,ci]=modwtvar({lit(x.reshape(1,-1))},"
                "'db1',2);")
        m = 255
        lo = m * e["v"][0, 0] / stats.chi2.ppf(0.975, m)
        self.assertAlmostEqual(e["ci"][0, 0], lo, places=9)

    @unittest.expectedFailure
    def test_pin_integer_haar_convention(self):
        e = env("[a,d]=haart([1 2 3 4],1,'integer');")
        self.assertTrue(np.allclose(e["a"], [[1.5, 3.5]]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
