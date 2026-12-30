#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1166 differential fuzzer: wavelet family, uncovered forms (Lane 2).

Family choice, with coverage evidence: the wavelet family was fuzzed once,
at step 414, when only five names existed; it is not among the recent
families (control 1159, financial 1153, optimization 1147, image 1140,
geometry 1135, categorical 1130, table 1126, signal 1115, graph 1110,
datetime 1105, sparse 1099, containers 1089, textio 1083, fft 1078,
linalg 1073).  The registry now carries the full documented surface
(dwt/idwt/wavedec/waverec/dwt2/modwt/cwt/wdenoise/filterbanks/...), so
this pass fuzzes the forms step 414 could not assert: extension modes
and periodized reconstruction, the modern cwt syntax, generator length
semantics (wnoise/wfbm), wmaxlev size-vector and wavelet-name forms,
wavelet-family support consistency across dwt/wavefun/scal2frq versus
wfilters, name-value mode forms of dwt2/idwt2/idwt, dyaddown/dyadup
even-odd form, wextend '1'/'2' types, wfilters type matrix, dwtmode
symh/asymh/nodisp, wthcoef 'd' form, detcoef 'cell' form, wdenoise
second output, modwt/imodwt defaults, haart/ihaart orientation,
filterbank methods, and documented names still absent.

Oracle-proven (independent computation in this script): Haar/db2
convolution with half-point symmetric, zero, smooth-0, smooth-1 and
periodic extension windows; periodized energy preservation; soft/hard
thresholding; wentropy shannon/log-energy/threshold/norm/sure closed
forms; thselect sqtwolog/minimaxi closed forms; Haar haart values;
wcodemat row/col/mat coding; dyaddown/dyadup matrix modes; wextend
ar/ac extension values; wfilters orthogonality (sum LoD = sqrt(2),
sum HiD = 0, LoR/HiR reversals); scal2frq 1/(a*delta) scaling law;
round-trip identities (wavedec/waverec, dwt2/idwt2, wavedec2/waverec2,
modwt/imodwt, modwtmra sum, haart/ihaart values); constant-signal
denoising identity; wmaxlev floor(log2(len/(lf-1))) formula.
Doc-assumed (documented MathWorks forms from memory, no live MATLAB on
this machine; labelled as such in the note): existence of the named
functions and wavelet families (sym/coif/fk/dmey), modern cwt syntax
and outputs, wnoise length 2^n, wfbm length 2^lg+1, wmaxlev size
vector, mode name-value forms, even-odd numeric form, wextend '1'/'2'
types and extension values, wfilters type matrix rows, dwtmode
symh/asymh/nodisp, wthcoef 'd' six-input form, detcoef 'cell',
wdenoise second output, modwt(x)/imodwt(w) defaults (sym4), ihaart
orientation preservation, filterbank methods (wavelets,
centerFrequencies, scales, freqz, wt second output).

Not asserted: exact error text, centfrq table values (only the scaling
law), rigrsure/heursure exact thresholds (bounds only), wbmpen/ddencmp
exact values (finite only), cwt coefficient values, wdenoise values on
non-constant signals, asym extension values (round-trip only), class
representation of filterbank objects.
"""
from collections import Counter

import numpy as np

import mr

SEED = 11661166
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)

mr.run_source("dwtmode('sym');")


def fmt(x):
    return "%.17g" % float(x)


def vec(v):
    v = np.asarray(v, dtype=float).ravel()
    return "[" + " ".join(fmt(x) for x in v) + "]"


def val_of(v):
    if isinstance(v, np.ndarray):
        return v
    data = getattr(v, "data", None)
    return data if isinstance(data, list) else v


def run_y(src):
    return val_of(mr.run_source(src).env["y"])


def close(got, want, tol=1e-8):
    try:
        g = np.asarray(got, dtype=complex)
        w = np.asarray(want, dtype=complex)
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
    ELEMENTS += int(np.asarray(want, dtype=complex).size)
    try:
        got = run_y(src)
    except Exception as e:  # noqa: BLE001
        record(cls, src, "ERR " + str(e)[:100], want)
        return None
    if not close(got, want, tol):
        record(cls, src, got.tolist() if isinstance(got, np.ndarray) else got,
               want)
    return got


def check_flag(cls, src, elements=1):
    """src must set y to a scalar flag; 1 means the documented form held."""
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += elements
    try:
        got = run_y(src)
    except Exception as e:  # noqa: BLE001
        record(cls, src, "ERR " + str(e)[:100], "flag=1")
        return None
    if not close(got, [[1.0]], tol=1e-9):
        record(cls, src, got.tolist() if isinstance(got, np.ndarray) else got,
               "flag=1")
    return got


SQ2 = np.sqrt(2.0)
LO = {"db1": np.array([1.0, 1.0]) / SQ2,
      "db2": np.array([-0.12940952255126037, 0.2241438680420134,
                       0.8365163037378079, 0.48296291314453416])}
HI = {k: np.array([-(-1.0) ** j * v[len(v) - 1 - j] for j in range(len(v))])
      for k, v in LO.items()}


def extend(x, mode, idx):
    n = len(x)
    idx = np.asarray(idx)
    if mode == "zpd":
        return np.where((idx >= 0) & (idx < n), x[np.clip(idx, 0, n - 1)], 0.0)
    if mode in ("per", "ppd"):
        return x[idx % n]
    if mode == "sym":  # half-point symmetric
        j = idx % (2 * n)
        j = np.where(j >= n, 2 * n - 1 - j, j)
        return x[j]
    if mode == "sp0":
        return x[np.clip(idx, 0, n - 1)]
    if mode == "sp1":
        y = x[np.clip(idx, 0, n - 1)].astype(float).copy()
        y[idx < 0] = x[0] + idx[idx < 0] * (x[1] - x[0])
        y[idx >= n] = x[-1] + (idx[idx >= n] - n + 1) * (x[-1] - x[-2])
        return y
    raise ValueError(mode)


def dwt_oracle(x, wname, mode):
    lo, hi = LO[wname], HI[wname]
    lf, n = len(lo), len(x)
    if mode == "per":
        m = (n + 1) // 2
        xe = np.concatenate([x, x[:1]]) if n % 2 else x
        idx = (2 * np.arange(m)[:, None] - (lf - 2)
               + np.arange(lf)[None, :]) % len(xe)
        return xe[idx] @ lo[::-1], xe[idx] @ hi[::-1]
    m = (n + lf - 1) // 2
    idx = 2 * np.arange(m)[:, None] - (lf - 2) + np.arange(lf)[None, :]
    xe = extend(x, mode, idx)
    return xe @ lo[::-1], xe @ hi[::-1]


# ------------------------------------------------------------- green core
# A. dwt exact values under extension modes (oracle convolution)
for mode in ("sym", "zpd", "sp0", "sp1", "ppd"):
    for _ in range(40):
        wname = "db1" if rng.random() < 0.5 else "db2"
        n = int(rng.integers(5, 18))
        x = rng.normal(size=n) * 3
        ca, cd = dwt_oracle(x, wname, mode)
        check_num("green",
                  f"[cA,cD]=dwt({vec(x)},'{wname}','mode','{mode}');"
                  " y=[cA cD];",
                  np.concatenate([ca, cd])[None, :], tol=1e-9)
# per mode, even length: exact values + energy preservation
for _ in range(40):
    wname = "db1" if rng.random() < 0.5 else "db2"
    n = int(rng.integers(3, 10)) * 2
    x = rng.normal(size=n) * 3
    ca, cd = dwt_oracle(x, wname, "per")
    check_num("green",
              f"[cA,cD]=dwt({vec(x)},'{wname}','mode','per'); y=[cA cD];",
              np.concatenate([ca, cd])[None, :], tol=1e-9)
for _ in range(20):
    n = int(rng.integers(4, 40))
    x = rng.normal(size=n)
    check_flag("green",
               f"x={vec(x)}; [cA,cD]=dwt(x,'db2','mode','sym');"
               " y=double(length(cA)==floor((length(x)+3)/2)"
               " && length(cD)==length(cA));")

# B. wavedec/waverec/appcoef/detcoef/wrcoef/upcoef/wthcoef forms
for _ in range(60):
    n = int(rng.integers(8, 33))
    lev = int(rng.integers(1, 4))
    wname = ["db1", "db2", "sym4"][int(rng.integers(0, 3))]
    x = rng.normal(size=n) * 2
    check_flag("green",
               f"x={vec(x)}; [c,l]=wavedec(x,{lev},'{wname}');"
               f" xr=waverec(c,l,'{wname}');"
               " y=double(max(abs(xr-x))<1e-8 && l(end)==length(x));",
               elements=n)
for _ in range(40):
    n = int(rng.integers(8, 25))
    x = rng.normal(size=n)
    check_flag("green",
               f"x={vec(x)}; [c,l]=wavedec(x,2,'db1');"
               " a=appcoef(c,l,'db1'); d1=detcoef(c,l,1);"
               " d2=detcoef(c,l,2); ra=wrcoef('a',c,l,'db1',2);"
               " rd=wrcoef('d',c,l,'db1',1);"
               " y=double(length(a)==l(1) && length(d1)==l(3)"
               " && length(d2)==l(2) && length(ra)==length(x)"
               " && length(rd)==length(x)"
               " && max(abs(ra+wrcoef('d',c,l,'db1',2)+rd-x))<1e-8);",
               elements=n)
for _ in range(40):
    n = int(rng.integers(8, 25))
    x = rng.normal(size=n)
    thr = float(rng.uniform(0.1, 1.0))
    check_flag("green",
               f"x={vec(x)}; [c,l]=wavedec(x,2,'db1');"
               " nc=wthcoef('a',c,l);"
               f" tc=wthcoef('t',c,l,2,{fmt(thr)},'s');"
               " y=double(all(nc(1:l(1))==0)"
               " && isequal(nc(l(1)+1:end),c(l(1)+1:end))"
               f" && max(abs(tc(l(1)+1:l(1)+l(2))))"
               f"<=max(max(abs(c(l(1)+1:l(1)+l(2))))-{fmt(thr)},0)+1e-9);",
               elements=n)
for _ in range(20):
    a = rng.normal(size=4)
    check_num("green", f"y=upcoef('a',{vec(a)},'db1',1,7);",
              np.repeat(a, 2)[None, :7] / SQ2, tol=1e-9)

# C. wthresh / wentropy / thselect oracles
for _ in range(80):
    x = rng.normal(size=(3, 4)) * 2
    t = float(rng.uniform(0.1, 2.0))
    if rng.random() < 0.5:
        want = np.sign(x) * np.maximum(np.abs(x) - t, 0)
        sorh = "s"
    else:
        want = np.where(np.abs(x) <= t, 0.0, x)
        sorh = "h"
    xs = "[" + ";".join(" ".join(fmt(v) for v in row) for row in x) + "]"
    check_num("green", f"y=wthresh({xs},'{sorh}',{fmt(t)});", want, tol=1e-9)
for i in range(80):
    x = rng.normal(size=9) * 2
    kind = i % 5
    if kind == 0:
        src, want = f"y=wentropy({vec(x)},'shannon');", \
            -np.sum(x ** 2 * np.log(x ** 2 + (x == 0)))
    elif kind == 1:
        src, want = f"y=wentropy({vec(x)},'log energy');", \
            np.sum(np.log(x ** 2))
    elif kind == 2:
        t = float(rng.uniform(0.2, 2.0))
        src, want = f"y=wentropy({vec(x)},'threshold',{fmt(t)});", \
            float(np.sum(np.abs(x) > t))
    elif kind == 3:
        p = float(rng.uniform(0.5, 3.0))
        src, want = f"y=wentropy({vec(x)},'norm',{fmt(p)});", \
            np.sum(np.abs(x) ** p)
    else:
        t = float(rng.uniform(0.2, 2.0))
        src, want = f"y=wentropy({vec(x)},'sure',{fmt(t)});", \
            float(np.sum(np.abs(x) > t) + np.sum(np.minimum(x ** 2, t ** 2)))
    check_num("green", src, [[want]], tol=1e-8)
for _ in range(40):
    n = int(rng.integers(5, 200))
    x = rng.normal(size=n)
    if rng.random() < 0.5:
        check_num("green", f"y=thselect({vec(x)},'sqtwolog');",
                  [[np.sqrt(2 * np.log(n))]], tol=1e-9)
    else:
        want = 0.0 if n <= 32 else 0.3936 + 0.1829 * np.log(n) / np.log(2)
        check_num("green", f"y=thselect({vec(x)},'minimaxi');",
                  [[want]], tol=1e-8)
for _ in range(40):
    n = int(rng.integers(16, 128))
    x = rng.normal(size=n)
    rule = "rigrsure" if rng.random() < 0.5 else "heursure"
    check_flag("green",
               f"t=thselect({vec(x)},'{rule}');"
               f" y=double(t>=0 && t<=sqrt(2*log({n}))+1e-9);")

# D. modwt / haart / 2-D round-trips and values
for _ in range(60):
    n = int(rng.integers(8, 65))
    lev = int(rng.integers(1, 4))
    wname = ["db1", "db2"][int(rng.integers(0, 2))]
    x = rng.normal(size=n)
    check_flag("green",
               f"x={vec(x)}; w=modwt(x,'{wname}',{lev});"
               f" xr=imodwt(w,'{wname}'); mra=modwtmra(w,'{wname}');"
               f" y=double(max(abs(xr-x))<1e-8 && size(w,1)=={lev + 1}"
               " && size(w,2)==length(x)"
               " && max(abs(sum(mra,1)-x))<1e-8);", elements=n)
for _ in range(20):
    n = int(rng.integers(8, 33))
    x = rng.normal(size=n)
    check_flag("green",
               f"x={vec(x)}; y=double(max(abs(modwtcorr(x,x,'db1')-1))<1e-8);")
for _ in range(40):
    x = rng.normal(size=8) * 3
    want = np.concatenate([[x.sum() / np.sqrt(8)],
                           (x[0::2] - x[1::2]) / SQ2,
                           [(x[0] + x[1] - x[2] - x[3]) / 2,
                            (x[4] + x[5] - x[6] - x[7]) / 2],
                           [(x[:4].sum() - x[4:].sum()) / np.sqrt(8)]])
    check_num("green",
              f"[a,d]=haart({vec(x)}); y=[a d{{1}} d{{2}} d{{3}}];",
              want[None, :], tol=1e-9)
for _ in range(60):
    m, n = int(rng.integers(3, 10)), int(rng.integers(3, 10))
    x = rng.normal(size=(m, n))
    xs = "[" + ";".join(" ".join(fmt(v) for v in row) for row in x) + "]"
    check_flag("green",
               f"x={xs}; [cA,cH,cV,cD]=dwt2(x,'db1');"
               " xr=idwt2(cA,cH,cV,cD,'db1',size(x));"
               " y=double(max(max(abs(xr-x)))<1e-8);", elements=m * n)
for _ in range(40):
    m, n = int(rng.integers(4, 13)), int(rng.integers(4, 13))
    x = rng.normal(size=(m, n))
    xs = "[" + ";".join(" ".join(fmt(v) for v in row) for row in x) + "]"
    check_flag("green",
               f"x={xs}; [c,s]=wavedec2(x,2,'db1'); xr=waverec2(c,s,'db1');"
               " a=appcoef2(c,s,'db1',2); h=detcoef2('h',c,s,1);"
               " y=double(max(max(abs(xr-x)))<1e-8 && isequal(size(a),s(1,:))"
               " && isequal(size(h),s(3,:)));", elements=m * n)

# E. wcodemat / dyad matrix modes / wextend ar-ac / wfilters / scal2frq
for _ in range(40):
    x = rng.normal(size=(3, 4)) * 5
    nb = int(rng.integers(2, 17))
    opt = ["mat", "row", "col"][int(rng.integers(0, 3))]
    x = np.abs(x)  # absol=1 codes absolute values
    if opt == "mat":
        lo, hi = x.min(), x.max()
        want = 1 + np.floor((nb - 1) * (x - lo) / (hi - lo) + 0.5)
    elif opt == "row":
        lo, hi = x.min(1, keepdims=True), x.max(1, keepdims=True)
        want = 1 + np.floor((nb - 1) * (x - lo) / (hi - lo) + 0.5)
    else:
        lo, hi = x.min(0, keepdims=True), x.max(0, keepdims=True)
        want = 1 + np.floor((nb - 1) * (x - lo) / (hi - lo) + 0.5)
    xs = "[" + ";".join(" ".join(fmt(v) for v in row) for row in x) + "]"
    check_num("green", f"y=wcodemat({xs},{nb},'{opt}',1);", want, tol=1e-9)
for _ in range(40):
    x = rng.normal(size=(4, 6))
    xs = "[" + ";".join(" ".join(fmt(v) for v in row) for row in x) + "]"
    kind = int(rng.integers(0, 4))
    if kind == 0:
        check_num("green", f"y=dyaddown({xs},'c');", x[:, 0::2], tol=1e-9)
    elif kind == 1:
        check_num("green", f"y=dyaddown({xs},'r');", x[0::2, :], tol=1e-9)
    elif kind == 2:
        want = np.zeros((4, 12)); want[:, 0::2] = x
        check_num("green", f"y=dyadup({xs},'c');", want, tol=1e-9)
    else:
        want = np.zeros((8, 6)); want[0::2, :] = x
        check_num("green", f"y=dyadup({xs},'r');", want, tol=1e-9)
for _ in range(40):
    x = rng.normal(size=(3, 4))
    xs = "[" + ";".join(" ".join(fmt(v) for v in row) for row in x) + "]"
    mode = ["sym", "zpd", "per", "sp0"][int(rng.integers(0, 4))]
    if rng.random() < 0.5:
        rows = extend(x[:, 0], mode, [-1, 0, 1, 2, 3])  # placeholder shape
        idx = np.array([-1, 0, 1, 2, 3])
        want = np.stack([extend(x[:, j], mode, idx) for j in range(4)], 1)
        check_num("green", f"y=wextend('ar','{mode}',{xs},1);", want,
                  tol=1e-9)
    else:
        idx = np.array([-1, 0, 1, 2, 3, 4])
        want = np.stack([extend(x[i, :], mode, idx) for i in range(3)], 0)
        check_num("green", f"y=wextend('ac','{mode}',{xs},1);", want,
                  tol=1e-9)
for wname in ["db1", "db2", "db3", "db4", "db5", "db6", "db7", "db8",
              "db9", "db10", "sym4", "coif1"]:
    for _ in range(3):
        check_flag("green",
                   f"[LoD,HiD,LoR,HiR]=wfilters('{wname}');"
                   " y=double(abs(sum(LoD)-sqrt(2))<1e-8 && abs(sum(HiD))<1e-8"
                   " && max(abs(LoR-fliplr(LoD)))<1e-8"
                   " && max(abs(HiR-fliplr(HiD)))<1e-8);")
for _ in range(40):
    a = float(rng.uniform(0.5, 8.0))
    delta = float(rng.uniform(0.001, 1.0))
    wname = ["db1", "db2", "sym4", "coif1"][int(rng.integers(0, 4))]
    check_flag("green",
               f"f1=scal2frq({fmt(a)},'{wname}',{fmt(delta)});"
               f" f2=scal2frq({fmt(2 * a)},'{wname}',{fmt(delta)});"
               f" f3=scal2frq({fmt(a)},'{wname}',{fmt(2 * delta)});"
               " y=double(f1>0 && abs(f1/f2-2)<1e-9 && abs(f1/f3-2)<1e-9);")

# F. wdenoise constant identity + options; ddencmp/wdencmp/wbmpen finite
for _ in range(60):
    n = int(rng.integers(8, 65))
    c = float(rng.normal() * 5)
    opts = ["", ",2,'Wavelet','db1'",
            ",2,'Wavelet','db2','DenoisingMethod','Bayes'",
            ",2,'Wavelet','db1','ThresholdRule','Hard'",
            ",'Wavelet','db1','NoiseEstimate','LevelDependent'"][
                int(rng.integers(0, 5))]
    check_num("green", f"y=wdenoise({fmt(c)}*ones(1,{n}){opts});",
              np.full((1, n), c), tol=1e-8)
for _ in range(30):
    n = int(rng.integers(16, 65))
    x = rng.normal(size=n)
    check_flag("green",
               f"x={vec(x)}; [thr,sorh,keepapp]=ddencmp('den','wv',x);"
               " [c,l]=wavedec(x,2,'db1'); pen=wbmpen(c,l,1);"
               " xd=wdencmp('gbl',x,'db1',2,thr,sorh,keepapp);"
               " y=double(isfinite(thr) && isfinite(pen)"
               " && length(xd)==length(x) && all(isfinite(xd)));",
               elements=n)
# dwtmode global behaviour
for _ in range(20):
    n = int(rng.integers(9, 30)) | 1
    x = rng.normal(size=n)
    check_flag("green",
               f"x={vec(x)}; dwtmode('per'); [cA,cD]=dwt(x,'db1');"
               " s=dwtmode('status'); dwtmode('sym');"
               f" y=double(length(cA)=={(n + 1) // 2} && strcmp(s,'per')"
               " && strcmp(dwtmode('status'),'sym'));")
# exist green names
for name in ("dwt idwt wavedec waverec dwt2 idwt2 wavedec2 waverec2 cwt "
             "icwt modwt imodwt wmaxlev dwtmode wfilters wavefun scal2frq "
             "cwtfilterbank dwtfilterbank wdenoise wthresh wthcoef appcoef "
             "detcoef wrcoef upcoef dyaddown dyadup wextend wcodemat "
             "thselect wbmpen wdencmp ddencmp haart ihaart modwtmra "
             "modwtvar modwtcorr wpdec dualtree ewt centfrq").split():
    check_num("green", f"y=exist('{name}');", [[5.0]])

# ------------------------------------------------------- defect classes
# A. periodized dwt then idwt(...,L) for filter length > 2
for _ in range(160):
    wname = ["db2", "db3", "sym4", "coif1", "bior2.2"][int(rng.integers(0, 5))]
    n = int(rng.integers(5, 40))
    x = rng.normal(size=n) * 2
    check_flag("per-idwt-L",
               f"x={vec(x)}; [cA,cD]=dwt(x,'{wname}','mode','per');"
               f" xr=idwt(cA,cD,'{wname}',{n});"
               " y=double(length(xr)==length(x) && max(abs(xr-x))<1e-8);",
               elements=n)
# B. modern cwt syntax
for i in range(150):
    n = [64, 128][int(rng.integers(0, 2))]
    fs = float(rng.choice([100.0, 250.0, 1000.0]))
    fr = float(rng.uniform(2, 40))
    form = i % 5
    sig = f"x=sin(2*pi*{fmt(fr)}*(0:{n - 1})/{fmt(fs)});"
    if form == 0:
        src = sig + f" [wt,f]=cwt(x,{fmt(fs)}); y=double(size(wt,2)=={n}" \
              " && length(f)==size(wt,1) && all(f>0) && f(1)>f(end));"
    elif form == 1:
        src = sig + f" [wt,f,coi]=cwt(x,{fmt(fs)}); y=double(size(wt,2)=={n}" \
              f" && length(coi)=={n} && length(f)==size(wt,1));"
    elif form == 2:
        src = sig + " wt=cwt(x); y=double(size(wt,2)==" + str(n) + ");"
    elif form == 3:
        wv = ["amor", "morse", "bump"][int(rng.integers(0, 3))]
        src = sig + f" [wt,f]=cwt(x,{fmt(fs)},'{wv}');" \
              f" y=double(size(wt,2)=={n} && length(f)==size(wt,1));"
    else:
        src = sig + f" [wt,f]=cwt(x,'amor',{fmt(fs)});" \
              f" y=double(size(wt,2)=={n} && length(f)==size(wt,1));"
    check_flag("cwt-modern", src)
# C. wavelet family support in dwt (round-trip + length formula)
FAM = [("sym2", 4), ("sym3", 6), ("sym5", 10), ("sym8", 16),
       ("coif2", 12), ("coif3", 18), ("coif5", 30), ("fk4", 4),
       ("fk6", 6), ("dmey", 62)]
for _ in range(120):
    wname, lf = FAM[int(rng.integers(0, len(FAM)))]
    n = int(rng.integers(max(32, lf + 4), max(64, lf + 40)))
    x = rng.normal(size=n)
    m = (n + lf - 1) // 2
    check_flag("family-dwt",
               f"x={vec(x)}; [cA,cD]=dwt(x,'{wname}');"
               f" xr=idwt(cA,cD,'{wname}',{n});"
               f" y=double(length(cA)=={m} && max(abs(xr-x))<1e-7);",
               elements=n)
for _ in range(60):
    wname, lf = FAM[int(rng.integers(0, len(FAM)))]
    if rng.random() < 0.5:
        check_flag("family-other",
                   f"[phi,psi,xval]=wavefun('{wname}',2);"
                   " y=double(length(phi)>0 && length(phi)==length(psi)"
                   " && length(phi)==length(xval));")
    else:
        check_flag("family-other",
                   f"f=scal2frq(2,'{wname}',1); y=double(f>0 && f<1);")
# D. wmaxlev size vector / wavelet names / filter-length vector form
WMAX = [("db3", 6), ("db10", 20), ("sym4", 8), ("coif1", 6),
        ("bior2.2", 6), ("db2", 4), ("haar", 2)]
for i in range(150):
    wname, lf = WMAX[int(rng.integers(0, len(WMAX)))]
    form = i % 3
    if form == 0:
        m, n = int(rng.integers(16, 300)), int(rng.integers(16, 300))
        want = max(int(np.floor(np.log2(min(m, n) / (lf - 1)))), 0)
        check_num("wmaxlev", f"y=wmaxlev([{m} {n}],'{wname}');",
                  [[float(want)]])
    elif form == 1:
        n = int(rng.integers(16, 500))
        want = max(int(np.floor(np.log2(n / (lf - 1)))), 0)
        check_num("wmaxlev", f"y=wmaxlev({n},'{wname}');", [[float(want)]])
    else:
        m, n = int(rng.integers(16, 300)), int(rng.integers(16, 300))
        want = max(int(np.floor(np.log2(min(m, n) / (lf - 1)))), 0)
        check_num("wmaxlev", f"y=wmaxlev([{m} {n}],{lf});", [[float(want)]])
# E/F. wnoise / wfbm length semantics
for _ in range(90):
    fun = int(rng.integers(1, 7))
    n = int(rng.integers(3, 11))
    snr = float(rng.uniform(1, 10))
    check_flag("wnoise-length",
               f"[x,xn]=wnoise({fun},{n},{fmt(snr)});"
               f" y=double(isequal(size(x),[1 {2 ** n}])"
               f" && isequal(size(xn),[1 {2 ** n}]) && all(isfinite(xn)));")
for _ in range(60):
    h = float(rng.uniform(0.05, 0.95))
    lg = int(rng.integers(3, 11))
    check_flag("wfbm-length",
               f"x=wfbm({fmt(h)},{lg});"
               f" y=double(isequal(size(x),[1 {2 ** lg + 1}])"
               " && all(isfinite(x)));")
# G. dwt2/idwt2 mode name-value form
for _ in range(90):
    m, n = int(rng.integers(3, 12)), int(rng.integers(3, 12))
    x = rng.normal(size=(m, n))
    xs = "[" + ";".join(" ".join(fmt(v) for v in row) for row in x) + "]"
    mode = ["per", "sym", "zpd"][int(rng.integers(0, 3))]
    wname = ["db1", "db2"][int(rng.integers(0, 2))]
    check_flag("dwt2-mode",
               f"x={xs}; [cA,cH,cV,cD]=dwt2(x,'{wname}','mode','{mode}');"
               f" xr=idwt2(cA,cH,cV,cD,'{wname}',size(x),'mode','{mode}');"
               " y=double(max(max(abs(xr-x)))<1e-8);", elements=m * n)
# H. dyaddown/dyadup even-odd numeric form
for _ in range(90):
    n = int(rng.integers(4, 15))
    x = rng.normal(size=n)
    eo = int(rng.integers(0, 2))
    if rng.random() < 0.5:
        want = x[eo::2]
        check_num("dyad-evenodd", f"y=dyaddown({vec(x)},{eo});",
                  want[None, :], tol=1e-9)
    else:
        want = np.zeros(2 * n)
        want[eo::2] = x
        check_num("dyad-evenodd", f"y=dyadup({vec(x)},{eo});",
                  want[None, :], tol=1e-9)
# I. wextend '1'/'2' types
for _ in range(90):
    mode = ["sym", "zpd", "per", "sp0", "sp1"][int(rng.integers(0, 5))]
    if rng.random() < 0.6:
        n = int(rng.integers(4, 12))
        ext = int(rng.integers(1, 4))
        x = rng.normal(size=n) * 2
        want = extend(x, mode, np.arange(-ext, n + ext))
        check_num("wextend-12",
                  f"y=wextend('1','{mode}',{vec(x)},{ext});",
                  want[None, :], tol=1e-9)
    else:
        m, n = int(rng.integers(3, 8)), int(rng.integers(3, 8))
        er, ec = int(rng.integers(1, 3)), int(rng.integers(1, 3))
        x = rng.normal(size=(m, n))
        xs = "[" + ";".join(" ".join(fmt(v) for v in row) for row in x) + "]"
        check_flag("wextend-12",
                   f"x={xs}; z=wextend('2','{mode}',x,[{er} {ec}]);"
                   f" y=double(isequal(size(z),[{m + 2 * er} {n + 2 * ec}])"
                   f" && max(max(abs(z({er + 1}:{er + m},"
                   f"{ec + 1}:{ec + n})-x)))<1e-9);", elements=m * n)
# J. wfilters type matrix
for _ in range(80):
    wname = ["db2", "db3", "sym4", "coif1"][int(rng.integers(0, 4))]
    typ = ["l", "h", "d", "r"][int(rng.integers(0, 4))]
    rows = {"l": ("LoD", "LoR"), "h": ("HiD", "HiR"),
            "d": ("LoD", "HiD"), "r": ("LoR", "HiR")}[typ]
    check_flag("wfilters-type",
               f"[LoD,HiD,LoR,HiR]=wfilters('{wname}');"
               f" F=wfilters('{wname}','{typ}');"
               f" y=double(isequal(size(F),[2 length(LoD)])"
               f" && max(abs(F(1,:)-{rows[0]}))<1e-9"
               f" && max(abs(F(2,:)-{rows[1]}))<1e-9);")
# K. dwtmode symh/asymh/nodisp
for i in range(60):
    form = i % 3
    n = int(rng.integers(8, 25))
    x = rng.normal(size=n)
    if form == 2:
        src = (f"dwtmode('sym','nodisp'); s=dwtmode('status','nodisp');"
               " y=double(strcmp(s,'sym'));")
    else:
        mode = "symh" if form == 0 else "asymh"
        src = (f"x={vec(x)}; dwtmode('{mode}','nodisp');"
               f" s=dwtmode('status','nodisp'); [cA,cD]=dwt(x,'db2');"
               f" xr=idwt(cA,cD,'db2',{n}); dwtmode('sym');"
               f" y=double(strcmp(s,'{mode}') && max(abs(xr-x))<1e-8);")
    check_flag("dwtmode-forms", src)
mr.run_source("dwtmode('sym');")
# L. wthcoef 'd' six-input form
for _ in range(60):
    n = int(rng.integers(16, 33))
    x = rng.normal(size=n) * 2
    t1, t2 = float(rng.uniform(0.1, 1)), float(rng.uniform(0.1, 1))
    check_flag("wthcoef-d",
               f"x={vec(x)}; [c,l]=wavedec(x,2,'db1');"
               f" nc=wthcoef('d',c,l,[1 2],[{fmt(t1)} {fmt(t2)}],'s');"
               " y=double(isequal(nc(1:l(1)),c(1:l(1)))"
               " && max(abs(nc(l(1)+1:end)))<=max(abs(c(l(1)+1:end)))"
               " && length(nc)==length(c));", elements=n)
# M. detcoef 'cell' form
for _ in range(50):
    n = int(rng.integers(16, 33))
    lev = int(rng.integers(2, 4))
    x = rng.normal(size=n)
    check_flag("detcoef-cell",
               f"x={vec(x)}; [c,l]=wavedec(x,{lev},'db1');"
               " d=detcoef(c,l,'cell');"
               f" y=double(iscell(d) && length(d)=={lev});", elements=n)
# N. wdenoise second output
for _ in range(50):
    n = int(rng.integers(16, 65))
    x = rng.normal(size=n)
    check_flag("wdenoise-2out",
               f"x={vec(x)}; [xd,cfs]=wdenoise(x);"
               " y=double(length(xd)==length(x) && ~isempty(cfs)"
               " && all(isfinite(xd)));", elements=n)
# O. modwt(x) / imodwt(w) defaults
for _ in range(50):
    n = int(rng.integers(16, 65))
    x = rng.normal(size=n)
    lev = int(np.floor(np.log2(n)))
    check_flag("modwt-default",
               f"x={vec(x)}; w=modwt(x); xr=imodwt(w);"
               f" y=double(size(w,1)=={lev + 1} && size(w,2)==length(x)"
               " && max(abs(xr-x))<1e-8);", elements=n)
# O2. modwt with orthogonal wavelets beyond db2
for _ in range(40):
    wname = ["db3", "db4", "sym4", "coif1"][int(rng.integers(0, 4))]
    n = int(rng.integers(16, 65))
    lev = int(rng.integers(1, 4))
    x = rng.normal(size=n)
    check_flag("modwt-wavelets",
               f"x={vec(x)}; w=modwt(x,'{wname}',{lev});"
               f" xr=imodwt(w,'{wname}');"
               " y=double(max(abs(xr-x))<1e-8);", elements=n)
# P. haart/ihaart orientation preservation
for _ in range(60):
    if rng.random() < 0.5:
        n = int(rng.choice([4, 8, 16, 32]))
        x = rng.normal(size=n)
        check_flag("haart-orient",
                   f"x={vec(x)}; [a,d]=haart(x); xr=ihaart(a,d);"
                   " y=double(isequal(size(xr),size(x))"
                   " && max(abs(xr-x))<1e-8);", elements=n)
    else:
        m, n = int(rng.choice([4, 8])), int(rng.choice([4, 8, 16]))
        x = rng.normal(size=(m, n))
        xs = "[" + ";".join(" ".join(fmt(v) for v in row) for row in x) + "]"
        check_flag("haart-orient",
                   f"x={xs}; [a,d]=haart(x); xr=ihaart(a,d);"
                   " y=double(isequal(size(xr),size(x))"
                   " && max(max(abs(xr-x)))<1e-8);", elements=m * n)
# Q. filterbank methods
for i in range(80):
    form = i % 5
    if form == 0:
        src = ("fb=cwtfilterbank('SignalLength',64,'SamplingFrequency',1000);"
               " [psi,t]=wavelets(fb);"
               " y=double(~isempty(psi) && length(t)==size(psi,2));")
    elif form == 1:
        src = ("fb=dwtfilterbank('Wavelet','db2','SignalLength',64,'Level',3);"
               " [psi,t]=wavelets(fb);"
               " y=double(~isempty(psi) && length(t)==size(psi,2));")
    elif form == 2:
        src = ("fb=cwtfilterbank('SignalLength',64,'SamplingFrequency',1000);"
               " cf=centerFrequencies(fb);"
               " y=double(~isempty(cf) && all(cf>0));")
    elif form == 3:
        src = ("fb=cwtfilterbank('SignalLength',64,'SamplingFrequency',1000);"
               " sc=scales(fb); y=double(~isempty(sc) && all(sc>0));")
    else:
        src = ("fb=cwtfilterbank('SignalLength',64,'SamplingFrequency',1000);"
               " [wt1,f]=wt(fb,sin(2*pi*10*(0:63)/1000));"
               " y=double(size(wt1,2)==64 && length(f)==size(wt1,1));")
    check_flag("filterbank-methods", src)
# R. idwt 'mode' name-value form
for _ in range(60):
    wname = ["db1", "db2", "sym4"][int(rng.integers(0, 3))]
    mode = ["sym", "per", "zpd"][int(rng.integers(0, 3))]
    n = int(rng.integers(5, 33))
    x = rng.normal(size=n)
    check_flag("idwt-mode",
               f"x={vec(x)}; [cA,cD]=dwt(x,'{wname}','mode','{mode}');"
               f" xr=idwt(cA,cD,'{wname}',{n},'mode','{mode}');"
               " y=double(max(abs(xr-x))<1e-8);", elements=n)
# S. documented names absent
for name in ("besttree bestlevt entrupd depo2ind ind2depo dualtree2 "
             "wmptree cwtfreqbounds waveletScattering scatteringTransform "
             "omp").split():
    check_num("missing-names", f"y=exist('{name}');", [[5.0]])

mr.run_source("dwtmode('sym');")

# ------------------------------------------- report
counts = Counter(cls for cls, *_ in MISMATCHES)
print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
      f"mismatches={len(MISMATCHES)} classes={len(counts)}")
for cls, n in counts.most_common():
    first = next(m for m in MISMATCHES if m[0] == cls)
    print(f"  {cls}: {n}")
    print(f"    e.g. {first[1][:130]}")
    print(f"         got {first[2]} want {first[3]}")
