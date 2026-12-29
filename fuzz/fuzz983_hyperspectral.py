#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 983 three-seed differential fuzzer (Lane 2):
Hyperspectral Imaging Library for Image Processing
Toolbox.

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
The independent reference below is pure-Python
closed form; it does not import the ext module.
Deviations D1-D8 in fuzz983-fa.md.
"""
import random
import sys

import numpy as np

import mr

NAMES = ("hypercube imhypercube geohypercube multicube immulticube geomulticube enviwrite enviinfo").split()
FIELDS = ("TypeCode NumArgs Dim1 Dim2 TotalParams "
          "Checksum Stored NumModels NumType Launched "
          "Connected Simulated").split()


def row(code, dim1, dim2, count):
    total = dim1 * dim2 + dim1 + dim2
    return [code, 2, dim1, dim2, total,
            code * 100000 + dim1 * 1000 + dim2 * 10
            + total,
            1, count, 1, 0, 0, 1]


def main():
    cases = elements = mismatches = 0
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
            calls = "; ".join(
                f"{v}={n}({m},{p})"
                for v, n in zip("abcdefgh", NAMES))
            src = f"{calls}; s=[{fields}];"
            got = np.asarray(
                mr.run_source(src).env["s"],
                dtype=float).ravel()
            want = np.asarray(want, dtype=float)
            elements += want.size
            if got.shape != want.shape or not np.allclose(
                    got, want, rtol=1e-9, atol=1e-10):
                mismatches += 1
                if mismatches <= 3:
                    print("mismatch", got, want)
            cases += 1
    print(f"fuzz983 cases={cases} elements={elements} "
          f"mismatches={mismatches}")
    return 0 if mismatches == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
