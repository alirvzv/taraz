#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1351 guard: Wavelet Toolbox vertical depth (Lane 2).

Differential battery vs brute-force / closed-form oracles written from
the documented MATLAB semantics: analysis filter bank
cA(k)=sum_i Lo_R(i)*x_ext(2k-lf+1+i), cD(k)=sum_i Hi_R(i)*x_ext(...)
with the documented dwtmode extensions (sym half-point, symw/asym/
asymw whole/half-point, zpd, ppd, sp0/sp1 smooth, per periodization
on even lengths), synthesis by upsample+convolve with Lo_R/Hi_R
cropped at lf-2, MODWT circular filter bank with filters scaled by
1/sqrt(2) (g=Lo_R/sqrt(2), h=Hi_R/sqrt(2), stride 2^(j-1)),
wthresh soft/hard formulas, wnoisest median(|cD|)/0.6745,
wmaxlev floor(log2(n/(lf-1))), qmf/orthfilt filter relations,
wextend extension values.  No Octave on this VM and no PyWavelets,
so oracles are brute force / closed form only; no Octave claim.
dwtmode persists across run_source calls in one process, so every
mode-dependent case sets the mode explicitly.  Step 1358 closed D01/D03 and most of D02 in
ext/wavelet/ext_compat_wavelet1358.py (215/217); step 1387
closed coif5 (216/217), sym45 remains pinned.  Run directly
for counts.
"""
import unittest

import numpy as np

import mr

RNG = np.random.default_rng(13511351)
CASES = []  # (section, name, src, expected, tol)
SQ2 = np.sqrt(2.0)
S = 1.0 / SQ2
FILT = {
    "haar": (np.array([S, S]), np.array([-S, S])),
    "db2": (np.array([-0.12940952255126037, 0.2241438680420134,
                      0.8365163037378079, 0.48296291314453416]),
            np.array([-0.48296291314453416, 0.8365163037378079,
                      -0.2241438680420134, -0.12940952255126037])),
    "bior2.2": (np.array([-0.17677669529663687, 0.3535533905932738,
                          1.0606601717798212, 0.3535533905932738,
                          -0.17677669529663687, 0.0]),
                np.array([0.0, 0.0, 0.3535533905932738,
                          -0.7071067811865476, 0.3535533905932738, 0.0])),
}
BIOR_R = (np.array([0.0, 0.0, 0.3535533905932738, 0.7071067811865476,
                    0.3535533905932738, 0.0]),
          np.array([0.17677669529663687, 0.3535533905932738,
                    -1.0606601717798212, 0.3535533905932738,
                    0.17677669529663687, 0.0]))


def fmt(a):
    a = np.asarray(a, dtype=float).ravel()
    return "[" + " ".join(repr(float(v)) for v in a) + "]"


def add(sec, name, src, expected, tol=1e-9):
    CASES.append((sec, name, src, np.asarray(expected, dtype=float), tol))


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def ext_val(x, p, mode):
    """x_ext at 1-based position p under documented dwtmode extension."""
    n = len(x)
    if 1 <= p <= n:
        return x[p - 1]
    if mode == "zpd":
        return 0.0
    if mode in ("ppd", "per"):
        return x[(p - 1) % n]
    if mode == "sym":  # half-point
        r = (p - 1) % (2 * n)
        return x[r if r < n else 2 * n - 1 - r]
    if mode == "symw":  # whole-point
        r = (p - 1) % (2 * n - 2)
        return x[r if r < n else 2 * n - 2 - r]
    if mode == "asym":  # antisymmetric half-point: -reflected
        r = (p - 1) % (2 * n)
        idx = r if r < n else 2 * n - 1 - r
        return -x[idx]
    if mode == "asymw":  # antisymmetric whole-point
        if p < 1:
            return 2 * x[0] - ext_val(x, 2 - p, "symw")
        return 2 * x[-1] - ext_val(x, 2 * n - p, "symw")
    if mode == "sp0":
        return x[0] if p < 1 else x[-1]
    if mode == "sp1":
        if p < 1:
            return x[0] + (p - 1) * (x[1] - x[0])
        return x[-1] + (p - n) * (x[-1] - x[-2])
    raise ValueError(mode)


def dwt_oracle(x, wname, mode="sym"):
    lo_d, hi_d = FILT[wname]
    lo_r = lo_d[::-1] if wname != "bior2.2" else BIOR_R[0]
    hi_r = hi_d[::-1] if wname != "bior2.2" else BIOR_R[1]
    lf, n = len(lo_d), len(x)
    m = n // 2 if mode == "per" else (n + lf - 1) // 2
    ca = np.empty(m)
    cd = np.empty(m)
    for k in range(1, m + 1):
        seg = np.array([ext_val(x, 2 * k - lf + 1 + i, mode)
                        for i in range(lf)])
        ca[k - 1] = lo_r @ seg
        cd[k - 1] = hi_r @ seg
    return ca, cd


def idwt_oracle(ca, cd, wname, m=None):
    lo_d, hi_d = FILT[wname]
    if wname == "bior2.2":
        lo_r, hi_r = BIOR_R
    else:
        lo_r, hi_r = lo_d[::-1], hi_d[::-1]
    lf = len(lo_d)
    up_a = np.zeros(2 * len(ca))
    up_a[::2] = ca
    up_d = np.zeros(2 * len(cd))
    up_d[::2] = cd
    full = np.convolve(up_a, lo_r) + np.convolve(up_d, hi_r)
    if m is None:
        m = 2 * len(ca) - lf + 2
    seg = full[lf - 2:lf - 2 + m]
    if len(seg) < m:
        seg = np.concatenate([seg, np.zeros(m - len(seg))])
    return seg


def wavedec_oracle(x, lev, wname):
    details, a = [], np.asarray(x, float)
    for _ in range(lev):
        a, d = dwt_oracle(a, wname, "sym")
        details.append(d)
    c = np.concatenate([a] + details[::-1])
    ell = [len(a)] + [len(d) for d in details[::-1]] + [len(x)]
    return c, ell, a, details


def sig(n):
    return RNG.standard_normal(n).round(3)


# ---------------------------------------------------------------- W01
# wfilters exact (haar/db2/bior2.2) + documented orthogonality
# properties for longer families (sum Lo_D=sqrt(2), sum Hi_D=0,
# unit norm, shift-by-2 orthogonality, Lo_R=wrev(Lo_D),
# Hi_R=wrev(Hi_D), Hi_D=-qmf(Lo_D)).
for wname in ("haar", "db2"):
    lo_d, hi_d = FILT[wname]
    add("W01", f"wfilters-{wname}-LoD",
        f"[a,b,c,d]=wfilters('{wname}'); y=a", [lo_d])
    add("W01", f"wfilters-{wname}-HiD",
        f"[a,b,c,d]=wfilters('{wname}'); y=b", [hi_d])
    add("W01", f"wfilters-{wname}-LoR",
        f"[a,b,c,d]=wfilters('{wname}'); y=c", [lo_d[::-1]])
    add("W01", f"wfilters-{wname}-HiR",
        f"[a,b,c,d]=wfilters('{wname}'); y=d", [hi_d[::-1]])
add("W01", "biorfilt-bior2.2-LoD",
    "[a,b,c,d]=biorfilt('bior2.2'); y=a", [FILT["bior2.2"][0]])
add("W01", "biorfilt-bior2.2-HiD",
    "[a,b,c,d]=biorfilt('bior2.2'); y=b", [FILT["bior2.2"][1]])
add("W01", "biorfilt-bior2.2-LoR",
    "[a,b,c,d]=biorfilt('bior2.2'); y=c", [BIOR_R[0]])
add("W01", "biorfilt-bior2.2-HiR",
    "[a,b,c,d]=biorfilt('bior2.2'); y=d", [BIOR_R[1]])
for wname, lf in (("db3", 6), ("db4", 8), ("db6", 12), ("db10", 20),
                  ("sym4", 8), ("sym6", 12), ("coif1", 6), ("coif3", 18)):
    add("W01", f"wfilters-{wname}-props",
        f"[a,b,c,d]=wfilters('{wname}'); "
        "y=[numel(a) sum(a) sum(b) sum(a.^2) sum(b.^2) "
        "sum(a(1:end-2).*a(3:end)) sum(b(1:end-2).*b(3:end))]",
        [[lf, SQ2, 0, 1, 1, 0, 0]], 1e-9)
    add("W01", f"wfilters-{wname}-wrev",
        f"[a,b,c,d]=wfilters('{wname}'); "
        "y=[c-fliplr(a) d-fliplr(b)]", [np.zeros(2 * lf)], 1e-12)
    add("W01", f"wfilters-{wname}-qmfrel",
        f"[a,b,c,d]=wfilters('{wname}'); y=b+qmf(a)",
        [np.zeros(lf)], 1e-12)

# ---------------------------------------------------------------- W02
# dwt exact vs filter-bank oracle, all documented extension modes.
for t, n in enumerate((7, 8, 9, 16, 15)):
    x = sig(n)
    ca, cd = dwt_oracle(x, "haar", "sym")
    add("W02", f"dwt-haar-sym-{t}",
        f"dwtmode('sym'); [a,b]=dwt({fmt(x)},'haar'); y=[a b]",
        [np.concatenate([ca, cd])])
for t, n in enumerate((8, 9, 12, 16, 15, 20)):
    x = sig(n)
    ca, cd = dwt_oracle(x, "db2", "sym")
    add("W02", f"dwt-db2-sym-{t}",
        f"dwtmode('sym'); [a,b]=dwt({fmt(x)},'db2'); y=[a b]",
        [np.concatenate([ca, cd])])
for t, (wname, n) in enumerate((("db2", 8), ("db2", 12), ("db2", 16),
                                ("haar", 8), ("haar", 10))):
    x = sig(n)
    ca, cd = dwt_oracle(x, wname, "per")
    add("W02", f"dwt-{wname}-per-{t}",
        f"dwtmode('per'); [a,b]=dwt({fmt(x)},'{wname}'); y=[a b]",
        [np.concatenate([ca, cd])])
for mode in ("zpd", "symw", "asym", "asymw", "ppd", "sp0", "sp1"):
    x = sig(10)
    ca, cd = dwt_oracle(x, "db2", mode)
    add("W02", f"dwt-db2-{mode}",
        f"dwtmode('{mode}'); [a,b]=dwt({fmt(x)},'db2'); y=[a b]",
        [np.concatenate([ca, cd])])
for mode in ("symw", "asym", "asymw", "sp1"):
    x = sig(9)
    ca, cd = dwt_oracle(x, "haar", mode)
    add("W02", f"dwt-haar-{mode}",
        f"dwtmode('{mode}'); [a,b]=dwt({fmt(x)},'haar'); y=[a b]",
        [np.concatenate([ca, cd])])
x = sig(8)
ca, cd = dwt_oracle(x, "haar", "sym")
add("W02", "dwt-custom-filters",
    f"dwtmode('sym'); [a,b]=dwt({fmt(x)},{fmt(FILT['haar'][0])},"
    f"{fmt(FILT['haar'][1])}); y=[a b]", [np.concatenate([ca, cd])])
add("W02", "dwt-column-vector",
    f"dwtmode('sym'); [a,b]=dwt({fmt(x)}','haar'); "
    "y=[size(a) a' b']",
    [np.concatenate([[len(ca), 1], ca, cd])])
for wname, lf in (("db4", 8), ("sym4", 8), ("coif1", 6), ("db10", 20),
                  ("bior2.2", 6), ("bior3.5", 12)):
    m = (12 + lf - 1) // 2
    add("W02", f"dwt-const-{wname}",
        f"dwtmode('sym'); [a,b]=dwt(3*ones(1,12),'{wname}'); y=[a b]",
        [np.concatenate([np.full(m, 3 * SQ2), np.zeros(m)])], 1e-7)
add("W02", "dwt-db2-ramp-detail-interior",
    "dwtmode('sym'); [a,b]=dwt(1:16,'db2'); y=b(2:end-1)",
    [np.zeros(7)], 1e-12)
for wname, n, lf in (("db4", 20, 8), ("coif1", 20, 6), ("db10", 40, 20),
                     ("bior3.5", 30, 12)):
    add("W02", f"dwt-length-{wname}",
        f"dwtmode('sym'); [a,b]=dwt(randn(1,{n}),'{wname}'); "
        "y=[numel(a) numel(b)]",
        [[(n + lf - 1) // 2] * 2])
add("W02", "dwt-per-odd-length-idwt",
    "dwtmode('per'); [a,b]=dwt([1 2 3 4 5 6 7],'db2'); "
    "y=[numel(a) idwt(a,b,'db2',7)]", [[4, 1, 2, 3, 4, 5, 6, 7]])

# ---------------------------------------------------------------- W03
# idwt / upcoef vs synthesis oracle and round trips.
for t, (wname, n, mode) in enumerate((("haar", 12, "sym"),
                                      ("db2", 12, "sym"),
                                      ("db4", 16, "sym"),
                                      ("bior2.2", 12, "sym"),
                                      ("db2", 12, "per"),
                                      ("haar", 9, "sym"))):
    x = sig(n)
    add("W03", f"idwt-roundtrip-{t}",
        f"dwtmode('{mode}'); [a,b]=dwt({fmt(x)},'{wname}'); "
        f"y=idwt(a,b,'{wname}',{n})", [x], 1e-9)
for t, wname in enumerate(("haar", "db2")):
    ca, cd = sig(5), sig(5)
    add("W03", f"idwt-approx-branch-{t}",
        f"dwtmode('sym'); y=idwt({fmt(ca)},zeros(1,5),'{wname}')",
        [idwt_oracle(ca, np.zeros(5), wname)])
    add("W03", f"idwt-detail-branch-{t}",
        f"dwtmode('sym'); y=idwt(zeros(1,5),{fmt(cd)},'{wname}')",
        [idwt_oracle(np.zeros(5), cd, wname)])
    add("W03", f"upcoef-a-{t}",
        f"dwtmode('sym'); y=upcoef('a',{fmt(ca)},'{wname}',1)",
        [idwt_oracle(ca, np.zeros(5), wname)])
    add("W03", f"upcoef-d-{t}",
        f"dwtmode('sym'); y=upcoef('d',{fmt(cd)},'{wname}',1)",
        [idwt_oracle(np.zeros(5), cd, wname)])
ca = sig(4)
exp = idwt_oracle(idwt_oracle(ca, np.zeros(4), "db2"),
                  np.zeros(len(idwt_oracle(ca, np.zeros(4), "db2"))),
                  "db2")
add("W03", "upcoef-db2-lev2",
    f"dwtmode('sym'); y=upcoef('a',{fmt(ca)},'db2',2)", [exp])
add("W03", "upcoef-length-arg",
    "dwtmode('sym'); y=upcoef('a',[1 2 3],'db2',1,6)",
    [idwt_oracle(np.array([1., 2, 3]), np.zeros(3), "db2", m=6)])
add("W03", "idwt-length-crop",
    "dwtmode('sym'); y=idwt([2.1213203435596424 4.949747468305833],"
    "[-0.7071067811865476 -0.7071067811865476],'haar',3)",
    [[1, 2, 3]], 1e-12)

# ---------------------------------------------------------------- W04
# wavedec structure, waverec, appcoef/detcoef/wrcoef, wthcoef.
for t, (wname, n, lev) in enumerate((("haar", 8, 3), ("db2", 16, 2),
                                     ("db2", 16, 3), ("haar", 20, 2))):
    x = sig(n)
    c, ell, a, details = wavedec_oracle(x, lev, wname)
    add("W04", f"wavedec-structure-{t}",
        f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        "y=[c l]", [np.concatenate([c, ell])])
    add("W04", f"waverec-roundtrip-{t}",
        f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        f"y=waverec(c,l,'{wname}')", [x], 1e-9)
    add("W04", f"appcoef-maxlev-{t}",
        f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        f"y=appcoef(c,l,'{wname}',{lev})", [a])
    add("W04", f"detcoef-lev1-{t}",
        f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        "y=detcoef(c,l,1)", [details[0]])
    # appcoef below max level: inverse approx-branch reconstruction
    # of a_lev up to that level (documented), not the original cA.
    if lev >= 2:
        up = idwt_oracle(a, np.zeros(len(a)), wname, m=ell[2])
        add("W04", f"appcoef-below-max-{t}",
            f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
            f"y=appcoef(c,l,'{wname}',{lev - 1})", [up])
    # wrcoef branches vs zeroed-branch inverse oracle
    lens = ell  # [aL, dL, ..., d1, n]
    sig_len = {lev: lens[0]}
    for j in range(lev, 0, -1):
        sig_len[j - 1] = lens[lev - j + 2] if j > 1 else lens[-1]
    # detail branch at level 1
    cur = np.zeros(len(details[0]))
    cur = idwt_oracle(np.zeros(len(details[0])), details[0], wname,
                      m=n) if lev == 1 else None
    if lev > 1:
        # reconstruct: a=0 at lev, details zero except d1 at last step
        cur_a = np.zeros(len(a))
        for j in range(lev, 0, -1):
            d = details[j - 1] if j == 1 else np.zeros(len(details[j - 1]))
            m_out = sig_len[j - 1]
            cur_a = idwt_oracle(cur_a, d, wname, m=m_out)
        cur = cur_a
    add("W04", f"wrcoef-detail1-{t}",
        f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        f"y=wrcoef('d',c,l,'{wname}',1)", [cur], 1e-9)
    cur_a = a
    for j in range(lev, 0, -1):
        cur_a = idwt_oracle(cur_a, np.zeros(len(details[j - 1])),
                            wname, m=sig_len[j - 1])
    add("W04", f"wrcoef-approx-{t}",
        f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},{lev},'{wname}'); "
        f"y=wrcoef('a',c,l,'{wname}',{lev})", [cur_a], 1e-9)
x = sig(16)
add("W04", "wrcoef-branches-sum",
    f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},2,'db2'); "
    "y=wrcoef('a',c,l,'db2',2)+wrcoef('d',c,l,'db2',2)"
    "+wrcoef('d',c,l,'db2',1)", [x], 1e-9)
c, ell, a, details = wavedec_oracle(x, 2, "db2")
exp = c.copy()
exp[:ell[0]] = 0
add("W04", "wthcoef-a-zeroes-approx",
    f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},2,'db2'); "
    "y=wthcoef('a',c,l)", [exp])
exp = c.copy()
exp[-ell[-2]:] = 0
add("W04", "wthcoef-d-zeroes-detail1",
    f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},2,'db2'); "
    "y=wthcoef('d',c,l,1)", [exp])
exp = c.copy()
for lev, thr in ((1, 0.3), (2, 0.5)):
    start = sum(ell[:2 - lev + 1])
    seg = slice(start, start + ell[2 - lev + 1])
    v = exp[seg]
    exp[seg] = np.sign(v) * np.maximum(np.abs(v) - thr, 0)
add("W04", "wthcoef-t-soft",
    f"dwtmode('sym'); [c,l]=wavedec({fmt(x)},2,'db2'); "
    "y=wthcoef('t',c,l,[1 2],[0.3 0.5],'s')", [exp])

# ---------------------------------------------------------------- W05
# MODWT circular filter bank, imodwt, modwtmra.
def modwt_oracle(x, lev, wname):
    lo_d, hi_d = FILT[wname]
    g = lo_d[::-1] / SQ2
    h = hi_d[::-1] / SQ2
    n = len(x)
    rows, v = [], np.asarray(x, float)
    for j in range(1, lev + 1):
        stride = 2 ** (j - 1)
        w = np.array([sum(h[l] * v[(t - stride * l) % n]
                          for l in range(len(h))) for t in range(n)])
        v = np.array([sum(g[l] * v[(t - stride * l) % n]
                          for l in range(len(g))) for t in range(n)])
        rows.append(w)
    return np.vstack(rows + [v])


for t, (wname, n, lev) in enumerate((("haar", 8, 1), ("haar", 8, 2),
                                     ("haar", 16, 3), ("db2", 8, 1),
                                     ("db2", 16, 2), ("db2", 16, 3))):
    x = sig(n)
    add("W05", f"modwt-{t}",
        f"y=modwt({fmt(x)},'{wname}',{lev})",
        modwt_oracle(x, lev, wname))
    add("W05", f"imodwt-roundtrip-{t}",
        f"w=modwt({fmt(x)},'{wname}',{lev}); y=imodwt(w,'{wname}')",
        [x], 1e-9)
    add("W05", f"modwt-energy-{t}",
        f"w=modwt({fmt(x)},'{wname}',{lev}); "
        "y=sum(sum(w.^2))", [[float(x @ x)]], 1e-8)
x = sig(16)
add("W05", "modwtmra-sum",
    f"w=modwt({fmt(x)},'db2',3); m=modwtmra(w,'db2'); y=sum(m)",
    [x], 1e-9)
add("W05", "modwtmra-means",
    f"w=modwt({fmt(x)},'db2',3); m=modwtmra(w,'db2'); "
    "y=[mean(m(1,:)) mean(m(2,:)) mean(m(3,:)) mean(m(4,:))]",
    [[0, 0, 0, float(np.mean(x))]], 1e-9)
add("W05", "modwt-const",
    "y=modwt(3*ones(1,8),'db2',2)",
    np.vstack([np.zeros((2, 8)), np.full((1, 8), 3.0)]), 1e-12)
add("W05", "modwtmra-const-details",
    "w=modwt(3*ones(1,8),'haar',2); m=modwtmra(w,'haar'); "
    "y=m(1:2,:)", np.zeros((2, 8)), 1e-12)

# ---------------------------------------------------------------- W06
# wthresh / wnoisest / wmaxlev / qmf / orthfilt / wextend.
for t in range(4):
    x = sig(12)
    thr = 0.4 + 0.2 * t
    add("W06", f"wthresh-soft-{t}",
        f"y=wthresh({fmt(x)},'s',{thr})",
        [np.sign(x) * np.maximum(np.abs(x) - thr, 0)])
    add("W06", f"wthresh-hard-{t}",
        f"y=wthresh({fmt(x)},'h',{thr})",
        [np.where(np.abs(x) > thr, x, 0.0)])
add("W06", "wthresh-hard-boundary",
    "y=wthresh([-1.5 1.5 1.5001],'h',1.5)", [[0, 0, 1.5001]])
add("W06", "wthresh-soft-boundary",
    "y=wthresh([-1.5 1.5],'s',1.5)", [[0, 0]])
for t, (cvec, ell, lev) in enumerate((
        (np.array([9., -1, 2, -3, 4]), [1, 4, 8], None),
        (np.array([9., 9, -1, 2, -3, 4, 5, -6]), [2, 2, 4, 8], 1),
        (np.array([9., 9, -1, 2, -3, 4, 5, -6]), [2, 2, 4, 8], 2),
        (np.array([1., 2, -0.5, 0.25, -1.5]), [1, 4, 8], None))):
    d1 = cvec[-ell[-2]:] if lev in (None, 1) else cvec[ell[0]:ell[0] + ell[1]]
    exp = np.median(np.abs(d1)) / 0.6745
    src = f"y=wnoisest({fmt(cvec)},{fmt(ell)}" + \
        (f",{lev})" if lev else ")")
    add("W06", f"wnoisest-{t}", src, [[exp]])
for t, (n, wname, lf) in enumerate(((100, "haar", 2), (100, "db2", 4),
                                    (8, "db2", 4), (7, "haar", 2),
                                    (1, "haar", 2), (1024, "db2", 4),
                                    (3, "db2", 4), (64, "haar", 2))):
    exp = int(np.floor(np.log2(n / (lf - 1)))) if n > lf - 1 else 0
    add("W06", f"wmaxlev-{t}", f"y=wmaxlev({n},'{wname}')", [[exp]])
for t in range(3):
    w = sig(6)
    exp = w[::-1] * np.array([1, -1, 1, -1, 1, -1])
    add("W06", f"qmf-{t}", f"y=qmf({fmt(w)})", [exp])
for t, wname in enumerate(("haar", "db2")):
    lo_d, hi_d = FILT[wname]
    add("W06", f"orthfilt-{t}",
        f"[a,b,c,d]=orthfilt({fmt(lo_d)}); y=[a;b;c;d]",
        np.vstack([lo_d, hi_d, lo_d[::-1], hi_d[::-1]]))
w = sig(6)
b_exp = np.array([(-1) ** (i + 1) * w[5 - i] for i in range(6)])
add("W06", "orthfilt-generic",
    f"[a,b,c,d]=orthfilt({fmt(w)}); y=[a;b;c;d]",
    np.vstack([w, b_exp, w[::-1], b_exp[::-1]]))
x = np.array([1., 2, 4, 7])
for mode in ("sym", "symw", "asymw", "zpd", "ppd", "sp0", "sp1"):
    exp = [ext_val(x, p, mode) for p in range(-1, 7)]
    add("W06", f"wextend-{mode}",
        f"y=wextend('1d','{mode}',{fmt(x)},2)", [exp])
add("W06", "wextend-asym",
    f"y=wextend('1d','asym',{fmt(x)},2)",
    [[ext_val(x, p, "asym") for p in range(-1, 7)]])
add("W06", "wextend-asym-ramp",
    "y=wextend('1d','asym',[1 2 3 4 5],2)",
    [[-2, -1, 1, 2, 3, 4, 5, -5, -4]])
add("W06", "wextend-ar-shape",
    "y=size(wextend('ar','sym',[1 2 3 4],2))", [[5, 4]])
add("W06", "wextend-ac-shape",
    "y=size(wextend('ac','sym',[1;2;3;4],2))", [[4, 5]])

# ---------------------------------------------------------------- W07
# centfrq/scal2frq relation, wavefun, wdenoise, cwt (old syntax).
for t, (scale, wname, delta) in enumerate(((2, "haar", 0.5),
                                           (4, "db2", 0.25),
                                           (1, "morl", 1))):
    add("W07", f"scal2frq-relation-{t}",
        f"y=scal2frq({scale},'{wname}',{delta})"
        f"*({scale}*{delta})-centfrq('{wname}')", [[0]], 1e-12)
add("W07", "wavefun-haar",
    "[p,s,x]=wavefun('haar',2); y=[p;s;x]",
    [[1, 1, 1, 1, 0], [1, 1, -1, -1, 0], [0, .25, .5, .75, 1]])
add("W07", "wavefun-db2-length",
    "[p,s,x]=wavefun('db2',3); y=[numel(p) x(1) x(end)]",
    [[25, 0, 3]])
add("W07", "wavefun-db2-phi-integers",
    "[p,s,x]=wavefun('db2',4); y=[p(x==1) p(x==2)]",
    [[(1 + np.sqrt(3)) / 2, (1 - np.sqrt(3)) / 2]], 1e-9)
add("W07", "wavefun-db2-phi-integral",
    "[p,s,x]=wavefun('db2',6); y=trapz(x,p)", [[1]], 1e-2)
add("W07", "wavefun-db2-psi-integral",
    "[p,s,x]=wavefun('db2',6); y=trapz(x,s)", [[0]], 1e-2)
add("W07", "wdenoise-const",
    "y=wdenoise(3*ones(1,16))", [np.full(16, 3.0)], 1e-12)
add("W07", "wdenoise-const-lev-wavelet",
    "y=wdenoise(-2*ones(1,32),2,'Wavelet','db2')",
    [np.full(32, -2.0)], 1e-9)
x = sig(16)
add("W07", "wdenoise-length",
    f"y=length(wdenoise({fmt(x)}))", [[16]])
add("W07", "wdenoise-haar-pair-mean",
    f"z=wdenoise({fmt(x)},1,'Wavelet','haar'); "
    "y=(z(1:2:end)+z(2:2:end))/2",
    [(x[0::2] + x[1::2]) / 2], 1e-9)
add("W07", "cwt-size",
    "y=size(cwt(sin(2*pi*(0:127)/16),[1 2 4 8 16],'morl'))",
    [[5, 128]])
add("W07", "cwt-linearity",
    f"x={fmt(sig(32))}; y=sum(sum(abs(cwt(2*x,[1 2 4],'morl'))))"
    "/sum(sum(abs(cwt(x,[1 2 4],'morl'))))", [[2]], 1e-9)
add("W07", "cwt-peak-period16",
    "x=sin(2*pi*(0:255)/16); c=cwt(x,1:32,'morl'); "
    "[m,i]=max(sum(abs(c),2)); y=i", [[13]])
add("W07", "cwt-peak-period32",
    "x=sin(2*pi*(0:511)/32); c=cwt(x,1:64,'morl'); "
    "[m,i]=max(sum(abs(c),2)); y=i", [[26]])
add("W07", "cwt-peak-mexh-period16",
    "x=sin(2*pi*(0:255)/16); c=cwt(x,1:32,'mexh'); "
    "[m,i]=max(sum(abs(c),2)); y=i", [[4]])

# ------------------------------------------- step 1358 closures
# D01 closed: centfrq documented grid values (morl 0.8125,
# mexh 0.25; scal2frq(32,'morl',0.01)=2.5391).
add("W07", "centfrq-morl", "y=centfrq('morl')", [[0.8125]], 1e-9)
add("W07", "centfrq-mexh", "y=centfrq('mexh')", [[0.25]], 1e-9)
add("W07", "scal2frq-morl-doc",
    "y=scal2frq(32,'morl',0.01)", [[0.8125 / 0.32]], 1e-9)
add("W07", "scal2frq-mexh-doc",
    "y=scal2frq(4,'mexh',1)", [[0.25 / 4]], 1e-9)
# D02 mostly closed in step 1358: wmaxlev any documented wavelet
# and Lo_D vector, dwt sym6/coif3, wfilters db21.  Step 1387
# closed coif5; still pinned: wfilters sym45 (no verifiable
# coefficient source; PyWavelets caps at sym20).
add("W06", "wmaxlev-db4", "y=wmaxlev(64,'db4')",
    [[int(np.floor(np.log2(64 / 7)))]])
add("W06", "wmaxlev-sym4", "y=wmaxlev(64,'sym4')",
    [[int(np.floor(np.log2(64 / 7)))]])
add("W06", "wmaxlev-coif1", "y=wmaxlev(64,'coif1')",
    [[int(np.floor(np.log2(64 / 5)))]])
add("W06", "wmaxlev-filter-vector",
    f"y=wmaxlev(100,{fmt(FILT['db2'][0])})",
    [[int(np.floor(np.log2(100 / 3)))]])
add("W01", "wfilters-db21",
    "[a,b]=wfilters('db21'); y=numel(a)", [[42]])
add("W01", "pin-wfilters-sym45",
    "[a,b]=wfilters('sym45'); y=numel(a)", [[90]])
add("W02", "dwt-const-sym6",
    "dwtmode('sym'); [a,b]=dwt(3*ones(1,12),'sym6'); y=[a b]",
    [np.concatenate([np.full(11, 3 * SQ2), np.zeros(11)])], 1e-7)
add("W02", "dwt-const-coif3",
    "dwtmode('sym'); [a,b]=dwt(3*ones(1,12),'coif3'); y=[a b]",
    [np.concatenate([np.full(14, 3 * SQ2), np.zeros(14)])], 1e-7)
add("W01", "wfilters-coif5",
    "[a,b]=wfilters('coif5'); y=numel(a)", [[30]])

PINNED = {name: "D02" for _, name, *_ in CASES
          if name.startswith("pin-")}


def evaluate():
    results = []
    for sec, name, src, exp, tol in CASES:
        try:
            got = run(src)
            ok = got.shape == exp.shape and np.allclose(
                got, exp, atol=tol, rtol=max(tol, 1e-9),
                equal_nan=True)
            detail = "" if ok else f"got {got.tolist()} want {exp.tolist()}"
        except Exception as e:  # noqa: BLE001 - a case, not a crash
            ok, detail = False, f"ERROR {e}"
        results.append((sec, name, ok, detail, src))
    return results


class TestWaveletVertical1351(unittest.TestCase):
    def test_green_cases(self):
        bad = [f"{s} {n}: {d} :: {src}"
               for s, n, ok, d, src in evaluate()
               if not ok and n not in PINNED]
        self.assertEqual(bad, [])


    @unittest.expectedFailure
    def test_pinned_d02_coverage(self):
        bad = [n for s, n, ok, d, src in evaluate()
               if PINNED.get(n) == "D02" and not ok]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    res = evaluate()
    secs = sorted({s for s, *_ in res})
    for s in secs:
        sub = [r for r in res if r[0] == s]
        print(f"{s}: {sum(r[2] for r in sub)}/{len(sub)}")
    print(f"TOTAL: {sum(r[2] for r in res)}/{len(res)}")
    for s, n, ok, d, src in res:
        if not ok:
            print(f"FAIL {s} {n}: {d[:220]} :: {src[:120]}")
