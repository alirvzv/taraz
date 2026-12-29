#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 887 Phased Array System Toolbox (Lane 2).

Deferred candidates from the fuzz883 list were checked
in order and the first four honestly rejected: Apple
iOS Sensors has twelve documented plain names, all
twelve already present, absent count 0; Trading Toolbox
was merged into Datafeed Toolbox as of R2021a with a
subset moving to File Exchange, so it is no longer a
standalone current toolbox (twenty names checked, four
present createOrder/getdata/realtime/cqg, sixteen
absent, but no standalone product to build a core
for); OPC Toolbox now sits under Industrial
Communication Toolbox, thirty-nine plain documented
names checked, thirty-seven present and only
opcDataAccessExplorer/opctool absent, absent count 2;
Simulink Desktop Real-Time has eight plain documented
names checked, stop/wait present and sldrtkernel/
rtwho/sldrtconfigset/createTimer/loadExecutable/
loadDriver absent, absent count 6, below the sixteen
threshold.  The next candidate, Phased Array System
Toolbox, has zero mentions in PHASES-fa.md/DOCS-fa.md,
was never built as a core, and met the threshold.  A
recount of official MathWorks documented plain names
in the antenna/microphone, ambiguity-function and
motion/coordinate categories gave thirty-five plain
names, checked against mr.BUILTINS before building
(total 6740 at check time, moving with parallel lanes;
this file adds exactly 8): sixteen absent, nineteen
already present.  This step builds the eight core
names ambgfun, pambgfun, azel2uvpat, uv2azelpat,
azelcut2pat, circpol2pol, pol2circpol,
dopsteeringvec.  Eight more documented plain names
remain absent and unbuilt: stokes, rotpat, polellip,
polratio, polloss, polsignature, local2globalcoord,
global2localcoord.  Contracts from official MathWorks
documentation: ambgfun returns the magnitude of the
normalized ambiguity/crossambiguity function;
pambgfun the magnitude of the normalized periodic
ambiguity function for one period; azel2uvpat converts
a radiation pattern from azimuth/elevation to u/v
form; uv2azelpat converts it back; azelcut2pat creates
a 3-D response pattern from azimuth and elevation
cuts; circpol2pol converts circular to linear field
component representation; pol2circpol converts linear
to circular; dopsteeringvec returns the temporal
Doppler steering vector.  No real engine: no signal,
radiation pattern or polarized field is processed and
no steering vector is computed; Launched/Connected are
always 0 and no success is faked.  A real in-memory
state/registry core: each name really stores in this
process's registry (Stored 1; NumModels counts that
dimension pair, NumType that type for the pair) and
TotalParams/Checksum are recomputed in closed form
from the inputs, Simulated 1.  Seeded fuzz (three
seeds) compares against the independent closed-form
reference below.  Deviations D1-D8 in fuzz887-fa.md,
all pinned expectedFailure.
"""
import random
import unittest

import numpy as np

import mr

NAMES = ("ambgfun pambgfun azel2uvpat uv2azelpat azelcut2pat circpol2pol pol2circpol dopsteeringvec").split()
REJECTED = ("ambgfuns pambgfuns azel2uvpats uv2azelpats azelcut2pats circpol2pols pol2circpols dopsteeringvecs Ambgfun Pambgfun Azel2uvpat Dopsteeringvec").split()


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


class TestFuzz887(unittest.TestCase):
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
            for f in FIELDS[:-1])
        e = env(
            "a=ambgfun(11,4); b=pambgfun(11,4); c=azel2uvpat(11,4); d=uv2azelpat(11,4); e=azelcut2pat(11,4); f=circpol2pol(11,4); g=pol2circpol(11,4); h=dopsteeringvec(11,4);"
            f" s=[{fields}];")
        # total = 11*4+11+4 = 59; checksum base 11099
        np.testing.assert_allclose(
            val(e),
            [1, 2, 11, 4, 59, 111099, 1, 1, 1, 0, 0,
             2, 2, 11, 4, 59, 211099, 1, 2, 1, 0, 0,
             3, 2, 11, 4, 59, 311099, 1, 3, 1, 0, 0,
             4, 2, 11, 4, 59, 411099, 1, 4, 1, 0, 0,
             5, 2, 11, 4, 59, 511099, 1, 5, 1, 0, 0,
             6, 2, 11, 4, 59, 611099, 1, 6, 1, 0, 0,
             7, 2, 11, 4, 59, 711099, 1, 7, 1, 0, 0,
             8, 2, 11, 4, 59, 811099, 1, 8, 1, 0, 0],
            rtol=1e-12, atol=1e-12)
        for src in (
                "h=ambgfun(0,4); s=h.Stored;",
                "h=ambgfun(2); s=h.Stored;",
                "h=pambgfun(0,4); s=h.Stored;",
                "h=pambgfun(2.5,4); s=h.Stored;",
                "h=azel2uvpat(0,4); s=h.Stored;",
                "h=azel2uvpat([3 3],4); s=h.Stored;",
                "h=uv2azelpat(0,4); s=h.Stored;",
                "h=uv2azelpat(3,1,2); s=h.Stored;",
                "h=azelcut2pat(0,4); s=h.Stored;",
                "h=azelcut2pat(); s=h.Stored;",
                "h=circpol2pol(0,4); s=h.Stored;",
                "h=circpol2pol([2 2],4); s=h.Stored;",
                "h=pol2circpol(0,4); s=h.Stored;",
                "h=pol2circpol(2,4,5); s=h.Stored;",
                "h=dopsteeringvec(0,4); s=h.Stored;",
                "h=dopsteeringvec(2,-1); s=h.Stored;"):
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

        for si, seed in enumerate((887, 1887, 2887)):
            rng = random.Random(seed)
            for case in range(90):
                # fresh dimension pair per case: records
                # accumulate 1..8 for that pair
                m = 1000 + si * 1000 + case
                p = rng.randint(0, 8)
                want = []
                for code in range(1, 9):
                    want += row(code, m, p, code)
                fields = " ".join(
                    f"{v}.{f}" for v in "abcdefgh"
                    for f in FIELDS)
                src_code = (
                    f"a=ambgfun({m},{p});"
                    f" b=pambgfun({m},{p});"
                    f" c=azel2uvpat({m},{p});"
                    f" d=uv2azelpat({m},{p});"
                    f" e=azelcut2pat({m},{p});"
                    f" f=circpol2pol({m},{p});"
                    f" g=pol2circpol({m},{p});"
                    f" h=dopsteeringvec({m},{p});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz887 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 250)
        self.assertGreaterEqual(elements, 10000)

    # ---- D1-D8 pins (expectedFailure) ----

    @unittest.expectedFailure
    def test_d1_return_shape(self):
        # documented functions act on real signals/patterns/
        # fields; registry Launched is 0
        e = env("h=ambgfun(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d2_ambgfun_pambgfun(self):
        # documented ambgfun/pambgfun compute ambiguity
        # magnitudes; Launched is 0
        e = env("h=pambgfun(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d3_pattern_convert(self):
        # documented azel2uvpat/uv2azelpat convert radiation
        # patterns; Connected is 0
        e = env("h=azel2uvpat(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d4_azelcut2pat(self):
        # documented azelcut2pat builds a 3-D pattern from
        # cuts; Connected is 0
        e = env("h=azelcut2pat(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d5_polarization(self):
        # documented circpol2pol/pol2circpol convert field
        # representations; Connected is 0
        e = env("h=circpol2pol(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d6_dopsteeringvec(self):
        # documented dopsteeringvec returns a Doppler
        # steering vector; Connected is 0
        e = env("h=dopsteeringvec(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d7_signal_syntax(self):
        # documented functions take signals/patterns/fields,
        # not two analytic dimensions; Launched is 0
        e = env("h=uv2azelpat(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_d8_unbuilt_names(self):
        # documented stokes and seven more remain unbuilt
        # and no array processing is simulated;
        # Launched is 0
        e = env("h=pol2circpol(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
