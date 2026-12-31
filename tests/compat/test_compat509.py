#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 509 Wavelet defect closures (Lane 1, D1-D8
of step 506).

D1 half: bior/rbio documented pairs from the analytic CDF
construction (documented bior2.2 example reproduced exactly,
perfect reconstruction everywhere); sym/coif other orders and
fk stay unbuilt.  D2 half: documented three-output centfrq,
RECFREQ is the wavefun-grid FFT peak (morl 0.8125, db2 iter 8
-> 0.6667); the primary output stays the fine-grid value, so
the D2 pin stays expectedFailure.  D3 closed for wthcoef
semantics (P percent of lower coefficients zeroed, documented;
ceil rounding is the labelled guess).  D4 half: documented
bior4.4 default, real cycle spinning and SHIFTS; exact Bayes
posterior-median rule undocumented.  D5 half: documented
32 voices/octave and bump, wcoherence smoothing 12; exact
bump/morse parameters are guesses.  D6 half: cwtft mean field
and cell scales/wavelet, wavefun2 orientation by the matrix
convention.  D7 half: sequency rows, documented ascending
cfreq, relenergy; fk18 default stays unbuilt and the D7 pin
stays expectedFailure.  D8 half: 18 documented siblings built;
dtcwt undocumented and dualtree (Kingsbury coefficients
unsourced) stay unbuilt.
"""
import math
import unittest

import numpy as np

import mr

NEW = ("dbwavf symwavf coifwavf biorwavf rbiowavf ewt iewt "
       "liftwave lwt ilwt wpdec2 wprec2 wprec cwtft2 "
       "cmddenoise wscalogram wt iwt").split()
OVERRIDDEN = ("dwt idwt wavedec waverec dwt2 idwt2 wavedec2 "
              "waverec2 wfilters biorfilt swt iswt swt2 "
              "iswt2 wavefun centfrq scal2frq wavefun2 "
              "wthcoef wdenoise2 wsst iwsst wcoherence "
              "cwtft icwtft modwpt imodwpt "
              "modwptdetails").split()


def env(src):
    return mr.run_source(src).env


def arr(e, name):
    a = np.asarray(e[name])
    return a if np.iscomplexobj(a) else a.astype(float)


class TestCompat509(unittest.TestCase):
    def test_exist_new_and_overridden(self):
        names = NEW + OVERRIDDEN
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(names))
        e = env(src)
        self.assertEqual(
            [e[f"a{i}"][0, 0] for i in range(len(names))],
            [5] * len(names))
        self.assertEqual(len(NEW), 18)
        # undocumented / unsourced names stay absent
        e = env("a=exist('dtcwt'); b=exist('dualtree');")
        self.assertEqual([e["a"][0, 0], e["b"][0, 0]], [0, 0])

    def test_d1_bior_documented_example_and_pr(self):
        e = env("[RF,DF]=biorwavf('bior2.2');")
        np.testing.assert_allclose(
            arr(e, "RF").ravel(), [0.25, 0.5, 0.25],
            atol=1e-12)
        np.testing.assert_allclose(
            arr(e, "DF").ravel(),
            [-0.125, 0.25, 0.75, 0.25, -0.125], atol=1e-12)
        for wname in ("bior1.1", "bior1.3", "bior2.2",
                      "bior3.5", "bior4.4", "bior5.5",
                      "bior6.8", "rbio3.5", "db15"):
            e = env(
                "rng(7); x=randn(1,64);"
                f"swc=swt(x,2,'{wname}');"
                f"xr=iswt(swc,'{wname}');"
                "d=max(abs(xr-x));"
                f"[C,L]=wavedec(x,2,'{wname}');"
                f"yr=waverec(C,L,'{wname}');"
                "d2=max(abs(yr-x));")
            self.assertLess(e["d"][0, 0], 1e-10, wname)
            self.assertLess(e["d2"][0, 0], 1e-10, wname)
        e = env("[LoD,HiD,LoR,HiR]=wfilters('bior3.5');")
        self.assertAlmostEqual(arr(e, "LoD").sum(),
                               math.sqrt(2.0), places=10)
        self.assertAlmostEqual(arr(e, "LoR").sum(),
                               math.sqrt(2.0), places=10)
        self.assertEqual(arr(e, "LoD").shape, (1, 12))

    def test_d2_centfrq_recfreq_grid(self):
        e = env("[f,xv,rf]=centfrq('morl');"
                "[f2,xv2,rf2]=centfrq('db2',8);")
        self.assertAlmostEqual(e["rf"][0, 0], 0.8125,
                               places=12)
        self.assertAlmostEqual(e["rf2"][0, 0], 2.0 / 3.0,
                               places=12)
        # step 1358: documented grid FREQ, not analytic peak
        self.assertAlmostEqual(e["f"][0, 0], 0.8125,
                               places=12)

    def test_d3_wthcoef_percent_zeroed(self):
        e = env("[C,L]=wavedec([1 3 2 5 4 9 7 8 6 10],1,"
                "'haar');"
                "NC=wthcoef('d',C,L,1,50);"
                "nz=sum(abs(NC(end-4:end))>0);"
                "N0=wthcoef('d',C,L,1,0);"
                "nz0=sum(abs(N0(end-4:end))>0);"
                "N100=wthcoef('d',C,L,1,100);"
                "nz100=sum(abs(N100(end-4:end))>0);")
        self.assertEqual(e["nz"][0, 0], 2)
        self.assertEqual(e["nz0"][0, 0], 5)
        self.assertEqual(e["nz100"][0, 0], 0)

    def test_d4_wdenoise2_default_and_spinning(self):
        e = env("im=wdenoise2(magic(16),2,'Wavelet',"
                "'bior4.4');"
                "[a,b,c,S,SH]=wdenoise2(magic(16),"
                "'CycleSpinning',2);")
        self.assertEqual(arr(e, "im").shape, (16, 16))
        self.assertEqual(arr(e, "a").shape, (16, 16))
        self.assertEqual(arr(e, "SH").shape, (2, 9))
        # denoising witness: deterministic noisy fixture
        rng = np.random.default_rng(3)
        clean = np.outer(np.sin(np.linspace(0, 3, 32)),
                         np.cos(np.linspace(0, 2, 32))) * 10
        noisy = clean + rng.normal(0, 1.0, clean.shape)
        src = "X=[" + ";".join(
            " ".join(f"{v:.17g}" for v in row)
            for row in noisy) + "]; Y=wdenoise2(X);"
        e = env(src)
        err_noisy = np.mean((noisy - clean) ** 2)
        err_den = np.mean((arr(e, "Y") - clean) ** 2)
        self.assertLess(err_den, err_noisy)

    def test_d5_wsst_defaults_bump_coherence(self):
        e = env("[sst,f]=wsst(sin(0:0.05:20),20,'bump');"
                "[sst2,f2]=wsst(sin(0:0.05:20),20);"
                "xr=iwsst(sst2,f2);")
        # 32 voices/octave, floor(log2(401))-1 = 7 octaves
        self.assertEqual(arr(e, "sst").shape[0], 224)
        self.assertEqual(arr(e, "sst2").shape[0], 224)
        x = np.sin(np.arange(0, 20.0001, 0.05))
        xr = arr(e, "xr").ravel()
        self.assertGreater(
            np.corrcoef(x, xr)[0, 1], 0.99)
        e = env("x=sin(0:0.05:20);"
                "[wcoh,wcs,f,coi]=wcoherence(x,x,20);"
                "m=min(min(wcoh));")
        self.assertGreater(e["m"][0, 0], 0.999)

    def test_d6_cwtft_mean_wavefun2_orientation(self):
        e = env("cs=cwtft({sin(0:0.1:10)+3,0.1},'wavelet',"
                "{'morl',6},'scales',{1,0.25,20});"
                "m=cs.mean; xr=icwtft(cs); mm=mean(xr);")
        self.assertTrue(np.isfinite(e["m"][0, 0]))
        self.assertAlmostEqual(e["m"][0, 0], e["mm"][0, 0],
                               places=6)
        e = env("[phi,psi,x]=wavefun('db2',6);"
                "[s,w1,w2,w3,xy]=wavefun2('db2',6);")
        phi, psi = arr(e, "phi").ravel(), arr(e, "psi").ravel()
        np.testing.assert_allclose(
            arr(e, "w1"), np.outer(psi, phi), atol=1e-12)
        np.testing.assert_allclose(
            arr(e, "w2"), np.outer(phi, psi), atol=1e-12)
        np.testing.assert_allclose(
            arr(e, "s"), np.outer(phi, phi), atol=1e-12)

    def test_d7_modwpt_sequency_relenergy(self):
        e = env("rng(42); x=randn(1,64);"
                "[w,lev,cf,en,re]=modwpt(x,'sym4',3);"
                "xr=imodwpt(w,'sym4',3);"
                "d=max(abs(xr-x)); s=sum(re);")
        np.testing.assert_allclose(
            arr(e, "cf").ravel(),
            [(k + 0.5) / 16 for k in range(8)], atol=1e-12)
        self.assertAlmostEqual(e["s"][0, 0], 1.0, places=10)
        self.assertLess(e["d"][0, 0], 1e-9)

    def test_d8_siblings_witnesses(self):
        e = env("F=dbwavf('db4');")
        np.testing.assert_allclose(
            arr(e, "F").ravel(),
            [0.1629, 0.5055, 0.4461, -0.0198, -0.1323,
             0.0218, 0.0233, -0.0075], atol=5e-4)
        self.assertAlmostEqual(arr(e, "F").sum(), 1.0,
                               places=10)
        e = env("x=sin(0:0.1:20)+0.5*sin(0:0.31:62);"
                "[mra,cfs]=ewt(x); xr=iewt(mra);"
                "d=max(abs(xr-x));"
                "ec=sum(sum(cfs.^2)); ex=sum(x.^2);")
        self.assertLess(e["d"][0, 0], 0.05)
        # Parseval tight frame (documented identity)
        self.assertAlmostEqual(e["ec"][0, 0] / e["ex"][0, 0],
                               1.0, delta=0.05)
        for src, want in (
                ("[ca,cd]=lwt([1 2 3 4 5 6 7 8],'Level',2);"
                 "xr=ilwt(ca,cd);",
                 [1, 2, 3, 4, 5, 6, 7, 8]),
                ("[ca,cd]=lwt([1 2 3 4 5 6 7 8],'Wavelet',"
                 "'bior2.2','Level',2);"
                 "xr=ilwt(ca,cd,'Wavelet','bior2.2');",
                 [1, 2, 3, 4, 5, 6, 7, 8]),
                ("[ca,cd]=lwt([2 4 6 8],'Int2Int',1);"
                 "xr=ilwt(ca,cd,'Int2Int',1);",
                 [2, 4, 6, 8])):
            e = env(src)
            np.testing.assert_allclose(
                arr(e, "xr").ravel(), want, atol=1e-10)
        e = env("t=wpdec2(magic(8),2,'haar'); X=wprec2(t);"
                "d=max(max(abs(X-magic(8))));"
                "t1=wpdec([1 2 3 4 5 6 7 8],2,'haar');"
                "x=wprec(t1);")
        self.assertLess(e["d"][0, 0], 1e-10)
        np.testing.assert_allclose(
            arr(e, "x").ravel(), [1, 2, 3, 4, 5, 6, 7, 8],
            atol=1e-10)
        e = env("[sd,co,L,tp,nb]=cmddenoise(sin(0:0.1:20),"
                "'db2',3);"
                "cs=cwtft2(magic(16),'Scales',[1 2]);"
                "img=wscalogram('',abs(randn(4,16)),"
                "'scales',[1 2 4 8]);")
        self.assertEqual(arr(e, "sd").shape, (1, 201))
        self.assertEqual(arr(e, "img").shape, (4, 16))
        self.assertLessEqual(arr(e, "img").max(), 255.0)
        e = env("fb=dwtfilterbank('SignalLength',64,"
                "'Wavelet','db2','Level',2);"
                "[C,L]=wt(fb,[1 2 3 4 5 6 7 8]);"
                "xr=iwt(fb,C,L);")
        np.testing.assert_allclose(
            arr(e, "xr").ravel(), [1, 2, 3, 4, 5, 6, 7, 8],
            atol=1e-10)

    def test_wavefun_families(self):
        e = env("[phi,psi,x]=wavefun('db4',6);"
                "dx=x(2)-x(1); i1=sum(phi)*dx; i2=sum(psi)*dx;")
        self.assertAlmostEqual(e["i1"][0, 0], 1.0, places=8)
        self.assertAlmostEqual(e["i2"][0, 0], 0.0, places=8)
        e = env("[pd,psd,pr,psr,x]=wavefun('bior3.5',6);"
                "dx=x(2)-x(1); i1=sum(pd)*dx; i2=sum(pr)*dx;")
        self.assertGreater(arr(e, "pd").size, 0)
        self.assertGreater(arr(e, "pr").size, 0)
        self.assertAlmostEqual(e["i1"][0, 0], 1.0, places=6)
        self.assertAlmostEqual(e["i2"][0, 0], 1.0, places=6)

    def test_invalid(self):
        for src in (
                "x=ewt();",
                "x=lwt([1 2],'Wavelet','db4');",
                "x=biorwavf('bior2.3');",
                "x=modwpt(randn(1,64),'fk18');",
                "x=wsst(randn(1,64),1,'VoicesPerOctave',31);",
                "x=wdenoise2(magic(4),5);",
                "x=dbwavf('sym4');",
                "x=wpdec2(magic(8),2,'nope');",
                "x=cwtft({sin(0:0.1:10),0.1},'scales',"
                "{1,0.25});",
                "x=centfrq('nope');"):
            with self.assertRaises(mr.EvalError, msg=src):
                env(src)

    def test_help_examples_run(self):
        for name in NEW:
            help_text = mr.BUILTIN_HELP[name]
            examples = [line for line in
                        help_text.splitlines()
                        if line.startswith("مثال:")]
            self.assertTrue(examples, name)
            env(examples[0][len("مثال:"):].strip() + ";")


if __name__ == "__main__":
    unittest.main()
