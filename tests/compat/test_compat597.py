#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 597 Risk Management compatibility
(D1-D8 of step 594).

Contracts verified against official MathWorks pages:
makedist Normal (mu/sigma, defaults 0/1) and tLocationScale
(mu/sigma/nu, defaults 0/1/5); creditDefaultCopula and
creditMigrationCopula Portfolio table variables, RatingLabels,
UseParallel "off", PortfolioLosses/PortfolioValues empty until
simulate; simulate(cc,NumScenarios) with Copula/
DegreesOfFreedom/BlockSize and getScenarios returning
NumCounterparties-by-N; confidenceBands RiskMeasure/
ConfidenceIntervalLevel/NumPoints table; transprob
ID/Date/Rating table with text ratings and default labels
AAA..D; developmentTriangle Origin/Development/Claims table,
LatestDiagonal, settable SelectedLinkRatio/TailFactor;
portfolioECL ID tables with scenario columns, ScenarioNames
and ScenarioProbabilities; varbacktest/esbacktest summary
columns, PortfolioID default 'Portfolio', Time default
1:NumRows, ES ExpectedSeverity/ObservedSeverity definitions;
unconditional Acerbi-Szekely test for esbacktestbysim (reject
below the simulated critical value); CDS
BusinessDayConvention actual/follow/previous/modifiedfollow/
modifiedprevious.  Pins removed from test_fuzz594.py: D1, D2,
D3, D4, D5, D7 (D6 pin kept: its expectation contradicts the
documented LatestDiagonal).  Remainders pinned here: exact
documented property set, pdobj pdf dispatch, makedist
PiecewiseLinear, transprob startDate, PortfolioLosses column
orientation, CDS StartDate effect, linkRatios table output,
portfolioECL table outputs, varbacktest runtests and
unconditionalNormal critical-value tables.
"""
import contextlib
import io
import unittest

import numpy as np

import mr

REJECTED = ("transprobtothresholds thresholdstotransprob "
            "concentrationIndex herfindahlIndex "
            "giniCoefficient kupiecTest christoffersenTest "
            "trafficLightTest cdsHazard defaultThreshold "
            "portfolioVaR expectedCreditLoss "
            "unconditionalNormal unconditionalT tl pof tuff "
            "cci tbf tbfi").split()


def env(src):
    return mr.run_source(src).env


def val(src, name="s"):
    return float(np.asarray(env(src)[name], dtype=float)
                 .ravel()[0])


def cell_texts(v):
    return [str(c) for row in v.data for c in row]


CC = ("cc=creditDefaultCopula([100;200],[0.02;0.03],"
      "[0.4;0.5],[0.5 0.5;0.6 0.4]);")
CMC = ("cmc=creditMigrationCopula([100 90 0;200 180 0],"
       "[1;2],[0.9 0.08 0.02;0.1 0.8 0.1;0 0 1],[0.4;0.5],"
       "[0.5 0.5;0.6 0.4]);")


class TestCompat597(unittest.TestCase):
    # ---------- D1 ----------
    def test_d1_class_protocol(self):
        self.assertEqual(env(CC + "s=class(cc);")["s"],
                         "creditDefaultCopula")
        self.assertEqual(val(CC + "s=isa(cc,"
                             "'creditDefaultCopula');"), 1.0)
        self.assertEqual(val(CC + "s=isobject(cc);"), 1.0)
        props = cell_texts(env(CC + "s=properties(cc);")["s"])
        for p in ("Portfolio", "FactorCorrelation",
                  "VaRLevel", "UseParallel",
                  "PortfolioLosses"):
            self.assertIn(p, props)
        self.assertNotIn("Type594", props)
        self.assertEqual(
            cell_texts(env(CC + "s=fieldnames(cc);")["s"]),
            props)
        self.assertEqual(val(CC + "s=isprop(cc,'VaRLevel');"),
                         1.0)
        self.assertEqual(val(CC + "s=length(cc);"), 1.0)
        self.assertEqual(val(CC + "s=isempty(cc);"), 0.0)
        self.assertEqual(
            val(CC + "[m,n]=size(cc); s=m+n;"), 2.0)
        methods = cell_texts(env(CC + "s=methods(cc);")["s"])
        for m in ("simulate", "getScenarios",
                  "portfolioRisk", "riskContribution",
                  "confidenceBands"):
            self.assertIn(m, methods)

    def test_d1_portfolio_table_and_setters(self):
        e = env(CC + "s=cc.Portfolio.EAD;")
        np.testing.assert_allclose(e["s"], [[100.0], [200.0]])
        self.assertEqual(env(CC + "s=cc.UseParallel;")["s"],
                         "off")
        self.assertEqual(
            val(CC + "cc.VaRLevel=0.99; s=cc.VaRLevel;"),
            0.99)
        self.assertEqual(
            val(CC + "cc=set(cc,'VaRLevel',0.9);"
                "s=get(cc,'VaRLevel');"), 0.9)
        with self.assertRaises(Exception):
            env(CC + "cc.PortfolioLosses=[1 2];")
        with self.assertRaises(Exception):
            env(CC + "cc.Bogus=1;")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            env(CC + "disp(cc);")
        self.assertIn("creditDefaultCopula with properties:",
                      buf.getvalue())

    def test_d1_migration_and_other_classes(self):
        self.assertEqual(env(CMC + "s=class(cmc);")["s"],
                         "creditMigrationCopula")
        labels = cell_texts(
            env(CMC + "s=cmc.RatingLabels;")["s"])
        self.assertEqual(labels, ["AAA", "AA", "A"])
        self.assertEqual(env(CMC + "s=cmc.UseParallel;")["s"],
                         "off")
        self.assertEqual(
            env("v=varbacktest([0.01;-0.05],[0.03;0.03]);"
                "s=class(v);")["s"], "varbacktest")
        self.assertEqual(
            env("d=developmentTriangle([100 150;120 nan]);"
                "s=class(d);")["s"], "developmentTriangle")
        self.assertEqual(
            env("r=developmentTriangle([100 150;120 nan]);"
                "p=developmentTriangle([80 120;90 nan]);"
                "m=chainLadder(r,p); s=class(m);")["s"],
            "chainLadder")

    @unittest.expectedFailure
    def test_d1_exact_documented_property_set(self):
        # MATLAB exposes only the documented properties;
        # Taraz also exposes EAD/PD/LGD/Weights fields.
        props = set(cell_texts(
            env(CC + "s=properties(cc);")["s"]))
        self.assertEqual(props, {
            "Portfolio", "FactorCorrelation", "VaRLevel",
            "UseParallel", "PortfolioLosses"})

    # ---------- D2 ----------
    def test_d2_makedist_defaults_and_var_es(self):
        self.assertAlmostEqual(
            val("pd=makedist('Normal');"
                "s=valueAtRisk(pd,0.95);"),
            1.6448536269514722, delta=1e-12)
        self.assertAlmostEqual(
            val("pd=makedist('tLocationScale'); s=pd.nu;"),
            5.0, delta=0)
        self.assertAlmostEqual(
            val("pd=makedist('tLocationScale','mu',-2,"
                "'sigma',1,'nu',20); s=valueAtRisk(pd,0.95);"),
            val("s=valueAtRisk('t',0.95,"
                "'DegreesOfFreedom',20,'Location',-2,"
                "'Scale',1);"), delta=1e-12)
        self.assertAlmostEqual(
            val("pd=makedist('Normal','mu',0.01,'sigma',0.02);"
                "s=expectedShortfall(pd,0.975);"),
            val("s=expectedShortfall('normal',0.975,'Mean',"
                "0.01,'StandardDeviation',0.02);"),
            delta=1e-12)
        self.assertEqual(
            env("pd=makedist('Normal'); s=class(pd);")["s"],
            "NormalDistribution")
        self.assertAlmostEqual(
            val("pd=makedist('Normal'); pd.sigma=2;"
                "s=valueAtRisk(pd,0.95);"),
            2 * 1.6448536269514722, delta=1e-12)

    def test_d2_fitdist_pdobj_and_invalid(self):
        # fitdist Normal pdobj: mu=2.5, MLE sigma=sqrt(1.25)
        self.assertAlmostEqual(
            val("pd=fitdist([1;2;3;4],'Normal');"
                "s=valueAtRisk(pd,0.95);"),
            -2.5 + np.sqrt(1.25) * 1.6448536269514722,
            delta=1e-12)
        with self.assertRaises(Exception):
            env("pd=makedist('Normal','sigma',-1);")
        with self.assertRaises(Exception):
            env("pd=makedist('tLocationScale','nu',0);")

    @unittest.expectedFailure
    def test_d2_makedist_piecewise_linear(self):
        e = env("pd=makedist('PiecewiseLinear','x',[0 1],"
                "'Fx',[0 1]); s=class(pd);")
        self.assertIn("Distribution", e["s"])

    def test_d2_pdobj_pdf_dispatch(self):  # closed step 1177
        self.assertAlmostEqual(
            val("pd=makedist('Normal'); s=pdf(pd,0);"),
            0.3989422804014327, delta=1e-12)

    # ---------- D3 ----------
    def test_d3_table_text_ratings_equal_numeric(self):
        table_src = (
            "data=table({'a';'a';'b';'b'},"
            "{'01-Jan-2020';'01-Jan-2021';'01-Jan-2020';"
            "'01-Jan-2021'},{'AAA';'AA';'BBB';'CCC'},"
            "'VariableNames',{'ID','Date','Rating'});"
            "s=transprob(data);")
        numeric_src = (
            "s=transprob([1 datenum(2020,1,1) 1;"
            "1 datenum(2021,1,1) 2;2 datenum(2020,1,1) 4;"
            "2 datenum(2021,1,1) 7]);")
        np.testing.assert_allclose(env(table_src)["s"],
                                   env(numeric_src)["s"],
                                   rtol=1e-12)

    def test_d3_cell_input_and_prep_and_labels(self):
        e = env("data={'a','01-Jan-2020','IG';"
                "'a','01-Jan-2021','SG';"
                "'b','01-Jan-2020','SG';"
                "'b','01-Jan-2021','D'};"
                "s=transprob(data,'labels',{'IG','SG','D'},"
                "'algorithm','cohort');")
        self.assertEqual(np.asarray(e["s"]).shape, (3, 3))
        self.assertAlmostEqual(float(e["s"][0, 1]), 100.0)
        e = env("data=table([1;1;2],[0;365;0],[1;2;3],"
                "'VariableNames',{'ID','Date','Rating'});"
                "p=transprobprep(data); s=p.numericRatings;")
        np.testing.assert_allclose(e["s"], [[1.0], [2.0],
                                            [3.0]])

    @unittest.expectedFailure
    def test_d3_transprob_start_date(self):
        e = env("data=table([1;1],[0;365],[1;2],"
                "'VariableNames',{'ID','Date','Rating'});"
                "s=transprob(data,'startDate',0,"
                "'endDate',365); s=s(1,1);")
        self.assertTrue(np.isfinite(float(e["s"].ravel()[0])))

    # ---------- D4 ----------
    def test_d4_simulate_dispatch_reproducible(self):
        src = ("rng(7); cc=creditDefaultCopula([100;200],"
               "[0.02;0.03],[0.4;0.5],[0.5 0.5;0.6 0.4]);"
               "cc=simulate(cc,20000); s=mean("
               "cc.PortfolioLosses);")
        first, second = val(src), val(src)
        self.assertEqual(first, second)
        # analytic EL = 100*.02*.4 + 200*.03*.5 = 3.8
        self.assertAlmostEqual(first, 3.8, delta=0.35)
        self.assertEqual(
            val("rng(1);" + CC + "cc=simulate(cc,100,"
                "'Copula','t','DegreesOfFreedom',5,"
                "'BlockSize',50);"
                "s=mean(cc.PortfolioLosses);") >= 0, True)

    def test_d4_get_scenarios_and_migration(self):
        e = env("rng(3);" + CC + "cc=simulate(cc,50);"
                "s=getScenarios(cc,[2 3]);"
                "t=cc.CounterpartyLosses([2 3],:).';")
        np.testing.assert_allclose(e["s"], e["t"])
        self.assertEqual(np.asarray(e["s"]).shape, (2, 2))
        self.assertTrue(np.isfinite(val(
            "rng(3);" + CMC + "cmc=simulate(cmc,1000);"
            "s=mean(cmc.PortfolioValues);")))
        with self.assertRaises(Exception):
            env(CC + "s=getScenarios(cc,1);")

    def test_d4_confidence_bands_options(self):
        e = env("rng(1);" + CC + "cc=simulate(cc,1000);"
                "b=confidenceBands(cc,'RiskMeasure','CVaR',"
                "'ConfidenceIntervalLevel',0.9,"
                "'NumPoints',5); s=b.NumScenarios;")
        self.assertEqual(np.asarray(e["s"]).shape, (5, 1))
        self.assertEqual(float(np.asarray(e["s"])[-1, 0]),
                         1000.0)
        names = e["b"].names
        self.assertEqual(names, ["NumScenarios", "Lower",
                                 "CVaR", "Upper"])

    @unittest.expectedFailure
    def test_d4_portfolio_losses_column_orientation(self):
        # Documented as NumScenarios-by-1; Taraz row vector.
        self.assertEqual(
            val("rng(1);" + CC + "cc=simulate(cc,100);"
                "s=size(cc.PortfolioLosses,2);"), 1.0)

    # ---------- D5 ----------
    def test_d5_integer_and_business_dates(self):
        self.assertEqual(
            val("[r,d,t]=cdsrpv01([3652.5 0.02],"
                "[3652.5 0.02],0,1826.25);"
                "s=all(d==round(d));"), 1.0)
        self.assertEqual(
            val("settle=datenum(2024,1,5);"
                "mat=datenum(2029,1,5);"
                "[r,d,t]=cdsrpv01([mat 0.02],[mat 0.02],"
                "settle,mat,'BusinessDayConvention',"
                "'follow'); w=weekday(d);"
                "s=all(w~=1 & w~=7);"), 1.0)
        self.assertEqual(
            val("[sp,d,t]=cdsspread([3652.5 0.02],"
                "[3652.5 0.02],0,1826.25,"
                "'BusinessDayConvention','previous');"
                "s=all(d==round(d));"), 1.0)
        with self.assertRaises(Exception):
            env("[r,d,t]=cdsrpv01([3652.5 0.02],"
                "[3652.5 0.02],0,1826.25,"
                "'BusinessDayConvention','bogus');")

    @unittest.expectedFailure
    def test_d5_cds_start_date_effect(self):
        plain = val("s=cdsprice([3652.5 0.02],"
                    "[3652.5 0.02],0,1826.25,100);")
        forward = val("s=cdsprice([3652.5 0.02],"
                      "[3652.5 0.02],0,1826.25,100,"
                      "'StartDate',365.25);")
        self.assertNotAlmostEqual(plain, forward, places=6)

    # ---------- D6 ----------
    def test_d6_table_latest_diagonal(self):
        e = env("data=table([1;1;2],[1;2;1],[100;150;120],"
                "'VariableNames',{'OriginYear',"
                "'DevelopmentYear','ReportedClaims'});"
                "d=developmentTriangle(data);"
                "s=d.LatestDiagonal;")
        np.testing.assert_allclose(e["s"], [[150.0], [120.0]])
        # named columns in another order
        e = env("data=table([100;150;120],[1;1;2],[1;2;1],"
                "'VariableNames',{'ReportedClaims',"
                "'OriginYear','DevelopmentYear'});"
                "d=developmentTriangle(data,'Origin',"
                "'OriginYear','Development',"
                "'DevelopmentYear','Claims',"
                "'ReportedClaims'); s=d.LatestDiagonal(1);")
        self.assertEqual(float(e["s"].ravel()[0]), 150.0)

    def test_d6_settable_link_ratio_and_tail(self):
        src = ("d=developmentTriangle([100 150 180;"
               "120 170 nan;140 nan nan]);")
        self.assertAlmostEqual(
            val(src + "d.SelectedLinkRatio=[1.2 1.1];"
                "s=d.CumulativeDevelopmentFactors(1);"),
            1.32, delta=1e-12)
        self.assertAlmostEqual(
            val(src + "d.TailFactor=1.05;"
                "s=d.CumulativeDevelopmentFactors(3);"),
            1.05, delta=1e-12)
        self.assertEqual(
            env(src + "d.Description='reported';"
                "s=d.Description;")["s"], "reported")

    @unittest.expectedFailure
    def test_d6_link_ratios_table_output(self):
        self.assertEqual(
            val("d=developmentTriangle([100 150;120 nan]);"
                "s=istable(linkRatios(d));"), 1.0)

    # ---------- D7 ----------
    def test_d7_numeric_scenarios_exact(self):
        self.assertAlmostEqual(
            val("s=portfolioECL([0.01 0.02],[0.4 0.4],"
                "[1000 900],'ScenarioProbabilities',"
                "[0.6 0.4]);"), 5.28, delta=1e-12)
        # scenario-major blocks: 2 scenarios x 2 periods
        self.assertAlmostEqual(
            val("s=portfolioECL([0.01 0.02 0.03 0.04],"
                "0.4,1000,'ScenarioProbabilities',"
                "[0.6 0.4]);"), 18.4, delta=1e-12)
        with self.assertRaises(Exception):
            env("s=portfolioECL([0.01 0.02],[0.4 0.4],"
                "[1000 900],'ScenarioProbabilities',"
                "[0.6 0.6]);")

    def test_d7_table_scenarios_exact(self):
        src = (
            "pd=table([1;1;2;2],[0.01;0.02;0.03;0.01],"
            "[0.02;0.01;0.01;0.03],'VariableNames',"
            "{'ID','Base','Adverse'});"
            "lgd=table([1;2],[0.4;0.5],'VariableNames',"
            "{'ID','LGD'});"
            "ead=table([1;2],[1000;2000],'VariableNames',"
            "{'ID','EAD'});"
            "[total,idECL,periodECL]=portfolioECL(pd,lgd,ead,"
            "'ScenarioNames',{'Base','Adverse'},"
            "'ScenarioProbabilities',[0.6 0.4]);"
            "s=total;")
        # loan1: .6*(.01+.02)*400 + .4*(.02+.01)*400 = 12
        # loan2: .6*(.03+.01)*1000 + .4*(.01+.03)*1000 = 40
        self.assertAlmostEqual(val(src), 52.0, delta=1e-12)
        e = env(src.replace("s=total;", "s=idECL;"))
        np.testing.assert_allclose(e["s"], [[12.0], [40.0]])

    @unittest.expectedFailure
    def test_d7_ecl_table_outputs(self):
        self.assertEqual(
            val("pd=table([1;1],[0.01;0.02],'VariableNames',"
                "{'ID','Base'});"
                "lgd=table([1],[0.4],'VariableNames',"
                "{'ID','LGD'});"
                "ead=table([1],[1000],'VariableNames',"
                "{'ID','EAD'});"
                "[total,idECL]=portfolioECL(pd,lgd,ead);"
                "s=istable(idECL);"), 1.0)

    # ---------- D8 ----------
    def test_d8_summary_var_exact(self):
        e = env("v=varbacktest([0.01;-0.05;0.02;-0.04],"
                "[0.03 0.01;0.03 0.01;0.03 0.01;0.03 0.01],"
                "'VaRID',{'A','B'},'VaRLevel',[0.95 0.99]);"
                "t=summary(v); s=t.Failures;")
        self.assertEqual(e["t"].names,
                         ["PortfolioID", "VaRID", "VaRLevel",
                          "ObservedLevel", "Observations",
                          "Failures", "Expected", "Ratio",
                          "FirstFailure", "Missing"])
        np.testing.assert_allclose(e["s"], [[2.0], [2.0]])
        np.testing.assert_allclose(
            env("v=varbacktest([0.01;-0.05],[0.03;0.03]);"
                "t=summary(v); s=t.FirstFailure;")["s"],
            [[2.0]])
        self.assertEqual(
            cell_texts(env(
                "v=varbacktest([0.01;-0.05],[0.03;0.03]);"
                "t=summary(v); s=t.PortfolioID;")["s"]),
            ["Portfolio"])

    def test_d8_summary_es_severity_exact(self):
        # failures on days 2,4: ES/VaR = 4/3, loss/VaR mean
        # = (0.05+0.04)/2/0.03 = 1.5
        src = ("e=esbacktest([0.01;-0.05;0.02;-0.04],"
               "[0.03;0.03;0.03;0.03],[0.04;0.04;0.04;0.04]);"
               "t=summary(e);")
        self.assertAlmostEqual(
            val(src + "s=t.ExpectedSeverity(1);"),
            4.0 / 3.0, delta=1e-12)
        self.assertAlmostEqual(
            val(src + "s=t.ObservedSeverity(1);"), 1.5,
            delta=1e-12)
        self.assertEqual(env(src + "s=class(e);")["s"],
                         "esbacktest")

    def test_d8_unconditional_simulated(self):
        # no failures: Z=1, simulated critical value < 1
        src = ("e=esbacktestbysim(zeros(100,1),"
               "0.03*ones(100,1),0.04*ones(100,1),'normal');"
               "t=unconditional(e,'NumScenarios',500,"
               "'Seed',1);")
        self.assertAlmostEqual(
            val(src + "s=t.TestStatistic(1);"), 1.0,
            delta=1e-12)
        self.assertEqual(
            cell_texts(env(src + "s=t.Unconditional;")["s"]),
            ["accept"])
        self.assertLess(
            val(src + "s=t.CriticalValue(1);"), 1.0)
        e = env(src.replace("t=unconditional",
                            "t=runtests"))
        self.assertIn("Unconditional", e["t"].names)

    @unittest.expectedFailure
    def test_d8_varbacktest_runtests(self):
        e = env("v=varbacktest([0.01;-0.05],[0.03;0.03]);"
                "t=runtests(v); s=istable(t);")
        self.assertEqual(float(np.asarray(
            e["s"], dtype=float).ravel()[0]), 1.0)

    @unittest.expectedFailure
    def test_d8_unconditional_normal_tables(self):
        e = env("e=esbacktest([0.01;-0.05],[0.03;0.03],"
                "[0.04;0.04]); t=unconditionalNormal(e);"
                "s=istable(t);")
        self.assertEqual(float(np.asarray(
            e["s"], dtype=float).ravel()[0]), 1.0)

    # ---------- names / help ----------
    def test_rejected_names_absent(self):
        for n in REJECTED:
            self.assertEqual(val(f"s=exist('{n}');"), 0.0, n)
        for n in ("makedist", "unconditional"):
            self.assertNotEqual(val(f"s=exist('{n}');"), 0.0, n)

    def test_help_examples_new_names(self):
        for n in ("makedist", "unconditional"):
            example = mr.BUILTIN_HELP[n].split("مثال:")[-1] \
                .strip()
            self.assertIn("s", env(example), n)


if __name__ == "__main__":
    unittest.main()
