#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1115 differential fuzzer: signal filtering / filter design (Lane 2).

First fuzz pass over this family (recent lanes: graph 1110, datetime
1105, sparse 1099, table 1094).  Random stable filters, random design
specs and random signals are checked in batches against independent
oracles, plus deterministic edge cases (missing forms/options/functions,
documented defaults, error cases).

Oracle: SciPy.signal (lfilter/filtfilt, butter/cheby1/cheby2/ellip/
bessel design, firwin/firls/remez/firwin2, freqz/group_delay,
dimpulse/dstep, upfirdn, decimate-IIR, welch/csd/coherence/periodogram,
spectrogram, find_peaks, *ord order estimation, tf2sos/residuez/
bilinear, windows, dpss) and hand implementations of documented
MATLAB semantics read this run from MathWorks pages: filter zi/zf and
dim, filtfilt length rule, butter/cheby/ellip/besself ftype and 's',
fir1 window/noscale/odd-order increment and 'DC-0'/'DC-1', freqz
'whole' with fs, grpdelay in samples with fs, impz n vector and sos
input, resample n=0/b-vector/[y,b]/tx forms and Kaiser FIR oracle
(firwin length 2*n*max(p,q)+1, cutoff 1/max(p,q), gain p, delay
trimmed), decimate default FIR order 30 (= explicit 30) and IIR
cheby1(8,0.05,0.8/r) filtfilt, interp [y,b] and intfilt 'Lagrange',
upfirdn matrix x/h, xcorr/xcov scale options and maxlag, conv shapes,
conv2 separable form, tf2sos options, isstable(b,a)/(sos), dpss
2*NW-1 tapers, pyulear/tfestimate default nfft 256, spectrogram
unnormalized STFT, medfilt1 padding modes, sgolayfilt, AR estimators.

Not asserted: designfilt/dfilt/fvtool/zplane objects and plots,
decimate explicit-FIR endpoint algorithm exact values (only the
documented default-order equality), impz/stepz default length,
state-space realization matrices (transfer checked instead), sos
section ordering/gain placement (transfer checked), kaiserord exact
values (spec checked), spectrogram/pwelch tiny-signal defaults,
single precision, timetable resample, name-value Dimension argument.
"""
from collections import Counter

import numpy as np
from scipy import signal as sg

import mr

SEED = 11151115
CASES = 0
ELEMENTS = 0
MISMATCHES = []  # (class, repro, got, want)
rng = np.random.default_rng(SEED)


def val_of(v):
    return v if isinstance(v, (np.ndarray, str)) else getattr(v, "data", v)


def arr_eq(got, want, tol=1e-8):
    if isinstance(want, str):
        return got == want
    try:
        g = np.asarray(got)
        w = np.asarray(want)
    except Exception:  # noqa: BLE001
        return repr(got) == repr(want)
    if g.dtype.kind in "USO" or w.dtype.kind in "USO":
        return g.tolist() == w.tolist()
    if g.shape != w.shape:
        if g.size == 1 and w.size == 1:
            g, w = g.ravel(), w.ravel()
        else:
            return False
    if g.dtype.kind == "b" or w.dtype.kind == "b":
        return bool(np.array_equal(g.astype(bool), w.astype(bool)))
    g = g.astype(complex)
    w = w.astype(complex)
    both_nan = np.isnan(g) & np.isnan(w)
    close = np.isclose(g, w, rtol=max(tol, 1e-7), atol=tol, equal_nan=False)
    inf_eq = (g == w) & np.isinf(g)
    return bool(np.all(close | both_nan | inf_eq))


def record(cls, repro, got, want, tol=1e-8):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    if not arr_eq(got, want, tol):
        MISMATCHES.append((cls, repro, repr(val_of(got))[:110],
                           repr(want)[:110]))


def check(cls, src, want, var="y", tol=1e-8):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    try:
        got = val_of(mr.run_source(src).env[var])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:100], repr(want)[:100]))
        return
    if not arr_eq(got, want, tol):
        MISMATCHES.append((cls, src, repr(got)[:110], repr(want)[:110]))


def check_err(cls, src):
    global CASES
    CASES += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    MISMATCHES.append((cls, src, "no error", "error"))


def check_sorted(cls, src, want, tol=1e-7):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size)
    try:
        got = sorted_roots(val_of(mr.run_source(src).env["y"]))
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:100], repr(want)[:100]))
        return
    if not arr_eq(got.reshape(-1, 1), want, tol):
        MISMATCHES.append((cls, src, repr(got)[:110], repr(want)[:110]))


def run_env(src):
    return {k: val_of(v) for k, v in mr.run_source(src).env.items()}


# ---- MATLAB source formatting -------------------------------------------
def num(v):
    v = complex(v)
    if v.imag == 0:
        return repr(float(v.real))
    return f"({v.real!r}{v.imag:+.17g}i)"


def vec(v):
    return "[" + " ".join(num(x) for x in np.ravel(v)) + "]"


def col(v):
    return "[" + ";".join(num(x) for x in np.ravel(v)) + "]"


def mat(m):
    m = np.atleast_2d(np.asarray(m))
    return "[" + ";".join(" ".join(num(x) for x in row) for row in m) + "]"


def rand_stable_a(order):
    poles = []
    while len(poles) < order:
        r = rng.uniform(0.1, 0.92)
        th = rng.uniform(0.15, 2.9)
        if len(poles) + 2 <= order and rng.random() < 0.8:
            poles += [r * np.exp(1j * th), r * np.exp(-1j * th)]
        else:
            poles.append(rng.uniform(-0.9, 0.9))
    return np.poly(poles).real


def sorted_roots(r):
    r = np.asarray(r, dtype=complex).ravel()
    return r[np.lexsort((r.imag, r.real))]


# ---- 1. filter / filtfilt / sosfilt --------------------------------------
for trial in range(90):
    nb = int(rng.integers(1, 6))
    na = int(rng.integers(1, 6))
    b = rng.standard_normal(nb)
    a = rand_stable_a(na - 1) if na > 1 else np.array([1.0])
    x = rng.standard_normal(int(rng.integers(5, 40)))
    m = max(nb, na) - 1
    if trial % 3 == 0 and m > 0:
        zi = rng.standard_normal(m)
        y, zf = sg.lfilter(b, a, x, zi=zi)
        check("G-filter", f"[y,zf]=filter({vec(b)},{vec(a)},{vec(x)},"
              f"{col(zi)});", y.reshape(1, -1))
        check("G-filter", f"[yy,y]=filter({vec(b)},{vec(a)},{vec(x)},"
              f"{col(zi)});", zf.reshape(-1, 1))
    elif trial % 3 == 1:
        X = rng.standard_normal((len(x), 3))
        check("G-filter", f"y=filter({vec(b)},{vec(a)},{mat(X)});",
              sg.lfilter(b, a, X, axis=0))
        check("G-filter", f"y=filter({vec(b)},{vec(a)},{mat(X)},[],2);",
              sg.lfilter(b, a, X, axis=1))
    else:
        check("G-filter", f"y=filter({vec(b)},{vec(a)},{col(x)});",
              sg.lfilter(b, a, x).reshape(-1, 1))
    if len(x) > 3 * max(nb, na, 2):
        bp = np.pad(b, (0, max(nb, na, 2) - nb))
        ap = np.pad(a, (0, max(nb, na, 2) - na))
        check("G-filtfilt", f"y=filtfilt({vec(b)},{vec(a)},{vec(x)});",
              sg.filtfilt(bp, ap, x).reshape(1, -1))
        X = rng.standard_normal((len(x), 2))
        check("G-filtfilt", f"y=filtfilt({vec(b)},{vec(a)},{mat(X)});",
              sg.filtfilt(bp, ap, X, axis=0))
    sos = sg.tf2sos(b, a)
    check("G-sosfilt", f"y=sosfilt({mat(sos)},{vec(x)});",
          sg.sosfilt(sos, x).reshape(1, -1))
    if len(x) > 3 * (2 * len(sos) + 1):
        check("D15", f"y=sosfiltfilt({mat(sos)},{vec(x)});",
              sg.sosfiltfilt(sos, x).reshape(1, -1))

# complex filter, a0 normalization, scalar gain
for _ in range(15):
    b = rng.standard_normal(3) + 1j * rng.standard_normal(3)
    x = rng.standard_normal(12)
    check("G-filter", f"y=filter({vec(b)},2,{vec(x)});",
          sg.lfilter(b, [2.0], x).reshape(1, -1))
check_err("G-filter", "y=filter([1 1],1,[1 2 3],[0 0]);")
check_err("G-filtfilt", "y=filtfilt([1 1 1],1,[1 2 3 4 5 6]);")
check_err("G-filtfilt", "y=filtfilt([1 1],1,[1 2 3]);")

# D13: filter zi along dim=2 and sosfilt zi/zf forms (documented)
for _ in range(12):
    X = rng.standard_normal((3, 9))
    zi = rng.standard_normal((3, 1))
    want = np.stack([sg.lfilter([1, 1], [1], X[i], zi=zi[i])[0]
                     for i in range(3)])
    check("D13", f"y=filter([1 1],1,{mat(X)},{mat(zi)},2);", want)
    sos = sg.butter(2, 0.4, output="sos")
    x = rng.standard_normal(20)
    zi2 = rng.standard_normal((len(sos), 2))
    y, zf = sg.sosfilt(sos, x, zi=zi2)
    check("D13", f"[y,zf]=sosfilt({mat(sos)},{vec(x)},{mat(zi2)});",
          y.reshape(1, -1))
    check("D13", f"[yy,y]=sosfilt({mat(sos)},{vec(x)},{mat(zi2)});", zf)

# ---- 2. IIR design --------------------------------------------------------
DESIGN = [
    ("butter", lambda n, wn, bt, an: sg.butter(n, wn, btype=bt, analog=an),
     lambda n, wn, bt, an: sg.butter(n, wn, btype=bt, analog=an,
                                     output="zpk"), ""),
    ("cheby1", lambda n, wn, bt, an: sg.cheby1(n, 2.5, wn, btype=bt,
                                               analog=an),
     lambda n, wn, bt, an: sg.cheby1(n, 2.5, wn, btype=bt, analog=an,
                                     output="zpk"), "2.5,"),
    ("cheby2", lambda n, wn, bt, an: sg.cheby2(n, 30, wn, btype=bt,
                                               analog=an),
     lambda n, wn, bt, an: sg.cheby2(n, 30, wn, btype=bt, analog=an,
                                     output="zpk"), "30,"),
    ("ellip", lambda n, wn, bt, an: sg.ellip(n, 2, 35, wn, btype=bt,
                                             analog=an),
     lambda n, wn, bt, an: sg.ellip(n, 2, 35, wn, btype=bt, analog=an,
                                    output="zpk"), "2,35,"),
]
for name, ba_fn, zpk_fn, extra in DESIGN:
    for trial in range(26):
        n = int(rng.integers(1, 7))
        bt = ["low", "high", "bandpass", "stop"][trial % 4]
        analog = trial % 5 == 4
        if bt in ("low", "high"):
            wn = rng.uniform(0.08, 0.92) if not analog else rng.uniform(0.5, 8)
            wn_src = repr(float(wn))
        else:
            lo = rng.uniform(0.08, 0.45) if not analog else rng.uniform(0.5, 3)
            hi = lo + (rng.uniform(0.15, 0.45) if not analog
                       else rng.uniform(1, 6))
            wn = [lo, hi]
            wn_src = vec(wn)
        ftype = "" if bt == "low" else f",'{bt}'"
        sflag = ",'s'" if analog else ""
        if analog and bt == "low":
            ftype, sflag = "", ",'s'"
        b, a = ba_fn(n, wn, bt, analog)
        src = f"[b,a]={name}({n},{extra}{wn_src}{ftype}{sflag});"
        check("G-design", src + " y=b;",
              np.pad(np.asarray(b, dtype=float),
                     (len(a) - len(b), 0)).reshape(1, -1), tol=1e-7)
        check("G-design", src + " y=a;", np.asarray(a).reshape(1, -1),
              tol=1e-7)
        z, p, k = zpk_fn(n, wn, bt, analog)
        check_sorted("G-design", f"[z,p,k]={name}({n},{extra}{wn_src}"
                     f"{ftype}{sflag}); y=p;",
                     sorted_roots(p).reshape(-1, 1), tol=1e-6)
        check("G-design", f"[z,p,k]={name}({n},{extra}{wn_src}{ftype}"
              f"{sflag}); y=k;", np.array([[k]]), tol=1e-7)
        if not analog and trial % 3 == 0:
            w = np.linspace(0.01, 3.0, 9)
            _, h = sg.freqz(b, a, worN=w)
            check("G-design-ss", f"[A,B,C,D]={name}({n},{extra}{wn_src}"
                  f"{ftype}); [bb,aa]=ss2tf(A,B,C,D);"
                  f" y=freqz(bb,aa,{vec(w)});", h.reshape(-1, 1), tol=1e-6)
# besself is analog, delay-normalized
for trial in range(16):
    n = int(rng.integers(1, 7))
    bt = ["low", "high", "bandpass", "stop"][trial % 4]
    if bt in ("low", "high"):
        wn = float(rng.uniform(0.5, 20))
        wn_src = repr(wn)
    else:
        wn = [float(rng.uniform(1, 5)), float(rng.uniform(8, 30))]
        wn_src = vec(wn)
    ftype = "" if bt == "low" else f",'{bt}'"
    b, a = sg.bessel(n, wn, btype=bt, analog=True, norm="delay")
    check("G-besself", f"[b,a]=besself({n},{wn_src}{ftype}); y=b;",
          np.pad(np.asarray(b, dtype=float),
                 (len(a) - len(b), 0)).reshape(1, -1), tol=1e-7)
    check("G-besself", f"[b,a]=besself({n},{wn_src}{ftype}); y=a;",
          np.asarray(a).reshape(1, -1), tol=1e-7)
check_err("G-design", "[b,a]=butter(2,1); y=b;")
check_err("G-design", "[b,a]=butter(2,0); y=b;")
check_err("G-design", "[b,a]=cheby1(2,-1,0.5); y=b;")
check_err("G-design", "[b,a]=ellip(2,3,2,0.5); y=b;")

# order estimation vs scipy
for _ in range(30):
    wp = float(rng.uniform(0.1, 0.5))
    ws = wp + float(rng.uniform(0.1, 0.35))
    rp, rs = float(rng.uniform(0.5, 4)), float(rng.uniform(15, 50))
    for fn, sfn in [("buttord", sg.buttord), ("cheb1ord", sg.cheb1ord),
                    ("cheb2ord", sg.cheb2ord), ("ellipord", sg.ellipord)]:
        n, wn = sfn(wp, ws, rp, rs)
        check("G-ord", f"[n,Wn]={fn}({wp!r},{ws!r},{rp!r},{rs!r});"
              " y=[n Wn];", np.array([[n, wn]]), tol=1e-7)
    n, wn = sg.buttord([wp, ws], [wp - 0.05, ws + 0.05], rp, rs)
    check("G-ord", f"[n,Wn]=buttord({vec([wp, ws])},"
          f"{vec([wp - 0.05, ws + 0.05])},{rp!r},{rs!r}); y=[n Wn];",
          np.array([[n, wn[0], wn[1]]]), tol=1e-7)

# ---- 3. FIR design ---------------------------------------------------------
for trial in range(70):
    n = int(rng.integers(2, 31))
    bt = ["low", "high", "bandpass", "stop"][trial % 4]
    if bt in ("low", "high"):
        wn = float(rng.uniform(0.1, 0.9))
        wn_src, cutoff = repr(wn), wn
    else:
        lo, hi = sorted(rng.uniform(0.1, 0.9, 2))
        wn_src, cutoff = vec([lo, hi]), [lo, hi]
    ftype = "" if bt == "low" else f",'{bt}'"
    ntaps = n + 1 + (1 if n % 2 == 1 and bt in ("high", "stop") else 0)
    want = sg.firwin(ntaps, cutoff, window="hamming",
                     pass_zero=(bt in ("low", "stop")))
    check("G-fir1", f"y=fir1({n},{wn_src}{ftype});",
          want.reshape(1, -1), tol=1e-9)
    if trial % 4 == 0:
        want_w = sg.firwin(ntaps, cutoff, window="hann",
                           pass_zero=(bt in ("low", "stop")))
        check("G-fir1", f"y=fir1({n},{wn_src}{ftype},hann({ntaps}));",
              want_w.reshape(1, -1), tol=1e-9)
    if trial % 5 == 0 and bt == "low":
        want_ns = sg.firwin(ntaps, cutoff, window="hamming",
                            pass_zero=True, scale=False)
        check("G-fir1", f"y=fir1({n},{wn_src},'noscale');",
              want_ns.reshape(1, -1), tol=1e-9)
check_err("G-fir1", "y=fir1(4,1);")
check_err("G-fir1", "y=fir1(4,[0.6 0.2]);")
check_err("G-fir1", "y=fir1(4,0.5,hann(4));")
# D06: fir1 'DC-0'/'DC-1' and fir2 window argument (documented)
for _ in range(8):
    lo, hi = sorted(rng.uniform(0.15, 0.85, 2))
    check("D06", f"y=fir1(10,{vec([lo, hi])},'DC-0');",
          sg.firwin(11, [lo, hi], window="hamming",
                    pass_zero=False).reshape(1, -1))
    check("D06", f"y=fir1(10,{vec([lo, hi])},'DC-1');",
          sg.firwin(11, [lo, hi], window="hamming",
                    pass_zero=True).reshape(1, -1))
    check("D06", "y=fir2(10,[0 0.3 0.6 1],[1 1 0 0],hann(11));",
          sg.firwin2(11, [0, 0.3, 0.6, 1], [1, 1, 0, 0],
                     window="hann").reshape(1, -1),
          tol=2e-3)
for trial in range(24):
    n = int(2 * rng.integers(2, 13))
    f = [0, 0.4, 0.55, 1]
    m = [1, 1, 0, 0] if trial % 2 == 0 else [0, 0, 1, 1]
    bands = [0, 0.2, 0.275, 0.5]
    gains = [m[0], m[2]]
    check("G-firls", f"y=firls({n},{vec(f)},{vec(m)});",
          sg.firls(n + 1, f, m, fs=2).reshape(1, -1), tol=1e-8)
    check("G-firpm", f"y=firpm({n},{vec(f)},{vec(m)});",
          sg.remez(n + 1, bands, gains, fs=1.0).reshape(1, -1), tol=5e-4)
    check("G-fir2", f"y=fir2({n},[0 0.4 0.6 1],[1 1 0 0]);",
          sg.firwin2(n + 1, [0, 0.4, 0.6, 1], [1, 1, 0, 0]).reshape(1, -1),
          tol=2e-3)
# firhalfband / intfilt properties: zero taps at even offsets, center 0.5
for r in [2, 3, 4]:
    env = run_env(f"y=intfilt({r},4,0.5);")
    taps = np.asarray(env["y"], dtype=float).ravel()
    record("G-intfilt", f"length intfilt({r},4,0.5)",
           np.array([[taps.size]]), np.array([[2 * r * 4 + 1]]))
    record("G-intfilt", f"symmetry intfilt({r},4,0.5)",
           np.array([[np.max(np.abs(taps - taps[::-1]))]]),
           np.array([[0.0]]), tol=1e-12)
    record("G-intfilt", f"zero taps intfilt({r},4,0.5)",
           taps[::r].reshape(1, -1),
           np.eye(1, 9, 4) * taps[4 * r], tol=0.03)

# ---- 4. freqz / grpdelay / phasez / freqs ---------------------------------
for trial in range(60):
    b = rng.standard_normal(int(rng.integers(1, 6)))
    a = rand_stable_a(int(rng.integers(0, 5)))
    npts = int(rng.choice([4, 8, 16, 64]))
    w, h = sg.freqz(b, a, worN=npts)
    check("G-freqz", f"y=freqz({vec(b)},{vec(a)},{npts});",
          h.reshape(-1, 1), tol=1e-9)
    check("G-freqz", f"[h,y]=freqz({vec(b)},{vec(a)},{npts});",
          w.reshape(-1, 1), tol=1e-12)
    fs = float(rng.choice([50, 100, 44100]))
    check("G-freqz", f"[h,y]=freqz({vec(b)},{vec(a)},{npts},{fs!r});",
          (w / np.pi * fs / 2).reshape(-1, 1), tol=1e-9)
    wv = np.sort(rng.uniform(0, np.pi, 7))
    _, hv = sg.freqz(b, a, worN=wv)
    check("G-freqz", f"y=freqz({vec(b)},{vec(a)},{vec(wv)});",
          hv.reshape(-1, 1), tol=1e-9)
    _, gd = sg.group_delay((b, a), w=npts)
    check("G-grpdelay", f"y=grpdelay({vec(b)},{vec(a)},{npts});",
          gd.reshape(-1, 1), tol=1e-7)
    check("G-phasez", f"y=phasez({vec(b)},{vec(a)},{npts});",
          np.unwrap(np.angle(h)).reshape(-1, 1), tol=1e-7)
    check("G-freqz-whole", f"y=freqz({vec(b)},{vec(a)},{npts},'whole');",
          sg.freqz(b, a, worN=np.linspace(0, 2 * np.pi, npts,
                                          endpoint=False))[1].reshape(-1, 1),
          tol=1e-9)
    # D01: 'whole' together with fs
    check("D01", f"[h,y]=freqz({vec(b)},{vec(a)},{npts},'whole',{fs!r});",
          (np.arange(npts) * fs / npts).reshape(-1, 1), tol=1e-9)
    # D02: sos input forms
    sos = sg.tf2sos(b, a)
    check("D02", f"y=freqz({mat(sos)},{npts});", h.reshape(-1, 1),
          tol=1e-8)
    check("D02", f"y=grpdelay({mat(sos)},{npts});", gd.reshape(-1, 1),
          tol=1e-7)
for _ in range(15):
    b = rng.standard_normal(3)
    a = np.array([1.0, rng.uniform(0.5, 3), rng.uniform(0.5, 3)])
    wv = np.array([0.0, 0.5, 1.0, 2.0, 10.0])
    check("G-freqs", f"y=freqs({vec(b)},{vec(a)},{vec(wv)});",
          (np.polyval(b, 1j * wv) / np.polyval(a, 1j * wv)).reshape(-1, 1),
          tol=1e-9)
check("G-freqz", "[h,w]=freqz([1 1],1); y=size(h);", np.array([[512, 1]]))
check_err("G-freqz", "y=freqz([1 1],1,0);")

# ---- 5. impz / stepz --------------------------------------------------------
for trial in range(40):
    b = rng.standard_normal(int(rng.integers(1, 5)))
    a = rand_stable_a(int(rng.integers(0, 4)))
    npts = int(rng.integers(4, 30))
    himp = sg.lfilter(b, a, np.eye(1, npts, 0).ravel())
    check("G-impz", f"y=impz({vec(b)},{vec(a)},{npts});",
          np.asarray(himp).reshape(-1, 1), tol=1e-9)
    hstep = sg.lfilter(b, a, np.ones(npts))
    check("G-stepz", f"y=stepz({vec(b)},{vec(a)},{npts});",
          np.asarray(hstep).reshape(-1, 1), tol=1e-9)
    fs = 100.0
    check("G-impz", f"[h,y]=impz({vec(b)},{vec(a)},{npts},{fs!r});",
          (np.arange(npts) / fs).reshape(-1, 1), tol=1e-12)
    # D08: impz with sample-index vector
    idx = np.array([0, 2, 5, 9])
    hall = sg.lfilter(b, a, np.eye(1, 10, 0).ravel())
    check("D08", f"y=impz({vec(b)},{vec(a)},{vec(idx)});",
          np.asarray(hall).ravel()[idx].reshape(-1, 1), tol=1e-9)
    # D02: sos input
    sos = sg.tf2sos(b, a)
    check("D02", f"y=impz({mat(sos)},{npts});",
          np.asarray(himp).reshape(-1, 1), tol=1e-8)
    check("D02", f"y=stepz({mat(sos)},{npts});",
          np.asarray(hstep).reshape(-1, 1), tol=1e-8)

# ---- 6. multirate -----------------------------------------------------------
def hand_resample(x, p, q, n=10, beta=5.0):
    maxpq = max(p, q)
    h = sg.firwin(2 * n * maxpq + 1, 1.0 / maxpq,
                  window=("kaiser", beta))
    return sg.resample_poly(x, p, q, window=h), h * p


for trial in range(40):
    x = rng.standard_normal(int(rng.integers(16, 80)))
    p, q = [(3, 2), (2, 1), (1, 2), (2, 3), (4, 3)][trial % 5]
    n = int(rng.choice([5, 10, 10, 7]))
    beta = float(rng.choice([5.0, 5.0, 0.0, 8.0]))
    want, h = hand_resample(x, p, q, n, beta)
    args = f"{p},{q}" if (n, beta) == (10, 5.0) else f"{p},{q},{n},{beta!r}"
    check("G-resample", f"y=resample({vec(x)},{args});",
          want.reshape(1, -1), tol=1e-9)
    if trial % 4 == 0:
        X = rng.standard_normal((len(x), 2))
        want_m = np.stack([hand_resample(X[:, j], p, q)[0]
                           for j in range(2)], axis=1)
        check("G-resample", f"y=resample({mat(X)},{p},{q});", want_m,
              tol=1e-9)
    # D03: documented resample forms
    check("D03", f"[y,b]=resample({vec(x)},{p},{q}); y=b;",
          h.reshape(1, -1), tol=1e-9)
    check("D03", f"y=resample({vec(x)},{p},{q},{vec(h)});",
          want.reshape(1, -1) if (n, beta) == (10, 5.0)
          else hand_resample(x, p, q)[0].reshape(1, -1), tol=1e-9)
for _ in range(10):
    x = rng.standard_normal(24)
    # n=0: nearest-neighbour interpolation
    idx = np.floor(np.arange(48) / 2 + 0.5).astype(int)
    want_nn = np.where(idx < 24, x[np.minimum(idx, 23)], 0.0)
    check("D03", f"y=resample({vec(x)},2,1,0);", want_nn.reshape(1, -1),
          tol=1e-9)
    # tx form: linear interpolation onto uniform grid, same endpoints/count
    tx = np.sort(rng.uniform(0, 10, 15))
    ty = np.linspace(tx[0], tx[-1], len(tx))
    check("D03", f"[y,ty]=resample({vec(x[:15])},{vec(tx)}); y=y;",
          np.interp(ty, tx, x[:15]).reshape(1, -1), tol=1e-9)
    check("D03", f"[yy,y]=resample({vec(x[:15])},{vec(tx)});",
          ty.reshape(1, -1), tol=1e-9)
check_err("G-resample", "y=resample([1 2 3],0,1);")
check_err("G-resample", "y=resample([1 2 3],2.5,1);")

for trial in range(30):
    x = rng.standard_normal(160)
    r = int(rng.choice([2, 3, 4]))
    check("G-decimate", f"y=decimate({vec(x)},{r});",
          sg.decimate(x, r, ftype="iir").reshape(1, -1), tol=1e-9)
    n_ord = int(rng.choice([4, 6, 10]))
    check("G-decimate", f"y=decimate({vec(x)},{r},{n_ord});",
          sg.decimate(x, r, n=n_ord, ftype="iir").reshape(1, -1), tol=1e-9)
    # D14: documented default FIR order is 30, so default == explicit 30
    env = run_env(f"a=decimate({vec(x)},{r},'fir');"
                  f" b=decimate({vec(x)},{r},30,'fir'); y=a-b;")
    record("D14", f"decimate fir default vs 30, r={r}",
           np.asarray(env["y"]), np.zeros_like(np.asarray(env["y"],
                                                          dtype=float)),
           tol=1e-12)
    check("G-decimate", f"y=numel(decimate({vec(x)},{r},'fir'));",
          np.array([[int(np.ceil(len(x) / r))]]))
check_err("G-decimate", "y=decimate(1:24,2);")

for trial in range(24):
    x = rng.standard_normal(20)
    r = int(rng.choice([2, 3]))
    env = run_env(f"y=interp({vec(x)},{r});")
    y = np.asarray(env["y"], dtype=float).ravel()
    record("G-interp", f"interp length r={r}", np.array([[len(y)]]),
           np.array([[len(x) * r]]))
    record("G-interp", f"interp original points approx r={r}",
           y[::r].reshape(1, -1), x.reshape(1, -1), tol=0.15)
    # D04: [y,b] second output and intfilt Lagrange form
    check("D04", f"[yy,y]=interp({vec(x)},{r}); y=size(y);",
          np.array([[2 * 4 * r + 1, 1]]))
    check("D04", f"y=size(intfilt({r},3,'Lagrange'));",
          np.array([[4 * r - 1, 1]]))
check("G-interp", "y=interp(ones(1,9),3);", np.ones((1, 27)), tol=1e-9)

for trial in range(36):
    x = rng.standard_normal(int(rng.integers(3, 20)))
    h = rng.standard_normal(int(rng.integers(1, 8)))
    p, q = int(rng.integers(1, 4)), int(rng.integers(1, 4))
    check("G-upfirdn", f"y=upfirdn({vec(x)},{vec(h)},{p},{q});",
          sg.upfirdn(h, x, p, q).reshape(1, -1), tol=1e-10)
    # D05: matrix x / matrix h
    X = rng.standard_normal((len(x), 2))
    want_m = np.stack([sg.upfirdn(h, X[:, j], p, q) for j in range(2)],
                      axis=1)
    check("D05", f"y=upfirdn({mat(X)},{vec(h)},{p},{q});", want_m,
          tol=1e-10)
    H = rng.standard_normal((len(h), 2))
    want_h = np.stack([sg.upfirdn(H[:, j], x, p, q) for j in range(2)],
                      axis=1)
    check("D05", f"y=upfirdn({vec(x)},{mat(H)},{p},{q});", want_h,
          tol=1e-10)
for _ in range(16):
    x = rng.standard_normal(30)
    r = int(rng.integers(2, 5))
    ph = int(rng.integers(0, r))
    check("G-downsample", f"y=downsample({vec(x)},{r},{ph});",
          x[ph::r].reshape(1, -1))
    want_up = np.zeros(len(x) * r)
    want_up[ph::r] = x
    check("G-upsample", f"y=upsample({vec(x)},{r},{ph});",
          want_up.reshape(1, -1))
check("G-buffer", "y=buffer(1:10,4,2);",
      np.array([[0, 1, 3, 5, 7], [0, 2, 4, 6, 8],
                [1, 3, 5, 7, 9], [2, 4, 6, 8, 10]], dtype=float))
check("G-buffer", "y=buffer(1:10,4,2,'nodelay');",
      np.array([[1, 3, 5, 7], [2, 4, 6, 8], [3, 5, 7, 9],
                [4, 6, 8, 10]], dtype=float))

# ---- 7. xcorr / xcov / autocorr --------------------------------------------
def hand_xcorr(x, y, maxlag=None, scale="none", cov=False):
    x = np.asarray(x, dtype=complex).ravel()
    y = np.asarray(y, dtype=complex).ravel()
    if cov:
        x, y = x - x.mean(), y - y.mean()
    n = max(len(x), len(y))
    xp = np.pad(x, (0, n - len(x)))
    yp = np.pad(y, (0, n - len(y)))
    lags = np.arange(-(n - 1), n)
    r = np.array([np.sum(xp[max(l, 0):n + min(l, 0)] *
                         np.conj(yp[max(-l, 0):n + min(-l, 0)]))
                  for l in lags])
    # MATLAB lag convention: r(l) = sum x(n+l) conj(y(n)); array above
    # already follows it via the slices; verify sign in green checks.
    if scale == "biased":
        r = r / n
    elif scale == "unbiased":
        r = r / (n - np.abs(lags))
    elif scale in ("coeff", "normalized"):
        r = r / np.sqrt(np.sum(np.abs(x) ** 2) * np.sum(np.abs(y) ** 2))
    if maxlag is not None:
        keep = np.abs(lags) <= maxlag
        r, lags = r[keep], lags[keep]
    return r, lags


for trial in range(48):
    nx = int(rng.integers(3, 14))
    x = rng.standard_normal(nx)
    y = rng.standard_normal(nx)
    scale = ["none", "biased", "unbiased", "coeff"][trial % 4]
    want, lags = hand_xcorr(x, y, scale=scale)
    check("G-xcorr", f"y=xcorr({vec(x)},{vec(y)},'{scale}');",
          want.reshape(1, -1), tol=1e-10)
    want_c, _ = hand_xcorr(x, y, scale=scale, cov=True)
    check("G-xcov", f"y=xcov({vec(x)},{vec(y)},'{scale}');",
          want_c.reshape(1, -1), tol=1e-10)
    ml = int(rng.integers(0, nx))
    want_ml, lags_ml = hand_xcorr(x, y, maxlag=ml)
    check("G-xcorr", f"[y,l]=xcorr({vec(x)},{vec(y)},{ml});",
          want_ml.reshape(1, -1), tol=1e-10)
    check("G-xcorr", f"[r,y]=xcorr({vec(x)},{vec(y)},{ml});",
          lags_ml.reshape(1, -1))
    check("G-xcorr", f"y=xcorr({col(x)});",
          hand_xcorr(x, x)[0].reshape(-1, 1), tol=1e-10)
    # autocorr: biased, mean removed, normalized
    xd = x - x.mean()
    acf = np.array([np.sum(xd[:nx - l] * xd[l:]) for l in range(nx)])
    acf = acf / acf[0]
    check("G-autocorr", f"y=autocorr({vec(x)});", acf.reshape(-1, 1),
          tol=1e-10)
check_err("G-xcorr", "y=xcorr([1 2 3],'bad');")

# ---- 8. conv family ----------------------------------------------------------
for trial in range(48):
    u = rng.standard_normal(int(rng.integers(1, 10)))
    v = rng.standard_normal(int(rng.integers(1, 8)))
    full = np.convolve(u, v)
    check("G-conv", f"y=conv({vec(u)},{vec(v)});", full.reshape(1, -1),
          tol=1e-10)
    check("G-conv", f"y=conv({col(u)},{col(v)});", full.reshape(-1, 1),
          tol=1e-10)
    if len(u) >= len(v):
        same = full[len(v) // 2:len(v) // 2 + len(u)]
        valid = full[len(v) - 1:len(u)]
        check("G-conv", f"y=conv({vec(u)},{vec(v)},'same');",
              same.reshape(1, -1), tol=1e-10)
        check("G-conv", f"y=conv({vec(u)},{vec(v)},'valid');",
              valid.reshape(1, -1), tol=1e-10)
    A = rng.standard_normal((4, 5))
    B = rng.standard_normal((3, 2))
    for shape in ["full", "same", "valid"]:
        if shape == "same":
            full2 = sg.convolve2d(A, B, mode="full")
            want2 = full2[B.shape[0] // 2:B.shape[0] // 2 + A.shape[0],
                          B.shape[1] // 2:B.shape[1] // 2 + A.shape[1]]
        else:
            want2 = sg.convolve2d(A, B, mode=shape)
        check("G-conv2", f"y=conv2({mat(A)},{mat(B)},'{shape}');",
              want2, tol=1e-10)
    # separable conv2(hcol,hrow,X)
    hc, hr = rng.standard_normal(3), rng.standard_normal(2)
    want_sep = sg.convolve2d(A, np.outer(hc, hr), mode="full")
    check("G-conv2-sep", f"y=conv2({col(hc)},{vec(hr)},{mat(A)});", want_sep,
          tol=1e-10)
    if len(u) > 2:
        q, r = np.polydiv(u, v) if len(u) >= len(v) else (np.array([0.0]), u)
        check("G-deconv", f"[y,r]=deconv({vec(u)},{vec(v)});",
              np.asarray(q).reshape(1, -1), tol=1e-9)
        rem = np.zeros(len(u))
        rem[-len(r):] = r if len(r) else rem
        check("G-deconv", f"[q,y]=deconv({vec(u)},{vec(v)});",
              rem.reshape(1, -1), tol=1e-9)
    check("G-convmtx", f"y=convmtx({vec(u)},3);",
          np.stack([np.pad(u, (j, 2 - j)) for j in range(3)],
                   axis=1), tol=1e-10)
check_err("G-conv", "y=conv([1 2],[1 1],'bad');")

# ---- 9. windows / dpss --------------------------------------------------------
WIN = [("hann", lambda n: sg.windows.hann(n, sym=True)),
       ("hamming", lambda n: sg.windows.hamming(n, sym=True)),
       ("blackman", lambda n: sg.windows.blackman(n, sym=True)),
       ("bartlett", lambda n: sg.windows.bartlett(n, sym=True)),
       ("triang", lambda n: sg.windows.triang(n)),
       ("kaiser", lambda n: sg.windows.kaiser(n, 0.5)),
       ("chebwin", lambda n: sg.windows.chebwin(n, 100)),
       ("flattopwin", lambda n: sg.windows.flattop(n, sym=True)),
       ("gausswin", lambda n: sg.windows.gaussian(n, (n - 1) / (2 * 2.5))),
       ("tukeywin", lambda n: sg.windows.tukey(n, 0.5, sym=True)),
       ("bohmanwin", lambda n: sg.windows.bohman(n, sym=True)),
       ("nuttallwin", lambda n: sg.windows.nuttall(n, sym=True)),
       ("parzenwin", lambda n: sg.windows.parzen(n)),
       ("rectwin", lambda n: sg.windows.boxcar(n)),
       ("blackmanharris", lambda n: sg.windows.blackmanharris(n, sym=True)),
       ("barthannwin", lambda n: sg.windows.barthann(n, sym=True))]
for name, fn in WIN:
    for n in [1, 2, 5, 16, 31]:
        check("G-windows", f"y={name}({n});", fn(n).reshape(-1, 1),
              tol=1e-9)
for name, fn in [("hann", sg.windows.hann), ("hamming", sg.windows.hamming),
                 ("blackman", sg.windows.blackman)]:
    for n in [4, 16]:
        check("G-windows", f"y={name}({n},'periodic');",
              fn(n, sym=False).reshape(-1, 1), tol=1e-9)
        check("G-windows", f"y={name}({n},'symmetric');",
              fn(n, sym=True).reshape(-1, 1), tol=1e-9)
check("G-windows", "y=kaiser(9,4);",
      sg.windows.kaiser(9, 4).reshape(-1, 1), tol=1e-9)
check("G-windows", "y=chebwin(9,60);",
      sg.windows.chebwin(9, 60).reshape(-1, 1), tol=1e-9)
check("G-windows", "y=tukeywin(9,0.25);",
      sg.windows.tukey(9, 0.25, sym=True).reshape(-1, 1), tol=1e-9)
# D11: dpss returns 2*NW-1 tapers
for n, nw in [(8, 2), (64, 4), (32, 3), (16, 2.5)]:
    kmax = int(2 * nw - 1)
    check("D11", f"y=size(dpss({n},{nw}));", np.array([[n, kmax]]))
    check("D11", f"[e,y]=dpss({n},{nw}); y=size(y);",
          np.array([[kmax, 1]]))

# ---- 10. spectral -------------------------------------------------------------
for trial in range(20):
    x = rng.standard_normal(128)
    y = 0.7 * x + 0.5 * rng.standard_normal(128)
    win = sg.windows.hann(32, sym=True)
    f, pxx = sg.welch(x, fs=100, window=win, noverlap=16, nfft=64,
                      detrend=False, scaling="density")
    check("G-pwelch", f"y=pwelch({vec(x)},hann(32),16,64,100);",
          pxx.reshape(-1, 1), tol=1e-8)
    _, pxy = sg.csd(x, y, fs=100, window=win, noverlap=16, nfft=64,
                    detrend=False, scaling="density")
    check("G-cpsd", f"y=cpsd({vec(x)},{vec(y)},hann(32),16,64,100);",
          pxy.reshape(-1, 1), tol=1e-8)
    _, coh = sg.coherence(x, y, fs=100, window=win, noverlap=16, nfft=64,
                          detrend=False)
    check("G-mscohere", f"y=mscohere({vec(x)},{vec(y)},hann(32),16,64,100);",
          coh.reshape(-1, 1), tol=1e-8)
    _, pxx2 = sg.welch(x, fs=100, window=win, noverlap=16, nfft=64,
                       detrend=False, scaling="density")
    _, pxy2 = sg.csd(x, y, fs=100, window=win, noverlap=16, nfft=64,
                     detrend=False, scaling="density")
    check("D16", f"y=tfestimate({vec(x)},{vec(y)},hann(32),16,64,100);",
          (pxy2 / pxx2).reshape(-1, 1), tol=1e-8)
    # nfft < length(x): documented FFT truncation, scaling by sum(w.^2)
    Xf = np.fft.rfft(x, n=64)
    pp = np.abs(Xf) ** 2 / (100 * len(x))
    pp[1:-1] *= 2
    check("D17", f"y=periodogram({vec(x)},[],64,100);",
          pp.reshape(-1, 1), tol=1e-8)
    _, pp2 = sg.periodogram(x, fs=100, window="boxcar", nfft=256,
                            detrend=False, scaling="density")
    check("G-periodogram", f"y=periodogram({vec(x)},[],256,100);",
          pp2.reshape(-1, 1), tol=1e-8)
    # spectrogram: MATLAB s is the unnormalized windowed FFT (one-sided)
    fs_, ts_, S = sg.spectrogram(x, fs=100, window=win, nperseg=32,
                                 noverlap=16, nfft=64, detrend=False,
                                 scaling="spectrum", mode="complex")
    check("G-spectrogram",
          f"y=spectrogram({vec(x)},hann(32),16,64,100);",
          S * np.sum(win), tol=1e-7)
    pks, _ = sg.find_peaks(x, height=1.0)
    check("G-findpeaks", f"[p,y]=findpeaks({vec(x)},'MinPeakHeight',1);",
          (pks + 1).reshape(1, -1).astype(float))
# D12: default nfft 256 for pyulear and tfestimate (129 one-sided points)
for _ in range(6):
    x = rng.standard_normal(100)
    check("D12", f"y=size(pyulear({vec(x)},4));", np.array([[129, 1]]))
    check("D12", f"y=size(tfestimate({vec(x)},{vec(x)}));",
          np.array([[129, 1]]))

# ---- 11. conversions ------------------------------------------------------------
for trial in range(36):
    b = rng.standard_normal(int(rng.integers(1, 6)))
    a = rand_stable_a(int(rng.integers(1, 6)))
    z, p, k = sg.tf2zpk(b, a)
    check_sorted("G-tf2zp", f"[z,p,k]=tf2zp({vec(b)},{vec(a)}); y=p;",
                 sorted_roots(p).reshape(-1, 1), tol=1e-7)
    check("G-tf2zp", f"[z,p,k]=tf2zp({vec(b)},{vec(a)}); y=k;",
          np.array([[k]]), tol=1e-8)
    bb, aa = sg.zpk2tf(z, p, k)
    check("G-zp2tf", f"[y,aa]=zp2tf({col(z)},{col(p)},{k!r});",
          np.pad(np.asarray(bb, dtype=float),
                 (max(len(z), len(p)) + 1 - len(bb), 0)).reshape(1, -1),
          tol=1e-7)
    # tf2sos / sos2tf via transfer function
    env = run_env(f"[sos,g]=tf2sos({vec(b)},{vec(a)}); y=sos;")
    sos = np.asarray(env["sos"], dtype=float)
    g = float(np.asarray(env["g"]).ravel()[0])
    w = np.linspace(0.01, 3.0, 11)
    sos_g = sos.copy()
    sos_g[0, :3] *= g
    _, h_sos = sg.sosfreqz(sos_g, worN=w)
    _, h_ref = sg.freqz(b, a, worN=w)
    record("G-tf2sos", f"tf2sos transfer trial {trial}",
           h_sos.reshape(-1, 1), h_ref.reshape(-1, 1), tol=1e-7)
    bb2, aa2 = sg.sos2tf(sos)
    check("G-sos2tf", f"[y,aa]=sos2tf({mat(sos)});",
          np.asarray(bb2).reshape(1, -1), tol=1e-7)
    # bilinear
    fs = 100.0
    bd, ad = sg.bilinear(b, a, fs)
    check("G-bilinear", f"[y,aa]=bilinear({vec(b)},{vec(a)},{fs!r});",
          np.asarray(bd).reshape(1, -1), tol=1e-8)
    check("G-bilinear", f"[bb,y]=bilinear({vec(b)},{vec(a)},{fs!r});",
          np.asarray(ad).reshape(1, -1), tol=1e-8)
    # residuez (distinct poles)
    r, pp, kk = sg.residuez(b, a)
    env = run_env(f"[r,p,k]=residuez({vec(b)},{vec(a)}); y=r;")
    record("G-residuez", f"residuez poles trial {trial}",
           sorted_roots(env["p"]), sorted_roots(pp), tol=1e-7)
    # D07: tf2sos options
    check("D07", f"[sos,g]=tf2sos({vec(b)},{vec(a)},'down'); y=size(sos);",
          np.array([[max(1, int(np.ceil(max(len(b), len(a)) - 1) / 2)), 6]]))
    check("D07", f"[sos,g]=tf2sos({vec(b)},{vec(a)},'order','up');"
          " y=size(sos);",
          np.array([[max(1, int(np.ceil(max(len(b), len(a)) - 1) / 2)), 6]]))
    # D09: isstable(b,a) and isstable(sos)
    check("D09", f"y=isstable({vec(b)},{vec(a)});", np.array([[True]]))
    check("D09", f"y=isstable({mat(sos)});", np.array([[True]]))
check("D09", "y=isstable([1],[1 -2]);", np.array([[False]]))
check("G-islinphase", "y=islinphase([1 2 1]);", np.array([[True]]))
check("G-islinphase", "y=islinphase([1 2 3]);", np.array([[False]]))
check("G-isminphase", "y=isminphase([1 -0.5]);", np.array([[True]]))
check("G-isminphase", "y=isminphase([1 -2]);", np.array([[False]]))
check("G-filtord", "y=filtord([1 1 1],[1 -0.5]);", np.array([[2.0]]))

# ---- 12. medfilt1 / sgolay / AR --------------------------------------------------
for trial in range(24):
    x = rng.standard_normal(31)
    k = int(rng.choice([3, 5, 7]))
    check("G-medfilt1", f"y=medfilt1({vec(x)},{k});",
          sg.medfilt(x, k).reshape(1, -1), tol=1e-10)
    want_tr = np.array([np.median(x[max(0, i - k // 2):i + k // 2 + 1])
                        for i in range(len(x))])
    check("G-medfilt1", f"y=medfilt1({vec(x)},{k},'truncate');",
          want_tr.reshape(1, -1), tol=1e-10)
    check("G-sgolayfilt", f"y=sgolayfilt({vec(x)},2,7);",
          sg.savgol_filter(x, 7, 2, mode="interp").reshape(1, -1),
          tol=1e-9)
    check("G-sgolay", "y=size(sgolay(2,7));", np.array([[7, 7]]))
for trial in range(24):
    # AR(2) process with known poles; Levinson oracle on biased autocorr
    e = rng.standard_normal(400)
    x = sg.lfilter([1], [1, -1.2, 0.5], e)
    order = 4
    r = np.correlate(x, x, "full")[len(x) - 1:len(x) + order] / len(x)
    # Levinson-Durbin
    acoef = np.zeros(order + 1)
    acoef[0] = 1.0
    err = r[0]
    for i in range(1, order + 1):
        acc = r[i] + np.sum(acoef[1:i] * r[i - 1:0:-1])
        kref = -acc / err
        acoef[1:i] += kref * acoef[i - 1:0:-1]
        acoef[i] = kref
        err *= (1 - kref ** 2)
    check("G-aryule", f"y=aryule({vec(x)},{order});",
          acoef.reshape(1, -1), tol=1e-8)
    check("G-lpc", f"y=lpc({vec(x)},{order});", acoef.reshape(1, -1),
          tol=1e-8)
    check("G-levinson", f"y=levinson({vec(r)},{order});",
          acoef.reshape(1, -1), tol=1e-8)
    check("G-poly2rc", f"y=rc2poly(poly2rc({vec(acoef)}));",
          acoef.reshape(1, -1), tol=1e-9)

# ---- 13. missing documented functions (D10) --------------------------------------
MISSING = ["buttap", "cheb1ap", "cheb2ap", "ellipap", "lp2lp", "lp2hp",
           "lp2bp", "lp2bs", "prony", "impinvar", "tf2latc", "latc2tf",
           "schurrc", "durbin", "zerophase", "impzlength", "stmcb",
           "cfirpm", "fircls", "fircls1", "firgauss", "iircomb",
           "iirnotch", "iirpeak", "designfilt"]
for name in MISSING:
    env = run_env(f"y=exist('{name}');")
    record("D10", f"exist('{name}') nonzero",
           np.array([[1.0 if float(np.asarray(env["y"]).ravel()[0]) else 0.0]]),
           np.array([[1.0]]))

# ---- summary ---------------------------------------------------------------------
if __name__ == "__main__":
    counts = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)} classes={len(counts)}")
    for cls, cnt in sorted(counts.items()):
        print(f"  {cls}: {cnt}")
    shown = Counter()
    for cls, repro, got, want in MISMATCHES:
        if shown[cls] < 3:
            print(f"[{cls}] {repro[:130]}\n    got={got}\n    want={want}")
            shown[cls] += 1
