#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 890 Phased Array System Toolbox
compat (Lane 1).

D1-D8 from fuzz887-fa.md, half-closed honestly in
ext_compat890.py: 8 new documented MathWorks names
from the eight step-887 remainders -- stokes, rotpat,
polellip, polratio, polloss, polsignature,
local2globalcoord, global2localcoord; absence of all
eight verified against mr.BUILTINS before building,
total 6756 at the check (moving with parallel lanes;
this file adds exactly 8) and no step-887 remainder
name is left -- plus 8 overrides of the step-887
names.  The step-887 fuzz basket is preserved exactly,
including argument counts, and only real measurable
behaviour and honest fields were added.  No success is
faked: Launched/Connected are always 0, no signal,
radiation pattern or polarized field is processed, no
ambiguity function or Doppler steering vector is
computed, no pattern is converted or rotated, no
Stokes parameter, polarization ellipse, ratio, loss
or signature is computed and no coordinate is
converted (HasArrayProcessing is 0).  The setters
really store in this process's compat registry
(Stored 1, NumCompatSettings, TotalNumModels) and the
new names really compute on their inputs (array-name/
record counts).  D1 half: Message, real Kind/Mode/
Engine text and compat counts; single outputs stay
registry structs, not the documented ambiguity
magnitude, radiation pattern or steering vector
(pinned).  D2 half: honest zero HasAmbiguityFunction/
HasPeriodicAmbiguityFunction, real
NumAmbiguityFunctions/NumPeriodicAmbiguityFunctions
echoes and compat store; no ambiguity function
computed (pinned).  D3 half: honest zero
HasAzElToUvPattern/HasUvToAzElPattern, real
NumAzElToUvPatterns/NumUvToAzElPatterns echoes and
compat store; no pattern converted (pinned).  D4
half: honest zero HasAzElCutPattern, real
NumAzElCutPatterns echo and compat store; no 3-D
pattern built from cuts (pinned).  D5 half: honest
zero HasCircularToLinearPolarization/
HasLinearToCircularPolarization, real
NumCircularToLinearPolarizations/
NumLinearToCircularPolarizations echoes and compat
store; no field representation converted (pinned).
D6 half: honest zero HasDopplerSteeringVector, real
NumDopplerSteeringVectors echo and compat store; no
Doppler steering vector computed (pinned).  D7 half:
honest zero NumNameValuePairs and compat store;
documented signal/pattern/field syntax not taken
(pinned).  D8 half: all eight documented remainder
names built and storing in the compat registry and
computing on data, none left unbuilt; nothing
launched, connected or processed (pinned).  Labelled
guesses are in the ext_compat890.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("stokes rotpat polellip polratio polloss "
       "polsignature local2globalcoord "
       "global2localcoord").split()
OVERRIDES = ("ambgfun pambgfun azel2uvpat uv2azelpat "
             "azelcut2pat circpol2pol pol2circpol "
             "dopsteeringvec").split()
REMAINING = []
REJECTED = ("stokess rotpats polellips polratios "
            "pollosss polsignatures "
            "local2globalcoords global2localcoords "
            "Stokes Rotpat Polellip Polloss").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat890(unittest.TestCase):
    def test_names_present(self):
        self.assertEqual(len(NEW), 8)
        self.assertEqual(len(OVERRIDES), 8)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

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

    def test_d1_message_and_kind(self):
        e = env(
            "a=pol2circpol(890101,4);"
            " b=dopsteeringvec(890101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasArrayProcessing];")
        np.testing.assert_allclose(
            val(e), [1, len("pol2circpol"),
                     len("Polarization"),
                     len("PHASEDARRAY"),
                     0, 0, 1, 1, 2,
                     len("dopsteeringvec"),
                     len("Steering"), 0,
                     2, 4, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_ambiguity_fields(self):
        e = env(
            "a=ambgfun(890102,3);"
            " b=pambgfun(890102,3);"
            " s=[a.HasAmbiguityFunction"
            " a.NumAmbiguityFunctions a.Launched"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " b.HasPeriodicAmbiguityFunction"
            " b.NumPeriodicAmbiguityFunctions"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode) a.HasArrayProcessing];")
        np.testing.assert_allclose(
            val(e), [0, 890102, 0, 1, 2,
                     len("ambgfun"),
                     len("Ambiguity"),
                     0, 890102, 0, 2, 4,
                     len("pambgfun"),
                     len("Ambiguity"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d3_pattern_convert_fields(self):
        e = env(
            "a=azel2uvpat(890103,2);"
            " b=uv2azelpat(890103,2);"
            " s=[a.HasAzElToUvPattern"
            " a.NumAzElToUvPatterns a.Connected"
            " a.NumCompatSettings a.TotalNumModels"
            " length(a.Kind) length(a.Mode)"
            " b.HasUvToAzElPattern"
            " b.NumUvToAzElPatterns"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 890103, 0, 1, 2,
                     len("azel2uvpat"),
                     len("Pattern"),
                     0, 890103, 0, 2, 4,
                     len("uv2azelpat"),
                     len("Pattern")],
            rtol=1e-12, atol=1e-12)

    def test_d4_azelcut_fields(self):
        e = env(
            "a=azelcut2pat(890104,4);"
            " s=[a.HasAzElCutPattern"
            " a.NumAzElCutPatterns"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasArrayProcessing];")
        np.testing.assert_allclose(
            val(e), [0, 890104, 0, 1, 2,
                     len("azelcut2pat"),
                     len("Pattern"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d5_polarization_fields(self):
        e = env(
            "a=circpol2pol(890105,5);"
            " b=pol2circpol(890105,5);"
            " s=[a.HasCircularToLinearPolarization"
            " a.NumCircularToLinearPolarizations"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)"
            " b.HasLinearToCircularPolarization"
            " b.NumLinearToCircularPolarizations"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)"
            " length(b.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 890105, 0, 1, 2,
                     len("circpol2pol"),
                     len("Polarization"),
                     0, 890105, 0, 2, 4,
                     len("pol2circpol"),
                     len("Polarization")],
            rtol=1e-12, atol=1e-12)

    def test_d6_dopsteering_fields(self):
        e = env(
            "a=dopsteeringvec(890106,5);"
            " s=[a.HasDopplerSteeringVector"
            " a.NumDopplerSteeringVectors"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasArrayProcessing];")
        np.testing.assert_allclose(
            val(e), [0, 890106, 0, 1, 2,
                     len("dopsteeringvec"),
                     len("Steering"), 0],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=circpol2pol(890108,2);"
            " b=pol2circpol(890109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 0)
        e = env(
            "a=stokes('pat890a',890201);"
            "b=rotpat('pat890bb',890202);"
            "c=polellip('pat890ccc',890203);"
            "d=polratio('pat890dddd',890204);"
            "e=polloss('pat890eeeee',890205);"
            "f=polsignature('pat890ffffff',890206);"
            "g=local2globalcoord('pat890ggggggg',890207);"
            "h=global2localcoord('pat890hhhhhhhh',890208);"
            " s=[a.Stored a.NumCompatSettings a.Launched a.Connected a.ArrayNameLength a.NumStokesVectors a.HasStokesVector a.StokesVectorsComputed length(a.Kind) b.Stored b.NumCompatSettings b.Launched b.Connected b.ArrayNameLength b.NumRotatedPatterns b.HasRotatedPattern b.PatternsRotated length(b.Kind) c.Stored c.NumCompatSettings c.Launched c.Connected c.ArrayNameLength c.NumPolarizationEllipses c.HasPolarizationEllipse c.PolarizationEllipsesComputed length(c.Kind) d.Stored d.NumCompatSettings d.Launched d.Connected d.ArrayNameLength d.NumPolarizationRatios d.HasPolarizationRatio d.PolarizationRatiosComputed length(d.Kind) e.Stored e.NumCompatSettings e.Launched e.Connected e.ArrayNameLength e.NumPolarizationLosses e.HasPolarizationLoss e.PolarizationLossesComputed length(e.Kind) f.Stored f.NumCompatSettings f.Launched f.Connected f.ArrayNameLength f.NumPolarizationSignatures f.HasPolarizationSignature f.PolarizationSignaturesComputed length(f.Kind) g.Stored g.NumCompatSettings g.Launched g.Connected g.ArrayNameLength g.NumLocalToGlobalCoords g.HasLocalToGlobalCoord g.LocalToGlobalCoordsConverted length(g.Kind) h.Stored h.NumCompatSettings h.Launched h.Connected h.ArrayNameLength h.NumGlobalToLocalCoords h.HasGlobalToLocalCoord h.GlobalToLocalCoordsConverted length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 7, 890201, 0, 0,
             len("stokes"),
             1, 1, 0, 0, 8, 890202, 0, 0,
             len("rotpat"),
             1, 1, 0, 0, 9, 890203, 0, 0,
             len("polellip"),
             1, 1, 0, 0, 10, 890204, 0, 0,
             len("polratio"),
             1, 1, 0, 0, 11, 890205, 0, 0,
             len("polloss"),
             1, 1, 0, 0, 12, 890206, 0, 0,
             len("polsignature"),
             1, 1, 0, 0, 13, 890207, 0, 0,
             len("local2globalcoord"),
             1, 1, 0, 0, 14, 890208, 0, 0,
             len("global2localcoord")],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=stokes(123,3); s=h.ArrayNameLength;",
                "h=stokes('',3); s=h.ArrayNameLength;",
                "h=stokes('a',-1); s=h.NumStokesVectors;",
                "h=rotpat('a',-1); s=h.NumRotatedPatterns;",
                "h=polellip('a',-1); s=h.NumPolarizationEllipses;",
                "h=polratio('a',-1); s=h.NumPolarizationRatios;",
                "h=polloss('a',-1); s=h.NumPolarizationLosses;",
                "h=polsignature('a',-1); s=h.NumPolarizationSignatures;",
                "h=local2globalcoord('a',-1); s=h.NumLocalToGlobalCoords;",
                "h=global2localcoord('a',-1); s=h.NumGlobalToLocalCoords;",
                "h=rotpat('',2); s=h.NumRotatedPatterns;",
                "h=rotpat('a',1.5); s=h.NumRotatedPatterns;",
                "h=polellip(123,1); s=h.NumPolarizationEllipses;",
                "h=polratio('a'); s=h.NumPolarizationRatios;",
                "h=polratio('a',2,3); s=h.NumPolarizationRatios;",
                "h=ambgfun(0,4); s=h.Stored;",
                "h=dopsteeringvec(2,-1); s=h.Stored;",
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
            # step-887 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("PHASEDARRAY"),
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
                    len("PHASEDARRAY"),
                    1] + specific

        # distinct name lengths isolate each new name's
        # compat-registry dimension pair
        arrays = ["pat890a", "pat890bb", "pat890ccc",
                  "pat890dddd", "pat890eeeee",
                  "pat890ffffff", "pat890ggggggg",
                  "pat890hhhhhhhh"]
        new_names = ["stokes",
                     "rotpat",
                     "polellip",
                     "polratio",
                     "polloss",
                     "polsignature",
                     "local2globalcoord",
                     "global2localcoord"]

        for si, seed in enumerate((890, 1890, 2890)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 990000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                counts = [790000 + si * 1000 + case
                          + i * 10000 for i in range(8)]
                want = (
                    basket(1, m, p, 1,
                           "ambgfun",
                           "Ambiguity", [0, m]) +
                    basket(2, m, p, 2,
                           "pambgfun",
                           "Ambiguity", [0, m]) +
                    basket(3, m, p, 3,
                           "azel2uvpat",
                           "Pattern", [0, m]) +
                    basket(4, m, p, 4,
                           "uv2azelpat",
                           "Pattern", [0, m]) +
                    basket(5, m, p, 5,
                           "azelcut2pat",
                           "Pattern", [0, m]) +
                    basket(6, m, p, 6,
                           "circpol2pol",
                           "Polarization", [0, m]) +
                    basket(7, m, p, 7,
                           "pol2circpol",
                           "Polarization", [0, m]) +
                    basket(8, m, p, 8, "dopsteeringvec",
                           "Steering", [0, m]))
                for i in range(8):
                    want += new_row(
                        9 + i, 2, len(arrays[i]),
                        counts[i], 2, [arrays[i]], 0,
                        new_names[i],
                        [len(arrays[i]), counts[i], 0, 0])
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumModels {v}.NumType"
                      " {v}.Launched {v}.Connected"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Mode)"
                      " length({v}.Engine)"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumModels"
                      " {v}.NumNameValuePairs"
                      " {v}.HasArrayProcessing"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasAmbiguityFunction a.NumAmbiguityFunctions",
                    "b.HasPeriodicAmbiguityFunction b.NumPeriodicAmbiguityFunctions",
                    "c.HasAzElToUvPattern c.NumAzElToUvPatterns",
                    "d.HasUvToAzElPattern d.NumUvToAzElPatterns",
                    "e.HasAzElCutPattern e.NumAzElCutPatterns",
                    "f.HasCircularToLinearPolarization f.NumCircularToLinearPolarizations",
                    "g.HasLinearToCircularPolarization g.NumLinearToCircularPolarizations",
                    "h.HasDopplerSteeringVector h.NumDopplerSteeringVectors",
                ]
                fields = " ".join(
                    ov.format(v=v) + " " + spec
                    for v, spec in zip("abcdefgh",
                                       specifics))
                nw = ("{v}.TypeCode {v}.NumArgs {v}.Dim1"
                      " {v}.Dim2 {v}.TotalParams"
                      " {v}.Checksum {v}.Stored"
                      " {v}.HasCompatModel"
                      " {v}.NumCompatSettings"
                      " {v}.Launched {v}.Connected"
                      " {v}.NumNameValuePairs"
                      " {v}.HasArrayProcessing"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.ArrayNameLength i.NumStokesVectors"
                    " i.HasStokesVector"
                    " i.StokesVectorsComputed",
                    "j.ArrayNameLength j.NumRotatedPatterns"
                    " j.HasRotatedPattern"
                    " j.PatternsRotated",
                    "k.ArrayNameLength k.NumPolarizationEllipses"
                    " k.HasPolarizationEllipse"
                    " k.PolarizationEllipsesComputed",
                    "l.ArrayNameLength l.NumPolarizationRatios"
                    " l.HasPolarizationRatio"
                    " l.PolarizationRatiosComputed",
                    "m.ArrayNameLength m.NumPolarizationLosses"
                    " m.HasPolarizationLoss"
                    " m.PolarizationLossesComputed",
                    "n.ArrayNameLength n.NumPolarizationSignatures"
                    " n.HasPolarizationSignature"
                    " n.PolarizationSignaturesComputed",
                    "o.ArrayNameLength o.NumLocalToGlobalCoords"
                    " o.HasLocalToGlobalCoord"
                    " o.LocalToGlobalCoordsConverted",
                    "q.ArrayNameLength q.NumGlobalToLocalCoords"
                    " q.HasGlobalToLocalCoord"
                    " q.GlobalToLocalCoordsConverted",
                ]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnoq",
                                       new_specifics))
                src_code = (
                    f" a=ambgfun({m},{p});"
                    f" b=pambgfun({m},{p});"
                    f" c=azel2uvpat({m},{p});"
                    f" d=uv2azelpat({m},{p});"
                    f" e=azelcut2pat({m},{p});"
                    f" f=circpol2pol({m},{p});"
                    f" g=pol2circpol({m},{p});"
                    f" h=dopsteeringvec({m},{p});"
                    f" i=stokes"
                    f"('{arrays[0]}',{counts[0]});"
                    f" j=rotpat"
                    f"('{arrays[1]}',{counts[1]});"
                    f" k=polellip"
                    f"('{arrays[2]}',{counts[2]});"
                    f" l=polratio"
                    f"('{arrays[3]}',{counts[3]});"
                    f" m=polloss"
                    f"('{arrays[4]}',{counts[4]});"
                    f" n=polsignature"
                    f"('{arrays[5]}',{counts[5]});"
                    f" o=local2globalcoord"
                    f"('{arrays[6]}',{counts[6]});"
                    f" q=global2localcoord"
                    f"('{arrays[7]}',{counts[7]});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz890 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=ambgfun(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_ambiguity(self):
        e = env("h=pambgfun(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_pattern_convert(self):
        e = env("h=azel2uvpat(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_azelcut(self):
        e = env("h=azelcut2pat(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_polarization(self):
        e = env("h=circpol2pol(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_dopsteering(self):
        e = env("h=dopsteeringvec(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_signal_syntax(self):
        e = env("h=uv2azelpat(2,4);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=global2localcoord('pat890z',1);"
                " s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
