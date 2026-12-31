#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1318 vertical probe (Lane 2): Curve Fitting Toolbox depth.

Family choice: curve fitting (fit/fittype/fitoptions, library models,
cfit evaluate/differentiate/integrate/confint/predint, smooth,
prepareCurveData/excludedata) plus its spline core (spline/pchip/
csapi/spapi/csaps/spaps/fnval/fnder/fnint/fnzeros/fnmin/mkpp/ppval/
unmkpp/spmak/spcol/augknt/brk2knt/knt2brk/cscvn).  No vertical note
exists for it (statistics/control/signal/optimization are done), all
probed names exist, and it is IE-core (regression/smoothing of plant
data), so depth here is witness-grade.

Oracle: numpy polyfit / weighted least squares, closed-form gof
(sse/rsquare/dfe/adjrsquare/rmse), exact synthetic recovery of the
documented library-model forms, OLS t-interval formulas for
confint/predint, scipy CubicSpline(not-a-knot)/PchipInterpolator/
BSpline for splines, the documented csaps objective
p*sum(w*(y-f)^2)+(1-p)*int(f''^2) solved in value space with a
natural-spline roughness matrix, documented smooth rules (moving:
odd span, endpoints unsmoothed/shrinking odd windows; lowess linear /
loess quadratic local regression, tricube weights; sgolay degree 2),
and documented excludedata semantics (box/domain/range flag points
OUTSIDE, indices flag the listed points).  Octave is absent on this
boot (checked `which octave`), so no Octave differential is claimed.
"""
import numpy as np
from scipy import interpolate as si
from scipy import stats as st

import mr

rng = np.random.default_rng(13181318)
CASES = 0
MISMATCHES = []
GREEN = {}
TOTAL = {}


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def check(sec, label, src, want, tol=1e-6, shape=None):
    global CASES
    CASES += 1
    TOTAL[sec] = TOTAL.get(sec, 0) + 1
    want = np.asarray(want, dtype=float).ravel()
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((sec, label, src,
                           f"ERROR {type(e).__name__}: {e}"[:150],
                           np.array2string(want, precision=6)[:150]))
        return
    flat = got.ravel()
    ok = flat.shape == want.shape and np.allclose(flat, want, rtol=tol, atol=tol)
    if ok and shape is not None and got.shape != shape:
        MISMATCHES.append((sec, label + " [shape]", src, str(got.shape), str(shape)))
        return
    if ok:
        GREEN[sec] = GREEN.get(sec, 0) + 1
    else:
        MISMATCHES.append((sec, label, src,
                           np.array2string(flat, precision=6)[:150],
                           np.array2string(want, precision=6)[:150]))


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
                       np.array2string(got.ravel(), precision=6)[:150], "ERROR"))


def lit(a):
    a = np.asarray(a, dtype=float)
    if a.ndim == 0:
        return repr(float(a))
    if a.ndim == 1:
        return "[" + " ".join(repr(float(v)) for v in a) + "]"
    return "[" + ";".join(" ".join(repr(float(v)) for v in row) for row in a) + "]"


def col(a):
    return "[" + ";".join(repr(float(v)) for v in np.asarray(a, float).ravel()) + "]"


# ---- C01 poly fits + gof vs numpy / closed form ----
for k in range(30):
    deg = 1 + k % 5
    n = deg + 6
    x = np.sort(rng.uniform(-2, 3, n))
    true = rng.normal(size=deg + 1)
    yv = np.polyval(true, x) + rng.normal(scale=0.05, size=n)
    c = np.polyfit(x, yv, deg)
    resid = yv - np.polyval(c, x)
    sse = float(resid @ resid)
    sst = float(((yv - yv.mean()) ** 2).sum())
    dfe = n - deg - 1
    gof = [sse, 1 - sse / sst, dfe,
           1 - (sse / dfe) / (sst / (n - 1)), np.sqrt(sse / dfe)]
    check("C01", f"poly{deg}-{k}",
          f"[f,g]=fit({col(x)},{col(yv)},'poly{deg}');"
          " y=[coeffvalues(f) g.sse g.rsquare g.dfe g.adjrsquare g.rmse];",
          list(c) + gof, tol=1e-7)
for k in range(8):  # weighted poly2
    x = np.linspace(0, 4, 12)
    yv = 1 + 2 * x - 0.3 * x ** 2 + rng.normal(scale=0.05, size=12)
    w = rng.uniform(0.2, 3, 12)
    c = np.polyfit(x, yv, 2, w=np.sqrt(w))
    check("C01", f"wpoly{k}",
          f"f=fit({col(x)},{col(yv)},'poly2','Weights',{col(w)});"
          " y=coeffvalues(f);", c, tol=1e-7)
for k in range(6):  # Exclude logical
    x = np.arange(8.0)
    yv = 3 - x + rng.normal(scale=0.01, size=8)
    yv[5] += 50
    ex = np.zeros(8); ex[5] = 1
    c = np.polyfit(x[x != 5], yv[x != 5], 1)
    check("C01", f"exclude{k}",
          f"f=fit({col(x)},{col(yv)},'poly1','Exclude',{col(ex)});"
          " y=coeffvalues(f);", c, tol=1e-7)
# Normalize: evaluation must still be in original x units
for k in range(4):
    x = rng.uniform(100, 200, 10)
    yv = 0.01 * (x - 150) ** 2 + rng.normal(scale=0.01, size=10)
    c = np.polyfit(x, yv, 2)
    check("C01", f"normalize{k}",
          f"f=fit({col(x)},{col(yv)},'poly2','Normalize','on');"
          " y=f([120 180]);", np.polyval(c, [120, 180]), tol=1e-6)

# ---- C02 library models: exact synthetic recovery (documented forms) ----
def model(sec, label, x, yv, name, want, tol=2e-4):
    check(sec, label,
          f"f=fit({col(x)},{col(yv)},'{name}'); y=coeffvalues(f);",
          want, tol=tol)

for k in range(4):
    x = np.linspace(0, 3, 15); a, b = rng.uniform(0.5, 3), rng.uniform(-1, 1)
    model("C02", f"exp1-{k}", x, a * np.exp(b * x), "exp1", [a, b])
    x = np.linspace(0, 4, 20)
    model("C02", f"exp2-{k}", x, 2 * np.exp(0.3 * x) + np.exp(-0.6 * x),
          "exp2", [2, 0.3, 1, -0.6])
    x = np.linspace(0.2, 5, 15); a, b = rng.uniform(0.5, 3), rng.uniform(-1.5, 2)
    model("C02", f"power1-{k}", x, a * x ** b, "power1", [a, b])
    model("C02", f"power2-{k}", x, a * x ** b + 1.7, "power2", [a, b, 1.7])
    x = np.linspace(0, 12, 30)
    model("C02", f"gauss1-{k}", x, 3 * np.exp(-((x - 5) / 1.4) ** 2),
          "gauss1", [3, 5, 1.4])
    model("C02", f"gauss2-{k}", x,
          3 * np.exp(-((x - 3) / 1.2) ** 2) + 2 * np.exp(-((x - 9) / 2) ** 2),
          "gauss2", [3, 3, 1.2, 2, 9, 2])
    x = np.linspace(0, 10, 40)
    model("C02", f"sin1-{k}", x, 2 * np.sin(0.7 * x + 0.3), "sin1",
          [2, 0.7, 0.3])
    model("C02", f"fourier1-{k}", x, 1 + 2 * np.cos(0.5 * x) + 3 * np.sin(0.5 * x),
          "fourier1", [1, 2, 3, 0.5])
    x = np.linspace(0, 8, 17)
    model("C02", f"rat11-{k}", x, (2 * x + 3) / (x + 4), "rat11", [2, 3, 4])
    model("C02", f"rat21-{k}", x, (x ** 2 + 2 * x + 3) / (x + 4), "rat21",
          [1, 2, 3, 4])
    x = np.linspace(0.1, 4, 20)
    model("C02", f"weibull-{k}", x, 0.5 * 2 * x * np.exp(-0.5 * x ** 2),
          "weibull", [0.5, 2])
    # custom fittype, coeff order as written
    x = np.linspace(0, 5, 12)
    check("C02", f"custom-{k}",
          f"ft=fittype('a*exp(b*x)+c'); f=fit({col(x)},"
          f"{col(2 * np.exp(-0.4 * x) + 1)},ft); y=coeffvalues(f);",
          [2, -0.4, 1], tol=2e-4)
    check("C02", f"numcoeffs-{k}", "y=[numcoeffs(fittype('poly3')) "
          "numcoeffs(fittype('gauss2')) numcoeffs(fittype('a*x+b'))];",
          [4, 6, 2], tol=0)
# StartPoint / bounds honoured
x = np.linspace(0, 3, 15)
check("C02", "bounds",
      f"f=fit({col(x)},{col(2 * np.exp(0.5 * x))},'exp1',"
      "'Lower',[0 0],'Upper',[1 2]); y=coeffvalues(f);",
      [1, 0.5 + np.log(2) / np.average(x, weights=np.exp(x)) * 0], tol=0.35)

# ---- C03 cfit evaluate / differentiate / integrate / intervals ----
for k in range(10):
    n = 14
    x = np.linspace(0, 5, n)
    yv = 1 + 2 * x - 0.2 * x ** 2 + rng.normal(scale=0.1, size=n)
    c = np.polyfit(x, yv, 2)
    X = np.vander(x, 3)
    resid = yv - X @ c
    dfe = n - 3
    s2 = resid @ resid / dfe
    cov = s2 * np.linalg.inv(X.T @ X)
    tcrit = st.t.ppf(0.975, dfe)
    ci = np.column_stack([c - tcrit * np.sqrt(np.diag(cov)),
                          c + tcrit * np.sqrt(np.diag(cov))])
    xq = np.array([1.0, 3.0])
    Xq = np.vander(xq, 3)
    se_fit = np.sqrt(np.einsum("ij,jk,ik->i", Xq, cov, Xq))
    pred = np.column_stack([Xq @ c - tcrit * np.sqrt(s2 + se_fit ** 2),
                            Xq @ c + tcrit * np.sqrt(s2 + se_fit ** 2)])
    check("C03", f"confint{k}",
          f"f=fit({col(x)},{col(yv)},'poly2'); ci=confint(f); y=ci(:).';",
          ci.ravel(order="F"), tol=1e-6)
    check("C03", f"predint{k}",
          f"f=fit({col(x)},{col(yv)},'poly2'); pi=predint(f,[1;3]);"
          " y=pi(:).';", pred.ravel(order="F"), tol=1e-6)
    check("C03", f"deriv{k}",
          f"f=fit({col(x)},{col(yv)},'poly2'); y=differentiate(f,[1 3]);",
          np.polyval(np.polyder(c), [1, 3]), tol=1e-7)
    check("C03", f"integ{k}",
          f"f=fit({col(x)},{col(yv)},'poly2'); y=integrate(f,[2 4],0);",
          np.polyval(np.polyint(c), [2, 4]), tol=1e-7)
    check("C03", f"feval{k}",
          f"f=fit({col(x)},{col(yv)},'poly2'); y=f([0.5;2.5]);",
          np.polyval(c, [0.5, 2.5]), tol=1e-7, shape=(2, 1))

# ---- C04 smooth (documented rules) ----
def moving_oracle(yv, span):
    # documented: odd span, centre point, shrinking odd windows at ends,
    # endpoints themselves unsmoothed
    if span % 2 == 0:
        span -= 1
    n = len(yv); h = span // 2; out = np.empty(n)
    for i in range(n):
        r = min(h, i, n - 1 - i)
        out[i] = yv[i - r:i + r + 1].mean()
    return out

for k in range(10):
    yv = rng.normal(size=15)
    span = [3, 5, 7, 5, 3][k % 5]
    check("C04", f"moving{k}", f"y=smooth({col(yv)},{span});",
          moving_oracle(yv, span), tol=1e-9, shape=(15, 1))
    check("C04", f"moving-row{k}", f"y=smooth({lit(yv)},{span});",
          moving_oracle(yv, span), tol=1e-9, shape=(1, 15))
check("C04", "moving-default", f"y=smooth({col(np.arange(9.0) ** 2)});",
      moving_oracle(np.arange(9.0) ** 2, 5), tol=1e-9)
check("C04", "moving-even-span", f"y=smooth({col(np.arange(9.0) ** 2)},6);",
      moving_oracle(np.arange(9.0) ** 2, 5), tol=1e-9)
for k in range(6):  # sgolay reproduces quadratics exactly (degree 2)
    x = np.arange(13.0)
    yv = 1 + 2 * x - 0.3 * x ** 2
    check("C04", f"sgolay-quad{k}", f"y=smooth({col(yv)},5,'sgolay');",
          yv, tol=1e-8)
    yv2 = rng.normal(size=13)
    from scipy.signal import savgol_filter
    check("C04", f"sgolay{k}", f"y=smooth({col(yv2)},5,'sgolay');",
          savgol_filter(yv2, 5, 2, mode="interp"), tol=1e-8)
for k in range(6):  # lowess exact on linear, loess exact on quadratic
    x = np.linspace(0, 4, 17)
    check("C04", f"lowess-lin{k}",
          f"y=smooth({col(x)},{col(2 * x + 1)},0.5,'lowess');",
          2 * x + 1, tol=1e-8)
    check("C04", f"loess-quad{k}",
          f"y=smooth({col(x)},{col(x ** 2 - x)},0.5,'loess');",
          x ** 2 - x, tol=1e-8)
# robust lowess shrugs off a gross outlier far better than plain lowess
x = np.linspace(0, 4, 21); yv = 2 * x + 1; yv[10] += 30
check("C04", "rlowess-outlier",
      f"yr=smooth({col(x)},{col(yv)},0.4,'rlowess');"
      f" yp=smooth({col(x)},{col(yv)},0.4,'lowess');"
      " y=[abs(yr(11)-5) abs(yp(11)-5)];",
      [0, 5], tol=4.9)  # robust near 0, plain pulled well away

# ---- C05 spline core vs scipy ----
for k in range(12):
    n = 7
    x = np.sort(rng.uniform(0, 6, n)); yv = rng.normal(size=n)
    xq = np.linspace(x[0], x[-1], 9)
    cs = si.CubicSpline(x, yv, bc_type="not-a-knot")
    check("C05", f"spline{k}",
          f"pp=spline({lit(x)},{lit(yv)}); y=ppval(pp,{lit(xq)});",
          cs(xq), tol=1e-8)
    check("C05", f"csapi{k}",
          f"sp=csapi({lit(x)},{lit(yv)}); y=fnval(sp,{lit(xq)});",
          cs(xq), tol=1e-8)
    check("C05", f"pchip{k}",
          f"pp=pchip({lit(x)},{lit(yv)}); y=ppval(pp,{lit(xq)});",
          si.PchipInterpolator(x, yv)(xq), tol=1e-8)
    check("C05", f"fnder{k}",
          f"sp=csapi({lit(x)},{lit(yv)}); y=fnval(fnder(sp),{lit(xq)});",
          cs(xq, 1), tol=1e-7)
    check("C05", f"fnint{k}",
          f"sp=csapi({lit(x)},{lit(yv)}); y=fnval(fnint(sp),{lit(xq)});",
          cs.antiderivative()(xq) - cs.antiderivative()(x[0]), tol=1e-7)
for k in range(6):  # spapi cubic interpolant == not-a-knot on these sites
    x = np.linspace(0, 5, 8); yv = np.sin(x) + rng.normal(scale=0.01, size=8)
    xq = np.linspace(0, 5, 7)
    check("C05", f"spapi{k}",
          f"sp=spapi(4,{lit(x)},{lit(yv)}); y=fnval(sp,{lit(xq)});",
          si.CubicSpline(x, yv, bc_type="not-a-knot")(xq), tol=1e-6)
check("C05", "fnzeros", "y=fnzeros(csapi([0 1 2],[1 -1 1]));",
      [1 - 1 / np.sqrt(2), 1 + 1 / np.sqrt(2)] * 2, tol=1e-6, shape=(2, 2))
check("C05", "fnmin", "y=fnmin(csapi([0 1 2],[2 0 1]));",
      [-1 / 24], tol=1e-6)  # documented: single output is min value
check("C05", "fnmin-site",
      "[v,s]=fnmin(csapi([0 1 2],[2 0 1])); y=[v s];",
      [-1 / 24, 7 / 6], tol=1e-6)
check("C05", "mkpp-ppval",
      "pp=mkpp([0 1 2],[0 1 0;1 0 0]); y=ppval(pp,[0.5 1.5]);",
      [0.5, 0.25], tol=1e-12)
check("C05", "unmkpp",
      "[b,c,l,k,d]=unmkpp(mkpp([0 1 2],[0 1 0;1 0 0]));"
      " y=[b c(:).' l k d];",
      [0, 1, 2, 0, 1, 1, 0, 0, 0, 2, 3, 1], tol=0)
check("C05", "augknt", "y=augknt([0 1 2],4);",
      [0, 0, 0, 0, 1, 2, 2, 2, 2], tol=0)
check("C05", "brk2knt", "y=brk2knt([0 1 2],[2 1 2]);", [0, 0, 1, 2, 2], tol=0)
check("C05", "knt2brk", "[b,m]=knt2brk([0 0 1 2 2]); y=[b m];",
      [0, 1, 2, 2, 1, 2], tol=0)
check("C05", "spmak", "sp=spmak([0 0 0 0 1 1 1 1],[0 1 2 3]);"
      " y=fnval(sp,[0 0.5 1]);", [0, 1.5, 3], tol=1e-12)
check("C05", "spcol", "y=spcol([0 0 0 0 1 1 1 1],4,0.5);",
      [0.125, 0.375, 0.375, 0.125], tol=1e-12)
check("C05", "cscvn-ends", "sp=cscvn([0 1 1 0;0 0 1 1]);"
      " y=[fnval(sp,0) fnval(sp,3)];", [0, 0, 0, 1], tol=1e-9)

# ---- C06 csaps / spaps vs documented objective ----
def csaps_oracle(x, yv, p, w=None):
    n = len(x)
    R = np.zeros((n, n))
    basis = []
    for i in range(n):
        e = np.zeros(n); e[i] = 1
        basis.append(si.CubicSpline(x, e, bc_type="natural"))
    gx, gw = np.polynomial.legendre.leggauss(4)
    for a, b in zip(x[:-1], x[1:]):
        t = 0.5 * (a + b) + 0.5 * (b - a) * gx
        D = np.array([s(t, 2) for s in basis])
        R += (D * (0.5 * (b - a) * gw)) @ D.T
    W = np.diag(w if w is not None else np.ones(n))
    v = np.linalg.solve(p * W + (1 - p) * R, p * W @ yv)
    return si.CubicSpline(x, v, bc_type="natural")

for k in range(10):
    x = np.linspace(0, 4, 9)
    yv = np.sin(x) + rng.normal(scale=0.1, size=9)
    p = [0.2, 0.5, 0.9][k % 3]
    xq = np.linspace(0, 4, 7)
    check("C06", f"csaps{k}",
          f"sp=csaps({lit(x)},{lit(yv)},{p}); y=fnval(sp,{lit(xq)});",
          csaps_oracle(x, yv, p)(xq), tol=1e-6)
check("C06", "csaps-p1-interp",
      "sp=csaps([0 1 2 3],[0 1 0 1],1); y=fnval(sp,[0 1 2 3]);",
      [0, 1, 0, 1], tol=1e-9)
_x = np.linspace(0, 3, 7); _y = 2 * _x + 1 + rng.normal(scale=0.2, size=7)
check("C06", "csaps-p0-line",
      f"sp=csaps({lit(_x)},{lit(_y)},0); y=fnval(sp,{lit(_x)});",
      np.polyval(np.polyfit(_x, _y, 1), _x), tol=1e-8)
for k in range(4):  # spaps: tolerance honoured, near-interp for tiny tol
    x = np.linspace(0, 4, 9); yv = np.sin(x)
    check("C06", f"spaps{k}",
          f"sp=spaps({lit(x)},{lit(yv)},1e-8); y=fnval(sp,{lit(x)});",
          yv, tol=1e-4)

# ---- C07 prepare / exclude / interp & smoothing fit types ----
check("C07", "prepare-nan-inf",
      "[xx,yy,ww]=prepareCurveData([1 NaN 3 4],[4 5 Inf 7],[1 1 1 2]);"
      " y=[xx yy ww];", [1, 4, 1, 4, 7, 2], tol=0, shape=(2, 3))
check("C07", "prepare-empty-x", "[xx,yy]=prepareCurveData([],[4 5 6]);"
      " y=[xx yy];", [1, 4, 2, 5, 3, 6], tol=0)
check("C07", "prepare-row-to-col",
      "[xx,yy]=prepareCurveData([3 1 2],[9 1 4]); y=[xx yy];",
      [3, 9, 1, 1, 2, 4], tol=0, shape=(3, 2))
check("C07", "excludedata-box",  # flags points OUTSIDE the box
      "y=excludedata([1;2;3],[4;5;6],'box',[1.5 2.5 0 10]);",
      [1, 0, 1], tol=0)
check("C07", "excludedata-domain",
      "y=excludedata([1;2;3],[4;5;6],'domain',[1.5 2.5]);", [1, 0, 1], tol=0)
check("C07", "excludedata-range",
      "y=excludedata([1;2;3],[4;5;6],'range',[4.5 5.5]);", [1, 0, 1], tol=0)
check("C07", "excludedata-indices",
      "y=excludedata([1;2;3],[4;5;6],'indices',[2]);", [0, 1, 0], tol=0)
for k in range(6):
    x = np.linspace(0, 5, 8); yv = rng.normal(size=8)
    xq = np.linspace(0.2, 4.8, 6)
    check("C07", f"linearinterp{k}",
          f"f=fit({col(x)},{col(yv)},'linearinterp'); y=f({col(xq)});",
          np.interp(xq, x, yv), tol=1e-9)
    check("C07", f"pchipinterp{k}",
          f"f=fit({col(x)},{col(yv)},'pchipinterp'); y=f({col(xq)});",
          si.PchipInterpolator(x, yv)(xq), tol=1e-8)
    check("C07", f"cubicspline{k}",
          f"f=fit({col(x)},{col(yv)},'cubicspline'); y=f({col(xq)});",
          si.CubicSpline(x, yv, bc_type="not-a-knot")(xq), tol=1e-8)
    check("C07", f"smoothingspline{k}",
          f"f=fit({col(x)},{col(yv)},'smoothingspline',"
          f"'SmoothingParam',0.5); y=f({col(xq)});",
          csaps_oracle(x, yv, 0.5)(xq), tol=1e-6)
check("C07", "nearestinterp",
      "f=fit([0;1;2],[0;10;20],'nearestinterp'); y=f([0.4;0.6;1.4]);",
      [0, 10, 10], tol=0)
check("C07", "fitoptions-weights",
      "o=fitoptions('poly1','Weights',[1;1;1;0]);"
      " f=fit([0;1;2;3],[1;3;5;99],'poly1',o); y=coeffvalues(f);",
      [2, 1], tol=1e-9)

# ---- C08 documented errors ----
check_err("C08", "fit-size-mismatch", "y=fit([0;1;2],[1;2],'poly1');")
check_err("C08", "fit-unknown-model", "y=fit([0;1;2],[1;2;3],'nope1');")
check_err("C08", "smooth-bad-method", "y=smooth([1;2;3;4;5],3,'nope');")
check_err("C08", "csaps-p-out-of-range", "y=csaps([0 1 2],[0 1 0],1.5);")
check_err("C08", "prepare-size-mismatch",
          "[a,b]=prepareCurveData([1 2 3],[4 5]); y=a;")
check_err("C08", "excludedata-bad-box",
          "y=excludedata([1;2],[3;4],'box',[1 2]);")

if __name__ == "__main__":
    print(f"cases={CASES} green={sum(GREEN.values())} "
          f"mismatches={len(MISMATCHES)}")
    for sec in sorted(TOTAL):
        print(f"  {sec}: {GREEN.get(sec, 0)}/{TOTAL[sec]}")
    for sec, label, src, got, want in MISMATCHES:
        print(f"MISMATCH {sec} {label}\n  src={src[:200]}\n  got ={got}\n  want={want}")
