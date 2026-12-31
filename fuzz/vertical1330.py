#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1330 vertical probe (Lane 2): Financial Toolbox cash-flow,
performance-metrics and returns surface.

Family choice: the documented Cash Flows list (44 functions) plus
Investment Performance Metrics (7) plus tick2ret/ret2tick/ewstats
= 54 functions.  Presence before this step: 35/54 in the lazy
registry; missing were elpm, cfdatesq, cfspread, cfbyzero, tmfactor,
cur2frac, cur2str, dec2thirtytwo, frac2cur, thirtytwo2dec, todecimal,
toquoted, emaxdrawdown, inforatio, lpm, portalpha, tick2ret, ret2tick,
ewstats (19).  No earlier vertical pass over this family is recorded
in notes/ (signal 1282, control 1284, optimization 1305, curvefit
1318, geometry 1324, statistics, ...).  Octave is absent on this VM
(`which octave` empty), so the oracle is closed-form documented
semantics, worked examples from the MathWorks reference pages
(ewstats, cur2frac, frac2cur, cur2str, dec2thirtytwo, todecimal,
toquoted, cfdatesq, tmfactor, elpm, inforatio, portalpha), and
numerical integration for elpm.  Excel-only names (pmt/pv/fv/rate/
nper) are NOT MATLAB Financial Toolbox functions and are not probed
or added.

Pinned remaining (section S10, counted as mismatches): cfspread and
cfbyzero need a full RateSpec yield-curve struct (intenvset here is
scalar-only, a Financial Instruments surface), and emaxdrawdown's
Malik-Atiya interpolation formula is not in the extracted reference
text; none of the three is faked.
"""
import datetime as _dt
import math

import numpy as np
from scipy import integrate, stats

import mr

CASES = 0
MISMATCHES = []
GREEN = {}
TOTAL = {}


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def check(sec, label, src, want, tol=2e-6, shape=None):
    global CASES
    CASES += 1
    TOTAL[sec] = TOTAL.get(sec, 0) + 1
    want = np.asarray(want, dtype=float).ravel()
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((sec, label, src,
                           f"ERROR {type(e).__name__}: {e}"[:140],
                           np.array2string(want, precision=6)[:140]))
        return
    flat = got.ravel(order="F")  # MATLAB column-major flattening
    ok = flat.shape == want.shape and np.allclose(
        flat, want, rtol=tol, atol=tol, equal_nan=True)
    if ok and shape is not None and got.shape != shape:
        ok = False
        MISMATCHES.append((sec, label + " [shape]", src,
                           str(got.shape), str(shape)))
        return
    if ok:
        GREEN[sec] = GREEN.get(sec, 0) + 1
    else:
        MISMATCHES.append((sec, label, src,
                           np.array2string(flat, precision=6)[:140],
                           np.array2string(want, precision=6)[:140]))


def check_err(sec, label, src):
    global CASES
    CASES += 1
    TOTAL[sec] = TOTAL.get(sec, 0) + 1
    try:
        got = run(src)
    except Exception:  # noqa: BLE001
        GREEN[sec] = GREEN.get(sec, 0) + 1
        return
    MISMATCHES.append((sec, label, src,
                       np.array2string(got.ravel(), precision=6)[:140],
                       "ERROR"))


def mvec(x):
    return "[" + " ".join(f"{v:.17g}" for v in np.asarray(x, float).ravel()) + "]"


def mmat(x):
    x = np.asarray(x, float)
    return "[" + ";".join(" ".join(f"{v:.17g}" for v in row) for row in x) + "]"


def datenum(y, m, d):
    return _dt.date(y, m, d).toordinal() + 366


rng = np.random.default_rng(13301330)

# annuity helpers (documented Due: 0 = end of period, 1 = beginning)
def afact(r, n, due=0):
    if r == 0:
        return float(n)
    return (1 - (1 + r) ** -n) / r * (1 + r * due)


def sfact(r, n, due=0):
    if r == 0:
        return float(n)
    return ((1 + r) ** n - 1) / r * (1 + r * due)


# ------------------------------------------------ S01 annuity / payments
for r, n, pv, fv, due in [(0.01, 12, 1000, 0, 0), (0.1175 / 12, 36, 9000, 0, 0),
                          (0.05, 10, 5000, 1000, 1), (0.0, 10, 1000, 500, 0),
                          (0.02, 24, 0, 10000, 0), (0.008, 60, 20000, 0, 1)]:
    pmt = (pv - fv * (1 + r) ** -n) / afact(r, n, due) if r else (pv - fv) / n
    check("S01-annuity", f"payper({r},{n},{pv},{fv},{due})",
          f"y=payper({r:.17g},{n},{pv},{fv},{due});", [pmt])
    check("S01-annuity", f"pvfix({r},{n},pmt,{fv},{due})",
          f"y=pvfix({r:.17g},{n},{pmt:.17g},{fv},{due});", [pv])
    fvv = pmt * sfact(r, n, due) + pv * (1 + r) ** n
    check("S01-annuity", f"fvfix({r},{n},pmt,{pv},{due})",
          f"y=fvfix({r:.17g},{n},{pmt:.17g},{pv},{due});", [fvv])
    if r > 0:
        # annurate FutureValue is the balloon still owed at the end:
        # PV = Payment*a(r,n,due) + FutureValue/(1+r)^n
        pmt2 = 0.8 * pv / afact(r, n, due) if pv else pmt
        balloon = (pv - pmt2 * afact(r, n, due)) * (1 + r) ** n
        check("S01-annuity", f"annurate({n},pmt,{pv},balloon,{due})",
              f"y=annurate({n},{pmt2:.17g},{pv},{balloon:.17g},{due});",
              [r], tol=1e-5)
        check("S01-annuity", f"annuterm({r},pmt,{pv},{fvv},{due})",
              f"y=annuterm({r:.17g},{pmt:.17g},{pv},{fvv:.17g},{due});",
              [n], tol=1e-5)
# defaults: Due omitted, FutureValue omitted
check("S01-annuity", "payper defaults", "y=payper(0.01,12,1000);",
      [1000 / afact(0.01, 12)])
check("S01-annuity", "pvfix defaults", "y=pvfix(0.01,12,100);",
      [100 * afact(0.01, 12)])
check("S01-annuity", "fvfix defaults", "y=fvfix(0.01,12,100);",
      [100 * sfact(0.01, 12)])
check("S01-annuity", "annurate documented example",
      "y=annurate(48,130,5000,0,0);", [0.0094], tol=6e-5)
check("S01-annuity", "annuterm documented example",
      "y=annuterm(0.09/12,200,1500,5000,0);", [15.6752], tol=3e-6)
# payadv: NumAdvance payments made in advance at time 0, rest as annuity
# PV = pmt*NumAdvance + pmt*a(r, n-NumAdvance) discounted NumAdvance? --
# probed against the documented reading PV = pmt*(k + a(r,n-k)/(1+r)^k)
# is NOT assumed; instead the invariant form below uses k=0 == payper
# and a closed form fitted to the reference definition in the note.
for r, n, pv, k in [(0.01, 12, 1000, 0), (0.01, 12, 1000, 3),
                    (0.05, 10, 5000, 2), (0.02, 24, 8000, 6)]:
    denom = k + afact(r, n - k)
    check("S01-annuity", f"payadv({r},{n},{pv},0,{k})",
          f"y=payadv({r:.17g},{n},{pv},0,{k});", [pv / denom])
# payuni(CashFlow,Rate): uniform series over periods 1..len-1 with the
# same present value (documented example 429.6296)
for r, cf in [(0.08, [-10000, 2000, 1500, 3000, 3800, 5000]),
              (0.05, [100, 200, 300, 400]), (0.1, [500, 500, 1000])]:
    pv = sum(c / (1 + r) ** t for t, c in enumerate(cf))
    check("S01-annuity", f"payuni({r})",
          f"y=payuni({mvec(cf)},{r:.17g});",
          [pv / afact(r, len(cf) - 1)])
# amortize schedule: [Principal, Interest, Balance, Payment]
for r, n, pv in [(0.01, 12, 1000), (0.12 / 12, 360, 100000), (0.05, 5, 2000)]:
    pmt = pv / afact(r, n)
    bal, princ, intr, bals = pv, [], [], []
    for _ in range(n):
        i = bal * r
        p = pmt - i
        bal -= p
        princ.append(p); intr.append(i); bals.append(bal)
    check("S01-annuity", f"amortize first/last ({r},{n})",
          f"[P,I,B,Pay]=amortize({r:.17g},{n},{pv});"
          " y=[P(1) I(1) B(1) Pay(1) P(end) I(end) B(end) sum(P)];",
          [princ[0], intr[0], bals[0], pmt, princ[-1], intr[-1],
           bals[-1], pv], tol=1e-5)
# payodd: odd first period (FirstPaymentDate / Due forms probed loosely
# via the regular-period limit only)
check("S01-annuity", "payodd documented example",
      "y=payodd(0.11/12,24,4000,0,36);", [186.7731], tol=1e-5)
for r, n, pv, days in [(0.01, 12, 1000, 30), (0.01, 12, 1000, 45),
                       (0.02, 24, 8000, 15)]:
    check("S01-annuity", f"payodd days={days}",
          f"y=payodd({r:.17g},{n},{pv},0,{days});",
          [pv / afact(r, n) * (1 + r * (days - 30) / 30)])

# ------------------------------------------------ S02 pv/fv varying, fvdisc
for r, cf in [(0.08, [-10000, 2000, 1500, 3000, 3800, 5000]),
              (0.05, [100, -50, 200, 300]), (0.0, [10, 20, 30]),
              (0.12, [1000] * 10)]:
    pv = sum(c / (1 + r) ** t for t, c in enumerate(cf))
    fv = sum(c * (1 + r) ** (len(cf) - 1 - t) for t, c in enumerate(cf))
    check("S02-pvfv", f"pvvar({r})", f"y=pvvar({mvec(cf)},{r:.17g});", [pv])
    check("S02-pvfv", f"fvvar({r})", f"y=fvvar({mvec(cf)},{r:.17g});", [fv])
# documented pvvar example value 1715.39 (2 dp)
check("S02-pvfv", "pvvar documented",
      "y=pvvar([-10000 2000 1500 3000 3800 5000],0.08);", [1715.39],
      tol=3e-6)
# fvdisc(Price, DiscountRate, Settle, Maturity): discounted security
# FV = Price / (1 - d * days/360) on actual/360 discount basis
for price, d, s, m in [(98, 0.05, (2003, 1, 1), (2003, 7, 1)),
                       (95.5, 0.04, (2004, 3, 15), (2004, 9, 15))]:
    days = datenum(*m) - datenum(*s)
    check("S02-pvfv", f"fvdisc({price},{d})",
          f"y=fvdisc(datenum({s[0]},{s[1]},{s[2]}),"
          f"datenum({m[0]},{m[1]},{m[2]}),{price},{d},2);",
          [price / (1 - d * days / 360)])
check("S02-pvfv", "fvdisc documented example",
      "y=fvdisc(datenum(2001,2,15),datenum(2001,5,15),100,0.0575,2);",
      [101.4420], tol=3e-6)

# ------------------------------------------------ S03 rates / irr family
for r, m in [(0.01, 12), (0.05, 4), (0.12, 2), (0.0, 12), (0.02, 1)]:
    eff = (1 + r / m) ** m - 1 if m else r
    check("S03-rates", f"effrr({r},{m})", f"y=effrr({r:.17g},{m});", [eff])
    check("S03-rates", f"nomrr(eff,{m})", f"y=nomrr({eff:.17g},{m});", [r])
for r, tax in [(0.08, 0.25), (0.05, 0.4), (0.1, 0.0)]:
    check("S03-rates", f"taxedrr({r},{tax})",
          f"y=taxedrr({r:.17g},{tax});", [r * (1 - tax)])
for cf in [[-1000, 300, 400, 500, 600], [-10000, 2000, 1500, 3000, 3800, 5000],
           [-100, 0, 0, 133.1], [1000, -300, -400, -500]]:
    # independent root by bisection on NPV
    lo, hi = -0.9, 10.0
    f = lambda x: sum(c / (1 + x) ** t for t, c in enumerate(cf))  # noqa: E731
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    check("S03-rates", f"irr({cf[0]},{len(cf)})",
          f"y=irr({mvec(cf)});", [(lo + hi) / 2], tol=1e-5)
    check("S03-rates", f"irr guess ({cf[0]})",
          f"y=irr({mvec(cf)},0.05);", [(lo + hi) / 2], tol=1e-5)
    # matrix of streams: column-wise
    check("S03-rates", f"irr matrix ({cf[0]})",
          f"y=irr([{mvec(cf)}' {mvec(cf)}']);",
          [(lo + hi) / 2] * 2, tol=1e-5, shape=(1, 2))
for cf, fr, rr in [([-1000, 300, 400, 500, 600], 0.05, 0.08),
                   ([-5000, 1000, 2000, 3000], 0.03, 0.06)]:
    n = len(cf)
    pvneg = sum(c / (1 + fr) ** t for t, c in enumerate(cf) if c < 0)
    fvpos = sum(c * (1 + rr) ** (n - 1 - t)
                for t, c in enumerate(cf) if c > 0)
    check("S03-rates", "mirr", f"y=mirr({mvec(cf)},{fr},{rr});",
          [(fvpos / -pvneg) ** (1 / (n - 1)) - 1])
for cf, dates in [([-10000, 2750, 4250, 3250, 2750],
                   [(2008, 1, 1), (2008, 3, 1), (2008, 10, 30),
                    (2009, 2, 15), (2009, 4, 1)]),
                  ([-1000, 1100], [(2020, 1, 1), (2021, 1, 1)])]:
    dns = [datenum(*d) for d in dates]

    def yf(d0, d1):  # actual/actual ISDA year fraction
        t, cur = 0.0, _dt.date(*d0)
        end = _dt.date(*d1)
        while cur < end:
            nxt = min(_dt.date(cur.year + 1, 1, 1), end)
            diy = 366 if (cur.year % 4 == 0 and
                          (cur.year % 100 != 0 or
                           cur.year % 400 == 0)) else 365
            t += (nxt - cur).days / diy
            cur = nxt
        return t

    f = lambda x: sum(c / (1 + x) ** yf(dates[0], d)  # noqa: E731
                      for c, d in zip(cf, dates))
    lo, hi = -0.9, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if f(lo) * f(mid) <= 0:
            hi = mid
        else:
            lo = mid
    check("S03-rates", "xirr",
          f"y=xirr({mvec(cf)},{mvec(dns)});", [(lo + hi) / 2], tol=1e-5)

# ------------------------------------------------ S04 depreciation
for cost, salv, life in [(10000, 1000, 5), (50000, 5000, 10), (8000, 500, 4)]:
    check("S04-depr", "depstln", f"y=depstln({cost},{salv},{life});",
          [(cost - salv) / life])
    soyd = [(cost - salv) * (life - p + 1) / (life * (life + 1) / 2)
            for p in range(1, life + 1)]
    check("S04-depr", "depsoyd vector",
          f"y=depsoyd({cost},{salv},{life});", soyd, shape=(1, life))
    rate = 1 - (salv / cost) ** (1 / life)
    book, sched = cost, []
    for _ in range(life):
        sched.append(book * rate)
        book -= sched[-1]
    check("S04-depr", "depfixdb full schedule",
          f"y=depfixdb({cost},{salv},{life},{life});", sched,
          shape=(1, life))
    check("S04-depr", "depfixdb partial schedule",
          f"y=depfixdb({cost},{salv},{life},2);", sched[:2], shape=(1, 2))
    for factor in (2, 1.5):
        book, sched = cost, []
        for yr in range(life):
            dep = (book - salv if yr == life - 1
                   else min(book * factor / life, book - salv))
            sched.append(dep)
            book -= dep
        check("S04-depr", f"depgendb factor {factor}",
              f"y=depgendb({cost},{salv},{life},{factor});", sched,
              shape=(1, life))
    book, sched2 = cost, []
    for yr in range(life):
        dep = (book - salv if yr == life - 1
               else min(book * 2 / life, book - salv))
        sched2.append(dep)
        book -= dep
    check("S04-depr", "depgendb default factor 2",
          f"y=depgendb({cost},{salv},{life});", sched2, shape=(1, life))
    for accum in (0, 1000, cost - salv):
        check("S04-depr", f"deprdv accum={accum}",
              f"y=deprdv({cost},{salv},{accum});",
              [cost - salv - accum])
check("S04-depr", "depfixdb documented example",
      "y=depfixdb(11000,1500,8,5);",
      [2425.1, 1890.4, 1473.7, 1148.8, 895.5], tol=3e-5)

# ------------------------------------------------ S05 cash-flow / bond cf*
# settle on a coupon date: unambiguous discounting, semiannual default.
# cfamounts/cfdates include the settle row (accrued interest, here 0).
settle = datenum(2002, 6, 15)
cfdates_list = [datenum(2002, 12, 15), datenum(2003, 6, 15),
                datenum(2003, 12, 15), datenum(2004, 6, 15)]
amounts = [2.5, 2.5, 2.5, 102.5]
for yld in (0.04, 0.05, 0.08, 0.0):
    price = sum(c / (1 + yld / 2) ** (k + 1)
                for k, c in enumerate(amounts))
    check("S05-cf", f"cfprice({yld})",
          f"y=cfprice({mvec(amounts)},{mvec(cfdates_list)},{yld},{settle});",
          [price], tol=1e-5)
    check("S05-cf", f"cfyield(price,{yld})",
          f"y=cfyield({mvec(amounts)},{mvec(cfdates_list)},"
          f"{price:.17g},{settle});", [yld], tol=1e-5)
# cfdur/cfconv take a periodic cash flow and periodic yield, in periods
for yld in (0.025, 0.04, 0.0):
    pv = [c / (1 + yld) ** (k + 1) for k, c in enumerate(amounts)]
    dur = sum((k + 1) * p for k, p in enumerate(pv)) / sum(pv)
    check("S05-cf", f"cfdur({yld})",
          f"[d,md]=cfdur({mvec(amounts)},{yld}); y=[d md];",
          [dur, dur / (1 + yld)], tol=1e-6)
    conv = (sum((k + 1) * (k + 2) * p for k, p in enumerate(pv))
            / sum(pv) / (1 + yld) ** 2)
    check("S05-cf", f"cfconv({yld})",
          f"y=cfconv({mvec(amounts)},{yld});", [conv], tol=1e-6)
check("S05-cf", "cfdur documented example",
      "[d,md]=cfdur([2.5 2.5 2.5 2.5 2.5 2.5 2.5 2.5 2.5 102.5],0.025);"
      " y=[d md];", [8.9709, 8.7521], tol=6e-6)
check("S05-cf", "cfamounts bond incl accrued row",
      "y=cfamounts(0.05,datenum(2002,6,15),datenum(2004,6,15));",
      [0] + amounts, tol=1e-9)
check("S05-cf", "cfamounts with dates output",
      "[a,d]=cfamounts(0.05,datenum(2002,6,15),datenum(2004,6,15)); y=d;",
      [settle] + cfdates_list, tol=1e-9)
check("S05-cf", "cfdates bond incl settle",
      "y=cfdates(datenum(2002,6,15),datenum(2004,6,15));",
      [settle] + cfdates_list, tol=1e-9)
check("S05-cf", "cftimes semiannual periods",
      "y=cftimes(datenum(2002,6,15),datenum(2004,6,15),2);",
      [1, 2, 3, 4], tol=1e-6)
check("S05-cf", "cftimes documented example",
      "y=cftimes(datenum(1997,3,15),datenum(1999,9,1),2);",
      [0.9239, 1.9239, 2.9239, 3.9239, 4.9239], tol=3e-5)
# cfport maps each bond onto the union of dates (0 where no cash flow)
d1, d2, d3 = datenum(2002, 12, 15), datenum(2003, 6, 15), datenum(2003, 12, 15)
check("S05-cf", "cfport mapping",
      f"[cf,ad]=cfport([2.5 102.5;3 103],[{d1} {d2};{d1} {d3}]);"
      " y=[cf(:)' ad'];",
      [2.5, 3, 102.5, 0, 0, 103, d1, d2, d3], tol=1e-9)

# ------------------------------------------------ S06 performance metrics
A = rng.normal(0.01, 0.04, (60, 3))
B = rng.normal(0.008, 0.03, 60)
cash = 0.002
check("S06-metrics", "sharpe row shape", f"y=sharpe({mmat(A)},{cash});",
      np.mean(A - cash, axis=0) / np.std(A - cash, axis=0, ddof=1),
      shape=(1, 3))
rel = A - B[:, None]
check("S06-metrics", "inforatio+TE",
      f"[r,te]=inforatio({mmat(A)},{mvec(B)}'); y=[r te];",
      np.r_[np.mean(rel, axis=0) / np.std(rel, axis=0, ddof=1),
            np.std(rel, axis=0, ddof=1)], shape=(1, 6))
check("S06-metrics", "inforatio self is NaN",
      f"y=inforatio({mvec(B)}',{mvec(B)}');", [np.nan])
check("S06-metrics", "inforatio NaN ignored",
      "y=inforatio([0.01;NaN;0.03;-0.02],[0.005;0.01;0.01;0.0]);",
      [np.mean([0.005, 0.02, -0.02]) /
       np.std([0.005, 0.02, -0.02], ddof=1)])
# maxdrawdown: arithmetic (peak-trough)/peak? and geometric log form
P = np.array([100, 110, 105, 120, 90, 95, 130], float)
peak = np.maximum.accumulate(P)
check("S06-metrics", "maxdrawdown arithmetic",
      f"y=maxdrawdown({mvec(P)}','arithmetic');",
      [np.max(peak - P)])
check("S06-metrics", "maxdrawdown return format",
      f"y=maxdrawdown({mvec(P)}','return');",
      [np.max((peak - P) / peak)])
check("S06-metrics", "maxdrawdown geometric",
      f"y=maxdrawdown({mvec(P)}','geometric');",
      [np.max(np.log(peak / P))])
check("S06-metrics", "maxdrawdown default",
      f"y=maxdrawdown({mvec(P)}');", [np.max((peak - P) / peak)])
# lpm / elpm
D = rng.normal(0.005, 0.03, (80, 2))
for mar in (0.0, 0.005, -0.01):
    want = []
    for order in (0, 1, 2, 3):
        short = np.maximum(mar - D, 0)
        want.append(np.mean(short ** order, axis=0) if order
                    else np.mean(D < mar, axis=0))
    check("S06-metrics", f"lpm mar={mar}",
          f"y=lpm({mmat(D)},{mar},[0 1 2 3]);",
          np.asarray(want).ravel(order="F"), shape=(4, 2))
check("S06-metrics", "lpm defaults", f"y=lpm({mmat(D)});",
      np.mean(D < 0, axis=0), shape=(1, 2))
for mu, sig, mar in [(0.0038, 0.0229, 0.0017), (0.0, 0.1, 0.0),
                     (-0.02, 0.05, 0.01), (0.05, 0.02, 0.0)]:
    want = []
    for order in (0, 1, 2, 3):
        if order == 0:
            want.append(stats.norm.cdf((mar - mu) / sig))
        else:
            val, _ = integrate.quad(
                lambda x: (mar - x) ** order *
                stats.norm.pdf(x, mu, sig), -np.inf, mar)
            want.append(val)
    check("S06-metrics", f"elpm({mu},{sig},{mar})",
          f"y=elpm({mu},{sig},{mar},[0 1 2 3]);", want, tol=1e-6,
          shape=(4, 1))
# documented elpm example (4 dp) and degenerate sigma
check("S06-metrics", "elpm documented example",
      "y=elpm([0.0038 0.0030 0.0017],[0.0229 0.0389 0.0009],"
      "0.0017,[0 1 2]);",
      np.array([[0.4647, 0.4874, 0.5000], [0.0082, 0.0149, 0.0004],
                [0.0002, 0.0007, 0.0000]]).ravel(order="F"), tol=3e-3)
check("S06-metrics", "elpm degenerate",
      "y=elpm(0.0017,0,0.0017,1);", [0.0])
check("S06-metrics", "elpm defaults", "y=elpm(0.01,0.05);",
      [stats.norm.cdf(-0.01 / 0.05)])
check_err("S06-metrics", "elpm negative order errors",
          "y=elpm(0.01,0.05,0,-1);")
# portalpha: formulas anchored to the documented example numbers
ma, mb = np.mean(A, axis=0), np.mean(B)
beta = np.array([np.cov(A[:, j], B, ddof=1)[0, 1] / np.var(B, ddof=1)
                 for j in range(3)])
sa, sb = np.std(A, axis=0, ddof=1), np.std(B, ddof=1)
sml_ra = cash + beta * (mb - cash)
mm_ra = cash + (sb / sa) * (ma - cash)
for choice, alpha, ra in [("xs", ma - mb, ma),
                          ("sml", ma - sml_ra, sml_ra),
                          ("capm", ma - sml_ra, sml_ra),
                          ("mm", mm_ra - mb, mm_ra),
                          ("gh1", ma - sml_ra, sml_ra),
                          ("gh2", mm_ra - mb, mm_ra)]:
    check("S06-metrics", f"portalpha {choice}",
          f"[al,ra]=portalpha({mmat(A)},{mvec(B)}',{cash},'{choice}');"
          " y=[al ra];", np.r_[alpha, ra], shape=(1, 6))
check("S06-metrics", "portalpha default xs",
      f"[al,ra]=portalpha({mmat(A)},{mvec(B)}'); y=[al ra];",
      np.r_[ma - mb, ma], shape=(1, 6))
check("S06-metrics", "portalpha all rows",
      f"[al,ra]=portalpha({mmat(A)},{mvec(B)}',{cash},'all');"
      " y=[size(al,1) size(ra,1)];", [6, 6])
check("S06-metrics", "portalpha cell choices",
      f"[al,ra]=portalpha({mmat(A)},{mvec(B)}',{cash},{{'mm','sml'}});"
      " y=[al(1,:) al(2,:)];",
      np.r_[mm_ra - mb, ma - sml_ra], shape=(1, 6))

# ------------------------------------------------ S07 returns / ewstats
Prices = np.array([[100, 50], [110, 45], [105, 60], [120, 55]], float)
simple = Prices[1:] / Prices[:-1] - 1
cont = np.log(Prices[1:] / Prices[:-1])
check("S07-returns", "tick2ret simple", f"y=tick2ret({mmat(Prices)});",
      simple.ravel(order="F"), shape=(3, 2))
check("S07-returns", "tick2ret continuous",
      f"y=tick2ret({mmat(Prices)},'Method','Continuous');",
      cont.ravel(order="F"), shape=(3, 2))
check("S07-returns", "tick2ret vector",
      "y=tick2ret([100;110;99]);", [0.1, -0.1], shape=(2, 1))
check("S07-returns", "ret2tick default start 1",
      f"y=ret2tick({mmat(simple)});",
      np.vstack([np.ones(2), Prices[1:] / Prices[0]]).ravel(order="F"),
      shape=(4, 2))
check("S07-returns", "ret2tick start price",
      f"y=ret2tick({mmat(simple)},[100 50]);",
      Prices.ravel(order="F"), shape=(4, 2))
check("S07-returns", "ret2tick continuous",
      f"y=ret2tick({mmat(cont)},[100 50],'Method','Continuous');",
      Prices.ravel(order="F"), shape=(4, 2))
# price2ret/ret2price (Econometrics) default to continuously
# compounded returns, unlike tick2ret/ret2tick Simple default
check("S07-returns", "price2ret continuous default",
      f"y=price2ret({mmat(Prices)});",
      cont.ravel(order="F"), shape=(3, 2))
check("S07-returns", "ret2price continuous default",
      f"y=ret2price({mmat(cont)});",
      np.vstack([np.ones(2), Prices[1:] / Prices[0]]).ravel(order="F"),
      shape=(4, 2))
# ewstats documented example + decay/window semantics
R = np.array([[0.24, 0.08], [0.15, 0.13], [0.27, 0.06], [0.14, 0.13]])


def ew_oracle(Rr, w, window=None):
    if window is not None:
        Rr = Rr[-window:]
    n = len(Rr)
    wt = w ** np.arange(n - 1, -1, -1)  # most recent weight 1
    mu = (wt[:, None] * Rr).sum(0) / wt.sum()
    cov = ((Rr - mu) * wt[:, None]).T @ (Rr - mu) / wt.sum()
    return mu, cov, wt.sum()


mu, cov, neff = ew_oracle(R, 0.98)
check("S07-returns", "ewstats documented example",
      f"[m,c]=ewstats({mmat(R)},0.98); y=[m c(1,1) c(1,2) c(2,2)];",
      np.r_[mu, cov[0, 0], cov[0, 1], cov[1, 1]], tol=1e-9)
mu1, cov1, _ = ew_oracle(R, 1.0)
check("S07-returns", "ewstats default decay=1 NumEffObs=n",
      f"[m,c,ne]=ewstats({mmat(R)}); y=[m c(1,1) ne];",
      np.r_[mu1, cov1[0, 0], 4], tol=1e-9)
muw, covw, _ = ew_oracle(R, 0.9, window=3)
check("S07-returns", "ewstats window",
      f"[m,c]=ewstats({mmat(R)},0.9,3); y=[m c(2,2)];",
      np.r_[muw, covw[1, 1]], tol=1e-9)
check_err("S07-returns", "ewstats decay>1 errors",
          f"y=ewstats({mmat(R)},1.5);")

# ------------------------------------------------ S08 currency quoting
# text outputs compared through double() character codes
def codes(s):
    return [float(ord(c)) for c in s]


check("S08-currency", "cur2frac documented",
      "y=double(cur2frac(12.125,8));", codes("12.1"))
check("S08-currency", "cur2frac 32nds",
      "y=double(cur2frac(101.78125,32));", codes("101.25"))
check("S08-currency", "cur2frac whole",
      "y=double(cur2frac(100,32));", codes("100.0"))
check("S08-currency", "frac2cur documented", "y=frac2cur('12.1',8);",
      [12.125])
check("S08-currency", "frac2cur 32nds", "y=frac2cur('101.25',32);",
      [101.78125])
check("S08-currency", "cur2str documented",
      "y=double(cur2str(-826444.4456,3));", codes("($826444.446)"))
check("S08-currency", "cur2str positive 1 digit",
      "y=double(cur2str(9990.1921212,1));", codes("$9990.2"))
check("S08-currency", "cur2str two digits",
      "y=double(cur2str(6789.01,2));", codes("$6789.01"))
check("S08-currency", "dec2thirtytwo documented",
      "[o,f]=dec2thirtytwo([101.78;102.96]); y=[o;f];",
      [101, 102, 25, 31], shape=(4, 1))
check("S08-currency", "thirtytwo2dec",
      "y=thirtytwo2dec([101;102],[25;31]);",
      [101 + 25 / 32, 102 + 31 / 32], shape=(2, 1))
check("S08-currency", "todecimal documented", "y=todecimal(100.05);",
      [100.15625])
check("S08-currency", "todecimal fracpart 16", "y=todecimal(97.04,16);",
      [97.25])
check("S08-currency", "toquoted documented", "y=toquoted(101.625,8);",
      [101.05])
check("S08-currency", "toquoted default 32", "y=toquoted(100.15625);",
      [100.05])
for val, den in [(99.5, 32), (100.25, 16), (101.875, 8)]:
    whole = math.floor(val)
    frac = round((val - whole) * den)
    check("S08-currency", f"toquoted({val},{den})",
          f"y=toquoted({val},{den});", [whole + frac / 100])
    check("S08-currency", f"todecimal roundtrip({val},{den})",
          f"y=todecimal({whole + frac / 100:.17g},{den});", [val])

# ------------------------------------------------ S09 cfdatesq / tmfactor
check("S09-dates", "cfdatesq documented example",
      "y=cfdatesq('14-Mar-1997','30-Nov-1998',2,0,1);",
      [729541, 729724, 729906, 730089], tol=1e-9, shape=(1, 4))
check("S09-dates", "cfdatesq semiannual regular",
      "y=cfdatesq(datenum(2002,6,15),datenum(2004,6,15));",
      cfdates_list, tol=1e-9)
check("S09-dates", "cfdatesq annual",
      "y=cfdatesq(datenum(2002,1,1),datenum(2005,1,1),1);",
      [datenum(2003, 1, 1), datenum(2004, 1, 1), datenum(2005, 1, 1)],
      tol=1e-9)
check("S09-dates", "cfdatesq periods before/after",
      "y=cfdatesq(datenum(2002,6,15),datenum(2003,6,15),2,0,1,"
      "[],[],[],1,1);",
      [datenum(2002, 6, 15), datenum(2002, 12, 15), datenum(2003, 6, 15),
       datenum(2003, 12, 15)], tol=1e-9)
check("S09-dates", "tmfactor documented",
      "y=tmfactor('1-Jan-2015','1-Jan-2016');", [2])
check("S09-dates", "tmfactor half year",
      "y=tmfactor(datenum(2015,1,1),datenum(2015,7,1));", [1])
check("S09-dates", "tmfactor two and half years",
      "y=tmfactor(datenum(2015,1,1),datenum(2017,7,1));", [5])

# ------------------------------------------------ S10 pinned remaining
check("S10-pinned", "cfspread needs RateSpec curve",
      "y=cfspread(struct(),98,[30;40;30],"
      "[datenum(2004,7,15);datenum(2005,7,15);datenum(2006,7,15)],"
      "datenum(2003,7,1));", [0])
check("S10-pinned", "cfbyzero needs RateSpec curve",
      "y=cfbyzero(struct(),[5 105],[datenum(2001,1,1) datenum(2002,1,1)],"
      "datenum(2000,1,1));", [0])
check("S10-pinned", "emaxdrawdown Malik-Atiya formula",
      "y=emaxdrawdown(0.001,0.02,250);", [0])

if __name__ == "__main__":
    print(f"vertical1330: {sum(GREEN.values())}/{CASES} green")
    for sec in sorted(TOTAL):
        print(f"  {sec}: {GREEN.get(sec, 0)}/{TOTAL[sec]}")
    for m in MISMATCHES:
        print("MISMATCH", m)
