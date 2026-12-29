#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 850 DSP System Toolbox compat
(Lane 1).

D1-D8 from fuzz847-fa.md, half-closed honestly in
ext_compat850.py: 8 new documented MathWorks plain
names, the first eight of the sixteen-name step-847
remainder -- designoptions, validstructures, setspecs,
designFracDelayFIR, fircband, fireqint, firlpnorm,
firpr2chfb; absence of all sixteen verified against
mr.BUILTINS before building, total 6596 at the check
-- plus 8 overrides of the step-847 names; this file
adds exactly 8 names.  Sources (from the step-847
catalog, read 2026-12-28): DSP System Toolbox
function list (UK.mathworks.com/help/releases/R2023a/
dsp/referencelist.html); filter-design page
(mathworks.com/help/releases/R2023b/dsp/
filter-design.html); designMultirateFIR page
(UK.mathworks.com/help/dsp/ref/
designmultiratefir.html).  Eight documented names
stay in the labelled remainder, unbuilt: iirlpnorm,
designHighpassFIR, designBandpassFIR,
designBandstopFIR, designHighpassIIR,
designBandpassIIR, designBandstopIIR, filterBuilder.
The step-847 fuzz basket is preserved exactly,
including argument counts, and only real measurable
behaviour and honest fields were added.  No success
is faked: Launched/Connected are always 0, no filter
is designed, no coefficients are computed, no
specification or dsp.* system object is built and no
streaming or hardware runs (HasFilterDesign and
HasStreaming are 0).  The setters really store in
this process's compat registry (Stored 1,
NumCompatSettings, TotalNumModels) and the new names
really compute on their inputs (DelaySamples,
BandCoefficients, IntervalCoefficients, NormWeight,
ChannelCoefficients, name/record counts).  D1 half:
Message, real Kind/Mode/Engine text and compat
counts; single outputs stay registry structs, not
the documented specification object or filter
coefficients (pinned).  D2 half: honest zero
HasSpecObject, real NumSpecs echo and compat store;
no filter-design specification object built
(pinned).  D3 half: honest zero HasDesignMethod/
HasDesignOptions, real NumMethods/NumOptions echoes
and compat store; no real method or option returned
(pinned).  D4 half: honest zero HasFIRFilter, real
NumCoefficients echoes and compat store; no FIR
filter designed or coefficient computed (pinned).
D5 half: honest zero HasMultirateFilter, real
NumStages echo and compat store; no multirate filter
designed (pinned).  D6 half: honest zero
HasLowpassFilter, real NumCoefficients echoes and
compat store; no lowpass FIR/IIR filter designed or
implemented (pinned).  D7 half: honest zero
NumNameValuePairs and compat store; documented
response-type/order/frequency/ripple syntax not
taken (pinned).  D8 half: eight plain documented
names built and storing in the compat registry and
computing on data, eight documented names and the
dsp.* classes still absent; nothing launched,
connected, streamed or run on hardware (pinned).
Labelled guesses are in the ext_compat850.py
docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("designoptions validstructures setspecs "
       "designFracDelayFIR fircband fireqint "
       "firlpnorm firpr2chfb").split()
OVERRIDES = ("fdesign designmethods designopts "
             "firceqrip firgr designMultirateFIR "
             "designLowpassFIR "
             "designLowpassIIR").split()
REMAINING = ("iirlpnorm designHighpassFIR "
             "designBandpassFIR designBandstopFIR "
             "designHighpassIIR designBandpassIIR "
             "designBandstopIIR filterBuilder").split()
REJECTED = ("designoptionss validstructuress "
            "setspecss designFracDelayFIRs fircbands "
            "fireqints firlpnorms firpr2chfbs "
            "Designoptions Validstructures Setspecs "
            "Fircband").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat850(unittest.TestCase):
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
            "a=firgr(850101,4);"
            " b=designLowpassIIR(850101,4);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " length(a.Mode) length(a.Engine)"
            " a.Launched a.Connected a.HasCompatModel"
            " a.NumCompatSettings a.TotalNumModels"
            " length(b.Kind) length(b.Mode)"
            " b.Launched b.NumCompatSettings"
            " b.TotalNumModels b.NumNameValuePairs"
            " b.HasFilterDesign b.HasStreaming];")
        np.testing.assert_allclose(
            val(e), [1, 5, 6, 9, 0, 0, 1, 1, 2,
                     16, 6, 0, 2, 4, 0, 0, 0],
            rtol=1e-12, atol=1e-12)

    def test_d2_fdesign_fields(self):
        e = env(
            "a=fdesign(850102,3);"
            " s=[a.HasSpecObject a.NumSpecs"
            " a.Launched a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode)];")
        np.testing.assert_allclose(
            val(e), [0, 850102, 0, 1, 2, 7, 6],
            rtol=1e-12, atol=1e-12)

    def test_d3_methods_opts_fields(self):
        e = env(
            "a=designmethods(850103,2);"
            " b=designopts(850103,2);"
            " s=[a.HasDesignMethod a.NumMethods"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasDesignOptions b.NumOptions"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 850103, 0, 1, 2, 13,
                     0, 850103, 0, 2, 4, 10],
            rtol=1e-12, atol=1e-12)

    def test_d4_fir_fields(self):
        e = env(
            "a=firceqrip(850104,4);"
            " b=firgr(850104,4);"
            " s=[a.HasFIRFilter a.NumCoefficients"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasFIRFilter b.NumCoefficients"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 850104, 0, 1, 2, 9,
                     0, 850104, 0, 2, 4, 5],
            rtol=1e-12, atol=1e-12)

    def test_d5_multirate_fields(self):
        e = env(
            "a=designMultirateFIR(850105,5);"
            " s=[a.HasMultirateFilter a.NumStages"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " length(a.Mode) a.HasStreaming];")
        np.testing.assert_allclose(
            val(e), [0, 850105, 0, 1, 2, 18, 6, 0],
            rtol=1e-12, atol=1e-12)

    def test_d6_lowpass_fields(self):
        e = env(
            "a=designLowpassFIR(850106,5);"
            " b=designLowpassIIR(850106,5);"
            " s=[a.HasLowpassFilter a.NumCoefficients"
            " a.Connected a.NumCompatSettings"
            " a.TotalNumModels length(a.Kind)"
            " b.HasLowpassFilter b.NumCoefficients"
            " b.Connected b.NumCompatSettings"
            " b.TotalNumModels length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0, 850106, 0, 1, 2, 16,
                     0, 850106, 0, 2, 4, 16],
            rtol=1e-12, atol=1e-12)

    def test_d7_name_value_fields(self):
        e = env(
            "a=designopts(850108,2);"
            " b=designLowpassFIR(850109,2);"
            " s=[a.Launched a.NumNameValuePairs"
            " a.Connected a.NumCompatSettings"
            " b.Launched b.NumNameValuePairs"
            " b.Connected b.NumCompatSettings];")
        np.testing.assert_allclose(
            val(e), [0, 0, 0, 1, 0, 0, 0, 1],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 8)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        e = env(
            "a=designoptions('meth850a',850201);"
            " b=validstructures('spec850b',850202);"
            " c=setspecs('spec850c',850203);"
            " d=designFracDelayFIR(850204,0.25);"
            " e=fircband(850205,3);"
            " f=fireqint(850206,4);"
            " g=firlpnorm(850207,2);"
            " h=firpr2chfb(850208,2);"
            " s=[a.Stored a.NumCompatSettings"
            " a.Launched a.Connected"
            " a.MethodNameLength a.NumOptions"
            " a.HasDesignOptions a.OptionsReturned"
            " length(a.Kind)"
            " b.Stored b.NumCompatSettings"
            " b.Launched b.Connected b.SpecNameLength"
            " b.NumStructures b.HasValidStructures"
            " b.StructuresReturned length(b.Kind)"
            " c.Stored c.NumCompatSettings"
            " c.Launched c.Connected c.SpecNameLength"
            " c.NumSpecs c.HasSpecObject c.SpecsSet"
            " length(c.Kind)"
            " d.Stored d.NumCompatSettings"
            " d.Launched d.Connected d.Order"
            " d.FracDelay d.DelaySamples"
            " d.HasFIRFilter length(d.Kind)"
            " e.Stored e.NumCompatSettings"
            " e.Launched e.Connected e.Order"
            " e.NumBands e.BandCoefficients"
            " e.HasFIRFilter length(e.Kind)"
            " f.Stored f.NumCompatSettings"
            " f.Launched f.Connected f.Order"
            " f.NumIntervals f.IntervalCoefficients"
            " f.HasFIRFilter length(f.Kind)"
            " g.Stored g.NumCompatSettings"
            " g.Launched g.Connected g.Order"
            " g.PNorm g.NormWeight g.HasFIRFilter"
            " length(g.Kind)"
            " h.Stored h.NumCompatSettings"
            " h.Launched h.Connected h.Order"
            " h.NumChannels h.ChannelCoefficients"
            " h.HasFilterBank length(h.Kind)];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 0, 8, 850201, 0, 0, 13,
             1, 1, 0, 0, 8, 850202, 0, 0, 15,
             1, 1, 0, 0, 8, 850203, 0, 0, 8,
             1, 1, 0, 0, 850204, 0.25, 212551, 0, 12,
             1, 1, 0, 0, 850205, 3, 2550618, 0, 8,
             1, 1, 0, 0, 850206, 4, 3400828, 0, 8,
             1, 1, 0, 0, 850207, 2, 1700414, 0, 9,
             1, 1, 0, 0, 850208, 2, 1700418, 0, 10],
            rtol=1e-9, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=designoptions(123,3);"
                " s=h.MethodNameLength;",
                "h=designoptions('',3);"
                " s=h.MethodNameLength;",
                "h=designoptions('a',-1);"
                " s=h.NumOptions;",
                "h=validstructures(123,2);"
                " s=h.NumStructures;",
                "h=validstructures('a',1.5);"
                " s=h.NumStructures;",
                "h=setspecs('',2); s=h.NumSpecs;",
                "h=setspecs('a',-1); s=h.NumSpecs;",
                "h=designFracDelayFIR(0,0.5);"
                " s=h.DelaySamples;",
                "h=designFracDelayFIR(20,0);"
                " s=h.DelaySamples;",
                "h=designFracDelayFIR(20,1);"
                " s=h.DelaySamples;",
                "h=fircband(20,0);"
                " s=h.BandCoefficients;",
                "h=fircband(20);"
                " s=h.BandCoefficients;",
                "h=fireqint(20,1.5);"
                " s=h.IntervalCoefficients;",
                "h=firlpnorm(20,0.5); s=h.NormWeight;",
                "h=firlpnorm(-1,2); s=h.NormWeight;",
                "h=firpr2chfb(20,0);"
                " s=h.ChannelCoefficients;",
                "h=firpr2chfb(20,-2);"
                " s=h.ChannelCoefficients;",
                "h=fdesign(0,4); s=h.Stored;",
                "h=designLowpassFIR(2,-1);"
                " s=h.Stored;"):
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
            # step-847 basket fields, then compat fields
            total = dim1 * dim2 + dim1 + dim2
            return [code, 2, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total,
                    1, count, 1, 0, 0, 1,
                    len(kind), len(mode),
                    len("DSPSystem"),
                    1, count, 2 * count, 0, 0, 0, 1] + specific

        def new_row(code, nargs, dim1, dim2, total,
                    texts, extra_sum, kind, specific):
            return [code, nargs, dim1, dim2, total,
                    code * 100000 + dim1 * 1000
                    + dim2 * 10 + total
                    + sum(csum(t) for t in texts)
                    + extra_sum,
                    1, 1, 1, 0, 0, 0, 0, 0, 1,
                    len(kind),
                    len("DSPSystem"),
                    1] + specific

        meth = "meth850x"
        spec = "spec850x"

        for si, seed in enumerate((850, 1850, 2850)):
            rng = random.Random(seed)
            for case in range(60):
                # fresh dimension pair per case: compat
                # settings accumulate 1..8 across the
                # overrides; new names are fresh
                m = 950000 + si * 10000 + case * 100
                p = rng.randint(0, 8)
                num_options = 630000 + si * 1000 + case
                num_structs = 640000 + si * 1000 + case
                num_specs = 650000 + si * 1000 + case
                order_d = 660000 + si * 1000 + case
                delay = 0.01 * (1 + case % 9)
                order_e = 670000 + si * 1000 + case
                bands = 1 + case % 5
                order_f = 680000 + si * 1000 + case
                intervals = 1 + case % 4
                order_g = 690000 + si * 1000 + case
                pnorm = 1 + case % 4
                order_h = 700000 + si * 1000 + case
                channels = 1 + case % 3
                want = (
                    basket(1, m, p, 1, "fdesign",
                           "Create", [0, m])
                    + basket(2, m, p, 2, "designmethods",
                             "Query", [0, m])
                    + basket(3, m, p, 3, "designopts",
                             "Query", [0, m])
                    + basket(4, m, p, 4, "firceqrip",
                             "Design", [0, m])
                    + basket(5, m, p, 5, "firgr",
                             "Design", [0, m])
                    + basket(6, m, p, 6,
                             "designMultirateFIR",
                             "Design", [0, m])
                    + basket(7, m, p, 7,
                             "designLowpassFIR",
                             "Design", [0, m])
                    + basket(8, m, p, 8,
                             "designLowpassIIR",
                             "Design", [0, m])
                    + new_row(9, 2, len(meth),
                              num_options, 2, [meth], 0,
                              "DesignOptions",
                              [len(meth), num_options,
                               0, 0])
                    + new_row(10, 2, len(spec),
                              num_structs, 2, [spec], 0,
                              "ValidStructures",
                              [len(spec), num_structs,
                               0, 0])
                    + new_row(11, 2, len(spec),
                              num_specs, 2, [spec], 0,
                              "SetSpecs",
                              [len(spec), num_specs,
                               0, 0])
                    + new_row(12, 2, order_d, delay, 2,
                              [], 0, "FracDelayFIR",
                              [order_d, delay,
                               order_d * delay, 0])
                    + new_row(13, 2, order_e, bands, 2,
                              [], 0, "Fircband",
                              [order_e, bands,
                               (order_e + 1) * bands, 0])
                    + new_row(14, 2, order_f, intervals,
                              2, [], 0, "Fireqint",
                              [order_f, intervals,
                               (order_f + 1) * intervals,
                               0])
                    + new_row(15, 2, order_g, pnorm, 2,
                              [], 0, "Firlpnorm",
                              [order_g, pnorm,
                               order_g * pnorm, 0])
                    + new_row(16, 2, order_h, channels,
                              2, [], 0, "Firpr2chfb",
                              [order_h, channels,
                               (order_h + 1) * channels,
                               0]))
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
                      " {v}.HasFilterDesign"
                      " {v}.HasStreaming"
                      " length({v}.Message)>0")
                specifics = [
                    "a.HasSpecObject a.NumSpecs",
                    "b.HasDesignMethod b.NumMethods",
                    "c.HasDesignOptions c.NumOptions",
                    "d.HasFIRFilter d.NumCoefficients",
                    "e.HasFIRFilter e.NumCoefficients",
                    "f.HasMultirateFilter f.NumStages",
                    "g.HasLowpassFilter"
                    " g.NumCoefficients",
                    "h.HasLowpassFilter"
                    " h.NumCoefficients"]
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
                      " {v}.HasFilterDesign"
                      " {v}.HasStreaming"
                      " {v}.Simulated length({v}.Kind)"
                      " length({v}.Engine)"
                      " length({v}.Message)>0")
                new_specifics = [
                    "i.MethodNameLength i.NumOptions"
                    " i.HasDesignOptions"
                    " i.OptionsReturned",
                    "j.SpecNameLength j.NumStructures"
                    " j.HasValidStructures"
                    " j.StructuresReturned",
                    "k.SpecNameLength k.NumSpecs"
                    " k.HasSpecObject k.SpecsSet",
                    "l.Order l.FracDelay"
                    " l.DelaySamples l.HasFIRFilter",
                    "m.Order m.NumBands"
                    " m.BandCoefficients"
                    " m.HasFIRFilter",
                    "n.Order n.NumIntervals"
                    " n.IntervalCoefficients"
                    " n.HasFIRFilter",
                    "o.Order o.PNorm o.NormWeight"
                    " o.HasFIRFilter",
                    "p.Order p.NumChannels"
                    " p.ChannelCoefficients"
                    " p.HasFilterBank"]
                fields += " " + " ".join(
                    nw.format(v=v) + " " + spec
                    for v, spec in zip("ijklmnop",
                                       new_specifics))
                src_code = (
                    f"a=fdesign({m},{p});"
                    f" b=designmethods({m},{p});"
                    f" c=designopts({m},{p});"
                    f" d=firceqrip({m},{p});"
                    f" e=firgr({m},{p});"
                    f" f=designMultirateFIR({m},{p});"
                    f" g=designLowpassFIR({m},{p});"
                    f" h=designLowpassIIR({m},{p});"
                    f" i=designoptions('{meth}',"
                    f"{num_options});"
                    f" j=validstructures('{spec}',"
                    f"{num_structs});"
                    f" k=setspecs('{spec}',"
                    f"{num_specs});"
                    f" l=designFracDelayFIR"
                    f"({order_d},{delay!r});"
                    f" m=fircband({order_e},{bands});"
                    f" n=fireqint({order_f},"
                    f"{intervals});"
                    f" o=firlpnorm({order_g},{pnorm});"
                    f" p=firpr2chfb({order_h},"
                    f"{channels});"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz850 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=fdesign(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_spec_object(self):
        e = env("h=fdesign(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_methods_opts(self):
        e = env("h=designmethods(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_fir_design(self):
        e = env("h=firgr(2,4); s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_multirate(self):
        e = env("h=designMultirateFIR(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_lowpass(self):
        e = env("h=designLowpassFIR(2,4);"
                " s=h.Connected;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_documented_syntax(self):
        e = env("h=designopts(2,4); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=fircband(20,3); s=h.Launched;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
