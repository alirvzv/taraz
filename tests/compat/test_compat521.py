#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 521 (Lane 1, compatibility): closing the
D1-D8 catalogue of step 518 RF circuit elements.

D1 closed (class/isa/isobject), D2 closed (sparameters and
groupdelay for elements and circuits, analytic ABCD/MNA
models), D3 half-closed (all 14 catalogue names built with
documented defaults; analysis where documented/analytic,
explicit errors where the model is undocumented), D4
half-closed (fieldnames hides the house Type marker; direct
s.Type and isfield remain), D5/D6 pins kept (struct
representation; bare-constructor list lives in mr.py), D7
half-closed (both Phaseshift/PhaseShift spellings carried,
the docs contradict themselves), D8 resolved (C=0 meanings,
negative Attenuation is gain, coupling endpoints work,
noisefigure of transmission lines).

Anchors are the official MathWorks examples: rfbudget Friis
cascade (TG [4 4 14], IIP3 [inf 9 9], SNR 73.98), rffilter
default DesignData (L 7.9577e-9, C 6.3662e-12, lclowpasstee)
and the documented bandpass lcladder values, Chebyshev
group delay 1.4403e-9 at 1.9 GHz, rfantenna TransmitReceive
Parameters -0.0025 for Z=[45 55], coaxial getZ0
38.4927-0.0201i at 6 GHz (checked through the S matrix of a
matched-length line against an independent RLGC computation
written here), circuit resistor example (series 50 ohm in a
100 ohm system: S21=0.8, S11=0.2).

Seeded fuzz (seed 521521) against analytic identities written
independently in this file: series/shunt/attenuator/
phaseshift/mutual S matrices, circuit nodal analysis versus
ABCD cascade, Friis cascade, group delay versus analytic
derivative.
"""
import math
import unittest

import numpy as np

import mr

NAMES = ("circuit add setports clone rfbudget amplifier "
         "modulator rfelement nport lcladder rffilter "
         "rfantenna txlineMicrostrip txlineCoaxial "
         "groupdelay").split()
REJECTED = ("txline rfFilter circuitElement groupDelay "
            "cloneElement").split()


def env(src):
    return mr.run_source(src).env


def val(src, var="v"):
    return env(src)[var]


class TestCompat521(unittest.TestCase):
    def test_exist_built_and_rejected(self):
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(NAMES))
        src += "".join(f"b{i}=exist('{n}');"
                       for i, n in enumerate(REJECTED))
        e = env(src)
        self.assertEqual([e[f"a{i}"][0, 0]
                          for i in range(len(NAMES))],
                         [5] * len(NAMES))
        self.assertEqual([e[f"b{i}"][0, 0]
                          for i in range(len(REJECTED))],
                         [0] * len(REJECTED))

    def test_d1_class_isa_isobject(self):
        cases = [
            ("capacitor(1e-6)", "capacitor"),
            ("inductor(1e-9)", "inductor"),
            ("resistor(50)", "resistor"),
            ("attenuator()", "attenuator"),
            ("seriesRLC()", "seriesRLC"),
            ("shuntRLC()", "shuntRLC"),
            ("mutualInductor()", "mutualInductor"),
            ("phaseshift()", "phaseshift"),
            ("amplifier()", "amplifier"),
            ("modulator()", "modulator"),
            ("rfelement()", "rfelement"),
            ("rffilter()", "rffilter"),
            ("lcladder(rffilter())", "lcladder"),
            ("rfantenna()", "rfantenna"),
            ("txlineCoaxial()", "txlineCoaxial"),
            ("txlineMicrostrip()", "txlineMicrostrip"),
            ("circuit()", "circuit"),
            ("rfbudget()", "rfbudget"),
        ]
        for expr, cls in cases:
            e = env(f"x={expr};c=class(x);i=isa(x,'{cls}');"
                    f"o=isobject(x);")
            self.assertEqual(e["c"], cls, expr)
            self.assertTrue(bool(e["i"][0, 0]), expr)
            self.assertTrue(bool(e["o"][0, 0]), expr)
        e = env("x=seriesRLC();i=isa(x,'shuntRLC');"
                "s=struct('a',1);c=class(s);o=isobject(s);")
        self.assertFalse(bool(e["i"][0, 0]))
        self.assertEqual(e["c"], "struct")
        self.assertFalse(bool(e["o"][0, 0]))

    def test_d4_fieldnames_hides_marker(self):
        e = env("f=fieldnames(seriesRLC());")
        fields = [r[0] for r in e["f"].data]
        self.assertNotIn("Type", fields)
        self.assertEqual(fields, ["Name", "R", "L", "C",
                                  "NumPorts", "Terminals"])
        # documented Type stays visible
        e = env("f=fieldnames(rfantenna());")
        self.assertIn("Type", [r[0] for r in e["f"].data])
        e = env("f=fieldnames(txlineMicrostrip());")
        self.assertIn("Type", [r[0] for r in e["f"].data])
        # plain struct fieldnames untouched
        e = env("f=fieldnames(struct('Type',1,'a',2));")
        self.assertEqual([r[0] for r in e["f"].data],
                         ["Type", "a"])

    def test_d7_phaseshift_both_spellings(self):
        e = env("p=phaseshift('PhaseShift',25);"
                "a=p.Phaseshift;b=p.PhaseShift;")
        self.assertEqual(e["a"][0, 0], 25)
        self.assertEqual(e["b"][0, 0], 25)
        e = env("p=phaseshift('Phaseshift',30);b=p.PhaseShift;")
        self.assertEqual(e["b"][0, 0], 30)

    def test_d2_sparameters_anchors(self):
        # attenuator official example shape + independent
        # Pozar ABCD->S check
        e = env("att=attenuator('Attenuation',18,'Zin',600,"
                "'Zout',600);s=sparameters(att,3e3);"
                "p=s.Parameters;z=s.Impedance;")
        self.assertEqual(e["p"].shape, (2, 2))
        self.assertEqual(e["z"][0, 0], 50)
        k = 10 ** (18 / 20)
        a_ = d_ = (k + 1 / k) / 2
        b_ = 600 * (k - 1 / k) / 2
        c_ = (k - 1 / k) / (2 * 600)
        den = a_ * 50 + b_ + c_ * 2500 + d_ * 50
        s11 = (a_ * 50 + b_ - c_ * 2500 - d_ * 50) / den
        s21 = 2 * 50 / den
        self.assertAlmostEqual(e["p"][0, 0], s11, places=12)
        self.assertAlmostEqual(e["p"][1, 0], s21, places=12)
        # phaseshift official example: S21 = exp(-j*25 deg)
        e = env("p=phaseshift('PhaseShift',25);"
                "s=sparameters(p,3e9);m=s.Parameters;")
        self.assertAlmostEqual(
            e["m"][1, 0], np.exp(-1j * math.radians(25)),
            places=12)
        self.assertAlmostEqual(e["m"][0, 0], 0, places=12)
        # seriesRLC default is a thru (D8: C=0 absent)
        e = env("s=sparameters(seriesRLC(),1e9);m=s.Parameters;")
        self.assertAlmostEqual(e["m"][1, 0], 1, places=12)
        # shuntRLC default is a thru (open branch)
        e = env("s=sparameters(shuntRLC(),1e9);m=s.Parameters;")
        self.assertAlmostEqual(e["m"][1, 0], 1, places=12)
        # negative Attenuation is gain (D8)
        e = env("s=sparameters(attenuator('Attenuation',-6),"
                "1e9);m=s.Parameters;")
        self.assertAlmostEqual(e["m"][1, 0], 10 ** (6 / 20),
                               places=12)
        # coupling endpoints (D8): k=0 diagonal, k=1 finite
        e = env("mi=mutualInductor('CouplingCoefficient',0);"
                "s=sparameters(mi,1e9);m=s.Parameters;")
        self.assertAlmostEqual(e["m"][1, 0], 0, places=12)
        e = env("mi=mutualInductor('CouplingCoefficient',1);"
                "s=sparameters(mi,1e9);m=s.Parameters;")
        self.assertTrue(np.all(np.isfinite(e["m"])))
        # rfantenna TransmitReceive documented anchor -0.0025
        e = env("ant=rfantenna('Type','TransmitReceive',"
                "'Z',[45 55]);s=sparameters(ant,1e9);"
                "m=s.Parameters;")
        self.assertAlmostEqual(e["m"][0, 0].real, -0.0025,
                               places=4)

    def test_documented_defaults(self):
        e = env("a=amplifier();n=a.Name;g=a.Gain;nf=a.NF;"
                "o=a.OIP3;z=a.Zin;u=a.UseNetworkData;")
        self.assertEqual(e["n"], "Amplifier")
        self.assertEqual((e["g"][0, 0], e["nf"][0, 0],
                          e["z"][0, 0], e["u"][0, 0]),
                         (0, 0, 50, 0))
        self.assertTrue(math.isinf(e["o"][0, 0]))
        e = env("m=modulator();lo=m.LO;ct=m.ConverterType;"
                "ir=m.ImageReject;")
        self.assertEqual(e["lo"][0, 0], 1e9)
        self.assertEqual(e["ct"], "Up")
        self.assertEqual(e["ir"][0, 0], 1)
        e = env("r=rfelement();n=r.Name;")
        self.assertEqual(e["n"], "RFelement")
        e = env("f=rffilter();t=f.FilterType;r=f.ResponseType;"
                "o=f.FilterOrder;u=f.UseFilterOrder;"
                "pa=f.PassbandAttenuation;sa=f.StopbandAttenuation;")
        self.assertEqual((e["t"], e["r"]), ("Butterworth",
                                            "Lowpass"))
        self.assertEqual((e["o"][0, 0], e["u"][0, 0]), (3, 1))
        self.assertAlmostEqual(e["pa"][0, 0],
                               10 * math.log10(2), places=12)
        self.assertEqual(e["sa"][0, 0], 40)
        e = env("a=rfantenna();t=a.Type;g=a.Gain;z=a.Z;"
                "e=a.TxEIRP;p=a.PathLoss;")
        self.assertEqual(e["t"], "Transmitter")
        self.assertEqual((e["g"][0, 0], e["z"][0, 0],
                          e["e"][0, 0], e["p"][0, 0]),
                         (0, 50, -30, 0))
        e = env("t=txlineCoaxial();o=t.OuterRadius;"
                "i=t.InnerRadius;er=t.EpsilonR;l=t.LineLength;")
        self.assertEqual((e["o"][0, 0], e["i"][0, 0],
                          e["er"][0, 0], e["l"][0, 0]),
                         (0.0026, 7.25e-4, 2.3, 0.01))
        e = env("t=txlineMicrostrip();w=t.Width;h=t.Height;"
                "er=t.EpsilonR;ty=t.Type;")
        self.assertEqual((e["w"][0, 0], e["h"][0, 0],
                          e["er"][0, 0]), (6e-4, 6.35e-4, 9.8))
        self.assertEqual(e["ty"], "Standard")
        e = env("b=rfbudget();s=b.Solver;au=b.AutoUpdate;")
        self.assertEqual(e["s"], "Friis")
        self.assertEqual(e["au"][0, 0], 1)
        e = env("c=circuit();n=c.Name;p=c.NumPorts;")
        self.assertEqual(e["n"], "unnamed")
        self.assertEqual(e["p"][0, 0], 0)

    def test_rffilter_anchors(self):
        # default DesignData documented anchor
        e = env("f=rffilter();l=f.DesignData.Inductors;"
                "c=f.DesignData.Capacitors;"
                "t=f.DesignData.Topology;")
        np.testing.assert_allclose(
            e["l"].ravel(), [7.9577e-9, 7.9577e-9], rtol=1e-4)
        np.testing.assert_allclose(
            e["c"].ravel(), [6.3662e-12], rtol=1e-4)
        self.assertEqual(e["t"], "lclowpasstee")
        # documented bandpass lcladder values (order 11)
        e = env("f=rffilter('ResponseType','Bandpass',"
                "'PassbandFrequency',[950e6 2200e6],"
                "'StopbandFrequency',[770e6 3000e6],"
                "'PassbandAttenuation',3,"
                "'StopbandAttenuation',40);"
                "l=lcladder(f);li=l.Inductances;"
                "lc=l.Capacitances;o=f.FilterOrder;")
        self.assertEqual(e["o"][0, 0], 11)
        doc_l = [1.8116e-9, 5.7297e-9, 8.3361e-9, 2.8294e-9,
                 1.2214e-8, 2.3802e-9]
        doc_c = [6.6900e-12, 2.1152e-12, 1.4539e-12,
                 4.2835e-12, 9.9228e-13, 5.0919e-12]
        np.testing.assert_allclose(
            e["li"].ravel()[:6], doc_l, rtol=1e-3)
        np.testing.assert_allclose(
            e["lc"].ravel()[:6], doc_c, rtol=1e-3)
        # Chebyshev group delay documented anchor
        e = env("f=rffilter('FilterType','Chebyshev',"
                "'ResponseType','Lowpass',"
                "'PassbandFrequency',2e9,'FilterOrder',5,"
                "'Implementation','LC Pi');"
                "gd=groupdelay(f,1.9e9);")
        self.assertAlmostEqual(e["gd"][0, 0], 1.4403e-9,
                               delta=2e-12)

    def test_rfbudget_anchor(self):
        e = env("b=rfbudget({amplifier('Gain',4),"
                "modulator('OIP3',13),rfelement('Gain',10)},"
                "2.1e9,-30,10e6);tg=b.TransducerGain;"
                "nf=b.NF;i3=b.IIP3;o3=b.OIP3;op=b.OutputPower;"
                "of=b.OutputFrequency;snr=b.SNR;")
        np.testing.assert_allclose(e["tg"].ravel(), [4, 4, 14])
        np.testing.assert_allclose(e["nf"].ravel(), [0, 0, 0])
        self.assertTrue(math.isinf(e["i3"].ravel()[0]))
        np.testing.assert_allclose(e["i3"].ravel()[1:], [9, 9])
        np.testing.assert_allclose(e["o3"].ravel()[1:],
                                   [13, 23])
        np.testing.assert_allclose(e["op"].ravel(),
                                   [-26, -26, -16])
        np.testing.assert_allclose(e["of"].ravel(),
                                   [2.1e9, 3.1e9, 3.1e9])
        self.assertAlmostEqual(e["snr"].ravel()[-1], 73.98,
                               delta=0.01)
        # name-value form
        e = env("b=rfbudget('Elements',"
                "{amplifier('Gain',10,'NF',3)},"
                "'InputFrequency',1e9,"
                "'AvailableInputPower',-20,"
                "'SignalBandwidth',1e6);tg=b.TransducerGain;"
                "nf=b.NF;")
        np.testing.assert_allclose(e["tg"].ravel(), [10])
        np.testing.assert_allclose(e["nf"].ravel(), [3])

    def test_circuit_anchors(self):
        # documented resistor example: series 50 in 100 ohm
        e = env("c=circuit();h=add(c,[1 2],resistor(50,'R50'));"
                "setports(c,[1 0],[2 0]);"
                "s=sparameters(c,1e9,100);m=s.Parameters;"
                "nm=c.ElementNames;")
        self.assertAlmostEqual(e["m"][1, 0], 0.8, places=12)
        self.assertAlmostEqual(e["m"][0, 0], 0.2, places=12)
        self.assertEqual(e["nm"].data, [["R50"]])
        # cascade documented names and nodes
        e = env("c=circuit([amplifier() amplifier()]);"
                "nm=c.ElementNames;nd=c.Nodes;")
        self.assertEqual(e["nm"].data,
                         [["Amplifier", "Amplifier_1"]])
        np.testing.assert_allclose(e["nd"].ravel(), [0, 1, 2, 3])
        # cascade of two 10 dB amplifiers: S21 = 100 in power
        # waves at 50 ohm (20 dB)
        e = env("c=circuit([amplifier('Gain',10) "
                "amplifier('Gain',10)]);"
                "s=sparameters(c,1e9);m=s.Parameters;")
        self.assertAlmostEqual(abs(e["m"][1, 0]), 10, places=9)
        # clone independence
        e = env("a=amplifier('Gain',4);b=clone(a);"
                "b.Gain=9;g=a.Gain;")
        self.assertEqual(e["g"][0, 0], 4)
        # ports unset is an explicit error
        with self.assertRaises(Exception):
            env("c=circuit();add(c,[1 2],resistor(50));"
                "s=sparameters(c,1e9);")

    def test_txline_anchors(self):
        # coaxial getZ0 anchor through S of a line whose
        # length is a quarter wave at 6 GHz in the dielectric:
        # independent RLGC computation here
        mu0 = 4e-7 * math.pi
        eps0 = 8.8541878128e-12
        a_r, b_r, er, sigma, f = 0.45e-3, 1.47e-3, 3.4, 5.8e7, 6e9
        w = 2 * math.pi * f
        lp = mu0 / (2 * math.pi) * math.log(b_r / a_r)
        cp = 2 * math.pi * eps0 * er / math.log(b_r / a_r)
        rs = math.sqrt(math.pi * f * mu0 / sigma)
        rp = rs / (2 * math.pi) * (1 / a_r + 1 / b_r)
        z0_line = np.sqrt((rp + 1j * w * lp) / (1j * w * cp))
        self.assertAlmostEqual(z0_line.real, 38.4927, places=4)
        self.assertAlmostEqual(z0_line.imag, -0.0201, places=4)
        gamma = np.sqrt((rp + 1j * w * lp) * (1j * w * cp))
        length = 0.01
        abcd = np.array(
            [[np.cosh(gamma * length),
              z0_line * np.sinh(gamma * length)],
             [np.sinh(gamma * length) / z0_line,
              np.cosh(gamma * length)]])
        den = abcd[0, 0] * 50 + abcd[0, 1] + abcd[1, 0] * 2500 \
            + abcd[1, 1] * 50
        s21 = 100 / den
        e = env("t=txlineCoaxial('OuterRadius',1.47e-3,"
                "'InnerRadius',0.45e-3,'EpsilonR',3.4,"
                "'SigmaCond',5.8e7);s=sparameters(t,6e9);"
                "m=s.Parameters;")
        self.assertAlmostEqual(e["m"][1, 0], s21, places=10)
        # lossless line noise figure is 0 dB (D8)
        e = env("t=txlineCoaxial();nf=noisefigure(t,1e9);")
        self.assertAlmostEqual(e["nf"][0, 0], 0, places=9)
        # microstrip default geometry is near 50 ohm:
        # |S11| small at 1 GHz under Hammerstad model
        e = env("t=txlineMicrostrip();s=sparameters(t,1e9);"
                "m=s.Parameters;")
        self.assertLess(abs(e["m"][0, 0]), 0.02)
        self.assertAlmostEqual(abs(e["m"][1, 0]), 1, places=6)

    def test_groupdelay_forms(self):
        # phaseshift: constant phase, zero group delay
        e = env("gd=groupdelay(phaseshift('Phaseshift',90),"
                "1e9);")
        self.assertAlmostEqual(e["gd"][0, 0], 0, delta=1e-15)
        # matched line: gd = length*sqrt(er)/c
        e = env("t=txlineCoaxial('EpsilonR',2.3,"
                "'LineLength',0.1);gd=groupdelay(t,1e9);")
        expect = 0.1 * math.sqrt(2.3) / 299792458.0
        self.assertAlmostEqual(e["gd"][0, 0], expect,
                               delta=expect * 0.02)
        # data object form
        e = env("s=sparameters(txlineCoaxial('LineLength',0.1),"
                "[0.9e9 1e9 1.1e9]);gd=groupdelay(s);")
        self.assertEqual(e["gd"].shape, (3, 1))
        self.assertTrue(np.all(e["gd"] > 0))

    def test_invalid_inputs_error(self):
        bad = [
            "amplifier('NF',-1)",
            "amplifier('Bogus',1)",
            "modulator('ConverterType','Sideways')",
            "rffilter('FilterType','Elliptic')",
            "rffilter('FilterType','InverseChebyshev')",
            "rffilter('Implementation','Transfer function')",
            "rfantenna('Gain',-1)",
            "txlineCoaxial('InnerRadius',1,'OuterRadius',0.5);"
            "s=sparameters(txlineCoaxial('InnerRadius',1,"
            "'OuterRadius',0.5),1e9)",
            "s=sparameters(txlineMicrostrip('Type','Embedded'),"
            "1e9)",
            "b=rfbudget({amplifier()},1e9,-30,1e6,"
            "'Solver','HarmonicBalance')",
            "n=nport()",
            "c=circuit();add(c,[1],resistor(50))",
            "gd=groupdelay(42)",
        ]
        for src in bad:
            with self.assertRaises(Exception, msg=src):
                env(src)

    def test_help_examples_run(self):
        for name in NAMES:
            help_text = mr.BUILTIN_HELP[name]
            examples = [line.split("مثال:", 1)[1].strip()
                        for line in help_text.splitlines()
                        if "مثال:" in line]
            self.assertTrue(examples, name)
            for src in examples:
                env(src)

    @unittest.expectedFailure
    def test_d5_assignment_revalidation_pin(self):
        # struct representation: assignment is not revalidated
        with self.assertRaises(Exception):
            env("a=amplifier();a.NF=-3;")

    def test_d6_bare_constructor_pin(self):
        # bare-name list lives in mr.py, untouched this lane
        e = env("f=rffilter;o=f.FilterOrder;")
        self.assertEqual(e["o"][0, 0], 3)

    @unittest.expectedFailure
    def test_heterogeneous_array_pin(self):
        # documented rfbudget([a m r]) heterogeneous array form
        # cannot exist over struct representation; cell form
        # is the documented alternative and works
        e = env("b=rfbudget([amplifier() modulator()],"
                "1e9,-30,1e6);tg=b.TransducerGain;")
        self.assertEqual(e["tg"].shape, (1, 2))

    def test_seeded_fuzz(self):
        rng = np.random.default_rng(521521)
        cases = 0
        mismatches = 0
        for _ in range(600):
            kind = int(rng.integers(0, 6))
            f = float(10 ** rng.uniform(6, 10))
            w = 2 * math.pi * f
            if kind == 0:  # seriesRLC S21 analytic
                r = float(rng.uniform(0, 200))
                lv = float(rng.uniform(0, 1e-7))
                cv = float(rng.uniform(0, 1e-10))
                z = r + 1j * w * lv + (1 / (1j * w * cv)
                                       if cv > 0 else 0)
                expect = 100 / (100 + z)
                e = env(f"s=sparameters(seriesRLC('R',{r!r},"
                        f"'L',{lv!r},'C',{cv!r}),{f!r});"
                        "m=s.Parameters;")
                got = e["m"][1, 0]
            elif kind == 1:  # shuntRLC S21 analytic
                r = float(rng.uniform(5, 500))
                cv = float(rng.uniform(0, 1e-10))
                y = 1 / r + 1j * w * cv
                expect = 2 / (2 + 50 * y)
                e = env(f"s=sparameters(shuntRLC('R',{r!r},"
                        f"'C',{cv!r}),{f!r});m=s.Parameters;")
                got = e["m"][1, 0]
            elif kind == 2:  # attenuator matched
                att = float(rng.uniform(-10, 40))
                expect = 10 ** (-att / 20)
                e = env(f"s=sparameters(attenuator("
                        f"'Attenuation',{att!r}),{f!r});"
                        "m=s.Parameters;")
                got = e["m"][1, 0]
            elif kind == 3:  # phaseshift
                phi = float(rng.uniform(0, 360))
                expect = np.exp(-1j * math.radians(phi))
                e = env(f"s=sparameters(phaseshift("
                        f"'Phaseshift',{phi!r}),{f!r});"
                        "m=s.Parameters;")
                got = e["m"][1, 0]
            elif kind == 4:  # Friis two-stage
                g1 = float(rng.uniform(-5, 20))
                nf1 = float(rng.uniform(0, 10))
                g2 = float(rng.uniform(-5, 20))
                nf2 = float(rng.uniform(0, 10))
                f_cum = 10 ** (nf1 / 10) + \
                    (10 ** (nf2 / 10) - 1) / 10 ** (g1 / 10)
                expect = 10 * math.log10(f_cum)
                e = env(f"b=rfbudget({{amplifier('Gain',{g1!r},"
                        f"'NF',{nf1!r}),amplifier('Gain',{g2!r},"
                        f"'NF',{nf2!r})}},1e9,-30,1e6);"
                        "v=b.NF;")
                got = e["v"].ravel()[-1]
            else:  # circuit cascade vs analytic series sum
                r1 = float(rng.uniform(0, 100))
                r2 = float(rng.uniform(0, 100))
                expect = 100 / (100 + r1 + r2)
                e = env(f"c=circuit();add(c,[1 2],"
                        f"resistor({r1!r}));"
                        f"add(c,[2 3],resistor({r2!r}));"
                        "setports(c,[1 0],[3 0]);"
                        f"s=sparameters(c,{f!r});m=s.Parameters;")
                got = e["m"][1, 0]
            cases += 1
            if not np.isclose(got, expect, rtol=1e-9,
                              atol=1e-12):
                mismatches += 1
        print(f"compat521 fuzz cases={cases} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)


if __name__ == "__main__":
    unittest.main()
