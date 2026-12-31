#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1387 guard: coif5 closed, sym45 still pinned (Lane 2).

Oracle is not the implementation table: the filter is checked
against its defining properties (length 30, sum sqrt(2), unit
norm, zero even-lag autocorrelation, wavelet vanishing moments
p=0..9, scaling raw moments 10^p about index 0 for
W=Lo_R/sqrt(2)), two anchor coefficients read from PyWavelets
in this step (Lo_D(1), Lo_D(20)), and a brute-force filter
bank built from the documented dwtmode extensions applied to
whatever wfilters returns (so dwt/idwt/wavedec/waverec are
checked against the definition, not against themselves).
sym45 and coif4 must stay named errors; the coif2 orientation
defect found in this step was pinned as expectedFailure and
fixed in step 1395 (documented coifwavf('coif2') starts
0.0116 -0.0293 ...).
Run directly for counts.
"""
import unittest

import numpy as np

import mr

CASES = []
RNG = np.random.default_rng(13871387)
X = RNG.normal(size=128)


def fmt(a):
    a = np.asarray(a, dtype=float).ravel()
    return "[" + " ".join(repr(float(v)) for v in a) + "]"


def add(name, src, exp, tol=1e-9):
    CASES.append((name, src, np.asarray(exp, dtype=float), tol))


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def filters():
    got = []
    for var in "abcd":
        got.append(run(
            f"[a,b,c,d]=wfilters('coif5'); y={var}").ravel())
    return got  # LoD HiD LoR HiR


LOD, HID, LOR, HIR = filters()
K = np.arange(30, dtype=float)

# --- defining properties of the coif5 filter ---
add("len", "[a,b]=wfilters('coif5'); y=[numel(a) numel(b)]",
    [[30, 30]])
add("sums", "[a,b,c,d]=wfilters('coif5'); "
    "y=[sum(a) sum(b) sum(c) sum(d)]",
    [[np.sqrt(2), 0, np.sqrt(2), 0]], 1e-12)
add("norms", "[a,b,c,d]=wfilters('coif5'); "
    "y=[sum(a.^2) sum(b.^2) sum(c.^2) sum(d.^2)]",
    [[1, 1, 1, 1]], 1e-12)
add("anchor-lod", "[a,b]=wfilters('coif5'); y=[a(1) a(20)]",
    [[-9.604010112767894e-08, 0.7742936228603274]], 1e-15)
add("orth-even-lags",
    "[a,b]=wfilters('coif5'); y=max(abs(["
    + " ".join(f"sum(a(1:end-{2*j}).*a({2*j+1}:end))"
               for j in range(1, 15)) + "]))",
    [[0]], 1e-12)
# wavelet vanishing moments p=0..9, scaled by 29^-p
add("wavelet-moments",
    "[a,b]=wfilters('coif5'); k=0:29; y=["
    + " ".join(f"sum((k/29).^{p}.*b)" for p in range(10))
    + "]", [np.zeros(10)], 1e-12)
# scaling W=Lo_R/sqrt(2): raw moments 10^p, p=1..5 (centre 2N)
add("scaling-moments",
    "[a,b,c,d]=wfilters('coif5'); k=0:29; w=c/sqrt(2); y=["
    + " ".join(f"sum(k.^{p}.*w)/10^{p}" for p in range(1, 6))
    + "]", [np.ones(5)], 1e-9)
add("coifwavf", "y=coifwavf('coif5'); "
    "y=[numel(y) sum(y) y(1)]",
    [[30, 1, -0.000212081862067494 / np.sqrt(2)]], 1e-12)
add("wfilters-d-r",
    "[a,b]=wfilters('coif5','d'); [c,d]=wfilters('coif5','r');"
    " y=[a(1) b(1) c(1) d(1)]",
    [[LOD[0], HID[0], LOR[0], HIR[0]]], 1e-15)
add("wmaxlev", "y=wmaxlev(1024,'coif5')", [[5]])

# --- brute-force filter bank oracle (documented extensions) ---
def ext_val(x, p, mode):
    n = len(x)
    if 1 <= p <= n:
        return x[p - 1]
    if mode == "zpd":
        return 0.0
    if mode in ("ppd", "per"):
        return x[(p - 1) % n]
    if mode == "sym":
        r = (p - 1) % (2 * n)
        return x[r if r < n else 2 * n - 1 - r]
    if mode == "symw":
        r = (p - 1) % (2 * n - 2)
        return x[r if r < n else 2 * n - 2 - r]
    if mode == "asym":
        # half-point antisymmetric, folded: f(j)=-f(-1-j) left,
        # f(j)=-f(2n-1-j) right (0-based j)
        j, s = p - 1, 1.0
        while j < 0 or j >= n:
            j = -1 - j if j < 0 else 2 * n - 1 - j
            s = -s
        return s * x[j]
    if mode == "asymw":
        # whole-point affine reflection, folded
        j, s, c = p - 1, 1.0, 0.0
        while j < 0 or j >= n:
            if j < 0:
                c += s * 2 * x[0]
                j = -j
            else:
                c += s * 2 * x[-1]
                j = 2 * n - 2 - j
            s = -s
        return s * x[j] + c
    if mode == "sp0":
        return x[min(max(p, 1), n) - 1]
    if mode == "sp1":
        if p < 1:
            return x[0] + (p - 1) * (x[1] - x[0])
        return x[-1] + (p - n) * (x[-1] - x[-2])
    raise ValueError(mode)


def oracle_dwt(x, mode):
    lf = len(LOD)
    if mode == "per":
        xp = x if len(x) % 2 == 0 else np.append(x, x[-1])
        cnt = len(xp) // 2
        seg = np.array([[xp[(2 * i - lf + 2 + j) % len(xp)]
                         for j in range(lf)]
                        for i in range(cnt)])
    else:
        cnt = (len(x) + lf - 1) // 2
        seg = np.array([[ext_val(x, 2 * i - lf + 3 + j, mode)
                         for j in range(lf)]
                        for i in range(cnt)])
    return seg @ LOD[::-1], seg @ HID[::-1]


for mode in ("sym", "symw", "asym", "asymw", "zpd", "ppd",
             "sp0", "sp1", "per"):
    ca, cd = oracle_dwt(X, mode)
    add(f"dwt-{mode}",
        f"dwtmode('{mode}'); [a,b]=dwt({fmt(X)},'coif5'); "
        "y=[a b]", [np.concatenate([ca, cd])], 1e-10)
    add(f"roundtrip-{mode}",
        f"dwtmode('{mode}'); x={fmt(X)}; "
        "[a,b]=dwt(x,'coif5'); "
        "y=max(abs(idwt(a,b,'coif5',128)-x))", [[0]], 1e-10)

add("dwt-const",
    "dwtmode('sym'); [a,b]=dwt(3*ones(1,12),'coif5'); y=[a b]",
    [np.concatenate([np.full(20, 3 * np.sqrt(2)),
                     np.zeros(20)])], 1e-9)
add("dwt-matrix-size",
    "dwtmode('sym'); [a,b]=dwt(ones(64,2),'coif5'); "
    "y=[size(a) size(b)]", [[46, 2, 46, 2]])
add("idwt-length",
    "y=numel(idwt(ones(1,46),ones(1,46),'coif5',64))", [[64]])

# wavedec = iterated oracle dwt; waverec inverts it
cur, details = X, []
for _ in range(3):
    cur, d = oracle_dwt(cur, "sym")
    details.append(d)
add("wavedec-sym",
    f"dwtmode('sym'); [c,l]=wavedec({fmt(X)},3,'coif5'); "
    "y=[c l]",
    [np.concatenate([cur] + details[::-1]
                    + [[len(cur)] + [len(d)
                                     for d in details[::-1]]
                       + [128]])], 1e-10)
for mode in ("sym", "asymw", "per"):
    add(f"wavedec-roundtrip-{mode}",
        f"dwtmode('{mode}'); x={fmt(X)}; "
        "[c,l]=wavedec(x,3,'coif5'); "
        "y=max(abs(waverec(c,l,'coif5')-x))", [[0]], 1e-10)
add("dwpt-name-vs-vector",
    f"x={fmt(X)}; [l,h]=wfilters('coif5','d'); "
    "t1=dwpt(x,'coif5'); t2=dwpt(x,l,h); "
    "y=numel(t1)-numel(t2)", [[0]])

ERRORS = [
    "[a,b]=wfilters('sym45'); y=numel(a)",
    "[a,b]=wfilters('coif4'); y=numel(a)",
    "dwtmode('sym'); [c,l]=wavedec([1 2 3 4],3,'coif5'); y=l",
    "dwtmode('sym'); y=waverec([1 2 3],[1 1 4],'coif5')",
    "[a,b]=wfilters('coif5','x'); y=1",
]


def evaluate():
    results = []
    for name, src, exp, tol in CASES:
        try:
            got = run(src)
            ok = got.shape == exp.shape and np.allclose(
                got, exp, atol=tol, rtol=max(tol, 1e-9))
            detail = "" if ok else \
                f"shape {got.shape} want {exp.shape}"
        except Exception as e:  # noqa: BLE001
            ok, detail = False, f"ERROR {e}"
        results.append((name, ok, detail, src))
    return results


class TestWaveletVertical1387(unittest.TestCase):
    def test_cases(self):
        bad = [f"{n}: {d} :: {s}" for n, ok, d, s in evaluate()
               if not ok]
        self.assertEqual(bad, [])

    def test_errors_stay_errors(self):
        for src in ERRORS:
            with self.assertRaises(mr.EvalError, msg=src):
                run(src)

    def test_pin_coif2_orientation(self):
        # documented coifwavf('coif2') = [0.0116 -0.0293 ...];
        # reversed-filter defect found step 1387, fixed step
        # 1395 (guard: tests/wavelet/test_vertical1395.py)
        got = run("y=coifwavf('coif2'); y=y(1:2)")
        self.assertTrue(np.allclose(
            got, [[0.0116, -0.0293]], atol=5e-5))


if __name__ == "__main__":
    res = evaluate()
    print(f"TOTAL: {sum(r[1] for r in res)}/{len(res)}")
    for n, ok, d, s in res:
        if not ok:
            print(f"FAIL {n}: {d[:200]} :: {s[:120]}")
