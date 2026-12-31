#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1166 guard: wavelet family, uncovered forms (Lane 2).

Family history: wavelet fuzzed once at step 414, when only five names
existed.  This pass fuzzes the forms that pass could not assert:
extension modes and periodized reconstruction, modern cwt syntax,
wnoise/wfbm length semantics, wmaxlev size-vector and wavelet-name
forms, family support consistency (dwt/wavefun/scal2frq vs wfilters),
dwt2/idwt2/idwt mode forms, dyaddown/dyadup even-odd form, wextend
'1'/'2' types, wfilters type matrix, dwtmode symh/asymh/nodisp,
wthcoef 'd', detcoef 'cell', wdenoise second output, modwt defaults
and wavelets, haart/ihaart orientation, filterbank methods, and
documented names still absent.

Witness: fuzz/fuzz1166.py (seed 11661166) -- 2,890 cases, 48,052
compared elements, 1,611 mismatches in 21 defect classes D01-D21;
everything else 0 mismatches, including dwt exact values under
sym/zpd/sp0/sp1/ppd/per extension (oracle convolution), wavedec/
waverec/appcoef/detcoef/wrcoef/upcoef/wthcoef 'a'/'t' forms, wthresh,
wentropy closed forms, thselect sqtwolog/minimaxi, modwt/imodwt/
modwtmra/modwtcorr (db1/db2), haart values, dwt2/idwt2 and
wavedec2/waverec2 round-trips, wcodemat, dyaddown/dyadup matrix
modes, wextend ar/ac, wfilters orthogonality, scal2frq scaling law,
wdenoise constant identity and options, ddencmp/wdencmp/wbmpen forms,
dwtmode global per/sym behaviour, and exist for 43 documented names.
Oracle-proven: Haar/db2 extension convolution, thresholding and
entropy closed forms, haart values, wcodemat coding, round-trip
identities, wmaxlev formula.  Doc-assumed (no live MATLAB): documented
names and wavelet families, modern cwt syntax, wnoise 2^n and wfbm
2^lg+1 lengths, mode name-value forms, even-odd form, wextend '1'/'2',
wfilters type rows, dwtmode symh/asymh/nodisp, wthcoef 'd', detcoef
'cell', wdenoise second output, modwt defaults, ihaart orientation,
filterbank methods.
Not asserted: error text, centfrq table values, rigrsure/heursure
exact thresholds, wbmpen/ddencmp exact values, cwt values, asym
extension values, filterbank class representation.

TestWaveletGreen1166 pins correct behaviour.
TestWaveletDefects1166 pins D01-D21 as expectedFailure:
  D01 idwt(...,L) after per-mode dwt, filter length > 2 (160).
  D02 modern cwt syntax and outputs rejected (150).
  D03 wmaxlev size vector / names beyond db2 rejected (134).
  D04 sym/coif/fk/dmey families rejected by dwt (120).
  D05 wnoise length is n, not 2^n; fun 5/6 absent (90).
  D06 dwt2/idwt2 'mode' name-value rejected (90).
  D07 dyaddown/dyadup even-odd numeric form rejected (90).
  D08 wextend '1'/'2' types rejected (90).
  D09 wfilters type 'l'/'h' rejected, 'd'/'r' not a matrix (80).
  D10 filterbank methods wavelets/centerFrequencies/scales/wt-2out (80).
  D11 wavefun/scal2frq reject sym/coif/fk/dmey families (60).
  D12 wfbm length is lg, not 2^lg+1 (60).
  D13 dwtmode symh/asymh/nodisp rejected (60).
  D14 wthcoef 'd' six-input form rejected (60).
  D15 idwt 'mode' name-value rejected (60).
  D16 detcoef 'cell' form rejected (50).
  D17 wdenoise second output rejected (50).
  D18 modwt(x)/imodwt(w) defaults rejected (50).
  D19 modwt rejects db3/db4/sym4/coif1 (40).
  D20 ihaart loses row orientation (26).
  D21 documented packet/scattering names missing (11).
"""
import unittest

import numpy as np

import mr


def val(src, var="y"):
    v = mr.run_source(src).env[var]
    return v if isinstance(v, np.ndarray) else v.data


def close(got, want, tol=1e-9):
    return np.allclose(np.asarray(got, dtype=complex),
                       np.asarray(want, dtype=complex), rtol=tol, atol=tol)


def flag(src):
    return close(val(src), [[1.0]])


class TestWaveletGreen1166(unittest.TestCase):
    def setUp(self):
        mr.run_source("dwtmode('sym');")

    def test_dwt_values_and_roundtrips(self):
        self.assertTrue(close(
            val("[cA,cD]=dwt([1 2 3 4 5],'db2','mode','sym'); y=cA;"),
            [[1.7677669529663689, 2.310789034541149, 5.268625679700986,
              7.105742992177682]], tol=1e-9))
        self.assertTrue(flag(
            "x=[1 3 2 5 4 7 6]; [c,l]=wavedec(x,2,'db2');"
            " y=double(max(abs(waverec(c,l,'db2')-x))<1e-9);"))
        self.assertTrue(flag(
            "x=[1 2 3;4 5 6;7 8 9]; [cA,cH,cV,cD]=dwt2(x,'db1');"
            " xr=idwt2(cA,cH,cV,cD,'db1',size(x));"
            " y=double(max(max(abs(xr-x)))<1e-9);"))
        self.assertTrue(flag(
            "x=sin(1:16); w=modwt(x,'db2',2);"
            " y=double(max(abs(imodwt(w,'db2')-x))<1e-9"
            " && max(abs(sum(modwtmra(w,'db2'),1)-x))<1e-9);"))

    def test_threshold_entropy_haart(self):
        self.assertTrue(close(val("y=wthresh([1 -2 3],'s',1.5);"),
                              [[0.0, -0.5, 1.5]]))
        self.assertTrue(close(val("y=wentropy([1 2 3 4],'shannon');"),
                              [[-69.68161820398917]], tol=1e-8))
        self.assertTrue(close(val("y=thselect([1 2 3 4 5 6 7 8],'sqtwolog');"),
                              [[np.sqrt(2 * np.log(8))]], tol=1e-9))
        self.assertTrue(close(
            val("[a,d]=haart([1 2 3 4 5 6 7 8]); y=[a d{1} d{2} d{3}];"),
            [[36 / np.sqrt(8)] + [-1 / np.sqrt(2)] * 4 + [-2.0, -2.0,
                                                          -16 / np.sqrt(8)]],
            tol=1e-9))

    def test_coding_and_denoise_constant(self):
        self.assertTrue(close(val("y=wcodemat([0 5 10;2 4 6],4,'mat',1);"),
                              [[1.0, 3.0, 4.0], [2.0, 2.0, 3.0]]))
        self.assertTrue(close(
            val("y=wdenoise(3*ones(1,16),2,'Wavelet','db1');"),
            np.full((1, 16), 3.0), tol=1e-8))
        self.assertTrue(flag(
            "[LoD,HiD,LoR,HiR]=wfilters('sym4');"
            " y=double(abs(sum(LoD)-sqrt(2))<1e-9 && abs(sum(HiD))<1e-9);"))


class TestWaveletDefects1166(unittest.TestCase):
    def setUp(self):
        mr.run_source("dwtmode('sym');")

    @unittest.expectedFailure
    def test_d01_per_idwt_l(self):
        self.assertTrue(flag(
            "x=[1 2 3 4 5]; [cA,cD]=dwt(x,'db2','mode','per');"
            " xr=idwt(cA,cD,'db2',5); y=double(max(abs(xr-x))<1e-9);"))

    @unittest.expectedFailure
    def test_d02_cwt_modern(self):
        self.assertTrue(flag(
            "x=sin(2*pi*10*(0:63)/1000); [wt,f]=cwt(x,1000);"
            " y=double(size(wt,2)==64 && length(f)==size(wt,1));"))
        self.assertTrue(flag(
            "x=sin(2*pi*10*(0:63)/1000); [wt,f,coi]=cwt(x,1000,'amor');"
            " y=double(length(coi)==64);"))

    # closed in step 1358 (wavelet vertical pins)
    def test_d03_wmaxlev_forms(self):
        self.assertTrue(close(val("y=wmaxlev([16 16],'db2');"), [[2.0]]))
        self.assertTrue(close(val("y=wmaxlev(100,'db3');"), [[4.0]]))

    # closed in step 1358 (wavelet vertical pins)
    def test_d04_family_dwt(self):
        self.assertTrue(flag(
            "x=sin(1:32); [cA,cD]=dwt(x,'sym2');"
            " xr=idwt(cA,cD,'sym2',32); y=double(max(abs(xr-x))<1e-8);"))
        self.assertTrue(flag(
            "x=sin(1:64); [cA,cD]=dwt(x,'coif2');"
            " xr=idwt(cA,cD,'coif2',64); y=double(max(abs(xr-x))<1e-8);"))

    @unittest.expectedFailure
    def test_d05_wnoise_length(self):
        self.assertTrue(flag(
            "[x,xn]=wnoise(1,3,7);"
            " y=double(isequal(size(x),[1 8]) && isequal(size(xn),[1 8]));"))

    @unittest.expectedFailure
    def test_d06_dwt2_mode(self):
        self.assertTrue(flag(
            "x=[1 2 3;4 5 6;7 8 9];"
            " [cA,cH,cV,cD]=dwt2(x,'db1','mode','per');"
            " xr=idwt2(cA,cH,cV,cD,'db1',size(x),'mode','per');"
            " y=double(max(max(abs(xr-x)))<1e-9);"))

    @unittest.expectedFailure
    def test_d07_dyad_evenodd(self):
        self.assertTrue(close(val("y=dyaddown([1 2 3 4],1);"), [[2.0, 4.0]]))
        self.assertTrue(close(val("y=dyadup([1 2],1);"),
                              [[0.0, 1.0, 0.0, 2.0]]))

    # closed in step 1358 (wavelet vertical pins)
    def test_d08_wextend_12(self):
        self.assertTrue(close(val("y=wextend('1','sym',[1 2 3],2);"),
                              [[2.0, 1.0, 1.0, 2.0, 3.0, 3.0, 2.0]]))
        self.assertTrue(flag(
            "z=wextend('2','zpd',[1 2;3 4],[1 1]);"
            " y=double(isequal(size(z),[4 4]));"))

    @unittest.expectedFailure
    def test_d09_wfilters_type(self):
        self.assertTrue(flag(
            "[LoD,HiD,LoR,HiR]=wfilters('db2'); F=wfilters('db2','l');"
            " y=double(isequal(size(F),[2 4])"
            " && max(abs(F(1,:)-LoD))<1e-9 && max(abs(F(2,:)-LoR))<1e-9);"))
        self.assertTrue(flag(
            "[LoD,HiD,LoR,HiR]=wfilters('db2'); F=wfilters('db2','d');"
            " y=double(isequal(size(F),[2 4])"
            " && max(abs(F(2,:)-HiD))<1e-9);"))

    @unittest.expectedFailure
    def test_d10_filterbank_methods(self):
        self.assertTrue(flag(
            "fb=cwtfilterbank('SignalLength',64,'SamplingFrequency',1000);"
            " [psi,t]=wavelets(fb); y=double(~isempty(psi));"))
        self.assertTrue(flag(
            "fb=cwtfilterbank('SignalLength',64,'SamplingFrequency',1000);"
            " cf=centerFrequencies(fb); y=double(~isempty(cf));"))

    @unittest.expectedFailure
    def test_d11_family_other(self):
        self.assertTrue(flag(
            "[phi,psi,xval]=wavefun('sym2',2);"
            " y=double(length(phi)==length(psi));"))
        self.assertTrue(flag("f=scal2frq(2,'coif2',1); y=double(f>0);"))

    @unittest.expectedFailure
    def test_d12_wfbm_length(self):
        self.assertTrue(flag(
            "x=wfbm(0.5,3); y=double(isequal(size(x),[1 9]));"))

    @unittest.expectedFailure
    def test_d13_dwtmode_forms(self):
        try:
            self.assertTrue(flag(
                "dwtmode('symh','nodisp'); s=dwtmode('status','nodisp');"
                " y=double(strcmp(s,'symh'));"))
        finally:
            mr.run_source("dwtmode('sym');")

    @unittest.expectedFailure
    def test_d14_wthcoef_d(self):
        self.assertTrue(flag(
            "x=sin(1:16); [c,l]=wavedec(x,2,'db1');"
            " nc=wthcoef('d',c,l,[1 2],[0.1 0.1],'s');"
            " y=double(length(nc)==length(c));"))

    @unittest.expectedFailure
    def test_d15_idwt_mode(self):
        self.assertTrue(flag(
            "x=[1 2 3 4 5]; [cA,cD]=dwt(x,'db2','mode','per');"
            " xr=idwt(cA,cD,'db2',5,'mode','per');"
            " y=double(max(abs(xr-x))<1e-9);"))

    @unittest.expectedFailure
    def test_d16_detcoef_cell(self):
        self.assertTrue(flag(
            "x=sin(1:16); [c,l]=wavedec(x,2,'db1'); d=detcoef(c,l,'cell');"
            " y=double(iscell(d) && length(d)==2);"))

    @unittest.expectedFailure
    def test_d17_wdenoise_2out(self):
        self.assertTrue(flag(
            "x=sin(1:16); [xd,cfs]=wdenoise(x);"
            " y=double(length(xd)==16 && ~isempty(cfs));"))

    @unittest.expectedFailure
    def test_d18_modwt_default(self):
        self.assertTrue(flag(
            "x=sin(1:16); w=modwt(x); xr=imodwt(w);"
            " y=double(max(abs(xr-x))<1e-8);"))

    @unittest.expectedFailure
    def test_d19_modwt_wavelets(self):
        self.assertTrue(flag(
            "x=sin(1:32); w=modwt(x,'sym4',2); xr=imodwt(w,'sym4');"
            " y=double(max(abs(xr-x))<1e-8);"))

    @unittest.expectedFailure
    def test_d20_haart_orientation(self):
        self.assertTrue(flag(
            "x=[1 2 3 4]; [a,d]=haart(x); xr=ihaart(a,d);"
            " y=double(isequal(size(xr),[1 4]) && max(abs(xr-x))<1e-9);"))

    @unittest.expectedFailure
    def test_d21_missing_names(self):
        for name in ("besttree", "bestlevt", "entrupd", "depo2ind",
                     "ind2depo", "dualtree2", "wmptree", "cwtfreqbounds",
                     "waveletScattering", "scatteringTransform", "omp"):
            self.assertTrue(close(val(f"y=exist('{name}');"), [[5.0]]),
                            name)


if __name__ == "__main__":
    unittest.main()
