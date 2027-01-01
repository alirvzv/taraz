#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 821 Financial Instruments compat
(Lane 1).

D1-D8 from fuzz818-fa.md, half-closed honestly in
ext_compat821.py: 8 new documented MathWorks plain
names (from the twenty-one unbuilt documented names
catalogued in step 818; absence of all twenty-one
verified against mr.BUILTINS before building, total
6481 at the check) instasian, instbarrier,
instswaption, instadd, instfind, instselect,
intenvset, intenvget, plus 8 overrides of the step-818
names; this file adds exactly 8 names.  Sources read
2026-12-28: MathWorks "Instrument Construction and
Portfolio Management Using Functions"
(nl.mathworks.com/help/fininst/portfolio-management.html)
for instasian/instbarrier/instswaption/instadd/
instfind/instselect; the instasian, instbarrier,
instswaption, instadd and intenvset reference pages at
mathworks.com/help/fininst for argument contracts; and
"Modeling the Interest-Rate Term Structure"
(se.mathworks.com/help/fininst/
modeling-the-interest-rate-term-structure.html) for
intenvset as RateSpec constructor and intenvget as its
accessor.  Twelve documented names stay in the
labelled remainder, unbuilt (instoptstock was built
later, step 1158; Gholam step1525 stale-pin sweep):
instoptbnd, instcompound, instaddfield, instdisp, asianbycrr,
barrierbybls, instoptembnd, instoptfloat,
instrangefloat, bondbyzero, swapbyzero, intenvprice.
The step-818 fuzz basket is preserved exactly and only
real measurable behaviour and honest fields were added.
No success is faked: Priced/Hedged are always 0, no
price is computed and no hedge is taken.  The setters
really store in this process's compat registry (Stored
1) and instfind/instselect read it (HasCompatInst,
Found, NumSelected); intenvset really stores the rate
environment and intenvget reads it (HasEnv, Value).
D1 half: Message, real Kind text and compat counts;
single outputs stay registry structs, not the
documented InstSet (pinned).  D2 half: real CouponRate
echo and compat store; no Bond pricing (pinned).  D3
half: real ConvRatio echo and compat store; no
conversion pricing (pinned).  D4 half: real Strike
echoes and compat store; no tree pricing (pinned).
D5 half: real CouponRate/SpreadBps echoes and compat
store; no zero-curve pricing (pinned).  D6 half: real
LegRate echo and compat store; no sensitivities or
hedging (pinned).  D7 half: real NumCashFlows/
TotalAmount and compat store; no discounting (pinned).
D8 half: eight plain documented names built and
storing/reading the compat and environment registries,
twelve documented names still absent; nothing priced
or hedged (pinned).
Labelled guesses are in the ext_compat821.py docstring.
"""
import random
import unittest

import numpy as np

import mr

NEW = ("instasian instbarrier instswaption instadd "
       "instfind instselect intenvset intenvget").split()
OVERRIDES = ("instbond instcbond instcap instfloor "
             "instfixed instfloat instswap instcf").split()
REMAINING = ("instoptbnd instcompound "
             "instaddfield instdisp asianbycrr "
             "barrierbybls instoptembnd instoptfloat "
             "instrangefloat bondbyzero swapbyzero "
             "intenvprice").split()
REJECTED = ("instasians instbarriers instswaptions "
            "instadds instfinds instselects intenvsets "
            "intenvgets Instasian Instbarrier Intenvset "
            "Intenvget").split()


def env(src):
    return mr.run_source(src).env


def val(e, k="s"):
    return np.asarray(e[k], dtype=float).ravel()


def csum(s):
    return sum(ord(c) for c in s)


class TestCompat821(unittest.TestCase):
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
            "a=instbond(0.04,760821,761821);"
            " b=instcap(0.035,760821,761821);"
            " s=[length(a.Message)>0 length(a.Kind)"
            " a.Priced a.Hedged a.HasCompatInst"
            " a.NumCompatSettings"
            " a.TotalNumInstruments"
            " length(b.Message)>0 length(b.Kind)"
            " b.Priced b.NumCompatSettings"
            " b.TotalNumInstruments];")
        np.testing.assert_allclose(
            val(e), [1, 4, 0, 0, 1, 1, 2,
                     1, 3, 0, 2, 4],
            rtol=1e-12, atol=1e-12)

    def test_d2_bond_fields(self):
        e = env(
            "a=instbond(0.045,760822,761822);"
            " s=[a.TypeCode a.CouponRate a.Rate"
            " a.Priced a.NumCompatSettings"
            " a.TotalNumInstruments length(a.Kind)];")
        np.testing.assert_allclose(
            val(e), [1, 0.045, 0.045, 0, 1, 2, 4],
            rtol=1e-12, atol=1e-12)

    def test_d3_cbond_fields(self):
        e = env(
            "a=instcbond(0.03,760823,761823,1.5);"
            " s=[a.TypeCode a.ConvRatio a.Extra"
            " a.Priced a.NumCompatSettings"
            " a.TotalNumInstruments length(a.Kind)];")
        np.testing.assert_allclose(
            val(e), [2, 1.5, 1.5, 0, 1, 2, 5],
            rtol=1e-12, atol=1e-12)

    def test_d4_cap_floor_fields(self):
        e = env(
            "a=instcap(0.035,760824,761824);"
            " b=instfloor(0.03,760824,761824);"
            " s=[a.Strike a.Priced a.NumCompatSettings"
            " a.TotalNumInstruments length(a.Kind)"
            " b.Strike b.Priced b.NumCompatSettings"
            " b.TotalNumInstruments length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0.035, 0, 1, 2, 3,
                     0.03, 0, 2, 4, 5],
            rtol=1e-12, atol=1e-12)

    def test_d5_fixed_float_fields(self):
        e = env(
            "a=instfixed(0.03,760825,761825);"
            " b=instfloat(2,760825,761825);"
            " s=[a.CouponRate a.Priced"
            " a.NumCompatSettings"
            " a.TotalNumInstruments length(a.Kind)"
            " b.SpreadBps b.Priced"
            " b.NumCompatSettings"
            " b.TotalNumInstruments length(b.Kind)];")
        np.testing.assert_allclose(
            val(e), [0.03, 0, 1, 2, 5,
                     2, 0, 2, 4, 5],
            rtol=1e-12, atol=1e-12)

    def test_d6_swap_fields(self):
        e = env(
            "a=instswap(0.025,760826,761826);"
            " s=[a.TypeCode a.LegRate a.Hedged a.Priced"
            " a.NumCompatSettings"
            " a.TotalNumInstruments length(a.Kind)];")
        np.testing.assert_allclose(
            val(e), [7, 0.025, 0, 0, 1, 2, 4],
            rtol=1e-12, atol=1e-12)

    def test_d7_cashflow_fields(self):
        e = env(
            "a=instcf([5 105],[761327 761827],760827);"
            " s=[a.TypeCode a.NumCashFlows"
            " a.TotalAmount a.Rate a.TenorDays"
            " a.Priced a.NumCompatSettings"
            " a.TotalNumInstruments length(a.Kind)];")
        np.testing.assert_allclose(
            val(e), [8, 2, 110, 110, 1000, 0, 1, 2, 8],
            rtol=1e-12, atol=1e-12)

    def test_d8_plain_names_work(self):
        self.assertEqual(len(REMAINING), 12)
        for n in REMAINING:
            self.assertNotIn(n, mr.BUILTINS)
        # Gholam step1525: instoptstock built later (step 1158),
        # so it left REMAINING; verify it really works, not just exists
        self.assertIn("instoptstock", mr.BUILTINS)
        eo = env("y=instoptstock('call',100,'european');"
                 " s=[y.Strike y.Stored];")
        np.testing.assert_allclose(val(eo), [100, 1],
                                   rtol=1e-12, atol=1e-12)
        e = env(
            "a=instasian('call',100,760828,761828);"
            " b=instbarrier('put',112,760828,761828,0,"
            "'DO',101);"
            " c=instswaption('call',0.03,761328,10,"
            "760828,761828);"
            " d=instadd('Cap',0.035,760828,761828);"
            " f=instfind(760828,761828,'instasian');"
            " g=instselect(760828,761828);"
            " r=intenvset('Rates',0.05,'StartDates',"
            "760828,'EndDates',761828);"
            " h=intenvget(760828,761828,'Rates');"
            " s=[a.Stored a.NumCompatSettings a.Priced"
            " a.Strike length(a.Kind) a.OptSpecLength"
            " b.Stored b.NumCompatSettings b.Priced"
            " b.Barrier length(b.Kind)"
            " c.Stored c.NumCompatSettings c.Priced"
            " c.Spread length(c.Kind)"
            " d.Stored d.NumCompatSettings d.Priced"
            " length(d.Kind)"
            " f.Found f.NumCompatSettings f.Priced"
            " g.Selected g.NumSelected g.Priced"
            " r.Stored r.HasEnv r.NumEnvSettings"
            " r.Compounding r.Priced"
            " h.Value h.HasEnv h.NumEnvSettings"
            " h.Priced];")
        np.testing.assert_allclose(
            val(e),
            [1, 1, 0, 100, 5, 4,
             1, 2, 0, 101, 7,
             1, 3, 0, 10, 8,
             1, 4, 0, 3,
             1, 4, 0,
             1, 4, 0,
             1, 1, 6, 2, 0,
             0.05, 1, 6, 0],
            rtol=1e-12, atol=1e-12)

    def test_documented_errors(self):
        for src in (
                "h=instasian('hold',100,738000,739000);"
                " s=h.Stored;",
                "h=instasian('call',-1,738000,739000);"
                " s=h.Stored;",
                "h=instasian('call',100,739000,738000);"
                " s=h.Stored;",
                "h=instbarrier('put',112,738000,739000,"
                "2,'DO',101); s=h.Stored;",
                "h=instbarrier('put',112,738000,739000,"
                "0,'XX',101); s=h.Stored;",
                "h=instbarrier('put',112,738000,739000,"
                "0,'DO',0); s=h.Stored;",
                "h=instswaption('call',0.03,738500,-1,"
                "738000,739000); s=h.Stored;",
                "h=instswaption('call',0.03,738500,10,"
                "739000,738000); s=h.Stored;",
                "h=instadd('Nope',0.03,738000,739000);"
                " s=h.Stored;",
                "h=instadd('Cap',0.03,739000,738000);"
                " s=h.Stored;",
                "h=instfind(739000,738000); s=h.Found;",
                "h=instselect(738000); s=h.Selected;",
                "h=intenvset('Rates',0.05,'StartDates',"
                "738000); s=h.Stored;",
                "h=intenvset('Rates',0.05,'StartDates',"
                "738000,'EndDates',739000,'Bogus',1);"
                " s=h.Stored;",
                "h=intenvset('Rates',0.05,'StartDates',"
                "738000,'EndDates',739000,"
                "'Compounding',5); s=h.Stored;",
                "h=intenvget(738000,739000,'Bogus');"
                " s=h.Value;",
                "h=instbond(-0.01,738000,739000);"
                " s=h.Stored;",
                "h=instswap(0.02,739000,738000);"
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
                    print("mismatch", g, w)

        def basket(code, nargs, rate, settle, maturity,
                   extra, count, kind_len, echo):
            # step-818 basket fields, then compat fields
            return [code, nargs, rate, settle, maturity,
                    maturity - settle, extra,
                    code * 100000 + round(rate * 10000)
                    + settle + maturity
                    + round(extra * 100),
                    1, count, 1, 0, 0, 0, 1,
                    kind_len, 1, count, 2 * count, 1] + echo

        def new_inst(code, nargs, rate, settle, maturity,
                     extra, count, kind_len, texts,
                     specific):
            return [code, nargs, rate, settle, maturity,
                    maturity - settle, extra,
                    code * 100000 + round(rate * 10000)
                    + settle + maturity
                    + round(extra * 100)
                    + sum(csum(t) for t in texts),
                    1, 1, count, 0, 0, 1,
                    kind_len, 1] + specific

        add_kinds = ("Asian Barrier Bond CBond Cap "
                     "CashFlow Compound Fixed Float Floor "
                     "Lookback OptBond OptStock Swap "
                     "Swaption").split()

        for seed in (821, 1821, 2821):
            rng = random.Random(seed)
            for case in range(60):
                # fresh date pair per case: compat
                # settings accumulate 1..8 across the
                # overrides, 9..12 across the new
                # setters; readers see 12
                settle = 700000 + seed * 1000 + case * 7
                tenor = rng.randint(30, 3650)
                maturity = settle + tenor
                mid = settle + tenor // 2
                r = [rng.randint(0, 900) / 10000
                     for _ in range(6)]
                spread_bps = rng.randint(-200, 400)
                conv = rng.randint(1, 400) / 100
                amt1 = rng.randint(1, 50)
                amt2 = rng.randint(50, 150)
                spec1 = rng.choice(["call", "put"])
                spec2 = rng.choice(["call", "put"])
                spec3 = rng.choice(["call", "put"])
                strike1 = rng.randint(10, 200)
                strike2 = rng.randint(10, 200)
                barrier = rng.randint(10, 200)
                rebate = rng.randint(0, 20)
                american = rng.randint(0, 1)
                bspec = rng.choice(
                    ["UI", "UO", "DI", "DO"])
                spread_sw = rng.randint(0, 50)
                kind = rng.choice(add_kinds)
                env_rate = rng.randint(0, 900) / 10000
                compounding = rng.choice(
                    [-1, 1, 2, 3, 4, 6, 12])
                want = (
                    basket(1, 3, r[0], settle, maturity,
                           0, 1, 4, [r[0]])
                    + basket(2, 4, r[1], settle, maturity,
                             conv, 2, 5, [conv])
                    + basket(3, 3, r[2], settle, maturity,
                             0, 3, 3, [r[2]])
                    + basket(4, 3, r[3], settle, maturity,
                             0, 4, 5, [r[3]])
                    + basket(5, 3, r[4], settle, maturity,
                             0, 5, 5, [r[4]])
                    + basket(6, 3, spread_bps, settle,
                             maturity, 0, 6, 5,
                             [spread_bps])
                    + basket(7, 3, r[5], settle, maturity,
                             0, 7, 4, [r[5]])
                    + basket(8, 3, amt1 + amt2, settle,
                             maturity, 2, 8, 8,
                             [2, amt1 + amt2])
                    + new_inst(9, 4, strike1, settle,
                               maturity, 0, 9, 5,
                               [spec1],
                               [strike1, len(spec1),
                                maturity])
                    + new_inst(10, 8, strike2, settle,
                               maturity, barrier, 10, 7,
                               [spec2, bspec],
                               [strike2, maturity,
                                american, barrier, rebate,
                                len(bspec), len(spec2)])
                    + new_inst(11, 6, r[0], settle,
                               maturity, spread_sw, 11, 8,
                               [spec3],
                               [r[0], mid, spread_sw,
                                len(spec3)])
                    + new_inst(12, 4, r[1], settle,
                               maturity, 0, 12, len(kind),
                               [kind], [])
                    # instfind reader
                    + [13, 3, settle, maturity,
                       maturity - settle,
                       13 * 100000 + settle + maturity
                       + csum("instbond"),
                       1, 12, 0, 0, 1, 1, 1,
                       len("instbond")]
                    # instselect reader
                    + [14, 2, settle, maturity,
                       maturity - settle,
                       14 * 100000 + settle + maturity,
                       1, 12, 0, 0, 1, 1, 1, 12, 0]
                    # intenvset
                    + [15, 10, env_rate, settle, maturity,
                       compounding, settle,
                       maturity - settle,
                       15 * 100000
                       + round(env_rate * 10000)
                       + settle + maturity + compounding,
                       1, 1, 6, 0, 0, 1, 8, 1]
                    # intenvget
                    + [16, 3, settle, maturity,
                       maturity - settle, len("Rates"),
                       env_rate,
                       16 * 100000 + settle + maturity
                       + csum("Rates"),
                       1, 6, 0, 0, 1, 8, 1])
                ov = ("{v}.TypeCode {v}.NumArgs {v}.Rate"
                      " {v}.Settle {v}.Maturity"
                      " {v}.TenorDays {v}.Extra"
                      " {v}.Checksum {v}.Stored"
                      " {v}.NumInstruments {v}.NumType"
                      " {v}.Basis {v}.Priced {v}.Hedged"
                      " {v}.Simulated length({v}.Kind)"
                      " {v}.HasCompatInst"
                      " {v}.NumCompatSettings"
                      " {v}.TotalNumInstruments"
                      " length({v}.Message)>0")
                echoes = ["a.CouponRate", "b.ConvRatio",
                          "c.Strike", "d.Strike",
                          "e.CouponRate", "f.SpreadBps",
                          "g.LegRate",
                          "h.NumCashFlows h.TotalAmount"]
                fields = " ".join(
                    ov.format(v=v) + " " + echo
                    for v, echo in zip("abcdefgh", echoes))
                fields += (
                    " i.TypeCode i.NumArgs i.Rate i.Settle"
                    " i.Maturity i.TenorDays i.Extra"
                    " i.Checksum i.Stored"
                    " i.HasCompatInst i.NumCompatSettings"
                    " i.Priced i.Hedged i.Simulated"
                    " length(i.Kind) length(i.Message)>0"
                    " i.Strike i.OptSpecLength"
                    " i.ExerciseDates"
                    " j.TypeCode j.NumArgs j.Rate j.Settle"
                    " j.Maturity j.TenorDays j.Extra"
                    " j.Checksum j.Stored"
                    " j.HasCompatInst j.NumCompatSettings"
                    " j.Priced j.Hedged j.Simulated"
                    " length(j.Kind) length(j.Message)>0"
                    " j.Strike j.ExerciseDates"
                    " j.AmericanOpt j.Barrier j.Rebate"
                    " length(j.BarrierSpec)"
                    " j.OptSpecLength"
                    " k.TypeCode k.NumArgs k.Rate k.Settle"
                    " k.Maturity k.TenorDays k.Extra"
                    " k.Checksum k.Stored"
                    " k.HasCompatInst k.NumCompatSettings"
                    " k.Priced k.Hedged k.Simulated"
                    " length(k.Kind) length(k.Message)>0"
                    " k.Strike k.ExerciseDates k.Spread"
                    " k.OptSpecLength"
                    " l.TypeCode l.NumArgs l.Rate l.Settle"
                    " l.Maturity l.TenorDays l.Extra"
                    " l.Checksum l.Stored"
                    " l.HasCompatInst l.NumCompatSettings"
                    " l.Priced l.Hedged l.Simulated"
                    " length(l.Kind) length(l.Message)>0"
                    " m.TypeCode m.NumArgs m.Settle"
                    " m.Maturity m.TenorDays m.Checksum"
                    " m.HasCompatInst m.NumCompatSettings"
                    " m.Priced m.Hedged m.Simulated"
                    " length(m.Message)>0 m.Found"
                    " m.QueryLength"
                    " n.TypeCode n.NumArgs n.Settle"
                    " n.Maturity n.TenorDays n.Checksum"
                    " n.HasCompatInst n.NumCompatSettings"
                    " n.Priced n.Hedged n.Simulated"
                    " length(n.Message)>0 n.Selected"
                    " n.NumSelected n.QueryLength"
                    " o.TypeCode o.NumArgs o.Rates"
                    " o.StartDates o.EndDates"
                    " o.Compounding o.ValuationDate"
                    " o.TenorDays o.Checksum o.Stored"
                    " o.HasEnv o.NumEnvSettings o.Priced"
                    " o.Hedged o.Simulated length(o.Kind)"
                    " length(o.Message)>0"
                    " p.TypeCode p.NumArgs p.StartDates"
                    " p.EndDates p.TenorDays"
                    " p.PropertyLength p.Value p.Checksum"
                    " p.HasEnv p.NumEnvSettings p.Priced"
                    " p.Hedged p.Simulated length(p.Kind)"
                    " length(p.Message)>0")
                src_code = (
                    f"a=instbond({r[0]},{settle},"
                    f"{maturity});"
                    f" b=instcbond({r[1]},{settle},"
                    f"{maturity},{conv});"
                    f" c=instcap({r[2]},{settle},"
                    f"{maturity});"
                    f" d=instfloor({r[3]},{settle},"
                    f"{maturity});"
                    f" e=instfixed({r[4]},{settle},"
                    f"{maturity});"
                    f" f=instfloat({spread_bps},{settle},"
                    f"{maturity});"
                    f" g=instswap({r[5]},{settle},"
                    f"{maturity});"
                    f" h=instcf([{amt1} {amt2}],"
                    f"[{mid} {maturity}],{settle});"
                    f" i=instasian('{spec1}',{strike1},"
                    f"{settle},{maturity});"
                    f" j=instbarrier('{spec2}',{strike2},"
                    f"{settle},{maturity},{american},"
                    f"'{bspec}',{barrier},{rebate});"
                    f" k=instswaption('{spec3}',{r[0]},"
                    f"{mid},{spread_sw},{settle},"
                    f"{maturity});"
                    f" l=instadd('{kind}',{r[1]},{settle},"
                    f"{maturity});"
                    f" m=instfind({settle},{maturity},"
                    f"'instbond');"
                    f" n=instselect({settle},{maturity});"
                    f" o=intenvset('Rates',{env_rate},"
                    f"'StartDates',{settle},'EndDates',"
                    f"{maturity},'Compounding',"
                    f"{compounding},'ValuationDate',"
                    f"{settle});"
                    f" p=intenvget({settle},{maturity},"
                    f"'Rates');"
                    f" s=[{fields}];")
                e = env(src_code)
                check(val(e), want)
                cases += 1
        print(f"fuzz821 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertEqual(cases, 180)
        self.assertGreaterEqual(elements, 10000)

    # ---- remainders (expectedFailure) ----

    @unittest.expectedFailure
    def test_pin_d1_return_shape(self):
        e = env("h=instbond(0.04,738000,739000);"
                " s=h.Priced;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d2_bond_pricing(self):
        e = env("h=instbond(0.04,738000,739000);"
                " s=h.Priced;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d3_cbond_pricing(self):
        e = env("h=instcbond(0.03,738000,739000,1.5);"
                " s=h.Priced;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d4_cap_floor_pricing(self):
        e = env("h=instcap(0.035,738000,739000);"
                " s=h.Priced;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d5_fixed_float_pricing(self):
        e = env("h=instfloat(2,738000,739000);"
                " s=h.Priced;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d6_swap_hedging(self):
        e = env("h=instswap(0.025,738000,739000);"
                " s=h.Hedged;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d7_cashflow_pricing(self):
        e = env("h=instcf([5 105],[738500 739000],"
                "738000); s=h.Priced;")
        self.assertEqual(val(e)[0], 1)

    @unittest.expectedFailure
    def test_pin_d8_remainder_and_engine(self):
        e = env("h=instasian('call',100,738000,739000);"
                " s=h.Priced;")
        self.assertEqual(val(e)[0], 1)


if __name__ == "__main__":
    unittest.main()
