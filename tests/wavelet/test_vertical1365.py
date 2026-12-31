#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1365 guard: wavedec/waverec vertical depth (Lane 2).

Gap from notes/wavelet/vertical1358-fa.md: wavedec/waverec had
their own internal path that rejected sym6/coif3 (and every other
name wfilters/dwt already had: sym2/3/5..10, coif2, db21..24)
and produced wrong coefficients under dwtmode 'asymw'
(measured before the fix: max |wavedec - iterated dwt| = 4.13
for db2, 25.06 for bior2.2, n=64/16; round-trip still exact,
so only a coefficient oracle sees it).

Oracle: brute-force documented filter bank.  Analysis step
cA(k) = sum_i Lo_D(lf-i) * x_ext(2k-lf+1+i), i=0..lf-1
(1-based positions), i.e.
kernel reverse(Lo_D)/reverse(Hi_D) over the segment, with the
documented dwtmode extensions written as their recursive
definitions (half-point sym/asym, whole-point symw/asymw with
affine reflection 2*edge - reflected, zpd, ppd/per, sp0/sp1).
Synthesis: upsample + convolve with Lo_R/Hi_R, crop at lf-2.
Filter coefficients come from wfilters (the coefficient source
already verified in step 1351/1358); the oracle checks the
decomposition/reconstruction mathematics, not the coefficients.
Constant-signal cases anchor sum(Lo_D)=sqrt(2), sum(Hi_D)=0
independently.  Run directly for counts.
"""
import unittest

import numpy as np

import mr

RNG = np.random.default_rng(13651365)
CASES = []  # (section, name, src, expected, tol)
SQ2 = np.sqrt(2.0)


def fmt(a):
    a = np.asarray(a, dtype=float).ravel()
    return "[" + " ".join(repr(float(v)) for v in a) + "]"


def add(sec, name, src, expected, tol=1e-9):
    CASES.append((sec, name, src, np.asarray(expected, dtype=float), tol))


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def filters(wname):
    f = run(f"[a,b,c,d]=wfilters('{wname}'); y=[a;b;c;d]")
    return f[0], f[1], f[2], f[3]


def ext_val(x, p, mode):
    """x_ext at 1-based position p, recursive documented forms."""
    n = len(x)
    if 1 <= p <= n:
        return x[p - 1]
    if mode == "zpd":
        return 0.0
    if mode in ("ppd", "per"):
        return x[(p - 1) % n]
    if mode == "sp0":
        return x[0] if p < 1 else x[-1]
    if mode == "sp1":
        if p < 1:
            return x[0] + (p - 1) * (x[1] - x[0])
        return x[-1] + (p - n) * (x[-1] - x[-2])
    if mode in ("sym", "symh"):  # half-point
        return ext_val(x, 1 - p if p < 1 else 2 * n + 1 - p, mode)
    if mode == "symw":  # whole-point
        return ext_val(x, 2 - p if p < 1 else 2 * n - p, mode)
    if mode in ("asym", "asymh"):  # antisymmetric half-point
        return -ext_val(x, 1 - p if p < 1 else 2 * n + 1 - p, mode)
    if mode == "asymw":  # antisymmetric whole-point
        if p < 1:
            return 2 * x[0] - ext_val(x, 2 - p, mode)
        return 2 * x[-1] - ext_val(x, 2 * n - p, mode)
    raise ValueError(mode)


def dwt_oracle(x, lo_d, hi_d, mode="sym"):
    lf, n = len(lo_d), len(x)
    if mode == "per":
        xp = x if n % 2 == 0 else np.concatenate([x, [x[-1]]])
        m = len(xp) // 2
        seg = np.array([[xp[(2 * k - lf + 2 + i) % len(xp)]
                         for i in range(lf)] for k in range(m)])
    else:
        m = (n + lf - 1) // 2
        seg = np.array([[ext_val(x, 2 * k - lf + 1 + i, mode)
                         for i in range(lf)] for k in range(1, m + 1)])
    return seg @ lo_d[::-1], seg @ hi_d[::-1]


def wavedec_oracle(x, lev, wname, mode="sym"):
    lo_d, hi_d, _, _ = filters(wname)
    details, a = [], np.asarray(x, float)
    for _ in range(lev):
        a, d = dwt_oracle(a, lo_d, hi_d, mode)
        details.append(d)
    c = np.concatenate([a] + details[::-1])
    ell = [len(a)] + [len(d) for d in details[::-1]] + [len(x)]
    return c, ell, a, details


def sig(n):
    return RNG.standard_normal(n).round(3)


# ---------------------------------------------------------------- V01
# wavedec coefficients + bookkeeping for names the internal path
# rejected (sym2/3/5..10, coif2/3, db21..24), sym mode.
for t, (wname, n, lev) in enumerate((
        ("sym6", 64, 2), ("sym6", 64, 3), ("coif3", 64, 2),
        ("sym2", 32, 3), ("sym3", 48, 2), ("sym5", 64, 2),
        ("sym10", 100, 2), ("coif2", 64, 3), ("db21", 128, 2),
        ("db24", 128, 1), ("sym6", 63, 2), ("coif3", 50, 2))):
    x = sig(n)
    c, ell, _, _ = wavedec_oracle(x, lev, wname)
    add("V01", f"wavedec-{wname}-{t}",
        f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        "y=[c l]", [np.concatenate([c, ell])], 1e-8)
    add("V01", f"waverec-roundtrip-{wname}-{t}",
        f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        f"y=waverec(c,l,'{wname}')", [x], 1e-8)

# waverec name form on oracle-built c,l (not via wavedec).
for t, (wname, n, lev) in enumerate((("sym6", 64, 2),
                                     ("coif3", 64, 2),
                                     ("db22", 128, 2))):
    x = sig(n)
    c, ell, _, _ = wavedec_oracle(x, lev, wname)
    add("V01", f"waverec-oracle-cl-{wname}-{t}",
        f"dwtmode('sym'); y=waverec({fmt(c)},{fmt(ell)},'{wname}')",
        [x], 1e-8)

# Constant signal anchors: approx 3*sqrt(2), detail 0 (sym/asymw).
for wname, lf in (("sym6", 12), ("coif3", 18), ("sym10", 20)):
    m = (64 + lf - 1) // 2
    add("V01", f"wavedec-const-{wname}",
        f"dwtmode('sym'); [c,l]=wavedec(3*ones(1,64),1,'{wname}'); y=c",
        [np.concatenate([np.full(m, 3 * SQ2), np.zeros(m)])], 1e-8)

# ---------------------------------------------------------------- V02
# asymw coefficients (the internal path was wrong here for every
# wavelet, core names and vector filters included).
for t, (wname, n, lev) in enumerate((
        ("db2", 64, 2), ("sym6", 64, 2), ("coif3", 64, 2),
        ("bior2.2", 32, 2), ("haar", 32, 3), ("sym4", 64, 3),
        ("db4", 63, 2), ("sym6", 16, 2), ("coif1", 40, 3))):
    x = sig(n)
    c, ell, _, _ = wavedec_oracle(x, lev, wname, "asymw")
    add("V02", f"wavedec-asymw-{wname}-{t}",
        f"dwtmode('asymw'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        "y=[c l]", [np.concatenate([c, ell])], 1e-8)
    add("V02", f"waverec-asymw-roundtrip-{wname}-{t}",
        f"dwtmode('asymw'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        f"y=waverec(c,l,'{wname}')", [x], 1e-8)

x = sig(48)
c, ell, _, _ = wavedec_oracle(x, 2, "db2", "asymw")
add("V02", "wavedec-asymw-vector-filters",
    f"dwtmode('asymw'); [lod,hid]=wfilters('db2'); "
    f"[c,l]=wavedec({fmt(x)},2,lod,hid); y=[c l]",
    [np.concatenate([c, ell])], 1e-9)
add("V02", "wavedec-asymw-const-sym6",
    "dwtmode('asymw'); [c,l]=wavedec(3*ones(1,64),1,'sym6'); y=c",
    [np.concatenate([np.full(37, 3 * SQ2), np.zeros(37)])], 1e-8)

# ---------------------------------------------------------------- V03
# Other extension modes with the new names, incl. per odd length.
for mode in ("zpd", "asym", "symw", "ppd", "sp0", "sp1", "per"):
    x = sig(64)
    c, ell, _, _ = wavedec_oracle(x, 2, "sym6", mode)
    add("V03", f"wavedec-sym6-{mode}",
        f"dwtmode('{mode}'); [c,l]=wavedec({fmt(x)},2,'sym6'); "
        "y=[c l]", [np.concatenate([c, ell])], 1e-8)
    add("V03", f"waverec-sym6-{mode}-roundtrip",
        f"dwtmode('{mode}'); [c,l]=wavedec({fmt(x)},2,'sym6'); "
        "y=waverec(c,l,'sym6')", [x], 1e-8)
x = sig(63)
c, ell, _, _ = wavedec_oracle(x, 2, "coif3", "per")
add("V03", "wavedec-coif3-per-odd",
    f"dwtmode('per'); [c,l]=wavedec({fmt(x)},2,'coif3'); y=[c l]",
    [np.concatenate([c, ell])], 1e-8)
add("V03", "waverec-coif3-per-odd-roundtrip",
    f"dwtmode('per'); [c,l]=wavedec({fmt(x)},2,'coif3'); "
    "y=waverec(c,l,'coif3')", [x], 1e-8)

# ---------------------------------------------------------------- V04
# Shapes, single output, detcoef on a new-name decomposition,
# and delegate-path regression (core names, sym mode unchanged).
x = sig(64)
c, ell, a, details = wavedec_oracle(x, 2, "sym6")
add("V04", "wavedec-sym6-column-input",
    f"dwtmode('sym'); [c,l]=wavedec({fmt(x)}',2,'sym6'); "
    "y=[size(c) size(l)]", [[1, len(c), 1, len(ell)]])
add("V04", "wavedec-sym6-single-output",
    f"dwtmode('sym'); y=wavedec({fmt(x)},2,'sym6')", [c], 1e-8)
add("V04", "detcoef-sym6-lev1",
    f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},2,'sym6'); "
    "y=detcoef(c,l,1)", [details[0]], 1e-8)
c2, ell2, _, _ = wavedec_oracle(x, 2, "db2")
add("V04", "wavedec-db2-sym-regression",
    f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},2,'db2'); y=[c l]",
    [np.concatenate([c2, ell2])], 1e-9)
add("V04", "waverec-db2-sym-regression",
    f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},2,'db2'); "
    "y=waverec(c,l,'db2')", [x], 1e-9)

# Error cases must stay errors (checked in the unittest below,
# not counted as value cases): level 0, level above floor(log2 n),
# unknown wavelet, waverec bookkeeping mismatch.
ERRORS = [
    "dwtmode('sym'); [c,l]=wavedec([1 2 3 4 5 6 7 8],0,'sym6'); y=l",
    "dwtmode('sym'); [c,l]=wavedec([1 2 3 4 5 6 7 8],4,'sym6'); y=l",
    "dwtmode('asymw'); [c,l]=wavedec([1 2 3 4 5 6 7 8],0,'db2'); y=l",
    "dwtmode('sym'); [c,l]=wavedec([1 2 3 4 5 6 7 8],1,'xyz'); y=l",
    "dwtmode('sym'); [c,l]=wavedec([1 2 3 4 5 6 7 8],1,'sym45'); y=l",
    "dwtmode('sym'); y=waverec([1 2 3],[1 1 4],'sym6')",
    "dwtmode('sym'); [c,l]=wavedec([1 2;3 4],1,'sym6'); y=l",
]


def evaluate():
    results = []
    for sec, name, src, exp, tol in CASES:
        try:
            got = run(src)
            ok = got.shape == exp.shape and np.allclose(
                got, exp, atol=tol, rtol=max(tol, 1e-9),
                equal_nan=True)
            detail = "" if ok else \
                f"shape {got.shape} want {exp.shape}, " \
                f"maxdiff {np.max(np.abs(got - exp)) if got.shape == exp.shape else float('nan'):.3g}"
        except Exception as e:  # noqa: BLE001 - a case, not a crash
            ok, detail = False, f"ERROR {e}"
        results.append((sec, name, ok, detail, src))
    return results


class TestWaveletVertical1365(unittest.TestCase):
    def test_value_cases(self):
        bad = [f"{s} {n}: {d} :: {src[:100]}"
               for s, n, ok, d, src in evaluate() if not ok]
        self.assertEqual(bad, [])

    def test_error_cases(self):
        for src in ERRORS:
            with self.assertRaises(Exception, msg=src):
                run(src)


if __name__ == "__main__":
    res = evaluate()
    secs = sorted({s for s, *_ in res})
    for s in secs:
        sub = [r for r in res if r[0] == s]
        print(f"{s}: {sum(r[2] for r in sub)}/{len(sub)}")
    print(f"TOTAL: {sum(r[2] for r in res)}/{len(res)}")
    for s, n, ok, d, src in res:
        if not ok:
            print(f"FAIL {s} {n}: {d[:200]}")
