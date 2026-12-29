#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1062 differential fuzzer: interpolation family, second pass (Lane 2).

Family choice: strings were fuzzed at step 1016, datetime at 1057;
interpolation was last fuzzed at step 298, and its two defects
(non-2D griddedInterpolant, 3D scatteredInterpolant) have since
closed (probe-verified before this run).  This pass re-verifies the
family broadly and targets angles step 298 did not cover:
griddedInterpolant grid-vector (ndgrid) orientation and full-grid
query form, tensor spline/makima/cubic in interp2/interp3/interpn,
clamped and row-matrix spline, fnder/fnint, scatteredInterpolant
extrapolation modes, griddata cubic/v4/natural linear reproduction,
NaN-in-v locality, and shape preservation.

Oracle: Octave/MATLAB are NOT on this machine.  Reference is
documented MATLAB semantics computed independently in Python, with
SciPy where semantics coincide:
  - interp1 linear/nearest/next/previous: piecewise definitions,
    nearest tie goes to the larger sample; default extrapolation
    NaN for linear/nearest/next/previous/cubic/v5cubic, method
    continuation for pchip/spline/makima; 'extrap' continues the
    method (end segment / end sample for nearest family); a scalar
    fills outside values.
  - spline = not-a-knot cubic spline (scipy CubicSpline), clamped
    form spline(x,[s0 y s1]) fixes end slopes; spline treats each
    ROW of a matrix y as a separate curve.
  - pchip = shape-preserving piecewise cubic Hermite
    (scipy PchipInterpolator).
  - makima = modified Akima: node slopes weighted by
    w1=|m_{i+1}-m_i|+|m_{i+1}+m_i|/2 (right secant pair) and
    w2=|m_{i-1}-m_{i-2}|+|m_{i-1}+m_{i-2}|/2 (left pair), secant
    slopes extended by linear extrapolation at both ends.
  - cubic/v5cubic on a uniform grid = Keys cubic convolution
    (a=-1/2) with quadratic-extrapolation padding; the same kernel
    applied separably per axis for interp2/interp3/interpn cubic,
    separable not-a-knot spline, and tensor-product bicubic
    Hermite with makima node slopes for 2-D makima.
  - interp2 uses meshgrid orientation (V rows are y); interpn and
    griddedInterpolant({x,y,...},V) use ndgrid orientation
    (size(V) = [numel(x) numel(y) ...]); interp3 is meshgrid
    (size(V) = [numel(y) numel(x) numel(z)]).  griddedInterpolant
    full-grid query F({xq,yq}) returns size
    [numel(xq) numel(yq)].  griddedInterpolant extrapolation
    'linear'/'nearest'/'none'/'clip'; scatteredInterpolant
    extrapolation 'linear'/'nearest'/'none'.
  - griddata/scatteredInterpolant linear/nearest = Delaunay
    piecewise linear / nearest sample (scipy ND interpolators);
    natural/cubic/v4 are judged by documented properties only:
    exact at samples and exact reproduction of a linear function
    inside the hull (v4 also outside: a linear function lies in
    the biharmonic null space).
  - interpft = trigonometric interpolation = scipy.signal.resample.
  - NaN in v: linear/nearest/next/previous are local (only the
    touching segment/sample is NaN, exact knots return their own
    value); spline is global (all NaN).
Not asserted (documentation uncertain offline): decreasing x,
Inf query with scalar extrapval, pchip/makima matrix-y orientation,
griddata duplicate points, griddedInterpolant(X,Y,V) vector form,
'linear' extrapolation combined with a non-linear gridded method.
Seed fixed.  Exit code 1 if any mismatch.
"""
import sys

import numpy as np
from scipy.interpolate import (CubicHermiteSpline, CubicSpline,
                               LinearNDInterpolator, NearestNDInterpolator,
                               PchipInterpolator, RegularGridInterpolator)
from scipy.signal import resample

import mr

SEED = 10621062
rng = np.random.default_rng(SEED)
stats = {}
examples = {}
runs = 0


def fmt(a):
    a = np.asarray(a)
    if a.ndim == 0:
        a = a.reshape(1, 1)
    if a.ndim == 1:
        a = a.reshape(1, -1)
    rows = []
    for row in a:
        cells = []
        for z in row:
            if np.iscomplexobj(a) or isinstance(z, complex):
                cells.append(f"({z.real:.17g})+({z.imag:.17g})*1i")
            else:
                cells.append(f"{float(z):.17g}")
        rows.append(" ".join(cells))
    return "[" + ";".join(rows) + "]"


def check(sec, src, expected, tol=1e-9):
    """Run src (assigns y), compare shape+values to expected array."""
    global runs
    runs += 1
    exp = np.asarray(expected, dtype=complex)
    st = stats.setdefault(sec, [0, 0])
    st[1] += exp.size
    try:
        got = mr.run_source(src).env["y"]
    except Exception as e:
        st[0] += exp.size
        examples.setdefault(sec, f"{src} -> {type(e).__name__}: {e}")
        return
    got = np.asarray(got, dtype=complex)
    if got.shape != exp.shape:
        st[0] += exp.size
        examples.setdefault(sec, f"{src} -> shape {got.shape}, want {exp.shape}")
        return
    bad = ~((np.isnan(got) & np.isnan(exp)) |
            (np.isclose(got, exp, rtol=tol, atol=tol, equal_nan=False)))
    nbad = int(bad.sum())
    if nbad:
        st[0] += nbad
        i = np.argwhere(bad)[0]
        examples.setdefault(
            sec, f"{src} -> got {got[tuple(i)]}, want {exp[tuple(i)]}")
    return got


def check_err(sec, src):
    global runs
    runs += 1
    st = stats.setdefault(sec, [0, 0])
    st[1] += 1
    try:
        mr.run_source(src)
        st[0] += 1
        examples.setdefault(sec, f"{src} -> no error")
    except mr.EvalError:
        pass
    except Exception as e:
        st[0] += 1
        examples.setdefault(sec, f"{src} -> raw {type(e).__name__}: {e}")


# ---- 1-D references -------------------------------------------------
def makima_slopes(x, v):
    m = np.diff(v) / np.diff(x)
    if len(m) > 1:
        me = np.concatenate([[3 * m[0] - 2 * m[1], 2 * m[0] - m[1]], m,
                             [2 * m[-1] - m[-2], 3 * m[-1] - 2 * m[-2]]])
    else:
        me = np.array([m[0]] * 5)
    w1 = np.abs(me[3:] - me[2:-1]) + np.abs(me[3:] + me[2:-1]) / 2
    w2 = np.abs(me[1:-2] - me[:-3]) + np.abs(me[1:-2] + me[:-3]) / 2
    den = w1 + w2
    return np.where(den == 0, (me[1:-2] + me[2:-1]) / 2,
                    (w1 * me[1:-2] + w2 * me[2:-1]) /
                    np.where(den == 0, 1, den))


def makima_ref(x, v, xq):
    return CubicHermiteSpline(x, v, makima_slopes(x, v),
                              extrapolate=True)(xq)


def cubic_conv_ref(x, v, xq):
    x = np.asarray(x, float)
    v = np.asarray(v, float)
    h = x[1] - x[0]
    cl = np.polyfit([0, 1, 2], v[:3], 2)
    cr = np.polyfit([0, 1, 2], v[-3:], 2)
    vp = np.concatenate([[np.polyval(cl, -2), np.polyval(cl, -1)], v,
                         [np.polyval(cr, 3), np.polyval(cr, 4)]])
    out = []
    for q in np.atleast_1d(xq):
        t = (q - x[0]) / h
        i = min(max(int(np.floor(t)), 0), len(x) - 2)
        u = t - i
        w = np.array([-0.5 * u + u**2 - 0.5 * u**3,
                      1 - 2.5 * u**2 + 1.5 * u**3,
                      0.5 * u + 2 * u**2 - 1.5 * u**3,
                      -0.5 * u**2 + 0.5 * u**3])
        out.append(w @ vp[i + 1:i + 5])
    return np.array(out)


def interp1_ref(x, v, xq, method, extrap=None):
    """extrap: None=default, 'extrap', or scalar fill."""
    x = np.asarray(x, float)
    v = np.asarray(v, complex)
    xq = np.asarray(xq, float)
    inside = (xq >= x[0]) & (xq <= x[-1])
    if method == "linear":
        vals = np.interp(xq, x, v.real) + 1j * np.interp(xq, x, v.imag)
        for i, q in enumerate(xq.ravel()):
            j = np.where(x == q)[0]
            if len(j):
                vals.ravel()[i] = v[j[0]]
        if extrap == "extrap":
            lo, hi = xq < x[0], xq > x[-1]
            vals = np.where(lo, v[0] + (v[1] - v[0]) / (x[1] - x[0]) *
                            (xq - x[0]), vals)
            vals = np.where(hi, v[-1] + (v[-1] - v[-2]) / (x[-1] - x[-2]) *
                            (xq - x[-1]), vals)
        elif extrap is None:
            vals = np.where(inside, vals, np.nan)
        else:
            vals = np.where(inside, vals, extrap)
        return vals
    if method in ("nearest", "next", "previous"):
        out = np.full(xq.shape, np.nan + 0j)
        for i, q in enumerate(xq.ravel()):
            if method == "nearest":
                j = len(x) - 1 - int(np.argmin(np.abs(x - q)[::-1]))
                ok = inside.ravel()[i] or extrap == "extrap"
            elif method == "next":
                j = int(np.searchsorted(x, q, "left"))
                ok = j < len(x) and q >= x[0]
                if extrap == "extrap":
                    j, ok = min(j, len(x) - 1), True
            else:
                j = int(np.searchsorted(x, q, "right")) - 1
                ok = j >= 0 and q <= x[-1]
                if extrap == "extrap":
                    j, ok = max(j, 0), True
            if ok:
                out.ravel()[i] = v[j]
        if extrap is not None and extrap != "extrap":
            out = np.where(inside, out, extrap)
        return out
    if method == "spline":
        out = CubicSpline(x, v, bc_type="not-a-knot",
                          extrapolate=True)(xq)
    elif method == "pchip":
        out = PchipInterpolator(x, v, extrapolate=True)(xq)
    elif method == "makima":
        out = makima_ref(x, v.real, xq) + 1j * makima_ref(x, v.imag, xq)
    elif method in ("cubic", "v5cubic"):
        out = cubic_conv_ref(x, v.real, xq) + \
            1j * cubic_conv_ref(x, v.imag, xq)
        if extrap is None:
            out = np.where(inside, out, np.nan)
    else:
        raise ValueError(method)
    if extrap is not None and extrap != "extrap":
        out = np.where(inside, out, extrap)
    return np.asarray(out, complex)


def tensor_ref(grids, V, queries, method):
    """Separable interpolation: V axes match grids; queries are
    equal-length point coordinate arrays.  Extrapolates (spline /
    makima / cubic-kernel continuation)."""
    cur = np.asarray(V, float)
    for axis, (g, q) in enumerate(zip(grids, queries)):
        cur = np.moveaxis(cur, axis, 0)
        rest = cur.shape[1:]
        flat = cur.reshape(len(g), -1)
        cols = [interp1_ref(g, flat[:, k], q, method, "extrap")
                for k in range(flat.shape[1])]
        cur = np.array(cols).T.reshape((len(q),) + rest)
        # contracted axis now holds query points; remaining grid axes
        # shift by one for the next iteration's moveaxis bookkeeping:
        # rebuild so axis order is [queries..., remaining grids...]
        # by moving the new axis to position `axis`.
        cur = np.moveaxis(cur, 0, axis)
    # diagonal: point i took coordinate i on every axis
    idx = tuple(np.arange(len(queries[0])) for _ in grids)
    return cur[idx]


def makima2d_ref(gx, gy, V, xq, yq):
    """Tensor-product modified Akima: bicubic Hermite with makima
    node slopes in each direction and mixed slopes from makima
    slopes of the x-slopes along y.  V is meshgrid (rows y).
    Extrapolates with the end cell polynomial."""
    V = np.asarray(V, float)
    dx = np.array([makima_slopes(gx, V[i, :]) for i in range(len(gy))])
    dy = np.array([makima_slopes(gy, V[:, j])
                   for j in range(len(gx))]).T
    dxy = np.array([makima_slopes(gy, dx[:, j])
                    for j in range(len(gx))]).T

    def basis(t):
        return (2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t,
                -2 * t**3 + 3 * t**2, t**3 - t**2)

    out = []
    for qx, qy in zip(xq, yq):
        j = min(max(np.searchsorted(gx, qx, "right") - 1, 0), len(gx) - 2)
        i = min(max(np.searchsorted(gy, qy, "right") - 1, 0), len(gy) - 2)
        hx, hy = gx[j + 1] - gx[j], gy[i + 1] - gy[i]
        bx = basis((qx - gx[j]) / hx)
        by = basis((qy - gy[i]) / hy)
        val = 0.0
        for iy, yy in enumerate((i, i + 1)):
            for ix, xx in enumerate((j, j + 1)):
                val += (by[2 * iy] * bx[2 * ix] * V[yy, xx]
                        + by[2 * iy] * bx[2 * ix + 1] * hx * dx[yy, xx]
                        + by[2 * iy + 1] * hy * bx[2 * ix] * dy[yy, xx]
                        + by[2 * iy + 1] * hy * bx[2 * ix + 1] * hx
                        * dxy[yy, xx])
        out.append(val)
    return np.array(out)


# ---- interp1: all methods x extrapolation modes ---------------------
for trial in range(10):
    n = int(rng.integers(5, 10))
    x = np.sort(rng.uniform(0, 5, n))
    x[0], x[-1] = 0.0, 5.0
    v = rng.normal(size=n)
    xu = np.linspace(0, 5, n)          # uniform grid for cubic kernel
    xq = np.concatenate([rng.uniform(-1.5, 6.5, 14), x[:3], [0.0, 5.0]])
    for method in ("linear", "nearest", "next", "previous",
                   "pchip", "spline", "makima"):
        for extrap, suffix in ((None, ""), ("extrap", ",'extrap'"),
                               (99.0, ",99")):
            if method in ("pchip", "spline", "makima") and \
                    extrap == "extrap":
                continue  # same as default, covered by None
            check(f"interp1-{method}",
                  f"y=interp1({fmt(x)},{fmt(v)},{fmt(xq)},'{method}'{suffix});",
                  interp1_ref(x, v, xq, method, extrap).reshape(1, -1))
    for method in ("cubic", "v5cubic"):
        for extrap, suffix in ((None, ""), ("extrap", ",'extrap'"),
                               (-7.0, ",-7")):
            check(f"interp1-{method}",
                  f"y=interp1({fmt(xu)},{fmt(v)},{fmt(xq)},'{method}'{suffix});",
                  interp1_ref(xu, v, xq, method, extrap).reshape(1, -1))
    # complex values, matrix Y, xq shape, v-only form
    vc = v + 1j * rng.normal(size=n)
    check("interp1-complex",
          f"y=interp1({fmt(x)},{fmt(vc)},{fmt(xq[:8])},'pchip');",
          interp1_ref(x, vc, xq[:8], "pchip").reshape(1, -1))
    Y = np.column_stack([v, rng.normal(size=n), rng.normal(size=n)])
    exp = np.column_stack([interp1_ref(x, Y[:, k], xq[:9], "spline")
                           for k in range(3)])
    check("interp1-matrixY",
          f"y=interp1({fmt(x)},{fmt(Y)},{fmt(xq[:9])},'spline');", exp)
    xqm = xq[:6].reshape(2, 3)
    check("interp1-xqshape",
          f"y=interp1({fmt(x)},{fmt(v)},{fmt(xqm)},'linear');",
          interp1_ref(x, v, xqm, "linear"))
# v-only form: sample points are 1:numel(v)
for trial in range(6):
    n = int(rng.integers(4, 9))
    v = rng.normal(size=n)
    xq = rng.uniform(0.5, n + 0.5, 9)
    check("interp1-vonly", f"y=interp1({fmt(v)},{fmt(xq)});",
          interp1_ref(np.arange(1, n + 1), v, xq, "linear").reshape(1, -1))
    check("interp1-vonly-pchip",
          f"y=interp1({fmt(v)},{fmt(xq)},'pchip');",
          interp1_ref(np.arange(1, n + 1), v, xq, "pchip").reshape(1, -1))

# ties and exact knots beside NaN; NaN locality; spline global NaN
check("interp1-ties",
      "y=interp1([0 2 4],[10 20 30],[1 3],'nearest');",
      np.array([[20.0, 30.0]]))
for trial in range(8):
    x = np.sort(rng.uniform(0, 6, 7))
    v = rng.normal(size=7)
    v[3] = np.nan
    xq = np.concatenate([x, (x[:-1] + x[1:]) / 2])
    for method in ("linear", "nearest", "next", "previous"):
        check(f"interp1-nanv-{method}",
              f"y=interp1({fmt(x)},{fmt(v)},{fmt(xq)},'{method}');",
              interp1_ref(x, v, xq, method).reshape(1, -1))
    check("interp1-nanv-spline",
          f"y=interp1({fmt(x)},{fmt(v)},{fmt(xq)},'spline');",
          np.full((1, len(xq)), np.nan))
check("interp1-nanxq",
      "y=interp1([0 1 2],[0 1 4],[NaN 0.5],'linear');",
      np.array([[np.nan, 0.5]]))
check("interp1-infxq-default",
      "y=interp1([0 1 2],[0 1 4],[Inf -Inf],'pchip');",
      np.array([[np.nan, np.nan]]))

# ---- interp2 / interpn / interp3 ------------------------------------
for trial in range(8):
    nx, ny = int(rng.integers(4, 7)), int(rng.integers(3, 6))
    gx = np.sort(rng.uniform(0, 4, nx)); gx[0] = 0
    gy = np.sort(rng.uniform(0, 3, ny)); gy[0] = 0
    V = rng.normal(size=(ny, nx))               # meshgrid (interp2)
    Vn = V.T                                     # ndgrid (interpn)
    xq = rng.uniform(-0.8, 4.8, 12)
    yq = rng.uniform(-0.6, 3.6, 12)
    for method in ("linear", "nearest"):
        rgi = RegularGridInterpolator((gy, gx), V, method=method,
                                      bounds_error=False, fill_value=np.nan)
        exp = rgi(np.column_stack([yq, xq])).reshape(1, -1)
        check(f"interp2-{method}",
              f"y=interp2({fmt(gx)},{fmt(gy)},{fmt(V)},{fmt(xq)},{fmt(yq)},'{method}');",
              exp)
        check(f"interpn-{method}",
              f"y=interpn({fmt(gx)},{fmt(gy)},{fmt(Vn)},{fmt(xq)},{fmt(yq)},'{method}');",
              exp)
    for method in ("spline", "makima"):
        if method == "makima":
            exp = makima2d_ref(gx, gy, V, xq, yq).reshape(1, -1)
        else:
            exp = tensor_ref([gy, gx], V, [yq, xq], method).reshape(1, -1)
        check(f"interp2-{method}",
              f"y=interp2({fmt(gx)},{fmt(gy)},{fmt(V)},{fmt(xq)},{fmt(yq)},'{method}');",
              exp)
        check(f"interpn-{method}",
              f"y=interpn({fmt(gx)},{fmt(gy)},{fmt(Vn)},{fmt(xq)},{fmt(yq)},'{method}');",
              exp)
    # scalar extrapval
    inside = (xq >= gx[0]) & (xq <= gx[-1]) & (yq >= gy[0]) & (yq <= gy[-1])
    rgi = RegularGridInterpolator((gy, gx), V, bounds_error=False,
                                  fill_value=np.nan)
    exp = np.where(inside, rgi(np.column_stack([yq, xq])), 42.0)
    check("interp2-extrapval",
          f"y=interp2({fmt(gx)},{fmt(gy)},{fmt(V)},{fmt(xq)},{fmt(yq)},'linear',42);",
          exp.reshape(1, -1))
    # refinement form interp2(V,k): linear on doubled grid
    if trial < 4:
        Vd = rng.normal(size=(3, 4))
        rgi = RegularGridInterpolator((np.arange(1, 4), np.arange(1, 5)),
                                      Vd, bounds_error=False,
                                      fill_value=np.nan)
        yy, xx = np.meshgrid(np.linspace(1, 3, 5), np.linspace(1, 4, 7),
                             indexing="ij")
        exp = rgi(np.column_stack([yy.ravel(), xx.ravel()])).reshape(5, 7)
        check("interp2-refine1", f"y=interp2({fmt(Vd)},1);", exp)

for trial in range(6):
    nx, ny = 6, 5
    gx, gy = np.linspace(0, 5, nx), np.linspace(0, 4, ny)  # uniform
    V = rng.normal(size=(ny, nx))
    xq = rng.uniform(0.2, 4.8, 12)
    yq = rng.uniform(0.2, 3.8, 12)
    exp = tensor_ref([gy, gx], V, [yq, xq], "cubic").reshape(1, -1)
    check("interp2-cubic",
          f"y=interp2({fmt(gx)},{fmt(gy)},{fmt(V)},{fmt(xq)},{fmt(yq)},'cubic');",
          exp)
    check("interpn-cubic",
          f"y=interpn({fmt(gx)},{fmt(gy)},{fmt(V.T)},{fmt(xq)},{fmt(yq)},'cubic');",
          exp)

for trial in range(6):
    gx = np.sort(rng.uniform(0, 3, 4)); gx[0] = 0
    gy = np.sort(rng.uniform(0, 2, 3)); gy[0] = 0
    gz = np.sort(rng.uniform(0, 4, 5)); gz[0] = 0
    V = rng.normal(size=(len(gy), len(gx), len(gz)))   # meshgrid interp3
    xq = rng.uniform(-0.5, 3.5, 10)
    yq = rng.uniform(-0.4, 2.4, 10)
    zq = rng.uniform(-0.6, 4.6, 10)
    for method in ("linear", "nearest"):
        rgi = RegularGridInterpolator((gy, gx, gz), V, method=method,
                                      bounds_error=False, fill_value=np.nan)
        exp = rgi(np.column_stack([yq, xq, zq])).reshape(1, -1)
        check(f"interp3-{method}",
              f"y=interp3({fmt(gx)},{fmt(gy)},{fmt(gz)},"
              f"cat(3,{','.join(fmt(V[:, :, k]) for k in range(len(gz)))}),"
              f"{fmt(xq)},{fmt(yq)},{fmt(zq)},'{method}');", exp)
    exp = tensor_ref([gy, gx, gz], V, [yq, xq, zq],
                     "spline").reshape(1, -1)
    check("interp3-spline",
          f"y=interp3({fmt(gx)},{fmt(gy)},{fmt(gz)},"
          f"cat(3,{','.join(fmt(V[:, :, k]) for k in range(len(gz)))}),"
          f"{fmt(xq)},{fmt(yq)},{fmt(zq)},'spline');", exp)

# ---- griddedInterpolant ---------------------------------------------
for trial in range(8):
    n = int(rng.integers(5, 9))
    x = np.sort(rng.uniform(0, 5, n)); x[0] = 0
    v = rng.normal(size=n)
    xq = rng.uniform(-1.5, 6.5, 12)
    for method in ("linear", "nearest", "pchip", "spline", "makima"):
        base = interp1_ref(x, v, xq, method, "extrap")
        for extrap in ("linear", "nearest", "none", "clip"):
            if extrap == "linear" and method != "linear":
                # documented meaning of 'linear' extrapolation for
                # non-linear methods is not certain offline; the
                # method-continuation behaviour is probe-only.
                continue
            if extrap == "linear":
                exp = base if method == "linear" else \
                    interp1_ref(x, v, xq, method, "extrap")
                # 'linear' extrapolation continues end segments for
                # linear/nearest/pchip-family? documented: linear
                # extrapolation uses end values slope for all methods
                lo, hi = xq < x[0], xq > x[-1]
                exp = np.where(lo, v[0] + (v[1] - v[0]) / (x[1] - x[0]) *
                               (xq - x[0]), exp)
                exp = np.where(hi, v[-1] + (v[-1] - v[-2]) /
                               (x[-1] - x[-2]) * (xq - x[-1]), exp)
                if method != "linear":
                    inside = (xq >= x[0]) & (xq <= x[-1])
                    exp = np.where(inside,
                                   interp1_ref(x, v, xq, method, "extrap"),
                                   exp)
            elif extrap == "nearest":
                exp = np.where(xq < x[0], v[0],
                               np.where(xq > x[-1], v[-1],
                                        interp1_ref(x, v, xq, method,
                                                    "extrap")))
            elif extrap == "clip":
                exp = interp1_ref(x, v, np.clip(xq, x[0], x[-1]), method,
                                  "extrap")
            else:
                exp = np.where((xq >= x[0]) & (xq <= x[-1]),
                               interp1_ref(x, v, xq, method, "extrap"),
                               np.nan)
            check(f"gridded1d-{method}-{extrap}",
                  f"F=griddedInterpolant({fmt(x)},{fmt(v)},'{method}',"
                  f"'{extrap}'); y=F({fmt(xq)});",
                  np.asarray(exp).reshape(1, -1))

# 2-D/3-D ndgrid orientation + full-grid query (documented contract)
for trial in range(6):
    gx = np.sort(rng.uniform(0, 4, 5)); gx[0] = 0
    gy = np.sort(rng.uniform(0, 3, 3)); gy[0] = 0
    Vn = rng.normal(size=(len(gx), len(gy)))     # ndgrid values
    xq = rng.uniform(0.1, 3.9, 10)
    yq = rng.uniform(0.1, 2.9, 10)
    rgi = RegularGridInterpolator((gx, gy), Vn, bounds_error=False,
                                  fill_value=None)  # MATLAB default extrapolation 'linear'
    exp = rgi(np.column_stack([xq, yq])).reshape(1, -1)
    check("gridded2d-ndgrid",
          f"F=griddedInterpolant({{{fmt(gx)},{fmt(gy)}}},{fmt(Vn)}); "
          f"y=F({fmt(xq)},{fmt(yq)});", exp)
    # full-grid query: size [numel(xq) numel(yq)], F(i,j) at (xq_i,yq_j)
    xg = rng.uniform(0.1, 3.9, 4)
    yg = rng.uniform(0.1, 2.9, 2)
    XX, YY = np.meshgrid(xg, yg, indexing="ij")
    expg = rgi(np.column_stack([XX.ravel(), YY.ravel()])).reshape(4, 2)
    check("gridded2d-fullgrid",
          f"F=griddedInterpolant({{{fmt(gx)},{fmt(gy)}}},{fmt(Vn)}); "
          f"y=F({{{fmt(xg)},{fmt(yg)}}});", expg)
    # 3-D ndgrid, non-cube
    gz = np.sort(rng.uniform(0, 2, 4)); gz[0] = 0
    V3 = rng.normal(size=(len(gx), len(gy), len(gz)))
    zq = rng.uniform(0.1, 1.9, 10)
    rgi3 = RegularGridInterpolator((gx, gy, gz), V3, bounds_error=False,
                                   fill_value=None)  # MATLAB default extrapolation 'linear'
    exp3 = rgi3(np.column_stack([xq, yq, zq])).reshape(1, -1)
    pages = ",".join(fmt(V3[:, :, k]) for k in range(len(gz)))
    check("gridded3d-ndgrid",
          f"F=griddedInterpolant({{{fmt(gx)},{fmt(gy)},{fmt(gz)}}},"
          f"cat(3,{pages})); y=F({fmt(xq)},{fmt(yq)},{fmt(zq)});", exp3)
    # V-only: grid 1:size(V,1), 1:size(V,2), ndgrid
    if trial < 3:
        Vv = rng.normal(size=(4, 3))
        xq2 = rng.uniform(1, 4, 8)
        yq2 = rng.uniform(1, 3, 8)
        rgiv = RegularGridInterpolator(
            (np.arange(1, 5), np.arange(1, 4)), Vv,
            bounds_error=False, fill_value=np.nan)
        check("gridded-Vonly",
              f"F=griddedInterpolant({fmt(Vv)}); y=F({fmt(xq2)},{fmt(yq2)});",
              rgiv(np.column_stack([xq2, yq2])).reshape(1, -1))

# ---- griddata / scatteredInterpolant --------------------------------
for trial in range(8):
    m = 40
    px, py = rng.uniform(0, 4, m), rng.uniform(0, 3, m)
    pv = rng.normal(size=m)
    xq = rng.uniform(-0.5, 4.5, 16)
    yq = rng.uniform(-0.5, 3.5, 16)
    lin = LinearNDInterpolator(np.column_stack([px, py]), pv)
    near = NearestNDInterpolator(np.column_stack([px, py]), pv)
    check("griddata-linear",
          f"y=griddata({fmt(px)},{fmt(py)},{fmt(pv)},{fmt(xq)},{fmt(yq)},'linear');",
          lin(xq, yq).reshape(1, -1))
    check("griddata-nearest",
          f"y=griddata({fmt(px)},{fmt(py)},{fmt(pv)},{fmt(xq)},{fmt(yq)},'nearest');",
          near(xq, yq).reshape(1, -1))
    check("scattered-linear-none",
          f"F=scatteredInterpolant({fmt(px.reshape(-1,1))},"
          f"{fmt(py.reshape(-1,1))},{fmt(pv.reshape(-1,1))},'linear','none');"
          f" y=F({fmt(xq)},{fmt(yq)});",
          lin(xq, yq).reshape(1, -1))
    # nearest extrapolation: outside -> nearest sample value
    expn = np.where(np.isnan(lin(xq, yq)), near(xq, yq), lin(xq, yq))
    check("scattered-linear-nearestextrap",
          f"F=scatteredInterpolant({fmt(px.reshape(-1,1))},"
          f"{fmt(py.reshape(-1,1))},{fmt(pv.reshape(-1,1))},'linear','nearest');"
          f" y=F({fmt(xq)},{fmt(yq)});",
          expn.reshape(1, -1))
    # property oracles: linear reproduction + exact at samples
    a, b, c = rng.normal(size=3)
    lv = a * px + b * py + c
    xi = rng.uniform(0.8, 3.2, 12)
    yi = rng.uniform(0.6, 2.4, 12)
    # keep queries inside hull with margin: use convex combo of samples
    w = rng.dirichlet(np.ones(m), size=12)
    xi, yi = w @ px, w @ py
    for method in ("natural", "cubic", "v4"):
        check(f"griddata-{method}-linrepro",
              f"y=griddata({fmt(px)},{fmt(py)},{fmt(lv)},{fmt(xi)},{fmt(yi)},'{method}');",
              (a * xi + b * yi + c).reshape(1, -1),
              tol=1e-7 if method == "cubic" else 1e-9)
        check(f"griddata-{method}-samples",
              f"y=griddata({fmt(px)},{fmt(py)},{fmt(pv)},{fmt(px[:10])},"
              f"{fmt(py[:10])},'{method}');",
              pv[:10].reshape(1, -1))
    check("scattered-natural-linrepro",
          f"F=scatteredInterpolant({fmt(px.reshape(-1,1))},"
          f"{fmt(py.reshape(-1,1))},{fmt(lv.reshape(-1,1))},'natural','none');"
          f" y=F({fmt(xi)},{fmt(yi)});",
          (a * xi + b * yi + c).reshape(1, -1))
    # linear extrapolation of linear data = the plane everywhere
    check("scattered-linear-linextrap",
          f"F=scatteredInterpolant({fmt(px.reshape(-1,1))},"
          f"{fmt(py.reshape(-1,1))},{fmt(lv.reshape(-1,1))},'linear','linear');"
          f" y=F({fmt(xq)},{fmt(yq)});",
          (a * xq + b * yq + c).reshape(1, -1))
    check("griddata-v4-linrepro-outside",
          f"y=griddata({fmt(px)},{fmt(py)},{fmt(lv)},{fmt(xq)},{fmt(yq)},'v4');",
          (a * xq + b * yq + c).reshape(1, -1))

# ---- pp forms: spline clamped/rows, pchip, makima, fnder, fnint -----
for trial in range(8):
    n = int(rng.integers(5, 9))
    x = np.sort(rng.uniform(0, 5, n)); x[0] = 0
    v = rng.normal(size=n)
    xq = rng.uniform(-1, 6, 12)
    s0, s1 = rng.normal(size=2)
    cs = CubicSpline(x, v, bc_type=((1, s0), (1, s1)), extrapolate=True)
    check("spline-clamped",
          f"y=spline({fmt(x)},{fmt(np.concatenate([[s0], v, [s1]]))},{fmt(xq)});",
          cs(xq).reshape(1, -1))
    Y = np.vstack([v, rng.normal(size=n), rng.normal(size=n)])
    exp = np.vstack([CubicSpline(x, Y[k], bc_type="not-a-knot",
                                 extrapolate=True)(xq) for k in range(3)])
    check("spline-rows", f"y=spline({fmt(x)},{fmt(Y)},{fmt(xq)});", exp)
    check("spline-ppval",
          f"pp=spline({fmt(x)},{fmt(v)}); y=ppval(pp,{fmt(xq)});",
          CubicSpline(x, v, bc_type="not-a-knot",
                      extrapolate=True)(xq).reshape(1, -1))
    check("pchip-ppval",
          f"pp=pchip({fmt(x)},{fmt(v)}); y=ppval(pp,{fmt(xq)});",
          PchipInterpolator(x, v, extrapolate=True)(xq).reshape(1, -1))
    check("makima-ppval",
          f"pp=makima({fmt(x)},{fmt(v)}); y=ppval(pp,{fmt(xq)});",
          makima_ref(x, v, xq).reshape(1, -1))
    pc = PchipInterpolator(x, v, extrapolate=True)
    check("fnder1-pchip",
          f"pp=pchip({fmt(x)},{fmt(v)}); y=ppval(fnder(pp),{fmt(xq)});",
          pc.derivative(1)(xq).reshape(1, -1))
    check("fnder2-pchip",
          f"pp=pchip({fmt(x)},{fmt(v)}); y=ppval(fnder(pp,2),{fmt(xq)});",
          pc.derivative(2)(xq).reshape(1, -1))
    check("fnint-pchip",
          f"pp=pchip({fmt(x)},{fmt(v)}); y=ppval(fnint(pp),{fmt(xq)});",
          pc.antiderivative()(xq).reshape(1, -1))
    csn = CubicSpline(x, v, bc_type="not-a-knot", extrapolate=True)
    check("fnder1-spline",
          f"pp=spline({fmt(x)},{fmt(v)}); y=ppval(fnder(pp),{fmt(xq)});",
          csn.derivative(1)(xq).reshape(1, -1))
    check("fnval-pchip",
          f"y=fnval(pchip({fmt(x)},{fmt(v)}),{fmt(xq)});",
          pc(xq).reshape(1, -1))

# mkpp / unmkpp round trip
for trial in range(6):
    breaks = np.sort(rng.uniform(0, 4, 5)); breaks[0] = 0
    coefs = rng.normal(size=(4, 3))
    xq = rng.uniform(-0.5, 4.5, 10)
    exp = []
    for q in xq:
        i = min(max(np.searchsorted(breaks, q, "right") - 1, 0), 3)
        t = q - breaks[i]
        exp.append(coefs[i, 0] * t**2 + coefs[i, 1] * t + coefs[i, 2])
    check("mkpp-ppval",
          f"pp=mkpp({fmt(breaks)},{fmt(coefs)}); y=ppval(pp,{fmt(xq)});",
          np.array(exp).reshape(1, -1))
    check("unmkpp-roundtrip",
          f"pp=mkpp({fmt(breaks)},{fmt(coefs)}); [b,c,l,k,d]=unmkpp(pp);"
          f" y=[l k d];",
          np.array([[4.0, 3.0, 1.0]]))

# ---- interpft --------------------------------------------------------
for trial in range(10):
    m = int(rng.integers(3, 12))
    v = rng.normal(size=m)
    for n in (m, m + 5, max(2, m - 2), 2 * m):
        check("interpft", f"y=interpft({fmt(v)},{n});",
              resample(v, n).reshape(1, -1))
    vc = v + 1j * rng.normal(size=m)
    check("interpft-complex", f"y=interpft({fmt(vc)},{m + 4});",
          resample(vc, m + 4).reshape(1, -1))
    M = rng.normal(size=(3, m))
    check("interpft-dim2", f"y=interpft({fmt(M)},{m + 3},2);",
          resample(M, m + 3, axis=1))
    check("interpft-dim1", f"y=interpft({fmt(M.T)},{m + 3},1);",
          resample(M.T, m + 3, axis=0))

# ---- documented errors ----------------------------------------------
for src in (
    "y=interp1([0 1 1 2],[0 1 2 4],1);",
    "y=interp1([0 NaN 2],[0 1 4],1);",
    "y=interp1([0 1 2],[0 1],1);",
    "y=interp1([0 1 2],[0 1 4],1,'bogus');",
    "y=interp1([0 1 2],[0 1 4],1,'linear','bogus');",
    "y=interp2([0 1 2],[0 1],[0 1;2 3],0.5,0.5);",
    "y=interp2([0 1],[0 1],[0 1;2 3],0.5,0.5,'pchip');",
    "y=interpn([0 1 2],[0 1],[0 1;2 3],0.5,0.5);",
    "y=griddata([0 1 0],[0 0 1],[1 2 3],0.1,0.1,'bogus');",
    "y=interpft([1 2 3],0);",
    "y=interpft([1 2 3],2.5);",
    "pp=mkpp([0 2 1],[1 0;1 0]); y=ppval(pp,0.5);",
    "F=griddedInterpolant([0 1 2],[0 1 4],'bogus'); y=F(0.5);",
    "F=griddedInterpolant([0 1 2],[0 1 4],'linear','bogus'); y=F(0.5);",
    "F=scatteredInterpolant([0;1],[0;0],[1;2],'bogus'); y=F(0,0);",
    "pp=pchip([0 1 1],[0 1 2]); y=ppval(pp,0.5);",
    "y=spline([0 1 2],[0 1],0.5);",
):
    check_err("errors", src)

# ---- report ----------------------------------------------------------
tot_bad = sum(s[0] for s in stats.values())
tot = sum(s[1] for s in stats.values())
print(f"seed {SEED} runs {runs} cases(elements) {tot} mismatches {tot_bad}")
for sec in sorted(stats):
    bad, n = stats[sec]
    flag = "" if bad == 0 else "  <-- " + examples.get(sec, "")
    print(f"{sec:34s} {n:6d} cases {bad:6d} mismatches{flag}")
sys.exit(1 if tot_bad else 0)
