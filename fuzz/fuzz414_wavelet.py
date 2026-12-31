#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 414 Lane 2: differential fuzz of the Wavelet Toolbox
numeric core (first pass).

Existing before this step: dwt, idwt, wfilters (core mr.py) and
wavedec, waverec (ext_phase176, Haar only).  Every other probed
documented name was absent (exist == 0): wrcoef, upcoef, detcoef,
appcoef, wfiltinfo, dwtmode, wmaxlev, dyaddown, dyadup, wextend,
wthresh, wthrmngr, ddencmp, wden, wpdec and the 2-D / packet /
MODWT / thresholding companions built in ext_fuzz414.py.

Reference: PyWavelets is NOT installed on this machine, so the
independent reference is coded here from the mathematical
definitions and the documented MathWorks contract: closed-form
Haar and Daubechies D4 (db2) filters in MATLAB order
(LoD = [(1-sqrt3), (3-sqrt3), (3+sqrt3), (1+sqrt3)]/(4 sqrt2),
HiD[k] = -(-1)^k LoD[lf-1-k], LoR/HiR the reversals), analysis
c[k] = sum_m F[m] x_ext[2k+1-m] under half-point symmetric
extension ('sym', the documented default dwtmode) with
floor((n+lf-1)/2) coefficients, synthesis by upsampling,
convolution with LoR/HiR and cropping lf-2 samples (perfect
reconstruction verified in the reference itself), soft/hard
thresholding, thselect closed forms (sqtwolog, minimaxi,
rigrsure SURE risk, heursure), MODWT circular convolution with
filters scaled by 1/sqrt(2), cascade-algorithm wavefun, and the
documented C/L and C/S bookkeeping.  Where the exact MathWorks
estimator is not derivable from the definition (ddencmp /
wthrmngr noise estimate, qmf sign parity, wenergy detail order)
the fuzzer pins the definition stated in ext_fuzz414.py's help
and fuzz414-fa.md catalogues it as unverified against MATLAB.

Counting: one element = one compared scalar (value, shape entry,
string); an error instead of a value mismatches every expected
element; invalid inputs must raise EvalError, a raw Python leak
is a mismatch.  Tolerance 1e-9 relative (wavefun 1e-9).
"""
import numpy as np

import mr

SEEDS = [414414, 2718, 42]
STATS = {}
EXAMPLES = []
NEW_PASS = [0]

NEW_NAMES = ("wrcoef upcoef detcoef appcoef wfiltinfo dwtmode "
             "wmaxlev dyaddown dyadup wextend wthresh wthrmngr "
             "ddencmp wden wpdec dwt2 idwt2 wavedec2 waverec2 "
             "appcoef2 detcoef2 wrcoef2 upcoef2 wcodemat wavefun "
             "orthfilt qmf wenergy wenergy2 wentropy thselect "
             "wdencmp modwt imodwt modwtmra wpcoef wprcoef").split()
UNBUILT = ("biorfilt wbmpen wdcbm cwt icwt wavemngr wnoise "
           "wdenoise dwtfilterbank cwtfilterbank wpsplt "
           "wpjoin").split()


def record(section, oks, label, new_name=True):
    st = STATS.setdefault(section, [0, 0, 0])
    st[0] += 1
    st[1] += len(oks)
    bad = sum(1 for o in oks if not o)
    st[2] += bad
    if new_name:
        NEW_PASS[0] += len(oks) - bad
    if bad and sum(1 for e in EXAMPLES if e[0] == section) < 6:
        EXAMPLES.append((section, label, bad, len(oks)))


def run(src):
    return mr.run_source(src).env


def lit(a):
    a = np.asarray(a, dtype=float)
    if a.ndim == 1:
        a = a.reshape(1, -1)
    rows = [" ".join(repr(float(v)) for v in row) for row in a]
    return "[" + ";".join(rows) + "]"


def cmp_arr(section, label, src, var, expected, tol=1e-9,
            new_name=True):
    exp = np.asarray(expected, dtype=float)
    if exp.ndim == 1:
        exp = exp.reshape(1, -1)
    try:
        got = run(src)[var]
        got = np.asarray(got, dtype=float)
    except Exception:
        record(section, [False] * (exp.size + 2), label, new_name)
        return
    oks = [got.shape == exp.shape]
    if got.shape == exp.shape:
        oks += list(np.abs(got - exp).ravel()
                    <= tol * (1 + np.abs(exp).ravel()))
    else:
        oks += [False] * exp.size
    oks.append(True)  # shape entries counted via size+2 scheme
    record(section, oks, label, new_name)


def cmp_scalar(section, label, src, var, expected, tol=1e-9,
               new_name=True):
    cmp_arr(section, label, src, var, [[expected]], tol, new_name)


def cmp_str(section, label, src, var, expected, new_name=True):
    try:
        got = run(src)[var]
        ok = got == expected
    except Exception:
        ok = False
    record(section, [ok], label, new_name)


def cmp_err(section, label, src, new_name=True):
    try:
        run(src)
        ok = False
    except mr.EvalError:
        ok = True
    except Exception:
        ok = False
    record(section, [ok], label, new_name)


# ---------- independent reference ----------
def filters(wname):
    if wname in ("haar", "db1"):
        lod = np.array([1.0, 1.0]) / np.sqrt(2)
    elif wname == "db2":
        s = np.sqrt(3.0)
        lod = np.array([1 - s, 3 - s, 3 + s, 1 + s]) \
            / (4 * np.sqrt(2))
    else:
        raise ValueError(wname)
    lf = len(lod)
    hid = np.array([-((-1.0) ** k) * lod[lf - 1 - k]
                    for k in range(lf)])
    return lod, hid, lod[::-1].copy(), hid[::-1].copy()


def ext_half(x, i):
    n = len(x)
    j = i % (2 * n)
    return x[j if j < n else 2 * n - 1 - j]


def dwt_ref(x, wname):
    lod, hid, _, _ = filters(wname)
    lf = len(lod)
    cnt = (len(x) + lf - 1) // 2
    ca = np.array([sum(lod[m] * ext_half(x, 2 * k + 1 - m)
                       for m in range(lf)) for k in range(cnt)])
    cd = np.array([sum(hid[m] * ext_half(x, 2 * k + 1 - m)
                       for m in range(lf)) for k in range(cnt)])
    return ca, cd


def idwt_ref(ca, cd, wname, length):
    _, _, lor, hir = filters(wname)
    ua = np.zeros(2 * len(ca)); ua[::2] = ca
    ud = np.zeros(2 * len(cd)); ud[::2] = cd
    full = np.convolve(ua, lor) + np.convolve(ud, hir)
    return full[len(lor) - 2:len(lor) - 2 + length]


def wavedec_ref(x, level, wname):
    details, cur = [], np.asarray(x, dtype=float)
    for _ in range(level):
        cur, d = dwt_ref(cur, wname)
        details.append(d)
    parts = [cur] + details[::-1]
    C = np.concatenate(parts)
    L = [len(cur)] + [len(d) for d in details[::-1]] + [len(x)]
    return C, L, cur, details  # details[j] is D_{j+1}


def upcoef_ref(kind, x, wname, steps, length=None):
    _, _, lor, hir = filters(wname)
    cur = np.asarray(x, dtype=float)
    for s in range(steps):
        f = hir if (kind == "d" and s == 0) else lor
        up = np.zeros(2 * len(cur)); up[::2] = cur
        full = np.convolve(up, f)
        default = 2 * len(cur) - len(f) + 2
        take = length if (length is not None
                          and s == steps - 1) else default
        cur = full[len(f) - 2:len(f) - 2 + take]
    return cur


def wrcoef_ref(kind, C, L, wname, level):
    nlev = len(L) - 2
    # segment offsets
    offs, pos = [], 0
    for ln in L[:-1]:
        offs.append(pos); pos += ln
    if kind == "a":
        cur = C[:L[0]].copy()
        start = nlev
    else:
        cur = np.zeros(L[0])
        start = nlev
    # reconstruct from top level down to 1, zeroing all but target
    for j in range(nlev, 0, -1):
        dlen = L[nlev - j + 1]
        doff = offs[nlev - j + 1]
        d = C[doff:doff + dlen] if (kind == "d" and j == level) \
            else np.zeros(dlen)
        target = L[-1] if j == 1 else L[nlev - (j - 1) + 1]
        cur = idwt_ref(cur, d, wname, target)
    return cur


def appcoef_ref(C, L, wname, level):
    nlev = len(L) - 2
    cur = C[:L[0]].copy()
    for j in range(nlev, level, -1):
        target = L[nlev - (j - 1) + 1]
        cur = upcoef_ref("a", cur, wname, 1, target)
    return cur


def dwt2_ref(X, wname):
    # rows first (along axis 1), then columns (axis 0);
    # cH = high along columns(x), low along rows(y)
    lod, hid, _, _ = filters(wname)

    def along(M, axis):
        lo = np.apply_along_axis(
            lambda v: dwt_ref(v, wname)[0], axis, M)
        hi = np.apply_along_axis(
            lambda v: dwt_ref(v, wname)[1], axis, M)
        return lo, hi
    row_lo, row_hi = along(X, 1)       # low/high along x
    ca, cv = along(row_lo, 0)          # cv: low x, high y
    ch, cd = along(row_hi, 0)          # ch: high x, low y
    return ca, ch, cv, cd


def idwt2_ref(ca, ch, cv, cd, wname, shape):
    def inv(lo, hi, length, axis):
        return np.apply_along_axis(
            lambda pair: pair, axis, lo)  # placeholder, unused
    # inverse columns first: row_lo from (ca,cv), row_hi (ch,cd)
    def inv_axis(lo, hi, length, axis):
        lo = np.moveaxis(lo, axis, 0)
        hi = np.moveaxis(hi, axis, 0)
        cols = [idwt_ref(lo[:, j], hi[:, j], wname, length)
                for j in range(lo.shape[1])]
        out = np.column_stack(cols)
        return np.moveaxis(out, 0, axis)
    row_lo = inv_axis(ca, cv, shape[0], 0)
    row_hi = inv_axis(ch, cd, shape[0], 0)
    return inv_axis(row_lo, row_hi, shape[1], 1)


def wavedec2_ref(X, level, wname):
    details, cur, sizes = [], X, []
    for _ in range(level):
        ca, ch, cv, cd = dwt2_ref(cur, wname)
        details.append((ch, cv, cd))
        cur = ca
    parts = [cur.ravel(order="F")]
    S = [cur.shape]
    for ch, cv, cd in details[::-1]:
        parts += [ch.ravel(order="F"), cv.ravel(order="F"),
                  cd.ravel(order="F")]
        S.append(ch.shape)
    S.append(X.shape)
    return np.concatenate(parts), S, cur, details


def thselect_ref(x, rule):
    x = np.asarray(x, dtype=float).ravel()
    n = len(x)
    if rule == "sqtwolog":
        return np.sqrt(2 * np.log(n))
    if rule == "minimaxi":
        return 0.0 if n <= 32 else 0.3936 + 0.1829 * np.log2(n)
    if rule == "rigrsure":
        sx = np.sort(np.abs(x)) ** 2
        k = np.arange(1, n + 1)
        risks = (n - 2 * k + np.cumsum(sx) + (n - k) * sx) / n
        return np.sqrt(sx[np.argmin(risks)])
    if rule == "heursure":
        eta = (np.sum(x ** 2) - n) / n
        crit = np.sqrt((np.log2(n)) ** 3 / n)
        if eta < crit:
            return thselect_ref(x, "sqtwolog")
        return min(thselect_ref(x, "rigrsure"),
                   thselect_ref(x, "sqtwolog"))
    raise ValueError(rule)


def wthresh_ref(x, sorh, thr):
    x = np.asarray(x, dtype=float)
    if sorh == "h":
        return np.where(np.abs(x) > thr, x, 0.0)
    return np.sign(x) * np.maximum(np.abs(x) - thr, 0.0)


def wden_ref(x, tptr, sorh, scal, level, wname):
    C, L, _, details = wavedec_ref(x, level, wname)
    sig1 = np.median(np.abs(details[0])) / 0.6745
    parts = [C[:L[0]]]
    # details list is D1..DN; C order A_N D_N..D_1
    newd = {}
    for j in range(1, level + 1):
        d = details[j - 1]
        if scal == "one":
            sigma = 1.0
        elif scal == "sln":
            sigma = sig1
        else:
            sigma = np.median(np.abs(d)) / 0.6745
        thr = 0.0 if sigma == 0 else \
            sigma * thselect_ref(d / sigma, tptr)
        newd[j] = wthresh_ref(d, sorh, thr)
    for j in range(level, 0, -1):
        parts.append(newd[j])
    Cn = np.concatenate(parts)
    return wrcoef_ref("a", Cn, L, wname, level) + sum(
        wrcoef_ref("d", Cn, L, wname, j)
        for j in range(1, level + 1))


def modwt_ref(x, wname, level):
    _, _, lor, hir = filters(wname)
    h, g = lor / np.sqrt(2), hir / np.sqrt(2)
    n = len(x)
    V, rows = np.asarray(x, dtype=float), []
    for j in range(1, level + 1):
        step = 2 ** (j - 1)
        W = np.array([sum(g[l] * V[(t - step * l) % n]
                          for l in range(len(g)))
                      for t in range(n)])
        V = np.array([sum(h[l] * V[(t - step * l) % n]
                          for l in range(len(h)))
                      for t in range(n)])
        rows.append(W)
    rows.append(V)
    return np.array(rows)


def imodwt_ref(W, wname):
    _, _, lor, hir = filters(wname)
    h, g = lor / np.sqrt(2), hir / np.sqrt(2)
    level = W.shape[0] - 1
    n = W.shape[1]
    V = W[-1].copy()
    for j in range(level, 0, -1):
        step = 2 ** (j - 1)
        V = np.array([
            sum(h[l] * V[(t + step * l) % n]
                + g[l] * W[j - 1][(t + step * l) % n]
                for l in range(len(h))) for t in range(n)])
    return V


def wavefun_ref(wname, it):
    """Exact dyadic values: integer phi from the refinement
    eigenvector (sum phi = 1), then phi(x) = sqrt(2) sum_k h[k]
    phi(2x-k) recursively; psi likewise with g = HiR."""
    _, _, lor, hir = filters(wname)
    h, g = lor, hir
    support = len(h) - 1
    if wname in ("haar", "db1"):
        phi_int = np.array([1.0, 0.0])
    else:  # db2: phi(1) = (1+sqrt3)/2, phi(2) = (1-sqrt3)/2
        s = np.sqrt(3.0)
        phi_int = np.array([0.0, (1 + s) / 2, (1 - s) / 2, 0.0])
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def phi_rec(num, den):
        # phi(num/den), den a power of two
        if num < 0 or num > support * den:
            return 0.0
        if den == 1:
            return float(phi_int[num])
        return np.sqrt(2) * sum(
            h[k] * phi_rec(num - k * den // 2, den // 2)
            for k in range(len(h)))

    den = 2 ** it
    x = np.arange(support * den + 1) / den
    phi = np.array([phi_rec(i, den)
                    for i in range(support * den + 1)])
    psi = np.array([
        np.sqrt(2) * sum(g[k] * phi_rec(i - k * den // 2,
                                        den // 2)
                         for k in range(len(g)))
        for i in range(support * den + 1)]) if den > 1 else \
        np.array([np.sqrt(2) * sum(g[k] * phi_rec(2 * i - k, 1)
                                   for k in range(len(g)))
                  for i in range(support + 1)])
    return phi, psi, x


# ---------- sections ----------
def main():
    for seed in SEEDS:
        rng = np.random.default_rng(seed)

        # exist of new names
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(NEW_NAMES))
        try:
            e = run(src)
            oks = [e[f"a{i}"][0, 0] == 5
                   for i in range(len(NEW_NAMES))]
        except Exception:
            oks = [False] * len(NEW_NAMES)
        record("exist_new", oks, f"seed{seed}")

        # existing wfilters / dwt / idwt / wavedec / waverec
        for wname in ("haar", "db2"):
            lod, hid, lor, hir = filters(wname)
            src = (f"[a,b,c,d]=wfilters('{wname}');")
            for var, exp in zip("abcd", (lod, hid, lor, hir)):
                cmp_arr("wfilters_existing", wname, src, var, exp,
                        new_name=False)
            src = f"[a,b]=wfilters('{wname}','d');"
            cmp_arr("wfilters_existing", wname + "d", src, "a",
                    lod, new_name=False)
            cmp_arr("wfilters_existing", wname + "d", src, "b",
                    hid, new_name=False)
            src = f"[a,b]=wfilters('{wname}','r');"
            cmp_arr("wfilters_existing", wname + "r", src, "a",
                    lor, new_name=False)
            cmp_arr("wfilters_existing", wname + "r", src, "b",
                    hir, new_name=False)
        for wname in ("haar", "db2"):
            for n in (4, 5, 8, 9, 16):
                x = rng.normal(size=n)
                ca, cd = dwt_ref(x, wname)
                src = f"[a,d]=dwt({lit(x)},'{wname}');"
                cmp_arr("dwt_existing", f"{wname}{n}", src, "a",
                        ca, new_name=False)
                cmp_arr("dwt_existing", f"{wname}{n}", src, "d",
                        cd, new_name=False)
                src = (f"x=idwt({lit(ca)},{lit(cd)},'{wname}',"
                       f"{n});")
                cmp_arr("idwt_existing", f"{wname}{n}", src, "x",
                        x, new_name=False)
                # column orientation
                src = f"[a,d]=dwt({lit(x.reshape(-1,1))},'{wname}');"
                cmp_arr("dwt_existing", f"{wname}{n}col", src,
                        "a", ca.reshape(-1, 1), new_name=False)
            # explicit filters
            x = rng.normal(size=9)
            lod, hid, _, _ = filters(wname)
            ca, cd = dwt_ref(x, wname)
            src = f"[a,d]=dwt({lit(x)},{lit(lod)},{lit(hid)});"
            cmp_arr("dwt_existing", wname + "filt", src, "a", ca,
                    new_name=False)
            cmp_arr("dwt_existing", wname + "filt", src, "d", cd,
                    new_name=False)
        for wname in ("haar", "db2"):
            for n, level in ((16, 3), (15, 2), (8, 2)):
                x = rng.normal(size=n)
                C, L, _, _ = wavedec_ref(x, level, wname)
                src = (f"[c,l]=wavedec({lit(x)},{level},"
                       f"'{wname}');")
                cmp_arr("wavedec_existing", f"{wname}{n}", src,
                        "c", C, new_name=False)
                cmp_arr("wavedec_existing", f"{wname}{n}", src,
                        "l", L, new_name=False)
                src = (f"x=waverec({lit(C)},{lit(L)},"
                       f"'{wname}');")
                cmp_arr("waverec_existing", f"{wname}{n}", src,
                        "x", x, new_name=False)

        # wrcoef / upcoef / detcoef / appcoef
        for wname in ("haar", "db2"):
            x = rng.normal(size=16)
            C, L, _, details = wavedec_ref(x, 3, wname)
            for j in (1, 2, 3):
                src = (f"y=wrcoef('d',{lit(C)},{lit(L)},"
                       f"'{wname}',{j});")
                cmp_arr("wrcoef", f"{wname}d{j}", src, "y",
                        wrcoef_ref("d", C, L, wname, j))
                src = f"y=detcoef({lit(C)},{lit(L)},{j});"
                cmp_arr("detcoef", f"{wname}{j}", src, "y",
                        details[j - 1])
                src = (f"y=appcoef({lit(C)},{lit(L)},"
                       f"'{wname}',{j});")
                cmp_arr("appcoef", f"{wname}{j}", src, "y",
                        appcoef_ref(C, L, wname, j))
            src = f"y=wrcoef('a',{lit(C)},{lit(L)},'{wname}',3);"
            cmp_arr("wrcoef", wname + "a3", src, "y",
                    wrcoef_ref("a", C, L, wname, 3))
            src = f"y=wrcoef('a',{lit(C)},{lit(L)},'{wname}');"
            cmp_arr("wrcoef", wname + "adef", src, "y",
                    wrcoef_ref("a", C, L, wname, 3))
            # explicit reconstruction filters
            _, _, lor, hir = filters(wname)
            src = (f"y=wrcoef('d',{lit(C)},{lit(L)},{lit(lor)},"
                   f"{lit(hir)},2);")
            cmp_arr("wrcoef", wname + "filt", src, "y",
                    wrcoef_ref("d", C, L, wname, 2))
            # upcoef
            v = rng.normal(size=5)
            for kind in ("a", "d"):
                for steps in (1, 2, 3):
                    src = (f"y=upcoef('{kind}',{lit(v)},"
                           f"'{wname}',{steps});")
                    cmp_arr("upcoef", f"{wname}{kind}{steps}",
                            src, "y",
                            upcoef_ref(kind, v, wname, steps))
                src = (f"y=upcoef('{kind}',{lit(v)},'{wname}',"
                       f"2,17);")
                cmp_arr("upcoef", f"{wname}{kind}L", src, "y",
                        upcoef_ref(kind, v, wname, 2, 17))

        # 2-D family
        for wname in ("haar", "db2"):
            X = rng.normal(size=(8, 10))
            ca, ch, cv, cd = dwt2_ref(X, wname)
            src = f"[a,h,v,d]=dwt2({lit(X)},'{wname}');"
            for var, exp in zip("ahvd", (ca, ch, cv, cd)):
                cmp_arr("dwt2", wname, src, var, exp)
            src = (f"x=idwt2({lit(ca)},{lit(ch)},{lit(cv)},"
                   f"{lit(cd)},'{wname}',[8 10]);")
            cmp_arr("idwt2", wname, src, "x", X)
            C, S, _, details = wavedec2_ref(X, 2, wname)
            src = f"[c,s]=wavedec2({lit(X)},2,'{wname}');"
            cmp_arr("wavedec2", wname, src, "c", C)
            cmp_arr("wavedec2", wname + "S", src, "s",
                    np.array(S, dtype=float))
            src = (f"x=waverec2({lit(C)},"
                   f"{lit(np.array(S,dtype=float))},'{wname}');")
            cmp_arr("waverec2", wname, src, "x", X)
            for kind, idx in (("h", 0), ("v", 1), ("d", 2)):
                src = (f"y=detcoef2('{kind}',{lit(C)},"
                       f"{lit(np.array(S,dtype=float))},1);")
                cmp_arr("detcoef2", wname + kind, src, "y",
                        details[0][idx])
            src = (f"y=appcoef2({lit(C)},"
                   f"{lit(np.array(S,dtype=float))},'{wname}',1);")
            # appcoef2 level1 = upsample A2 approx branch to
            # level-1 size: reconstruct via idwt2 with zero det
            a2 = C[:S[0][0] * S[0][1]].reshape(S[0], order="F")
            z = np.zeros_like(a2)
            exp = idwt2_ref(a2, z, z, z, wname, S[2])
            cmp_arr("appcoef2", wname, src, "y", exp)
            src = (f"y=wrcoef2('a',{lit(C)},"
                   f"{lit(np.array(S,dtype=float))},'{wname}',2);")
            # wrcoef2 a2: zero details both levels
            Cn = C.copy()
            Cn[S[0][0] * S[0][1]:] = 0
            # rebuild manually
            cur = a2
            for lev in (2, 1):
                zz = np.zeros_like(cur)
                target = S[2] if lev == 2 else S[3]
                cur = idwt2_ref(cur, zz, zz, zz, wname, target)
            cmp_arr("wrcoef2", wname + "a", src, "y", cur)
            src = (f"y=wrcoef2('h',{lit(C)},"
                   f"{lit(np.array(S,dtype=float))},'{wname}',1);")
            h1 = details[0][0]
            z1 = np.zeros_like(h1)
            # level1 H component: approx zero at level1 size
            exp = idwt2_ref(z1, h1, z1, z1, wname, S[3])
            cmp_arr("wrcoef2", wname + "h1", src, "y", exp)
            v = rng.normal(size=(3, 4))
            src = f"y=upcoef2('a',{lit(v)},'{wname}',1);"
            z = np.zeros((3, 4))
            # default size: 2*size-lf+2 per dim
            lf = len(filters(wname)[0])
            exp = idwt2_ref(v, z, z, z, wname,
                            (2 * 3 - lf + 2, 2 * 4 - lf + 2))
            cmp_arr("upcoef2", wname, src, "y", exp)

        # dyaddown / dyadup / wextend / wmaxlev / dwtmode
        x = rng.normal(size=9)
        cmp_arr("dyaddown", "def", f"y=dyaddown({lit(x)});", "y",
                x[0::2])
        cmp_arr("dyaddown", "e", f"y=dyaddown({lit(x)},'e');",
                "y", x[1::2])
        cmp_arr("dyaddown", "o", f"y=dyaddown({lit(x)},'o');",
                "y", x[0::2])
        X = rng.normal(size=(6, 8))
        cmp_arr("dyaddown", "m", f"y=dyaddown({lit(X)},'o','m');",
                "y", X[0::2, 0::2])
        cmp_arr("dyaddown", "r", f"y=dyaddown({lit(X)},'e','r');",
                "y", X[1::2, :])
        cmp_arr("dyaddown", "c", f"y=dyaddown({lit(X)},'e','c');",
                "y", X[:, 1::2])
        y = np.zeros(2 * len(x)); y[0::2] = x
        cmp_arr("dyadup", "def", f"y=dyadup({lit(x)});", "y", y)
        y2 = np.zeros(2 * len(x)); y2[1::2] = x
        cmp_arr("dyadup", "o", f"y=dyadup({lit(x)},'o');", "y", y2)
        cmp_arr("dyadup", "e", f"y=dyadup({lit(x)},'e');", "y", y)
        Y = np.zeros((12, 16)); Y[0::2, 0::2] = X
        cmp_arr("dyadup", "m", f"y=dyadup({lit(X)},'e','m');",
                "y", Y)
        for mode, exp in (
                ("zpd", np.concatenate([[0, 0], x, [0, 0]])),
                ("sym", np.concatenate([[x[1], x[0]], x,
                                        [x[-1], x[-2]]])),
                ("symw", np.concatenate([[x[2], x[1]], x,
                                         [x[-2], x[-3]]])),
                ("ppd", np.concatenate([x[-2:], x, x[:2]])),
                ("sp0", np.concatenate([[x[0], x[0]], x,
                                        [x[-1], x[-1]]]))):
            cmp_arr("wextend", mode,
                    f"y=wextend('1d','{mode}',{lit(x)},2);",
                    "y", exp)
        # sp1 linear extrapolation
        d0, d1 = x[1] - x[0], x[-1] - x[-2]
        exp = np.concatenate([[x[0] - 2 * d0, x[0] - d0], x,
                              [x[-1] + d1, x[-1] + 2 * d1]])
        cmp_arr("wextend", "sp1",
                f"y=wextend('1d','sp1',{lit(x)},2);", "y", exp)
        cmp_arr("wextend", "ar",
                f"y=wextend('ar','zpd',{lit(X)},2);", "y",
                np.vstack([np.zeros((2, 8)), X,
                           np.zeros((2, 8))]))
        cmp_arr("wextend", "ac",
                f"y=wextend('ac','sym',{lit(X)},1);", "y",
                np.hstack([X[:, :1], X, X[:, -1:]]))
        for n, wname in ((16, "haar"), (15, "haar"), (16, "db2"),
                         (100, "db2"), (7, "db2")):
            lf = len(filters(wname)[0])
            exp = int(np.floor(np.log2(n / (lf - 1)))) \
                if n >= lf - 1 else 0
            cmp_scalar("wmaxlev", f"{n}{wname}",
                       f"y=wmaxlev({n},'{wname}');", "y", exp)
        cmp_scalar("wmaxlev", "lf", "y=wmaxlev(100,4);", "y",
                   int(np.floor(np.log2(100 / 3))))
        cmp_str("dwtmode", "get", "y=dwtmode;", "y", "sym") \
            if False else None
        cmp_str("dwtmode", "get", "y=dwtmode();", "y", "sym")
        # set returns previous, then restore
        try:
            e = run("a=dwtmode('zpd');b=dwtmode();"
                    "c=dwtmode('sym');d=dwtmode();")
            oks = [e["a"] == "sym", e["b"] == "zpd",
                   e["c"] == "zpd", e["d"] == "sym"]
        except Exception:
            oks = [False] * 4
            try:
                run("dwtmode('sym');")
            except Exception:
                pass
        record("dwtmode", oks, "setget")
        for wname in ("haar", "db2"):
            lod, hid, lor, hir = filters(wname)
            src = f"s=wfiltinfo('{wname}');a=s.Length;b=s.LoD;"
            cmp_scalar("wfiltinfo", wname, src, "a", len(lod))
            cmp_arr("wfiltinfo", wname, src, "b", lod)
            cmp_str("wfiltinfo", wname + "name",
                    f"s=wfiltinfo('{wname}');y=s.Name;", "y",
                    wname)

        # thresholding family
        x = rng.normal(size=40) * 2
        for sorh in ("s", "h"):
            for thr in (0.0, 0.5, 1.5):
                cmp_arr("wthresh", sorh,
                        f"y=wthresh({lit(x)},'{sorh}',{thr});",
                        "y", wthresh_ref(x, sorh, thr))
        X = rng.normal(size=(5, 6))
        cmp_arr("wthresh", "mat",
                f"y=wthresh({lit(X)},'s',0.7);", "y",
                wthresh_ref(X, "s", 0.7))
        for rule in ("rigrsure", "heursure", "sqtwolog",
                     "minimaxi"):
            cmp_scalar("thselect", rule,
                       f"y=thselect({lit(x)},'{rule}');", "y",
                       thselect_ref(x, rule))
            src = (f"[t,s,k]=wthrmngr('den','{rule}',{lit(x)});")
            cmp_scalar("wthrmngr", rule, src, "t",
                       thselect_ref(x, rule))
            cmp_str("wthrmngr", rule + "s", src, "s", "s")
            cmp_scalar("wthrmngr", rule + "k", src, "k", 1)
        # ddencmp den: sigma from Haar detail (pairwise diffs)
        sig = rng.normal(size=64)
        d1 = (sig[0::2] - sig[1::2]) / np.sqrt(2)
        sigma = np.median(np.abs(d1)) / 0.6745
        thr = sigma * np.sqrt(2 * np.log(len(sig)))
        src = f"[t,s,k]=ddencmp('den','wv',{lit(sig)});"
        cmp_scalar("ddencmp", "thr", src, "t", thr)
        cmp_str("ddencmp", "sorh", src, "s", "s")
        cmp_scalar("ddencmp", "keep", src, "k", 1)
        # wden / wdencmp
        sig = np.sin(np.linspace(0, 6, 64)) \
            + 0.3 * rng.normal(size=64)
        for wname in ("haar", "db2"):
            for scal in ("one", "sln", "mln"):
                src = (f"y=wden({lit(sig)},'sqtwolog','s',"
                       f"'{scal}',3,'{wname}');")
                cmp_arr("wden", wname + scal, src, "y",
                        wden_ref(sig, "sqtwolog", "s", scal, 3,
                                 wname), tol=1e-8)
            src = (f"y=wden({lit(sig)},'rigrsure','h','mln',"
                   f"2,'{wname}');")
            cmp_arr("wden", wname + "rig", src, "y",
                    wden_ref(sig, "rigrsure", "h", "mln", 2,
                             wname), tol=1e-8)
            # wdencmp gbl
            C, L, _, _ = wavedec_ref(sig, 3, wname)
            Cn = C.copy()
            Cn[L[0]:] = wthresh_ref(C[L[0]:], "s", 0.4)
            exp = wrcoef_ref("a", Cn, L, wname, 3) + sum(
                wrcoef_ref("d", Cn, L, wname, j)
                for j in (1, 2, 3))
            src = (f"y=wdencmp('gbl',{lit(sig)},'{wname}',3,"
                   f"0.4,'s',1);")
            cmp_arr("wdencmp", wname + "gbl", src, "y", exp,
                    tol=1e-8)
            # lvd thresholds per level [t1 t2 t3] for D1..D3
            thrs = [0.1, 0.3, 0.6]
            Cn = C.copy()
            offs, pos = [], 0
            for ln in L[:-1]:
                offs.append(pos); pos += ln
            for j in (1, 2, 3):
                o = offs[3 - j + 1]
                Cn[o:o + L[3 - j + 1]] = wthresh_ref(
                    C[o:o + L[3 - j + 1]], "h", thrs[j - 1])
            exp = wrcoef_ref("a", Cn, L, wname, 3) + sum(
                wrcoef_ref("d", Cn, L, wname, j)
                for j in (1, 2, 3))
            src = (f"y=wdencmp('lvd',{lit(sig)},'{wname}',3,"
                   f"{lit(thrs)},'h',1);")
            cmp_arr("wdencmp", wname + "lvd", src, "y", exp,
                    tol=1e-8)
            # keepapp=0 zeroes approximation
            Cn2 = Cn.copy(); Cn2[:L[0]] = 0
            exp = sum(wrcoef_ref("d", Cn2, L, wname, j)
                      for j in (1, 2, 3))
            src = (f"y=wdencmp('lvd',{lit(sig)},'{wname}',3,"
                   f"{lit(thrs)},'h',0);")
            cmp_arr("wdencmp", wname + "keep0", src, "y", exp,
                    tol=1e-8)

        # wcodemat / wavefun / orthfilt / qmf / wenergy / wentropy
        X = rng.normal(size=(6, 7)) * 3
        for opt in ("mat", "row", "col"):
            if opt == "mat":
                mn, mx = X.min(), X.max()
                exp = np.round((X - mn) / (mx - mn) * 15) + 1
            elif opt == "row":
                mn = X.min(axis=1, keepdims=True)
                mx = X.max(axis=1, keepdims=True)
                exp = np.round((X - mn) / (mx - mn) * 15) + 1
            else:
                mn = X.min(axis=0, keepdims=True)
                mx = X.max(axis=0, keepdims=True)
                exp = np.round((X - mn) / (mx - mn) * 15) + 1
            cmp_arr("wcodemat", opt,
                    f"y=wcodemat({lit(X)},16,'{opt}');", "y", exp)
        cmp_arr("wcodemat", "abs",
                f"y=wcodemat({lit(X)},8,'mat',1);", "y",
                np.round((np.abs(X) - np.abs(X).min())
                         / (np.abs(X).max() - np.abs(X).min())
                         * 7) + 1)
        for wname in ("haar", "db2"):
            phi, psi, xv = wavefun_ref(wname, 5)
            src = f"[p,q,x]=wavefun('{wname}',5);"
            cmp_arr("wavefun", wname + "phi", src, "p", phi,
                    tol=1e-8)
            cmp_arr("wavefun", wname + "psi", src, "q", psi,
                    tol=1e-8)
            cmp_arr("wavefun", wname + "x", src, "x", xv)
            lod, hid, lor, hir = filters(wname)
            src = f"[a,b,c,d]=orthfilt('{wname}');"
            for var, exp in zip("abcd", (lod, hid, lor, hir)):
                cmp_arr("orthfilt", wname, src, var, exp)
            src = f"[a,b,c,d]=orthfilt({lit(lod)});"
            for var, exp in zip("abcd", (lod, hid, lor, hir)):
                cmp_arr("orthfilt", wname + "vec", src, var, exp)
            # qmf(w)[k] = (-1)^k w[lf-1-k] ('even'), negated
            # for 'odd' (definition pinned in help)
            lf = len(lod)
            exp = np.array([((-1.0) ** k) * lor[lf - 1 - k]
                            for k in range(lf)])
            cmp_arr("qmf", wname, f"y=qmf({lit(lor)});", "y", exp)
            cmp_arr("qmf", wname + "odd",
                    f"y=qmf({lit(lor)},'odd');", "y", -exp)
        x = rng.normal(size=32)
        C, L, _, details = wavedec_ref(x, 3, "db2")
        tot = np.sum(C ** 2)
        ea = 100 * np.sum(C[:L[0]] ** 2) / tot
        ed = [100 * np.sum(details[j] ** 2) / tot
              for j in range(3)]  # D1..D3 order pinned in help
        src = f"[a,d]=wenergy({lit(C)},{lit(L)});"
        cmp_scalar("wenergy", "ea", src, "a", ea)
        cmp_arr("wenergy", "ed", src, "d", ed)
        X = rng.normal(size=(8, 8))
        C2, S, _, det2 = wavedec2_ref(X, 2, "haar")
        tot = np.sum(C2 ** 2)
        na = S[0][0] * S[0][1]
        ea = 100 * np.sum(C2[:na] ** 2) / tot
        # Eh/Ev/Ed per level summed over levels, order pinned
        eh = ev = edd = 0.0
        for ch, cv, cd in det2:
            eh += 100 * np.sum(ch ** 2) / tot
            ev += 100 * np.sum(cv ** 2) / tot
            edd += 100 * np.sum(cd ** 2) / tot
        src = (f"[a,h,v,d]=wenergy2({lit(C2)},"
               f"{lit(np.array(S,dtype=float))});")
        cmp_scalar("wenergy2", "ea", src, "a", ea)
        cmp_scalar("wenergy2", "eh", src, "h", eh)
        cmp_scalar("wenergy2", "ev", src, "v", ev)
        cmp_scalar("wenergy2", "ed", src, "d", edd)
        v = rng.normal(size=20)
        s = v ** 2
        cmp_scalar("wentropy", "shannon",
                   f"y=wentropy({lit(v)},'shannon');", "y",
                   -np.sum(s[s > 0] * np.log(s[s > 0])))
        cmp_scalar("wentropy", "logenergy",
                   f"y=wentropy({lit(v)},'log energy');", "y",
                   np.sum(np.log(s)))
        cmp_scalar("wentropy", "threshold",
                   f"y=wentropy({lit(v)},'threshold',0.5);", "y",
                   np.sum(np.abs(v) > 0.5))
        cmp_scalar("wentropy", "norm",
                   f"y=wentropy({lit(v)},'norm',1.5);", "y",
                   np.sum(np.abs(v) ** 1.5))
        cmp_scalar("wentropy", "sure",
                   f"y=wentropy({lit(v)},'sure',0.5);", "y",
                   len(v) - np.sum(np.abs(v) <= 0.5)
                   + np.sum(np.minimum(s, 0.25)))

        # wavelet packet
        for wname in ("haar", "db2"):
            x = rng.normal(size=16)
            # reference tree breadth-first: node 0 root,
            # children 2n+1 (approx), 2n+2 (detail)
            nodes = {0: x}
            for depth in range(3):
                for node in range(2 ** depth - 1,
                                  2 ** (depth + 1) - 1):
                    ca, cd = dwt_ref(nodes[node], wname)
                    nodes[2 * node + 1] = ca
                    nodes[2 * node + 2] = cd
            src = (f"t=wpdec({lit(x)},3,'{wname}');"
                   f"a=t.depth;b=t.wname;")
            cmp_scalar("wpdec", wname + "depth", src, "a", 3)
            cmp_str("wpdec", wname + "wname", src, "b", wname)
            for node in (0, 1, 2, 5, 6, 13):
                src = (f"t=wpdec({lit(x)},3,'{wname}');"
                       f"y=wpcoef(t,{node});")
                cmp_arr("wpcoef", f"{wname}{node}", src, "y",
                        nodes[node])
            for node in (0, 1, 2, 5):
                # wprcoef: reconstruct component: walk up
                cur, nd = nodes[node], node
                # lengths along path: signal lengths per depth
                lens = [16]
                cur_len = 16
                for _ in range(3):
                    ca, _ = dwt_ref(np.zeros(cur_len), wname)
                    cur_len = len(ca)
                    lens.append(cur_len)
                depth = int(np.floor(np.log2(node + 1)))
                for dpth in range(depth, 0, -1):
                    parent = (node - 1) // 2 if dpth == depth \
                        else None
                    is_detail = (nd % 2 == 0)
                    z = np.zeros_like(cur)
                    if is_detail:
                        cur = idwt_ref(z, cur, wname,
                                       lens[dpth - 1])
                    else:
                        cur = idwt_ref(cur, z, wname,
                                       lens[dpth - 1])
                    nd = (nd - 1) // 2
                src = (f"t=wpdec({lit(x)},3,'{wname}');"
                       f"y=wprcoef(t,{node});")
                cmp_arr("wprcoef", f"{wname}{node}", src, "y", cur)

        # MODWT
        for wname in ("haar", "db2"):
            x = rng.normal(size=32)
            W = modwt_ref(x, wname, 3)
            cmp_arr("modwt", wname,
                    f"y=modwt({lit(x)},'{wname}',3);", "y", W)
            cmp_arr("imodwt", wname,
                    f"y=imodwt({lit(W)},'{wname}');", "y", x)
            # MRA rows sum to x; row j = imodwt of single row
            mra = []
            for r in range(4):
                W1 = np.zeros_like(W); W1[r] = W[r]
                mra.append(imodwt_ref(W1, wname))
            cmp_arr("modwtmra", wname,
                    f"y=modwtmra({lit(W)},'{wname}');", "y",
                    np.array(mra))

        # invalid inputs must raise EvalError
        bad = [
            "y=wrcoef('x',[1 2],[1 1 2],'haar',1);",
            "y=wrcoef('d',[1 2],[1 1 2],'haar',5);",
            "y=detcoef([1 2],[1 1 2],0);",
            "y=appcoef([1 2],[1 1 2],'haar',7);",
            "y=upcoef('x',[1 2],'haar',1);",
            "y=wmaxlev(0,'haar');",
            "y=wmaxlev(16,'nosuch');",
            "y=dyaddown([1 2],'x');",
            "y=dyadup([1 2],'x');",
            "y=wextend('1d','nosuch',[1 2 3],2);",
            "y=wextend('9d','sym',[1 2 3],2);",
            "y=wthresh([1 2],'x',0.5);",
            "y=wthresh([1 2],'s',-1);",
            "y=thselect([1 2],'nosuch');",
            "y=dwtmode('nosuch');",
            "y=wden([1 2 3 4],'nosuch','s','one',1,'haar');",
            "y=wden([1 2 3 4],'sqtwolog','s','nosuch',1,'haar');",
            "y=wdencmp('nosuch',[1 2 3 4],'haar',1,0.5,'s',1);",
            "y=wpdec([1 2 3 4],-1,'haar');",
            "t=wpdec([1 2 3 4],2,'haar');y=wpcoef(t,99);",
            "y=modwt([1 2 3 4],'haar',0);",
            "y=wcodemat([1 2;3 4],1);",
            "y=wentropy([1 2],'nosuch');",
            "y=dwt2([1 2;3 4],'nosuch');",
            "[a,h,v,d]=dwt2([1 2;3 4],'haar');"
            "y=idwt2(a,h,v,[1 2],'haar');",
        ]
        for src in bad:
            cmp_err("invalid", src[:40], src)
        # restore mode in case a bad dwtmode set it
        try:
            run("dwtmode('sym');")
        except Exception:
            pass

        # unbuilt documented names: exist must be 5 in MATLAB
        src = "".join(f"a{i}=exist('{n}');"
                      for i, n in enumerate(UNBUILT))
        try:
            e = run(src)
            oks = [e[f"a{i}"][0, 0] == 5
                   for i in range(len(UNBUILT))]
        except Exception:
            oks = [False] * len(UNBUILT)
        record("unbuilt_exist", oks, f"seed{seed}",
               new_name=False)

        # other wavelet families are valid MATLAB, unsupported here
        for wname in ("db3", "sym4", "coif1", "bior3.5"):
            x = rng.normal(size=16)
            src = f"[a,d]=dwt({lit(x)},'{wname}');"
            # expected: success with some coefficients; count
            # shape elements only (values unknown to reference)
            try:
                e = run(src)
                oks = [e["a"].size > 0, e["d"].size > 0]
            except Exception:
                oks = [False, False]
            record("families", oks, wname, new_name=False)
            src = f"[a,b,c,d]=wfilters('{wname}');"
            try:
                e = run(src)
                oks = [e["a"].size > 0]
            except Exception:
                oks = [False]
            record("families", oks, wname + "wf", new_name=False)

        # dwtmode must affect dwt (documented): zpd extension
        x = rng.normal(size=9)
        lod, hid, _, _ = filters("haar")
        cnt = (9 + 1) // 2
        def zext(i):
            return x[i] if 0 <= i < len(x) else 0.0
        ca = np.array([sum(lod[m] * zext(2 * k + 1 - m)
                           for m in range(2))
                       for k in range(cnt)])
        src = (f"dwtmode('zpd');[a,d]=dwt({lit(x)},'haar');"
               f"dwtmode('sym');")
        cmp_arr("dwtmode_effect", "zpd", src, "a", ca,
                new_name=False)
        try:
            run("dwtmode('sym');")
        except Exception:
            pass

    total_cases = sum(v[0] for v in STATS.values())
    total_elem = sum(v[1] for v in STATS.values())
    total_bad = sum(v[2] for v in STATS.values())
    print(f"seeds={SEEDS} cases={total_cases} "
          f"elements={total_elem} mismatched={total_bad}")
    print(f"new-name passing elements={NEW_PASS[0]}")
    for section in sorted(STATS):
        c, e, b = STATS[section]
        print(f"  {section}: cases={c} elements={e} bad={b}")
    for section, label, bad, tot in EXAMPLES:
        print(f"  ex {section} {label}: {bad}/{tot} bad")


if __name__ == "__main__":
    main()
