#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 986 Hyperspectral Imaging Library
compat (Lane 1).

D1-D8 from fuzz983-fa.md, half-closed honestly in
ext_compat986.py.  Eight documented absent remainders
of step 983 are taken (assignData, cropData,
selectBands, removeBands, resampleBands, colorize,
apply, denoiseNGMeet); absence of all eight verified
against mr.BUILTINS before building, total 7138 at
the check (moving with parallel lanes; this file
adds exactly 8).  Forty-five documented plain absent
names of the family honestly remain unbuilt and the
three already-present names gather, merge, run were
not rebuilt -- plus 8 overrides of the step-983
names.  The step-983 fuzz basket is preserved
exactly, including argument counts, and only real
measurable behaviour and honest fields were added.
No success is faked: Launched/Connected are always
0, no hyperspectral or multispectral file is read,
no data cube is built, no ENVI file is written or
header read, no data assigned or cropped, no band
selected, removed or resampled, no color image
estimated, no function applied to a block and no
denoising performed (HasHyperspectralAccess is 0).
The setters really store in this process's compat
registry (Stored 1, NumCompatSettings,
TotalNumModels) and the new names really compute on
their inputs (target-name/record counts).  D1 half:
Message, real Kind/Mode/Engine text and compat
counts; single outputs stay registry structs, not
the documented read hyperspectral data (pinned).
D2 half: honest zero HasReadHyperspectralImage, real
NumImhypercubeSets echo and compat store; no
hyperspectral image read (pinned).  D3 half: honest
zero HasReadGeospatialHyperspectralImage, real
NumGeohypercubeSets echo and compat store; no
geospatial hyperspectral image read (pinned).  D4
half: honest zero HasReadMultispectralData, real
NumMulticubeSets echo and compat store; no
multispectral data read (pinned).  D5 half: honest
zero HasReadMultispectralImage, real
NumImmulticubeSets echo and compat store; no
multispectral image read (pinned).  D6 half: honest
zero HasReadGeospatialMultispectralImage, real
NumGeomulticubeSets echo and compat store; no
geospatial multispectral image read and documented
file-path syntax not taken (pinned).  D7 half:
honest zero HasWrittenEnviFile, real
NumEnviwriteSets echo and compat store; no ENVI
file written (pinned).  D8 half: honest zero
HasReadEnviHeader, real NumEnviinfoSets echo and
compat store, eight documented names built and
storing in the compat registry and computing on
data, forty-five documented plain absent names
left; nothing launched or connected (pinned).
Labelled guesses are in the ext_compat986.py
docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("assignData cropData selectBands removeBands "
       "resampleBands colorize apply "
       "denoiseNGMeet").split()
OVERRIDES = ("hypercube imhypercube geohypercube "
       "multicube immulticube geomulticube enviwrite "
       "enviinfo").split()
PRESENT = "gather merge run".split()
REMAINING = ("sharpencnmf dn2radiance dn2reflectance "
       "radiance2Reflectance correctOOB empiricalLine "
       "fastInScene flatField iarr logResiduals rrs "
       "subtractDarkPixel sharc smileMetric reduceSmile "
       "hyperpca hypermnf inverseProjection ppi fippi "
       "nfindr countEndmembersHFC estimateAbundanceLS "
       "readEcostressSig resampleSignature "
       "removeContinuum sam sid jmsam sidsam ns3 "
       "spectralMatch detectTarget anomalyRX "
       "spectralIndices customSpectralIndex ndvi "
       "hyperslic hyperseganchor "
       "groundTruthSpectralImage changeFilePaths "
       "selectLabelsByGroup selectLabelsByName "
       "SpectralImageSource settingsDialog").split()
REJECTED = ("assignDatas cropDatas selectBandss "
       "removeBandss resampleBandss colorizes applys "
       "denoiseNGMeets assignDatax cropDatax "
       "selectBandsx removeBandsx").split()
MODES = ["Hypercube", "Imhypercube", "Geohypercube",
         "Multicube", "Immulticube", "Geomulticube",
         "Enviwrite", "Enviinfo"]
SPECIFIC = [
    ("HasReadHyperspectralData", "NumHypercubeSets"),
    ("HasReadHyperspectralImage", "NumImhypercubeSets"),
    ("HasReadGeospatialHyperspectralImage",
     "NumGeohypercubeSets"),
    ("HasReadMultispectralData", "NumMulticubeSets"),
    ("HasReadMultispectralImage", "NumImmulticubeSets"),
    ("HasReadGeospatialMultispectralImage",
     "NumGeomulticubeSets"),
    ("HasWrittenEnviFile", "NumEnviwriteSets"),
    ("HasReadEnviHeader", "NumEnviinfoSets"),
]
NEW_SPECIFIC = [
    ("NumAssignDataSets", "HasAssignedData",
     "AssignDataSetsSet"),
    ("NumCropDataSets", "HasCroppedData",
     "CropDataSetsSet"),
    ("NumSelectBandsSets", "HasSelectedBands",
     "SelectBandsSetsSet"),
    ("NumRemoveBandsSets", "HasRemovedBands",
     "RemoveBandsSetsSet"),
    ("NumResampleBandsSets", "HasResampledBands",
     "ResampleBandsSetsSet"),
    ("NumColorizeSets", "HasColorized",
     "ColorizeSetsSet"),
    ("NumApplySets", "HasAppliedFunction",
     "ApplySetsSet"),
    ("NumDenoiseNGMeetSets", "HasDenoisedNGMeet",
     "DenoiseNGMeetSetsSet"),
]

def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat986(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 8)
        self.assertEqual(len(OVERRIDES), 8)
        self.assertEqual(len(REMAINING), 45)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def _pair(self, idxs, dim1, dim2):
        src = "".join(
            f"{v}={OVERRIDES[i]}({dim1},{dim2});"
            for v, i in zip("abcdefgh", idxs))
        fields = []
        want = []
        for k, (v, i) in enumerate(zip("abcdefgh", idxs)):
            has_f, num_f = SPECIFIC[i]
            fields.append(
                f"{v}.{has_f} {v}.{num_f} {v}.Launched"
                f" {v}.Connected {v}.NumCompatSettings"
                f" {v}.TotalNumModels length({v}.Kind)"
                f" length({v}.Mode)"
                f" {v}.HasHyperspectralAccess"
                f" {v}.NumNameValuePairs"
                f" length({v}.Message)>0"
                f" length({v}.Engine)")
            want += [0, dim1, 0, 0, k + 1, 2 * (k + 1),
                     len(OVERRIDES[i]), len(MODES[i]),
                     0, 0, 1,
                     len("HyperspectralImaging")]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-12, atol=1e-12)

    def test_d1_message_and_kind(self):
        self._pair([0, 1], 986101, 4)

    def test_d2_imhypercube_fields(self):
        self._pair([1], 986102, 3)

    def test_d3_geohypercube_fields(self):
        self._pair([2], 986103, 2)

    def test_d4_multicube_fields(self):
        self._pair([3], 986104, 4)

    def test_d5_immulticube_fields(self):
        self._pair([4], 986105, 5)

    def test_d6_geomulticube_fields(self):
        self._pair([5], 986106, 5)

    def test_d7_enviwrite_fields(self):
        self._pair([6, 7], 986108, 2)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(PRESENT), 3)
        for n in PRESENT:
            self.assertIn(n, mr.BUILTINS)
        targets = ["tgt986a", "tgt986bb", "tgt986ccc",
                   "tgt986dddd", "tgt986eeeee",
                   "tgt986ffffff", "tgt986ggggggg",
                   "tgt986hhhhhhhh"]
        src = ""
        fields = []
        want = []
        for i, (n, t) in enumerate(zip(NEW, targets)):
            v = "abcdefgh"[i]
            count = 986201 + i
            num_f, has_f, done_f = NEW_SPECIFIC[i]
            src += f"{v}={n}('{t}',{count});"
            fields.append(
                f"{v}.Stored {v}.NumCompatSettings"
                f" {v}.Launched {v}.Connected"
                f" {v}.TargetNameLength {v}.{num_f}"
                f" {v}.{has_f} {v}.{done_f}"
                f" length({v}.Kind)"
                f" {v}.HasHyperspectralAccess")
            want += [1, 1, 0, 0, len(t), count, 0, 0,
                     len(n), 0]
        e = env(src + " s=[" + " ".join(fields) + "];")
        np.testing.assert_allclose(
            val(e), want, rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=assignData(123,3); s=h.TargetNameLength;",
                "h=assignData('',3); s=h.TargetNameLength;",
                "h=assignData('a',-1); s=h.NumAssignDataSets;",
                "h=cropData('a',-1); s=h.NumCropDataSets;",
                "h=selectBands('a',-1); s=h.NumSelectBandsSets;",
                "h=removeBands('a',-1); s=h.NumRemoveBandsSets;",
                "h=resampleBands('a',-1); s=h.NumResampleBandsSets;",
                "h=colorize('a',-1); s=h.NumColorizeSets;",
                "h=apply('a',-1); s=h.NumApplySets;",
                "h=denoiseNGMeet('a',-1); s=h.NumDenoiseNGMeetSets;",
                "h=cropData('',2); s=h.NumCropDataSets;",
                "h=cropData('a',1.5); s=h.NumCropDataSets;",
                "h=selectBands(123,1); s=h.NumSelectBandsSets;",
                "h=removeBands('a'); s=h.NumRemoveBandsSets;",
                "h=removeBands('a',2,3); s=h.NumRemoveBandsSets;",
                "h=hypercube(0,4); s=h.Stored;",
                "h=enviinfo(2,-1); s=h.Stored;",
                ):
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
                    bad = [i for i in range(w.size)
                           if not np.isclose(
                               g[i], w[i], rtol=tol,
                               atol=1e-10)]
                    print("mismatch idx", bad,
                          [(float(g[i]), float(w[i]))
                           for i in bad])

        def basket(code, dim1, dim2, count,
                   kind, mode, specific):
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("HyperspectralImaging"),
                    1, count, 2 * count, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 1,
                    len(kind),
                    len("HyperspectralImaging"),
                    1] + specific

        targets = ["tgt986a", "tgt986bb", "tgt986ccc",
                   "tgt986dddd", "tgt986eeeee",
                   "tgt986ffffff", "tgt986ggggggg",
                   "tgt986hhhhhhhh"]

        for si, seed in enumerate((986, 1986, 2986)):
            rng = random.Random(seed)
            for case in range(60):
                m = 986000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [986000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = []
                for i in range(8):
                    want += basket(
                        i + 1, m, p, i + 1,
                        OVERRIDES[i], MODES[i], [0, m])
                for i in range(8):
                    want += new_row(
                        9 + i, 2, len(targets[i]),
                        counts[i], 2, [targets[i]], 0,
                        NEW[i],
                        [len(targets[i]), counts[i], 0, 0])
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatStreaming"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasHyperspectralAccess"
                      " length({v}.Message)>0")
                fields = " ".join(
                    ov.format(v=v)
                    + f" {v}.{SPECIFIC[i][0]}"
                    f" {v}.{SPECIFIC[i][1]}"
                    for i, v in enumerate("abcdefgh"))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatStreaming"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasHyperspectralAccess"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                fields += " " + " ".join(
                    nw.format(v=v)
                    + f" {v}.TargetNameLength"
                    f" {v}.{NEW_SPECIFIC[i][0]}"
                    f" {v}.{NEW_SPECIFIC[i][1]}"
                    f" {v}.{NEW_SPECIFIC[i][2]}"
                    for i, v in enumerate("ijklmnop"))
                src_code = "".join(
                    f" {v}={OVERRIDES[i]}({m},{p});"
                    for i, v in enumerate("abcdefgh"))
                src_code += "".join(
                    f" {v}={NEW[i]}"
                    f"('{targets[i]}',{counts[i]});"
                    for i, v in enumerate("ijklmnop"))
                src_code += f" s=[{fields}];"
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz986 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=hypercube(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_imhypercube(self):
        e = env("h=imhypercube(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_geohypercube(self):
        e = env("h=geohypercube(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_multicube(self):
        e = env("h=multicube(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_immulticube(self):
        e = env("h=immulticube(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_geomulticube(self):
        e = env("h=geomulticube(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_enviwrite(self):
        e = env("h=enviwrite(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=assignData('tgt986z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

if __name__ == "__main__":
    unittest.main()
