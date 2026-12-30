#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1153 differential fuzzer: financial family, uncovered surface (Lane 2).

Family choice, with coverage evidence: the financial family was fuzzed at
step 350 (basics: yearfrac/bonds/cash-flow), step 442 (Black-Scholes,
binomial tree, bonds, coupons), step 586 (Portfolio objects) and step 818
(Financial Instruments registry).  The technical-indicator surface, the
yield-curve bootstrap surface and the derivative tree-pricing surface have
never had a dedicated fuzz pass: grep of PHASES-fa.md and DOCS-fa.md for
rsindex/macd/bollinger/zbtprice/optstockbycrr returns 0 hits, and every
documented name of those three surfaces is absent from BUILTINS (verified
this run).  Recent lanes were optimization 1147, image 1140, geometry 1135,
categorical 1130, table 1126, signal 1115, graph 1110, datetime 1105.
This pass therefore fuzzes (a) existence of the documented indicator /
yield-curve / tree-pricing names, (b) the documented financial form of
movavg (modern syntax movavg(Data,type,windowSize), MathWorks page read
this run), (c) price2ret/ret2price numeric returns, and (d) the present
money-market / annuity / depreciation / risk / duration surface that
steps 350/442 did not assert, against closed-form oracles.  Black-Scholes
Greeks and Black-76 are re-asserted only as a control (step 442 surface).

Oracle: closed forms implemented independently below (Black-Scholes and
Black-76 with scipy.stats.norm, CRR tree, annuity algebra, depreciation
schedules, Treasury-bill money-market/bond-equivalent/discount formulas
with actual day counts, duration/convexity sums on a coupon date), plus
documented MathWorks semantics read this run:
- movavg(Data,type,windowSize), type in 'simple','square-root','linear',
  'square','exponential','triangular','modified','custom' (Lead/Lag form
  removed); output has the same number of rows as Data.
- tbillprice(Rate,Settle,Maturity,Type): Type 1 money-market yield
  (actual/360), 2 bond-equivalent yield (actual/365), 3 discount rate
  (actual/360); price per 100 face.  tbillyield returns
  [MMYield,BEYield,Discount]; tbilldisc2yield [BEYield,MMYield].
- zbtprice/zbtyield bootstrap a zero curve from bond prices/yields;
  zero2disc/zero2fwd/zero2pyld and inverses convert curves.
- maxdrawdown default Format 'return' is the positive peak-to-trough
  fraction; 'arithmetic' absolute drop, 'geometric' log drop;
  MaxDDIndex is 2-by-N, NaN when a series never draws down.
- deprdv(Cost,Salvage,Accum) remaining depreciable value;
  depgendb(Cost,Salvage,Life,Factor) declining-balance schedule whose
  last entry makes the sum Cost-Salvage; depfixdb fixed declining
  balance with rate 1-(Salvage/Cost)^(1/Life).
- price2ret(TickSeries) numeric returns, default Method 'Continuous'
  (log), 'Periodic' simple; ret2price inverts, StartPrice default 1.
- annuterm(Rate,Payment,PresentValue,FutureValue,Due) number of periods;
  payuni(CashFlow,Rate) uniform-series equivalent payment;
  cfdur(CFlowAmounts,CFlowDates,Yield,Freq) duration of a cash flow.
- Documented indicator names: rsindex, macd, bollinger, stochosc,
  willpctr, negvolidx, posvolidx, onbalvol, chaikosc, chaikvolat,
  tsaccel, tsmom, williamsad, hhigh, llow, medprice, typprice, tpvi,
  trix, adline, adosc, aroon, diridx, dirmov.
- Documented tree/exotic pricing names: optstockbycrr, optstockbybks,
  optstockbylr, optstockbyrgw, optstockbytt, optstockbyfd,
  optstockbysensbyfd, asianbyls, asianbybks, barrierbybks,
  lookbackbybks, spreadbybks, swapbybks, capbybks, floorbybks,
  bondbybks, swaptionbybks, instoptstock, eurprice, amprice.

Not asserted: exact error text, CDS pricing values (cdsprice surface),
payodd exact odd-period formula (only the Days=30 identity with payper
and monotonicity in Days), movavg warm-up values (only row count and the
final window value), bond duration off a coupon date, blsimpv tolerance
edge forms.
"""
from collections import Counter
from datetime import date, timedelta

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

import mr

SEED = 11531153
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)


def fmt(x):
    return "%.17g" % float(x)


def vec(v, col=False):
    v = np.asarray(v, dtype=float).ravel()
    return "[" + (";" if col else " ").join(fmt(x) for x in v) + "]"


def val_of(v):
    if isinstance(v, np.ndarray):
        return v
    data = getattr(v, "data", None)
    return data if isinstance(data, list) else v


def run_y(src):
    return val_of(mr.run_source(src).env["y"])


def close(got, want, tol=1e-8):
    try:
        g = np.asarray(got, dtype=float)
        w = np.asarray(want, dtype=float)
    except Exception:  # noqa: BLE001
        return False
    if g.shape != w.shape:
        return False
    scale = np.maximum(1.0, np.abs(w))
    return bool(np.all((np.abs(g - w) <= tol * scale)
                       | (np.isnan(g) & np.isnan(w))
                       | (np.isinf(g) & (g == w))))


def record(cls, src, got, want):
    MISMATCHES.append((cls, src, repr(got)[:110], repr(want)[:110]))


def check_num(cls, src, want, tol=1e-8):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want, dtype=float).size)
    try:
        got = run_y(src)
    except Exception as e:  # noqa: BLE001
        record(cls, src, "ERR " + str(e)[:100], want)
        return None
    if not close(got, want, tol):
        record(cls, src, got.tolist() if isinstance(got, np.ndarray) else got,
               want)
    return got


def check_pred(cls, src, pred, want_desc, elements=1):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += elements
    try:
        got = run_y(src)
    except Exception as e:  # noqa: BLE001
        record(cls, src, "ERR " + str(e)[:100], want_desc)
        return None
    try:
        ok = bool(pred(got))
    except Exception as e:  # noqa: BLE001
        ok = False
        got = "pred ERR " + str(e)[:60]
    if not ok:
        record(cls, src, got.tolist() if isinstance(got, np.ndarray) else got,
               want_desc)
    return got


# ------------------------------------------- A. documented names absent
INDICATORS = ("rsindex macd bollinger stochosc willpctr negvolidx "
              "posvolidx onbalvol chaikosc chaikvolat tsaccel tsmom "
              "williamsad hhigh llow medprice typprice tpvi trix adline "
              "adosc aroon diridx dirmov").split()
YIELDCURVE = ("zbtprice zbtyield zero2disc disc2zero zero2fwd fwd2zero "
              "zero2pyld pyld2zero tbl2bond tr2bonds").split()
TREEPRICE = ("optstockbycrr optstockbybks optstockbylr optstockbyrgw "
             "optstockbytt optstockbyfd optstockbysensbyfd asianbyls "
             "asianbybks barrierbybks lookbackbybks spreadbybks swapbybks "
             "capbybks floorbybks bondbybks swaptionbybks instoptstock "
             "eurprice amprice").split()
for name in INDICATORS:
    check_num("missing-indicator", f"y=exist('{name}');", [[5.0]])
for name in YIELDCURVE:
    check_num("missing-yieldcurve", f"y=exist('{name}');", [[5.0]])
for name in TREEPRICE:
    check_num("missing-treeprice", f"y=exist('{name}');", [[5.0]])

# ------------------------------------------- B. movavg documented form
for _ in range(60):
    n = int(rng.integers(8, 30))
    x = 100 + np.cumsum(rng.normal(0, 1, n))
    k = int(rng.integers(2, 8))
    check_pred("movavg-form",
               f"y=movavg({vec(x, col=True)},'simple',{k});",
               lambda g, x=x, k=k: np.asarray(g, dtype=float).shape
               == (len(x), 1)
               and abs(np.asarray(g, dtype=float)[-1, 0]
                       - x[-k:].mean()) < 1e-9,
               "same rows, last = SMA of last window")
    check_pred("movavg-form",
               f"y=movavg({vec(x, col=True)},'exponential',{k});",
               lambda g, x=x: np.asarray(g, dtype=float).shape
               == (len(x), 1)
               and np.isfinite(np.asarray(g, dtype=float)[-1, 0]),
               "same rows, finite last EMA")
    w = rng.uniform(0.1, 1.0, k)
    check_pred("movavg-form",
               f"y=movavg({vec(x, col=True)},'custom',{vec(w, col=True)});",
               lambda g, x=x, w=w: np.asarray(g, dtype=float).shape
               == (len(x), 1)
               and abs(np.asarray(g, dtype=float)[-1, 0]
                       - float(np.dot(w, x[-len(w):]) / w.sum())) < 1e-9,
               "same rows, last = weighted mean")

# ------------------------------------------- C. price2ret / ret2price
for _ in range(100):
    n = int(rng.integers(5, 25))
    p = 50 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
    check_num("price2ret", f"y=price2ret({vec(p, col=True)});",
              np.diff(np.log(p)).reshape(-1, 1), tol=1e-10)
    check_num("price2ret",
              f"y=price2ret({vec(p, col=True)},[],'Periodic');",
              (p[1:] / p[:-1] - 1).reshape(-1, 1), tol=1e-10)
    r = rng.normal(0, 0.02, n)
    s0 = float(rng.uniform(10, 200))
    check_num("ret2price", f"y=ret2price({vec(r, col=True)},{fmt(s0)});",
              (s0 * np.exp(np.concatenate([[0], np.cumsum(r)])))
              .reshape(-1, 1), tol=1e-10)
    check_num("ret2price",
              f"y=ret2price({vec(r, col=True)},{fmt(s0)},[],'Periodic');",
              (s0 * np.cumprod(np.concatenate([[1], 1 + r])))
              .reshape(-1, 1), tol=1e-10)

# ------------------------------------------- D. Black-Scholes control
def bs(S, K, r, T, sig, q=0.0):
    d1 = (np.log(S / K) + (r - q + 0.5 * sig ** 2) * T) / (sig * np.sqrt(T))
    d2 = d1 - sig * np.sqrt(T)
    call = S * np.exp(-q * T) * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    put = K * np.exp(-r * T) * norm.cdf(-d2) - S * np.exp(-q * T) * norm.cdf(-d1)
    return call, put, d1, d2


for _ in range(120):
    S = float(rng.uniform(20, 300)); K = float(rng.uniform(20, 300))
    r = float(rng.uniform(0, 0.12))  # negative Rate: named error (step 445)
    T = float(rng.uniform(0.02, 3))
    sig = float(rng.uniform(0.05, 0.9)); q = float(rng.uniform(0, 0.06))
    c, p, d1, d2 = bs(S, K, r, T, sig, q)
    a = ",".join(fmt(v) for v in (S, K, r, T, sig, q))
    check_num("bls", f"[c,p]=blsprice({a}); y=[c p];", [[c, p]], tol=1e-9)
    check_num("bls", f"[dc,dp]=blsdelta({a}); y=[dc dp];",
              [[np.exp(-q * T) * norm.cdf(d1),
                -np.exp(-q * T) * norm.cdf(-d1)]], tol=1e-9)
    check_num("bls", f"y=blsgamma({a});",
              [[np.exp(-q * T) * norm.pdf(d1) / (S * sig * np.sqrt(T))]],
              tol=1e-9)
    check_num("bls", f"y=blsvega({a});",
              [[S * np.exp(-q * T) * norm.pdf(d1) * np.sqrt(T)]], tol=1e-9)
    if c - max(S * np.exp(-q * T) - K * np.exp(-r * T), 0) > 0.01 * S:
        check_num("bls", f"y=blsimpv({fmt(S)},{fmt(K)},{fmt(r)},{fmt(T)},"
                         f"{fmt(c)},10,{fmt(q)});", [[sig]], tol=1e-6)

# ------------------------------------------- E. Black-76 control
for _ in range(100):
    F = float(rng.uniform(20, 300)); K = float(rng.uniform(20, 300))
    r = float(rng.uniform(0, 0.1)); T = float(rng.uniform(0.05, 2))
    sig = float(rng.uniform(0.05, 0.8))
    d1 = (np.log(F / K) + 0.5 * sig ** 2 * T) / (sig * np.sqrt(T))
    d2 = d1 - sig * np.sqrt(T)
    c = np.exp(-r * T) * (F * norm.cdf(d1) - K * norm.cdf(d2))
    p = np.exp(-r * T) * (K * norm.cdf(-d2) - F * norm.cdf(-d1))
    a = ",".join(fmt(v) for v in (F, K, r, T, sig))
    check_num("blk", f"[c,p]=blkprice({a}); y=[c p];", [[c, p]], tol=1e-9)
    if c - np.exp(-r * T) * max(F - K, 0) > 0.01 * F:
        check_num("blk", f"y=blkimpv({fmt(F)},{fmt(K)},{fmt(r)},{fmt(T)},"
                         f"{fmt(c)});", [[sig]], tol=1e-6)

# ------------------------------------------- F. binomial tree / binomopt
def crr(S, K, r, T, sig, steps, american=False, put=False, q=0.0):
    dt = T / steps
    u = np.exp(sig * np.sqrt(dt)); d = 1 / u
    p = (np.exp((r - q) * dt) - d) / (u - d)
    nodes = S * u ** np.arange(steps, -1, -1) * d ** np.arange(0, steps + 1)
    val = np.maximum(K - nodes, 0) if put else np.maximum(nodes - K, 0)
    for i in range(steps - 1, -1, -1):
        val = np.exp(-r * dt) * (p * val[:-1] + (1 - p) * val[1:])
        if american:
            nodes = S * u ** np.arange(i, -1, -1) * d ** np.arange(0, i + 1)
            ex = np.maximum(K - nodes, 0) if put else np.maximum(nodes - K, 0)
            val = np.maximum(val, ex)
    return val[0]


for _ in range(60):
    S = float(rng.uniform(50, 150)); K = float(rng.uniform(50, 150))
    r = float(rng.uniform(0, 0.08)); T = float(rng.uniform(0.25, 2))
    sig = float(rng.uniform(0.1, 0.5)); steps = int(rng.integers(2, 9))
    inc = T / steps
    # binprice(Price,Strike,Rate,Time,Increment,Volatility,Flag,
    #          DividendRate,Dividend,ExDiv); Flag 0 = call, 1 = put
    for flag, put in ((1, False), (0, True)):
        want = crr(S, K, r, T, sig, steps, american=True, put=put)
        check_num("binprice",
                  f"[A,V]=binprice({fmt(S)},{fmt(K)},{fmt(r)},{fmt(T)},"
                  f"{fmt(inc)},{fmt(sig)},{flag},0,0,0); y=V(1,1);",
                  [[want]], tol=1e-8)
    want_e = crr(S, K, r, T, sig, 200)
    check_pred("binomopt",
               f"y=binomopt({fmt(S)},{fmt(K)},{fmt(T)},{fmt(r)},{fmt(sig)},"
               f"'call');",
               lambda g, w=want_e: abs(float(np.asarray(g).ravel()[0]) - w)
               < 0.02 * max(1.0, w),
               "near CRR-200 European call")
    want_a = crr(S, K, r, T, sig, 200, american=True, put=True)
    check_pred("binomopt",
               f"y=binomopt({fmt(S)},{fmt(K)},{fmt(T)},{fmt(r)},{fmt(sig)},"
               f"'put','american');",
               lambda g, w=want_a: abs(float(np.asarray(g).ravel()[0]) - w)
               < 0.02 * max(1.0, w),
               "near CRR-200 American put")

# ------------------------------------------- G. annuity / TVM
for _ in range(100):
    r = float(rng.uniform(0.001, 0.03)); n = int(rng.integers(2, 60))
    pv = float(rng.uniform(100, 100000))
    pmt = pv * r / (1 - (1 + r) ** -n)
    a = f"{fmt(r)},{n},{fmt(pv)}"
    check_num("tvm", f"y=payper({a});", [[pmt]], tol=1e-9)
    check_num("tvm", f"y=payper({a},0,1);", [[pmt / (1 + r)]], tol=1e-9)
    check_num("tvm", f"y=pvfix({fmt(r)},{n},{fmt(pmt)});", [[pv]], tol=1e-9)
    check_num("tvm", f"y=fvfix({fmt(r)},{n},{fmt(pmt)});",
              [[pmt * ((1 + r) ** n - 1) / r]], tol=1e-9)
    check_num("tvm", f"y=annurate({n},{fmt(pmt)},{fmt(pv)});", [[r]],
              tol=1e-8)
    check_num("annuterm", f"y=annuterm({fmt(r)},{fmt(pmt)},{fmt(pv)});",
              [[float(n)]], tol=1e-8)
    check_num("tvm", f"[pr,ip,bal,pay]=amortize({a}); y=[sum(pr) bal(end)];",
              [[pv, 0.0]], tol=1e-7)
    cf = rng.uniform(-50, 500, int(rng.integers(3, 10)))
    pv_cf = float(np.sum(cf / (1 + r) ** np.arange(len(cf))))  # pvvar: first flow at t=0
    a_uni = pv_cf * (1 - 1 / (1 + r)) / (1 - (1 + r) ** -len(cf))
    check_num("payuni", f"y=payuni({vec(cf)},{fmt(r)});", [[a_uni]],
              tol=1e-9)
    check_num("tvm", f"y=pvvar({vec(cf)},{fmt(r)});", [[pv_cf]], tol=1e-9)
    check_num("tvm", f"y=fvvar({vec(cf)},{fmt(r)});",
              [[float(np.sum(cf * (1 + r) ** np.arange(len(cf) - 1, -1, -1)))]],
              tol=1e-9)
    check_pred("payodd",
               f"y=[payodd({a},0,30) payper({a}) "
               f"payodd({a},0,10)];",
               lambda g: abs(np.asarray(g, float)[0, 0]
                             - np.asarray(g, float)[0, 1]) < 1e-9
               and np.asarray(g, float)[0, 2] < np.asarray(g, float)[0, 1],
               "Days=30 equals payper, shorter first period pays less")

# ------------------------------------------- H. irr / mirr / xirr / xnpv
for _ in range(80):
    n = int(rng.integers(3, 10))
    cf = np.concatenate([[-rng.uniform(500, 5000)],
                         rng.uniform(50, 1500, n - 1)])
    f = lambda x: np.sum(cf / (1 + x) ** np.arange(n))  # noqa: E731
    if f(-0.9) * f(5.0) > 0:
        continue
    want = brentq(f, -0.9, 5.0)
    check_num("irr", f"y=irr({vec(cf)});", [[want]], tol=1e-7)
    fr = float(rng.uniform(0, 0.08)); rr_ = float(rng.uniform(0, 0.08))
    fv_pos = np.sum(np.maximum(cf, 0) * (1 + rr_) ** np.arange(n - 1, -1, -1))
    pv_neg = np.sum(np.minimum(cf, 0) / (1 + fr) ** np.arange(n))
    want_m = (fv_pos / -pv_neg) ** (1 / (n - 1)) - 1
    check_num("mirr-negative" if want_m < 0 else "irr",
              f"y=mirr({vec(cf)},{fmt(fr)},{fmt(rr_)});",
              [[want_m]], tol=1e-8)
    d0 = date(2020, 1, 1)
    days = np.sort(rng.integers(0, 1500, n)); days[0] = 0
    datenums = [737791 + int(d) for d in days]  # datenum(2020-01-01)
    rate = float(rng.uniform(0, 0.15))
    want_x = float(np.sum(cf / (1 + rate) ** (days / 365.0)))
    check_num("xnpv", f"y=xnpv({fmt(rate)},{vec(cf)},{vec(datenums)});",
              [[want_x]], tol=1e-7)
    g = lambda x: np.sum(cf / (1 + x) ** (days / 365.0))  # noqa: E731
    if g(-0.9) * g(5.0) < 0:
        check_num("xirr-precision", f"y=xirr({vec(cf)},{vec(datenums)});",
                  [[brentq(g, -0.9, 5.0)]], tol=1e-7)

# ------------------------------------------- I. effrr / nomrr
for _ in range(60):
    r = float(rng.uniform(0.001, 0.3)); m = int(rng.choice([1, 2, 4, 12, 52]))
    check_num("effrr", f"y=effrr({fmt(r)},{m});",
              [[(1 + r / m) ** m - 1]], tol=1e-11)
    check_num("effrr", f"y=nomrr({fmt((1 + r / m) ** m - 1)},{m});",
              [[r]], tol=1e-10)
rv = rng.uniform(0.01, 0.2, 4); mv = np.array([1, 2, 4, 12], float)
check_num("effrr-vector", f"y=effrr({vec(rv)},{vec(mv)});",
          ((1 + rv / mv) ** mv - 1).reshape(1, -1), tol=1e-11)
check_num("effrr-vector",
          f"y=nomrr({vec((1 + rv / mv) ** mv - 1)},{vec(mv)});",
          rv.reshape(1, -1), tol=1e-10)

# ------------------------------------------- J. depreciation
for _ in range(60):
    C = float(rng.uniform(1000, 100000)); S = float(rng.uniform(0, 0.3 * C))
    L = int(rng.integers(2, 15))
    check_num("depr", f"y=depstln({fmt(C)},{fmt(S)},{L});",
              [[(C - S) / L]], tol=1e-11)
    syd = (C - S) * np.arange(L, 0, -1) / (L * (L + 1) / 2)
    check_num("depr", f"y=depsoyd({fmt(C)},{fmt(S)},{L});",
              syd.reshape(1, -1), tol=1e-11)
    accum = float(rng.uniform(0, C - S))
    check_num("depr", f"y=deprdv({fmt(C)},{fmt(S)},{fmt(accum)});",
              [[C - S - accum]], tol=1e-11)
    fac = float(rng.choice([1.5, 2.0]))
    bal, sched = C, []
    for i in range(L):
        d = bal * fac / L
        if i == L - 1 or bal - d < S:
            d = bal - S
        sched.append(d); bal -= d
        if bal <= S + 1e-12:
            sched += [0.0] * (L - len(sched))
            break
    check_num("depr", f"y=depgendb({fmt(C)},{fmt(S)},{L},{fmt(fac)});",
              np.array(sched).reshape(1, -1), tol=1e-9)
    if S > 0:
        rate_db = 1 - (S / C) ** (1 / L)
        bal, sched = C, []
        for _i in range(L):
            d = bal * rate_db
            sched.append(d); bal -= d
        check_num("depr", f"y=depfixdb({fmt(C)},{fmt(S)},{L},{L});",
                  np.array(sched).reshape(1, -1), tol=5e-3)

# ------------------------------------------- K. money market / tbill
EPOCH = date(2020, 1, 1)
DN0 = 737791  # datenum('01-Jan-2020') in MATLAB serial days
for _ in range(80):
    settle = EPOCH + timedelta(days=int(rng.integers(0, 700)))
    days = int(rng.integers(20, 180))
    mat = settle + timedelta(days=days)
    ds, dm = DN0 + (settle - EPOCH).days, DN0 + (mat - EPOCH).days
    rate = float(rng.uniform(0.001, 0.08))
    check_num("tbill", f"y=tbillprice({fmt(rate)},{ds},{dm},1);",
              [[100 / (1 + rate * days / 360)]], tol=1e-10)
    check_num("tbill", f"y=tbillprice({fmt(rate)},{ds},{dm},2);",
              [[100 / (1 + rate * days / 365)]], tol=1e-10)
    check_num("tbill", f"y=tbillprice({fmt(rate)},{ds},{dm},3);",
              [[100 * (1 - rate * days / 360)]], tol=1e-10)
    price = float(rng.uniform(95, 99.9))
    mm = (100 - price) / price * 360 / days
    bey = (100 - price) / price * 365 / days
    disc = (100 - price) / 100 * 360 / days
    check_num("tbill", f"[a,b,c]=tbillyield({fmt(price)},{ds},{dm});"
                       f" y=[a b c];", [[mm, bey, disc]], tol=1e-10)
    check_num("tbill", f"[a,b]=tbilldisc2yield({fmt(disc)},{ds},{dm});"
                       f" y=[a b];", [[bey, mm]], tol=1e-10)
    check_num("tbillyield2disc", f"y=tbillyield2disc({fmt(bey)},{ds},{dm});",
              [[disc]], tol=1e-10)
    check_num("tbill", f"y=tbillval01({ds},{dm});",
              [[days / 360 * 0.01]], tol=1e-12)
    face = float(rng.uniform(50, 200))
    check_num("disc", f"y=discrate({ds},{dm},{fmt(face)},{fmt(price)},2);",
              [[(face - price) / face * 360 / days]], tol=1e-10)
    check_num("disc", f"y=discrate({ds},{dm},{fmt(face)},{fmt(price)},3);",
              [[(face - price) / face * 365 / days]], tol=1e-10)
    check_num("disc", f"y=prdisc({ds},{dm},{fmt(face)},{fmt(disc)},2);",
              [[face * (1 - disc * days / 360)]], tol=1e-10)
    check_num("disc", f"y=prdisc({ds},{dm},{fmt(face)},{fmt(disc)},3);",
              [[face * (1 - disc * days / 365)]], tol=1e-10)

# ------------------------------------------- L. sharpe / drawdown / port
for _ in range(80):
    n = int(rng.integers(10, 60)); k = int(rng.integers(1, 5))
    R = rng.normal(0.001, 0.02, (n, k))
    cash = float(rng.uniform(0, 0.001))
    want = (R.mean(0) - cash) / R.std(0, ddof=1)
    src_r = "[" + ";".join(" ".join(fmt(v) for v in row) for row in R) + "]"
    check_num("sharpe", f"y=sharpe({src_r},{fmt(cash)});",
              want.reshape(1, -1), tol=1e-9)
    P = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
    peak = np.maximum.accumulate(P)
    dd = (peak - P) / peak
    ti = int(np.argmax(dd)); pi = int(np.argmax(P[:ti + 1]))
    check_num("maxdd", f"[a,b]=maxdrawdown({vec(P, col=True)});"
                       f" y=[a b(1) b(2)];",
              [[dd[ti], pi + 1, ti + 1]], tol=1e-10)
    check_num("maxdd", f"y=maxdrawdown({vec(P, col=True)},'arithmetic');",
              [[float(np.max(peak - P))]], tol=1e-10)
    check_num("maxdd", f"y=maxdrawdown({vec(P, col=True)},'geometric');",
              [[float(np.max(np.log(peak / P)))]], tol=1e-10)
    mu = rng.uniform(0, 0.2, k)
    A = rng.normal(0, 0.1, (k, k)); cov = A @ A.T + 0.01 * np.eye(k)
    w = rng.uniform(0.1, 1, k); w = w / w.sum()
    src_cov = "[" + ";".join(" ".join(fmt(v) for v in row)
                             for row in cov) + "]"
    check_num("port", f"y=portvar({vec(mu)},{src_cov},{vec(w)});",
              [[float(w @ cov @ w)]], tol=1e-10)
    check_num("port", f"y=portstd({vec(mu)},{src_cov},{vec(w)});",
              [[float(np.sqrt(w @ cov @ w))]], tol=1e-10)

# ------------------------------------------- M. duration / convexity
for _ in range(60):
    years = int(rng.integers(1, 21)); freq = 2  # semiannual bond basis; other Period values not asserted
    coupon = float(rng.uniform(0, 0.1)); yld = float(rng.uniform(0.005, 0.1))
    nper = years * freq
    cf = np.full(nper, 100 * coupon / freq); cf[-1] += 100
    t = np.arange(1, nper + 1) / freq
    pv = cf / (1 + yld / freq) ** (t * freq)
    price = pv.sum()
    mac = float(np.sum(t * pv) / price)
    mod = mac / (1 + yld / freq)
    conv = float(np.sum(cf * t * (t + 1 / freq)
                        / (1 + yld / freq) ** (t * freq + 2)) / price)
    ds = DN0
    dm = DN0 + int(round(years * 365.2425))
    # settle exactly on a coupon date: use 01-Jan-2020 -> 01-Jan-(2020+years)
    dm = 737791 + sum(366 if (2020 + i) % 4 == 0 else 365
                      for i in range(years))
    check_num("duration",
              f"[a,b,c]=bnddury({fmt(yld)},{fmt(coupon)},{ds},{dm},"
              f"{freq},0); y=[a b c];",
              [[mod, mac, mac * freq]], tol=2e-3)
    check_num("duration",
              f"[a,b,c]=bnddurp({fmt(price)},{fmt(coupon)},{ds},{dm},"
              f"{freq},0); y=[a b c];",
              [[mod, mac, mac * freq]], tol=2e-3)
    check_num("convexity",
              f"[a,b]=bndconvy({fmt(yld)},{fmt(coupon)},{ds},{dm},"
              f"{freq},0); y=a;",
              [[conv]], tol=5e-3)
    check_num("cfdur",
              f"[a,b]=cfdur({vec(cf, col=True)},{vec(t, col=True)},"
              f"{fmt(yld)},{freq}); y=[a b];",
              [[mac, mod]], tol=1e-9)
    check_num("cfdur",
              f"y=cfconv({vec(cf, col=True)},{vec(t, col=True)},"
              f"{fmt(yld)},{freq});",
              [[conv]], tol=1e-9)

if __name__ == "__main__":
    by = Counter(cls for cls, *_ in MISMATCHES)
    print("seed=%d cases=%d elements=%d mismatches=%d classes=%d"
          % (SEED, CASES, ELEMENTS, len(MISMATCHES), len(by)))
    for cls, n in sorted(by.items()):
        print("  %s: %d" % (cls, n))
        for _, repro, got, want in [m for m in MISMATCHES if m[0] == cls][:3]:
            print("    repro: %s\n      got %s want %s"
                  % (repro[:220], got, want))
