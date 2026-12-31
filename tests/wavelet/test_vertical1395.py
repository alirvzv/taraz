#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1395 guard: coif2/coif3 orientation fixed (Lane 2).

The defect pinned as expectedFailure in step 1387: Taraz Lo_D
for coif2/coif3 was the published rec_lo (reversed), while
haar/db2/db10/sym10/coif1/coif5 matched dec_lo.  Verified in
this step against PyWavelets read as an oracle only (wheel
1.10.0, pywt 1.8.0, not a project dependency): before the fix
max|Lo_D-dec_lo| was 0.87 (coif2) / 0.78 (coif3) and
max|Lo_D-rec_lo| was 1.2e-14 / 7.4e-12; after reversing the
N>=2 branch of coif_lod in ext/compat/ext_compat581.py all
four filters match dec_lo/dec_hi/rec_lo/rec_hi to those same
tolerances, and documented coifwavf('coif2') =
[0.0116 -0.0293 -0.0476 0.2730 ...] holds.  Anchors below are
oracle coefficients read in this step; the rest is defining
properties (centre of mass 4N-1, scaling raw moments (2N)^p
for W=Lo_R/sqrt(2), wavelet vanishing moments, orthogonality)
plus a brute-force filter bank from the documented dwtmode
extensions, so consumer surfaces (dwt/idwt/wavedec/waverec/
dwpt/dwt3/wavedec3) are checked against the definition.
Run directly for counts.
"""
import unittest

import numpy as np

import mr

CASES = []
RNG = np.random.default_rng(13951395)
X = RNG.normal(size=128)


def fmt(a):
    a = np.asarray(a, dtype=float).ravel()
    return "[" + " ".join(repr(float(v)) for v in a) + "]"


def add(name, src, exp, tol=1e-9):
    CASES.append((name, src, np.asarray(exp, dtype=float), tol))


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def filters(wname):
    return [run(f"[a,b,c,d]=wfilters('{wname}'); y={v}").ravel()
            for v in "abcd"]


# --- orientation anchors: oracle dec_lo ends + documented
# coifwavf example (4 dp) ---
add("coif2-lod-ends",
    "[a,b]=wfilters('coif2'); y=[a(1) a(2) a(11) a(12)]",
    [[-0.000720549445520347, -0.0018232088709110323,
      -0.04146493678687178, 0.01638733646320364]], 1e-12)
add("coif3-lod-ends",
    "[a,b]=wfilters('coif3'); y=[a(1) a(2) a(17) a(18)]",
    [[-3.459977319727278e-05, -7.0983302506379e-05,
      0.007782596425672746, -0.003793512864380802]], 1e-10)
add("coif2-coifwavf-documented",
    "y=coifwavf('coif2'); y=y(1:4)",
    [[0.0116, -0.0293, -0.0476, 0.2730]], 5e-5)
add("coif3-coifwavf-head",
    "y=coifwavf('coif3'); y=y(1)",
    [[-0.002682]], 5e-7)
# controls unchanged: coif1/coif5 were already documented-way
add("coif1-anchor",
    "[a,b]=wfilters('coif1'); y=[a(1) a(4)]",
    [[-0.01565572813546454, 0.8525720202116004]], 1e-12)
add("coif5-anchor",
    "[a,b]=wfilters('coif5'); y=[a(1) a(20)]",
    [[-9.604010112767894e-08, 0.7742936228603274]], 1e-15)

# --- defining properties, both orders ---
for n in (2, 3):
    lod, hid, lor, hir = filters(f"coif{n}")
    lf = 6 * n
    k = np.arange(lf, dtype=float)
    add(f"coif{n}-len",
        f"[a,b,c,d]=wfilters('coif{n}'); "
        "y=[numel(a) numel(b) numel(c) numel(d)]",
        [[lf, lf, lf, lf]])
    add(f"coif{n}-sums-norms",
        f"[a,b,c,d]=wfilters('coif{n}'); "
        "y=[sum(a) sum(b) sum(c) sum(d) "
        "sum(a.^2) sum(b.^2) sum(c.^2) sum(d.^2)]",
        [[np.sqrt(2), 0, np.sqrt(2), 0, 1, 1, 1, 1]], 1e-11)
    # centre of mass of Lo_D is 4N-1 in the documented
    # orientation (was 2N, the reversed branch)
    add(f"coif{n}-com",
        f"[a,b]=wfilters('coif{n}'); k=0:{lf - 1}; "
        "y=sum(k.*a)/sum(a)", [[4 * n - 1]], 1e-9)
    add(f"coif{n}-orth-even-lags",
        f"[a,b]=wfilters('coif{n}'); y=max(abs(["
        + " ".join(f"sum(a(1:end-{2*j}).*a({2*j+1}:end))"
                   for j in range(1, lf // 2)) + "]))",
        [[0]], 1e-11)
    add(f"coif{n}-wavelet-moments",
        f"[a,b]=wfilters('coif{n}'); k=0:{lf - 1}; y=["
        + " ".join(f"sum((k/{lf - 1}).^{p}.*b)"
                   for p in range(2 * n)) + "]",
        [np.zeros(2 * n)], 1e-11)
    # scaling W=Lo_R/sqrt(2): raw moments (2N)^p, p=1..2N-1
    add(f"coif{n}-scaling-moments",
        f"[a,b,c,d]=wfilters('coif{n}'); k=0:{lf - 1}; "
        "w=c/sqrt(2); y=["
        + " ".join(f"sum(k.^{p}.*w)/{(2 * n) ** p}"
                   for p in range(1, 2 * n)) + "]",
        [np.ones(2 * n - 1)], 1e-9)
    add(f"coif{n}-coifwavf-is-lor",
        f"[a,b,c,d]=wfilters('coif{n}'); "
        f"y=max(abs(coifwavf('coif{n}')-c/sqrt(2)))",
        [[0]], 1e-14)
    add(f"coif{n}-quad-relations",
        f"[a,b,c,d]=wfilters('coif{n}'); "
        "y=[max(abs(c-fliplr(a))) max(abs(d-fliplr(b)))]",
        [[0, 0]], 1e-14)


# --- brute-force filter bank (documented dwtmode extensions
# applied to whatever wfilters returns) ---
def ext_val(x, p, mode):
    """x at 1-based position p under the documented mode."""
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
        j, s = p - 1, 1.0
        while j < 0 or j >= n:
            j = -1 - j if j < 0 else 2 * n - 1 - j
            s = -s
        return s * x[j]
    if mode == "asymw":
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


def oracle_dwt(x, lod, hid, mode):
    lf = len(lod)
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
    return seg @ lod[::-1], seg @ hid[::-1]


for n in (2, 3):
    lod, hid, _, _ = filters(f"coif{n}")
    for mode in ("sym", "symw", "asym", "asymw", "zpd", "ppd",
                 "sp0", "sp1", "per"):
        ca, cd = oracle_dwt(X, lod, hid, mode)
        add(f"coif{n}-dwt-{mode}",
            f"dwtmode('{mode}'); [a,b]=dwt({fmt(X)},'coif{n}'); "
            "y=[a b]", [np.concatenate([ca, cd])], 1e-10)
        add(f"coif{n}-roundtrip-{mode}",
            f"dwtmode('{mode}'); x={fmt(X)}; "
            f"[a,b]=dwt(x,'coif{n}'); "
            f"y=max(abs(idwt(a,b,'coif{n}',128)-x))",
            [[0]], 1e-10)
    # wavedec = iterated oracle dwt; waverec inverts it
    cur, details = X, []
    for _ in range(3):
        cur, d = oracle_dwt(cur, lod, hid, "sym")
        details.append(d)
    add(f"coif{n}-wavedec-sym",
        f"dwtmode('sym'); [c,l]=wavedec({fmt(X)},3,'coif{n}'); "
        "y=[c l]",
        [np.concatenate([cur] + details[::-1]
                        + [[len(cur)]
                           + [len(d) for d in details[::-1]]
                           + [128]])], 1e-10)
    for mode in ("sym", "asymw", "per"):
        add(f"coif{n}-wavedec-roundtrip-{mode}",
            f"dwtmode('{mode}'); x={fmt(X)}; "
            f"[c,l]=wavedec(x,3,'coif{n}'); "
            f"y=max(abs(waverec(c,l,'coif{n}')-x))",
            [[0]], 1e-10)
    # name form must equal explicit-filter form on every
    # surface that takes both (581 consumers included)
    add(f"coif{n}-dwt-name-vs-vector",
        f"x={fmt(X)}; [l,h]=wfilters('coif{n}','d'); "
        f"[a1,b1]=dwt(x,'coif{n}'); [a2,b2]=dwt(x,l,h); "
        "y=[max(abs(a1-a2)) max(abs(b1-b2))]", [[0, 0]], 1e-12)
    add(f"coif{n}-dwpt-name-vs-vector",
        f"x={fmt(X)}; [l,h]=wfilters('coif{n}','d'); "
        f"t1=dwpt(x,'coif{n}'); t2=dwpt(x,l,h); "
        "y=double(isequal(t1,t2))", [[1]])
    add(f"coif{n}-dwt3-roundtrip",
        "X=reshape(sin(1:512),8,8,8); "
        f"wt=dwt3(X,'coif{n}'); Y=idwt3(wt); "
        "y=max(abs(Y(:)-X(:)))", [[0]], 1e-10)
    add(f"coif{n}-wavedec3-roundtrip",
        "X=reshape(sin(1:512),8,8,8); "
        f"w=wavedec3(X,2,'coif{n}'); Y=waverec3(w); "
        "y=max(abs(Y(:)-X(:)))", [[0]], 1e-10)

# same per-idwt defect hit every EXTRA_DWT name (step 1358
# idwt ignored the mode); guard two non-coif representatives
for wname in ("sym6", "db21"):
    add(f"{wname}-roundtrip-per",
        f"dwtmode('per'); x={fmt(X)}; "
        f"[a,b]=dwt(x,'{wname}'); "
        f"y=max(abs(idwt(a,b,'{wname}',128)-x))",
        [[0]], 1e-10)

ERRORS = [
    "[a,b]=wfilters('sym45'); y=numel(a)",
    "[a,b]=wfilters('coif4'); y=numel(a)",
    "y=coifwavf('coif4')",
    "[a,b]=wfilters('coif2','x'); y=1",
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


class TestWaveletVertical1395(unittest.TestCase):
    def test_cases(self):
        bad = [f"{n}: {d} :: {s}" for n, ok, d, s in evaluate()
               if not ok]
        self.assertEqual(bad, [])

    def test_errors_stay_errors(self):
        for src in ERRORS:
            with self.assertRaises(mr.EvalError, msg=src):
                run(src)


if __name__ == "__main__":
    res = evaluate()
    print(f"TOTAL: {sum(r[1] for r in res)}/{len(res)}")
    for n, ok, d, s in res:
        if not ok:
            print(f"FAIL {n}: {d[:200]} :: {s[:120]}")
