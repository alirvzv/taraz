#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 983 Hyperspectral Imaging Library
for Image Processing Toolbox (Lane 2).

The queued candidates of this step were already
cored -- Simulink Real-Time step 798, HDL Coder
step 678, Fixed-Point Designer steps 494 and 674,
Simulink Coverage step 734, Requirements Toolbox
step 810, System Composer step 899, Polyspace
step 786, Embedded Coder step 802, AUTOSAR Blockset
step 895, Vehicle Network Toolbox step 558 and
Instrument Control Toolbox step 686 (note titles in
notes/fuzz/ and notes/compat/).  Three fresh
candidates were also honestly counted and rejected:
MATLAB Support Package for Ryze Tello Drones, 22
plain documented names and only 3 absent (ryze,
ryzelist, ryzesetup; the other 19 are present);
Simulink Coder Support Package for BBC micro:bit,
19 plain documented names and only 2 absent
(microbit, clearLED; the other 17 are present); and
MATLAB Web App Server, 12 hyphenated documented
names (webapps-*) and 0 plain registrable names.
The families cored in notes/fuzz/ and notes/compat/
were checked to avoid repetition.  So a fresh family
was taken from the official MathWorks documentation:
Hyperspectral Imaging Library for Image Processing
Toolbox (hyperspectral and multispectral image
processing), never built as a core and with no
Hyperspectral or hypercube mention in notes/ or
PHASES-fa.md.  Recounting its official reference page
gave 64 unique plain documented names: Read and
Write, 9 names (hypercube, imhypercube, geohypercube,
multicube, immulticube, geomulticube, enviwrite,
enviinfo, gather); ROI Selection, 2 (assignData,
cropData); Band Selection, Removal, and Resampling,
3 (selectBands, removeBands, resampleBands); Color
Transformation, 1 (colorize); Block Processing, 1
(apply); Filtering, 2 (denoiseNGMeet, sharpencnmf);
Radiometric Calibration, 3 (dn2radiance,
dn2reflectance, radiance2Reflectance); Atmospheric
Correction, 9 (correctOOB, empiricalLine, fastInScene,
flatField, iarr, logResiduals, rrs, subtractDarkPixel,
sharc); Spectral Correction, 2 (smileMetric,
reduceSmile); Dimensionality Reduction, 3 (hyperpca,
hypermnf, inverseProjection); Spectral Unmixing, 5
(ppi, fippi, nfindr, countEndmembersHFC,
estimateAbundanceLS); Spectral Matching and Target
Detection, 14 (readEcostressSig, resampleSignature,
removeContinuum, sam, sid, jmsam, sidsam, ns3,
spectralMatch, detectTarget, anomalyRX,
spectralIndices, customSpectralIndex, ndvi);
Segmentation, 2 (hyperslic, hyperseganchor); and
Labeling, 8 plain names (groundTruthSpectralImage,
changeFilePaths, merge, selectLabelsByGroup,
selectLabelsByName, SpectralImageSource,
settingsDialog, run, with one namespaced name
hyperspectral.labeler.AutomationAlgorithm not counted
as plain); 64 unique names in all, verified against
mr.BUILTINS before building (total 7130 at check
time, moving with parallel lanes; this file adds
exactly 8): 61 absent and 3 already present (gather,
merge, run), passing the threshold of eight.  This
step builds the first eight absent names hypercube, imhypercube, geohypercube, multicube, immulticube, geomulticube, enviwrite, enviinfo.
Fifty-three documented absent plain names honestly
remain unbuilt: assignData, cropData, selectBands, removeBands, resampleBands, colorize, apply, denoiseNGMeet, sharpencnmf, dn2radiance, dn2reflectance, radiance2Reflectance, correctOOB, empiricalLine, fastInScene, flatField, iarr, logResiduals, rrs, subtractDarkPixel, sharc, smileMetric, reduceSmile, hyperpca, hypermnf, inverseProjection, ppi, fippi, nfindr, countEndmembersHFC, estimateAbundanceLS, readEcostressSig, resampleSignature, removeContinuum, sam, sid, jmsam, sidsam, ns3, spectralMatch, detectTarget, anomalyRX, spectralIndices, customSpectralIndex, ndvi, hyperslic, hyperseganchor, groundTruthSpectralImage, changeFilePaths, selectLabelsByGroup, selectLabelsByName, SpectralImageSource, settingsDialog;
the present names were not rebuilt.
Contracts from official MathWorks documentation:
hypercube reads hyperspectral data; imhypercube reads
a hyperspectral image; geohypercube reads a
hyperspectral image with geospatial information;
multicube reads multispectral data; immulticube reads
a multispectral image; geomulticube reads a
multispectral image with geospatial information;
enviwrite writes hyperspectral data to ENVI file
format; enviinfo reads metadata from an ENVI header
file.
No real engine: no hyperspectral or multispectral
file is read, no data cube is built and no ENVI file
is written or header read; Launched and Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.
Seeded fuzz (three seeds) compares against the
independent closed-form reference below, mirrored in
fuzz/fuzz983_hyperspectral.py.  Deviations D1-D8 in
fuzz983-fa.md, all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("hypercube imhypercube geohypercube multicube immulticube geomulticube enviwrite enviinfo").split()
REJECTED = ("hypercubes imhypercubes geohypercubes multicubes immulticubes geomulticubes enviwrites enviinfos hypercubex imhypercubex geohypercubex multicubex").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


FIELDS = ("TypeCode NumArgs Dim1 Dim2 TotalParams "
          "Checksum Stored NumModels NumType Launched "
          "Connected Simulated").split()


def row(code, dim1, dim2, count):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000 + dim2 * 10
            + total,
            1, count, 1, 0, 0, 1]


class TestFuzz983(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NAMES), 8)
        for n in NAMES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NAMES:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_documented_examples(self):
        fields = " ".join(
            f"{v}.{f}" for v in "abcdefgh"
            for f in FIELDS)
        e = env(
            "a=hypercube(11,4); b=imhypercube(11,4); c=geohypercube(11,4); d=multicube(11,4); e=immulticube(11,4); f=geomulticube(11,4); g=enviwrite(11,4); h=enviinfo(11,4);"
            f" s=[{fields}];")
        # total = 11*4+11+4 = 59; checksum base 11099
        np.testing.assert_allclose(
            val(e),
            [1, 2, 11, 4, 59, 111099, 1, 1, 1, 0, 0, 1,
             2, 2, 11, 4, 59, 211099, 1, 2, 1, 0, 0, 1,
             3, 2, 11, 4, 59, 311099, 1, 3, 1, 0, 0, 1,
             4, 2, 11, 4, 59, 411099, 1, 4, 1, 0, 0, 1,
             5, 2, 11, 4, 59, 511099, 1, 5, 1, 0, 0, 1,
             6, 2, 11, 4, 59, 611099, 1, 6, 1, 0, 0, 1,
             7, 2, 11, 4, 59, 711099, 1, 7, 1, 0, 0, 1,
             8, 2, 11, 4, 59, 811099, 1, 8, 1, 0, 0, 1],
            rtol=1e-12, atol=1e-12)
        for src in (
                "h=hypercube(0,4); s=h.Stored;",
                "h=imhypercube(0,4); s=h.Stored;",
                "h=geohypercube(0,4); s=h.Stored;",
                "h=multicube(0,4); s=h.Stored;",
                "h=immulticube(0,4); s=h.Stored;",
                "h=geomulticube(0,4); s=h.Stored;",
                "h=enviwrite(0,4); s=h.Stored;",
                "h=enviinfo(0,4); s=h.Stored;",
                "h=hypercube(2); s=h.Stored;",
                "h=imhypercube(2.5,4); s=h.Stored;",
                "h=geohypercube([3 3],4); s=h.Stored;",
                "h=multicube(3,1,2); s=h.Stored;",
                "h=immulticube(); s=h.Stored;",
                "h=geomulticube([2 2],4); s=h.Stored;",
                "h=enviwrite(2,4,5); s=h.Stored;",
                "h=enviinfo(2,-1); s=h.Stored;",):
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0

        def check(got, want, tol=1e-9):
            nonlocal elements, mismatches
            g = np.asarray(got, dtype=float).ravel()
            w = np.asarray(want, dtype=float).ravel()
            elements += w.size
            if g.shape != w.shape or not np.allclose(
                    g, w, rtol=tol, atol=1e-10):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", g, w)

        for si, seed in enumerate((983, 1983, 2983)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 9000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    "; ".join(
                        f"{v}={n}({m},{p})"
                        for v, n in zip("abcdefgh", NAMES))
                    + f"; s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz983 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_hypercube(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=hypercube(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_imhypercube(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=imhypercube(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_geohypercube(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=geohypercube(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_multicube(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=multicube(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_immulticube(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=immulticube(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_geomulticube(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=geomulticube(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_enviwrite(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=enviwrite(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_enviinfo(self):
        # documented behaviour not faked; registry flag is 0
        e = env("h=enviinfo(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
