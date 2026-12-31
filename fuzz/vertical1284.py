#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1284 vertical probe (Lane 2): control systems family.

Family: tf/ss/zpk/pid/frd models and conversions, step/impulse/
initial/lsim (continuous and discrete), bode/nyquist/freqresp/
evalfr/sigma/margin/allmargin, pole/zero/tzero/damp/dcgain/
isstable/order/stepinfo, feedback/series/parallel and system
operators, c2d/d2c (zoh/foh/tustin/prewarp/impulse/matched),
lqr/dlqr/place/acker/ctrb/obsv/gram/lyap/dlyap/care/dare,
norm/bandwidth/getPeakGain, delays, gensig, documented errors.

Oracle: scipy.signal (TransferFunction/lti/dlti step, impulse,
lsim, bode, cont2discrete, place_poles) and scipy.linalg
(solve_continuous/discrete_are, solve_continuous/discrete_
lyapunov, expm) where MATLAB semantics coincide; closed form
(polynomial algebra for interconnections, bilinear/prewarp
substitution, matched pole-zero mapping with DC matching,
Ackermann formula, margin/bandwidth/peak root-finding on the
exact frequency response, stepinfo metrics from a dense exact
step response); documented MATLAB conventions (discrete impulse
scaled by 1/Ts, margin no-crossover Wcg/Wcp = NaN with Gm/Pm
Inf, pid parallel form, pidstd standard form with N=10 default,
step/bode/pole column shapes).  Conventions with no exact oracle
(stepinfo PeakTime of a monotone response, gensig square phase,
bode/nyquist default frequency grid, biproper impulse delta)
are invariant cases, counted separately, never defects.

Step 1298 oracle corrections (all three were oracle errors, not
defects): bandwidth uses the documented literal -3 dB factor
10^(-3/20); rlocus r is poles x gains (column j = roots for
k(j)); bode phase unwraps on a dense chain between requested
frequencies, not on the requested points alone.
"""
import numpy as np
from scipy import signal as sp
from scipy import linalg as sla
from scipy.optimize import brentq

import mr

CASES = 0
INVARIANT_CASES = 0
MISMATCHES = []
GREEN_BY_SEC = {}
TOTAL_BY_SEC = {}


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=complex)


def _close(flat, want, tol):
    if flat.shape != want.shape:
        return False
    for g, w in zip(flat, want):
        if np.isnan(w.real) or np.isnan(w.imag):
            if not (np.isnan(g.real) or np.isnan(g.imag)):
                return False
        elif np.isinf(w.real) or np.isinf(w.imag):
            if not (np.isinf(g.real) and np.sign(g.real) == np.sign(w.real)
                    or np.isinf(g.imag) and np.sign(g.imag) == np.sign(w.imag)):
                return False
        elif abs(g - w) > tol + tol * abs(w):
            return False
    return True


def check(sec, label, src, want, tol=2e-6, shape=None):
    global CASES
    CASES += 1
    TOTAL_BY_SEC[sec] = TOTAL_BY_SEC.get(sec, 0) + 1
    want = np.asarray(want, dtype=complex).ravel()
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((sec, label, src, f"ERROR {type(e).__name__}: {e}"[:130],
                           np.array2string(want, precision=6)[:130]))
        return
    if shape is not None and got.shape != shape:
        MISMATCHES.append((sec, label + " [shape]", src, str(got.shape), str(shape)))
        return
    if _close(got.ravel(), want, tol):
        GREEN_BY_SEC[sec] = GREEN_BY_SEC.get(sec, 0) + 1
    else:
        MISMATCHES.append((sec, label, src,
                           np.array2string(got.ravel(), precision=6)[:130],
                           np.array2string(want, precision=6)[:130]))


def check_err(sec, label, src):
    global CASES
    CASES += 1
    TOTAL_BY_SEC[sec] = TOTAL_BY_SEC.get(sec, 0) + 1
    try:
        got = run(src)
    except Exception:  # noqa: BLE001
        GREEN_BY_SEC[sec] = GREEN_BY_SEC.get(sec, 0) + 1
        return
    MISMATCHES.append((sec, label, src,
                       np.array2string(got.ravel(), precision=6)[:130], "ERROR"))


def check_inv(sec, label, src, pred, desc):
    global INVARIANT_CASES
    INVARIANT_CASES += 1
    TOTAL_BY_SEC[sec] = TOTAL_BY_SEC.get(sec, 0) + 1
    try:
        got = run(src)
        ok = bool(pred(got))
    except Exception as e:  # noqa: BLE001
        got, ok = f"ERROR {type(e).__name__}: {e}", False
    if ok:
        GREEN_BY_SEC[sec] = GREEN_BY_SEC.get(sec, 0) + 1
    else:
        MISMATCHES.append((sec, label + " [invariant]", src, str(got)[:130], desc))


def mvec(x):
    return "[" + " ".join(f"{v:.17g}" for v in np.asarray(x, dtype=float).ravel()) + "]"


def mmat(A):
    A = np.asarray(A, dtype=float)
    return "[" + "; ".join(" ".join(f"{v:.17g}" for v in row) for row in A) + "]"


def mcvec(x):
    parts = []
    for v in np.asarray(x, dtype=complex).ravel():
        parts.append(f"({v.real:.17g}{v.imag:+.17g}i)")
    return "[" + " ".join(parts) + "]"


def tf_src(num, den, ts=None):
    s = f"tf({mvec(num)},{mvec(den)}"
    return s + (f",{ts:.17g})" if ts is not None else ")")


def tfdata_src(expr):
    return f"sys={expr}; [n,d]=tfdata(sys,'v'); y=[n d];"


def polyadd(a, b):
    n = max(len(a), len(b))
    return np.pad(a, (n - len(a), 0)) + np.pad(b, (n - len(b), 0))


def resp(num, den, w, ts=0.0):
    s = np.exp(1j * np.asarray(w, float) * ts) if ts > 0 else 1j * np.asarray(w, float)
    return np.polyval(num, s) / np.polyval(den, s)


def bode_phase_deg(num, den, w, ts=0.0, h=None):
    """Continuous (unwrapped) bode phase in degrees at w.

    Unwrapping only the requested points is wrong when the true
    phase moves more than 180 deg between two of them while the
    principal values differ by less (step 1298, rand9: -124.5 at
    w=2 to -305.6 at w=5, principal +54.4).  Sample each interval
    densely (geometric) and unwrap the whole chain, anchored at
    the principal angle of the first requested point; h, when
    given, supplies the requested-point responses (singular w=0).
    """
    w = np.asarray(w, float)
    if h is None:
        h = resp(num, den, w, ts)
    pts_w, pts_h, keep = [w[0]], [h[0]], [0]
    for i in range(len(w) - 1):
        a, b = w[i], w[i + 1]
        lo = a if a > 0 else b * 1e-12
        mid = np.geomspace(lo, b, 4002)[1:-1]
        pts_w.extend(mid)
        pts_h.extend(resp(num, den, mid, ts))
        keep.append(len(pts_w))
        pts_w.append(b)
        pts_h.append(h[i + 1])
    ph = np.unwrap(np.angle(np.asarray(pts_h, dtype=complex)))
    return ph[keep] * 180 / np.pi


def sorted_roots(r):
    return np.array(sorted(np.asarray(r, dtype=complex),
                           key=lambda v: (round(v.real, 9), round(v.imag, 9))))


rng = np.random.default_rng(12841284)

# named systems: (label, num, den)
SYS = [
    ("lag1", [1.0], [1.0, 1.0]),
    ("lag2", [2.0], [1.0, 3.0]),
    ("under", [1.0], [1.0, 2.0, 5.0]),
    ("zero2", [1.0, 2.0], [1.0, 3.0, 2.0]),
    ("integ", [1.0], [1.0, 1.0, 0.0]),
    ("biproper", [2.0, 1.0], [1.0, 2.0]),
    ("unstable", [1.0], [1.0, -1.0]),
    ("third", [6.0], [1.0, 6.0, 11.0, 6.0]),
    ("nmp", [-1.0, 1.0], [1.0, 2.0, 1.0]),
    ("resonant", [25.0], [1.0, 1.0, 25.0]),
]
W = np.array([0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 50.0])
T = np.arange(0.0, 4.01, 0.5)  # equally spaced: scipy lsim/step require it

# ---------------------------------------------------------- S01 models
for label, num, den in SYS:
    check("S01-model", f"tfdata {label}", tfdata_src(tf_src(num, den)),
          np.r_[num, den], tol=1e-12)
    check("S01-model", f"pole {label}",
          f"p=pole({tf_src(num, den)}); y=sortrows([real(p) imag(p)]).'(:).';",
          np.array([[v.real, v.imag] for v in sorted_roots(np.roots(den))]).ravel(),
          tol=1e-6)
    zr = np.roots(num) if len(num) > 1 else np.array([])
    check("S01-model", f"zero {label}",
          f"z=zero({tf_src(num, den)}); y=[numel(z) sortrows([real(z) imag(z)]).'(:).'];",
          np.r_[len(zr), np.array([[v.real, v.imag] for v in sorted_roots(zr)]).ravel()]
          if len(zr) else [0.0], tol=1e-6)
    dc = num[-1] / den[-1] if den[-1] != 0 else np.inf
    check("S01-model", f"dcgain {label}", f"y=dcgain({tf_src(num, den)});", [dc], tol=1e-9)
    check("S01-model", f"order/isstable {label}",
          f"sys={tf_src(num, den)}; y=[order(sys) isstable(sys) isct(sys) isdt(sys) "
          f"isproper(sys) issiso(sys)];",
          [len(den) - 1, bool(np.all(np.roots(den).real < 0)), 1, 0, 1, 1], tol=0)
    # tf -> ss -> tf round trip (transfer function, not realisation)
    check("S01-model", f"tf->ss->tf {label}",
          tfdata_src(f"tf(ss({tf_src(num, den)}))"), np.r_[num, den], tol=1e-6)
    # tf -> zpk -> tf round trip
    check("S01-model", f"tf->zpk->tf {label}",
          tfdata_src(f"tf(zpk({tf_src(num, den)}))"), np.r_[num, den], tol=1e-6)

# zpk construction incl. complex pairs, empty z/p, discrete
for label, z, p, k, ts in (
        ("real", [-1.0], [-2.0, -3.0], 4.0, None),
        ("complex", [-1 + 2j, -1 - 2j], [-3.0], 2.0, None),
        ("noz", [], [-1.0, -2.0], 3.0, None),
        ("nop", [-1.0], [], 2.0, None),
        ("disc", [0.5], [0.9, 0.8], 0.1, 0.1)):
    num = k * np.poly(z) if len(z) else np.array([k])
    den = np.poly(p) if len(p) else np.array([1.0])
    expr = f"zpk({mcvec(z) if len(z) else '[]'},{mcvec(p) if len(p) else '[]'},{k}" \
           + (f",{ts})" if ts else ")")
    check("S01-model", f"zpk {label}", tfdata_src(expr),
          np.r_[np.real_if_close(num), np.real_if_close(den)], tol=1e-9)
    check("S01-model", f"zpkdata {label}",
          f"[zz,pp,kk]=zpkdata({expr},'v'); y=[kk numel(zz) numel(pp)];",
          [k, len(z), len(p)], tol=1e-9)

# ss construction / ssdata / ss->tf, MIMO size
A2 = np.array([[-1.0, 1.0], [0.0, -2.0]])
B2 = np.array([[0.0], [1.0]])
C2 = np.array([[1.0, 0.0]])
check("S01-model", "ssdata roundtrip",
      f"sys=ss({mmat(A2)},{mmat(B2)},{mmat(C2)},0); [A,B,C,D]=ssdata(sys); "
      f"y=[A(:).' B.' C D];",
      np.r_[A2.ravel(order="F"), B2.ravel(), C2.ravel(), 0.0], tol=1e-12)
num2, den2 = sp.ss2tf(A2, B2, C2, [[0.0]])
num2 = np.trim_zeros(num2.ravel(), 'f')
if len(num2) == 0:
    num2 = np.array([0.0])
check("S01-model", "ss->tf", tfdata_src(f"ss({mmat(A2)},{mmat(B2)},{mmat(C2)},0)"),
      np.r_[num2.ravel(), den2], tol=1e-9)
check("S01-model", "ss MIMO size",
      "sys=ss([-1 0;0 -2],[1 0;0 1],[1 0;0 1],[0 0;0 0]); y=size(sys);",
      [2, 2], tol=0)
check("S01-model", "tf('s') algebra",
      "s=tf('s'); sys=(s+2)/(s^2+3*s+2); [n,d]=tfdata(sys,'v'); y=[n d];",
      [1, 2, 1, 3, 2], tol=1e-9)
check("S01-model", "tf('z',Ts) algebra",
      "z=tf('z',0.1); sys=1/(z-0.5); [n,d,ts]=tfdata(sys,'v'); y=[n d ts];",
      [1, 1, -0.5, 0.1], tol=1e-12)
# pid parallel / pidstd standard (N=10 default), discrete pid
for label, src, num, den in (
        ("pid P", "pid(2,0,0)", [2.0], [1.0]),
        ("pid PI", "pid(1,2,0)", [1.0, 2.0], [1.0, 0.0]),
        ("pid PID Tf=0", "pid(1,2,3)", [3.0, 1.0, 2.0], [1.0, 0.0]),
        ("pid PID Tf=.1", "pid(1,2,3,0.1)", [3.1, 1.2, 2.0], [0.1, 1.0, 0.0]),
        ("pidstd", "pidstd(1,2,3)", [3.3, 1.15, 0.5], [0.3, 1.0, 0.0]),
        ("pidstd N=5", "pidstd(2,4,1,5)",
         2 * np.array([1 * (1 + 1 / 5) + 0, 0, 0]) + np.array([0, 0, 0]), [1.0])):
    if label == "pidstd N=5":
        # Kp(1+1/(Ti s)+Td s/((Td/N)s+1)), Kp=2,Ti=4,Td=1,N=5:
        # den s(0.2s+1); num 2*[s(0.2s+1)+0.25(0.2s+1)+s^2]
        num = 2 * np.array([1.2, 1.05, 0.25])
        den = np.array([0.2, 1.0, 0.0])
    check("S01-model", label, tfdata_src(src), np.r_[num, den], tol=1e-9)
check("S01-model", "minreal cancels",
      tfdata_src("minreal(tf([1 1],[1 2 1]))"), [1, 1, 1], tol=1e-9)
check("S01-model", "minreal no cancel",
      tfdata_src("minreal(tf(1,[1 3 2]))"), [1, 1, 3, 2], tol=1e-9)
check("S01-model", "tzero", "y=tzero(tf([1 1],[1 2 1]));", [-1.0], tol=1e-9)
check("S01-model", "frd/frdata",
      "sys=frd(tf(1,[1 1]),[0.1 1 10]); [r,w]=frdata(sys); y=[squeeze(r).' w.'];",
      np.r_[resp([1], [1, 1], [0.1, 1, 10]), [0.1, 1, 10]], tol=1e-9)
check("S01-model", "static gain tf",
      "sys=tf(5,1); y=[dcgain(sys) order(sys) step(sys,[0 1]).'];",
      [5, 0, 5, 5], tol=1e-12)
check("S01-model", "zero tf", "sys=tf(0,[1 1]); y=[dcgain(sys) step(sys,[0 1]).'];",
      [0, 0, 0], tol=1e-12)

# ---------------------------------------------------------- S02 time response (continuous)
for label, num, den in SYS:
    if label == "unstable":
        tgrid = np.array([0.0, 0.5, 1.0])
    else:
        tgrid = T
    lti = sp.TransferFunction(num, den)
    _, ystep = sp.step(lti, T=tgrid)
    check("S02-time", f"step {label}",
          f"y=step({tf_src(num, den)},{mvec(tgrid)});", ystep,
          tol=1e-6, shape=(len(tgrid), 1))
    if len(num) < len(den):  # strictly proper: finite impulse
        _, yimp = sp.impulse(lti, T=tgrid)
        check("S02-time", f"impulse {label}",
              f"y=impulse({tf_src(num, den)},{mvec(tgrid)});", yimp, tol=1e-6)
    u = np.sin(tgrid) + 0.5 * np.cos(2 * tgrid)
    _, yls, _ = sp.lsim(lti, u, tgrid)
    check("S02-time", f"lsim sin {label}",
          f"y=lsim({tf_src(num, den)},{mvec(u)},{mvec(tgrid)});", yls, tol=1e-6)
# lsim with initial condition (ss form), initial response, step final time form
x0 = np.array([0.5, -1.0])
yinit = np.array([C2 @ sla.expm(A2 * t) @ x0 for t in T]).ravel()
check("S02-time", "initial ss",
      f"sys=ss({mmat(A2)},{mmat(B2)},{mmat(C2)},0); y=initial(sys,{mvec(x0)},{mvec(T)});",
      yinit, tol=1e-6)
u = np.ones_like(T)
_, yls, _ = sp.lsim(sp.StateSpace(A2, B2, C2, [[0.0]]), u, T, X0=x0)
check("S02-time", "lsim x0 ss",
      f"sys=ss({mmat(A2)},{mmat(B2)},{mmat(C2)},0); "
      f"y=lsim(sys,{mvec(u)},{mvec(T)},{mvec(x0)});", yls, tol=1e-6)
check("S02-time", "step Tf form endpoints",
      "[y,t]=step(tf(1,[1 1]),5); y=[t(1) t(end) y(1) y(end) numel(t)];",
      [0, 5, 0, 1 - np.exp(-5), 201], tol=1e-6)
check_inv("S02-time", "step default grid monotone to DC",
          "[y,t]=step(tf(1,[1 1])); y=[t(1) y(1) y(end)];",
          lambda g: abs(g.ravel()[0]) < 1e-12 and abs(g.ravel()[1]) < 1e-12
          and 0.99 < g.ravel()[2].real <= 1.0,
          "starts 0, ends near DC (default horizon is implementation choice)")
# delays
for kind in ("InputDelay", "OutputDelay"):
    check("S02-time", f"{kind} step",
          f"sys=tf(1,[1 1],'{kind}',0.5); y=step(sys,[0 0.25 1 2]);",
          [0, 0, 1 - np.exp(-0.5), 1 - np.exp(-1.5)], tol=1e-6)
    check("S02-time", f"{kind} bode phase",
          f"sys=tf(1,[1 1],'{kind}',0.5); [m,p]=bode(sys,2); y=[m p];",
          [abs(resp([1], [1, 1], [2])[0]),
           np.angle(resp([1], [1, 1], [2])[0]) * 180 / np.pi - 2 * 0.5 * 180 / np.pi],
          tol=1e-6)

# ---------------------------------------------------------- S03 discrete + c2d/d2c
DSYS = [("dlag", [0.09516258196404048], [1.0, -0.9048374180359596], 0.1),
        ("dzero", [1.0, -0.5], [1.0, -1.7, 0.72], 0.05),
        ("dinteg", [0.05, 0.05], [1.0, -1.0], 0.1),
        ("dunstable", [1.0], [1.0, -1.1], 0.2)]
for label, num, den, ts in DSYS:
    n = 8
    dlti = sp.dlti(num, den, dt=ts)
    _, yd = sp.dstep(dlti, n=n)
    check("S03-disc", f"dstep {label}",
          f"y=step({tf_src(num, den, ts)},{mvec(np.arange(n) * ts)});",
          np.asarray(yd).ravel(), tol=1e-6, shape=(n, 1))
    _, yd = sp.dimpulse(dlti, n=n)
    check("S03-disc", f"dimpulse {label} (1/Ts scale)",
          f"y=impulse({tf_src(num, den, ts)},{mvec(np.arange(n) * ts)});",
          np.asarray(yd).ravel() / ts, tol=1e-6)
    u = np.sin(np.arange(n) * ts)
    _, yd = sp.dlsim(dlti, u)
    check("S03-disc", f"dlsim {label}",
          f"y=lsim({tf_src(num, den, ts)},{mvec(u)},{mvec(np.arange(n) * ts)});",
          np.asarray(yd).ravel(), tol=1e-6)
    check("S03-disc", f"ddcgain/isstable {label}",
          f"sys={tf_src(num, den, ts)}; y=[dcgain(sys) isstable(sys) isdt(sys)];",
          [np.polyval(num, 1) / np.polyval(den, 1) if abs(np.polyval(den, 1)) > 1e-12
           else np.inf,
           bool(np.all(np.abs(np.roots(den)) < 1)), 1], tol=1e-6)

def subst_ratio(num, den, c):
    """H(s), s=c(z-1)/(z+1) -> (num_z, den_z) descending powers."""
    n = len(den) - 1
    def conv(poly):
        out = np.zeros(n + 1)
        m = len(poly) - 1
        for i, coef in enumerate(poly):
            k = m - i  # power of s
            term = coef * c ** k * np.polymul(
                np.poly1d([1.0, -1.0]) ** k, np.poly1d([1.0, 1.0]) ** (n - k))
            tc = np.asarray(term, dtype=float)
            out += np.pad(tc, (n + 1 - len(tc), 0))
        return out
    return conv(num), conv(den)

for label, num, den in SYS[:6] + [SYS[7]]:
    for method, smethod in (("zoh", "zoh"), ("foh", "foh"),
                            ("tustin", "bilinear"), ("impulse", "impulse")):
        if method == "impulse" and len(num) == len(den):
            continue  # biproper impulse-invariant has a delta term; no oracle
        bd, ad, _ = sp.cont2discrete((num, den), 0.1, method=smethod)
        bd = np.trim_zeros(bd.ravel(), 'f')  # MATLAB tf numerator is trimmed
        if len(bd) == 0:
            bd = np.array([0.0])
        check("S03-disc", f"c2d {method} {label}",
              f"sys=c2d({tf_src(num, den)},0.1,'{method}'); "
              f"[n,d,ts]=tfdata(sys,'v'); y=[n d ts];",
              np.r_[bd.ravel(), ad, 0.1], tol=1e-6)
    # prewarp closed form
    wp = 2.0
    c = wp / np.tan(wp * 0.1 / 2)
    bd, ad = subst_ratio(np.asarray(num, float), np.asarray(den, float), c)
    bd, ad = bd / ad[0], ad / ad[0]
    check("S03-disc", f"c2d prewarp {label}",
          f"sys=c2d({tf_src(num, den)},0.1,'prewarp',2); [n,d]=tfdata(sys,'v'); y=[n d];",
          np.r_[bd, ad], tol=1e-6)
    # matched pole-zero: finite zeros/poles map z=exp(s Ts), zeros at
    # infinity (relative degree) map to z=-1, gain matched at DC
    if den[-1] != 0 and num[-1] != 0:
        zr = np.roots(num) if len(num) > 1 else np.array([])
        pr = np.roots(den)
        rel = (len(den) - 1) - (len(num) - 1)
        zd = np.r_[np.exp(zr * 0.1), -np.ones(rel)]
        pd_ = np.exp(pr * 0.1)
        bd = np.poly(zd) if len(zd) else np.array([1.0])
        ad = np.poly(pd_)
        gain = (num[-1] / den[-1]) * np.polyval(ad, 1) / np.polyval(bd, 1)
        check("S03-disc", f"c2d matched {label}",
              f"sys=c2d({tf_src(num, den)},0.1,'matched'); [n,d]=tfdata(sys,'v'); y=[n d];",
              np.r_[np.real_if_close(gain * bd), np.real_if_close(ad)], tol=1e-6)
check("S03-disc", "c2d matched integrator",
      "sys=c2d(tf(1,[1 0]),0.1,'matched'); [n,d]=tfdata(sys,'v'); y=[n d];",
      [0.05, 0.05, 1, -1], tol=1e-9)
check("S03-disc", "c2d default zoh",
      "sys=c2d(tf(1,[1 1]),0.1); [n,d]=tfdata(sys,'v'); y=[n d];",
      [1 - np.exp(-0.1), 1, -np.exp(-0.1)], tol=1e-9)
# d2c: tustin inverse closed form, zoh round trip, 1st-order zoh closed form
for label, num, den, ts in DSYS[:2]:
    # z=(1+sTs/2)/(1-sTs/2): substitute via subst_ratio on reversed polys:
    # build with generic polynomial composition in s
    def compose(poly):
        n = len(den) - 1
        out = np.zeros(n + 1)
        m = len(poly) - 1
        for i, coef in enumerate(poly):
            k = m - i
            term = coef * np.polymul(np.poly1d([ts / 2, 1.0]) ** k,
                                     np.poly1d([-ts / 2, 1.0]) ** (n - k))
            tc = np.asarray(term, dtype=float)
            out += np.pad(tc, (n + 1 - len(tc), 0))
        return out
    bc, ac = compose(np.asarray(num, float)), compose(np.asarray(den, float))
    bc, ac = bc / ac[0], ac / ac[0]
    check("S03-disc", f"d2c tustin {label}",
          f"sys=d2c({tf_src(num, den, ts)},'tustin'); [n,d]=tfdata(sys,'v'); y=[n d];",
          np.r_[bc, ac], tol=1e-6)
for label, num, den in (SYS[0], SYS[2], SYS[3]):
    check("S03-disc", f"d2c(c2d zoh) roundtrip {label}",
          f"sys=d2c(c2d({tf_src(num, den)},0.05,'zoh'),'zoh'); "
          f"[n,d]=tfdata(sys,'v'); y=[n d];",
          np.r_[num, den], tol=1e-4)
    check("S03-disc", f"d2c(c2d tustin) roundtrip {label}",
          f"sys=d2c(c2d({tf_src(num, den)},0.05,'tustin'),'tustin'); "
          f"[n,d]=tfdata(sys,'v'); y=[n d];",
          np.r_[num, den], tol=1e-6)

# ---------------------------------------------------------- S04 frequency response
for label, num, den in SYS:
    h = resp(num, den, W)
    if label == "integ":
        h[0] = complex(-1.0, -np.inf)  # limit of 1/(jw(1+jw)) as w->0+
    check("S04-freq", f"bode {label}",
          f"[m,p,w]=bode({tf_src(num, den)},{mvec(W)}); y=[squeeze(m).' squeeze(p).' w.'];",
          np.r_[np.abs(h), bode_phase_deg(num, den, W, h=h), W], tol=1e-6)
    check("S04-freq", f"nyquist {label}",
          f"[re,im,w]=nyquist({tf_src(num, den)},{mvec(W)}); "
          f"y=[squeeze(re).' squeeze(im).' w.'];",
          np.r_[h.real, h.imag, W], tol=1e-6)
    check("S04-freq", f"freqresp {label}",
          f"y=freqresp({tf_src(num, den)},{mvec(W)}).';", h, tol=1e-6)
    check("S04-freq", f"sigma {label}",
          f"[sv,w]=sigma({tf_src(num, den)},{mvec(W)}); y=[sv.' w.'];",
          np.r_[np.abs(h), W], tol=1e-6)
check("S04-freq", "evalfr complex",
      "y=evalfr(tf(1,[1 1]),(1+2i));", [1 / (2 + 2j)], tol=1e-12)
check("S04-freq", "evalfr discrete z=1",
      "y=evalfr(tf(1,[1 1],0.1),1);", [0.5], tol=1e-12)
for label, num, den, ts in DSYS:
    wd = np.array([0.1, 1.0, 5.0, 20.0])
    h = resp(num, den, wd, ts)
    check("S04-freq", f"bode discrete {label}",
          f"[m,p,w]=bode({tf_src(num, den, ts)},{mvec(wd)}); "
          f"y=[squeeze(m).' squeeze(p).'];",
          np.r_[np.abs(h), bode_phase_deg(num, den, wd, ts, h)], tol=1e-6)
check_inv("S04-freq", "bode default grid (OU)",
          "[m,p,w]=bode(tf(1,[1 1])); y=[numel(w) w(1) w(end)];",
          lambda g: g.ravel()[0].real >= 50 and g.ravel()[1].real > 0
          and g.ravel()[2].real > g.ravel()[1].real,
          "OU: default grid is implementation choice, increasing positive")

def margin_oracle(num, den, ts=0.0):
    hi = np.pi / ts if ts > 0 else 1e6
    w = np.logspace(-8, np.log10(hi), 200001)
    h = resp(num, den, w, ts)
    mag, ph = np.abs(h), np.unwrap(np.angle(h)) * 180 / np.pi
    gm, wcg, pm, wcp = np.inf, np.nan, np.inf, np.nan
    for i in range(len(w) - 1):
        if (ph[i] + 180) * (ph[i + 1] + 180) < 0:
            f = lambda x: np.unwrap(np.angle(resp(num, den, [w[i], x], ts)))[1] \
                + np.angle(resp(num, den, [w[i]], ts))[0] * 0 + np.pi
            # phase via continuous branch anchored at w[i]
            def ph_at(x, i=i):
                hh = resp(num, den, np.logspace(np.log10(w[i]), np.log10(x), 200), ts)
                return ph[i] + np.unwrap(np.angle(hh))[-1] * 180 / np.pi \
                    - np.angle(hh[0]) * 180 / np.pi + 180
            root = brentq(ph_at, w[i], w[i + 1])
            g = 1 / abs(resp(num, den, [root], ts)[0])
            if g < gm:
                gm, wcg = g, root
        if (mag[i] - 1) * (mag[i + 1] - 1) < 0:
            root = brentq(lambda x: abs(resp(num, den, [x], ts)[0]) - 1,
                          w[i], w[i + 1])
            hh = resp(num, den, np.logspace(-8, np.log10(root), 20001), ts)
            p = np.unwrap(np.angle(hh))[-1] * 180 / np.pi
            if 180 + p < pm:
                pm, wcp = 180 + p, root
    return gm, pm, wcg, wcp

for label, num, den in (SYS[0], SYS[4], SYS[7],
                        ("loop10", [10.0], [1.0, 3.0, 2.0, 0.0]),
                        ("loop100", [100.0], [1.0, 6.0, 11.0, 6.0])):
    check("S04-freq", f"margin {label}",
          f"[Gm,Pm,Wcg,Wcp]=margin({tf_src(num, den)}); y=[Gm Pm Wcg Wcp];",
          margin_oracle(num, den), tol=1e-4)
check("S04-freq", "allmargin fields",
      "a=allmargin(tf(1,[1 1 0])); y=[a.GainMargin a.PhaseMargin "
      "a.GMFrequency a.PMFrequency];",
      margin_oracle([1], [1, 1, 0]), tol=1e-4)
# rlocus at given gains: roots of den + k*num
for kvals in ([0.0, 1.0, 10.0],):
    want = []
    for k in kvals:
        want += list(sorted_roots(np.roots(polyadd([1, 3, 2, 0],
                                                   np.r_[np.zeros(1), k * np.array([1.0])]))))
    # documented MATLAB: r has one column per gain (column j =
    # closed-loop roots for k(j)), one row per pole; k a column.
    # (Step 1298: the 1284/1291 oracle had this transposed.)
    check("S04-freq", "rlocus gains",
          f"[r,k]=rlocus(tf(1,[1 3 2 0]),{mvec(kvals)}); "
          f"y=[sortrows([real(r(:,1)) imag(r(:,1))]).'(:).' "
          f"sortrows([real(r(:,2)) imag(r(:,2))]).'(:).' "
          f"sortrows([real(r(:,3)) imag(r(:,3))]).'(:).' k(:).'];",
          np.r_[np.array([[v.real, v.imag] for v in want]).ravel(), kvals], tol=1e-6)
check("S04-freq", "rlocus shape",
      "[r,k]=rlocus(tf(1,[1 3 2]),[0 1 10 100]); y=[size(r) size(k)];",
      [2, 4, 4, 1], tol=0)

# ---------------------------------------------------------- S05 damp/stepinfo/norms
for label, num, den in SYS:
    p = np.roots(den)
    wn = np.abs(p)
    zeta = -p.real / np.where(wn == 0, 1, wn)
    rows = sorted(zip(wn, zeta, p.real, p.imag),
                  key=lambda r: (round(r[0], 9), round(r[1], 9),
                                 round(r[2], 9), round(r[3], 9)))
    check("S05-char", f"damp {label}",
          f"[wn,z,pp]=damp({tf_src(num, den)}); "
          f"y=sortrows([wn z real(pp) imag(pp)]).'(:).';",
          np.array(rows).ravel(), tol=1e-6)
for label, num, den, ts in DSYS[:3]:
    p = np.roots(den)
    s = np.log(p.astype(complex)) / ts
    wn = np.abs(s)
    zeta = np.where(wn == 0, 0.0, -s.real / np.where(wn == 0, 1, wn))
    rows = sorted(zip(wn, zeta, p.real, p.imag),
                  key=lambda r: (round(r[0], 9), round(r[1], 9),
                                 round(r[2], 9), round(r[3], 9)))
    check("S05-char", f"damp discrete {label}",
          f"[wn,z,pp]=damp({tf_src(num, den, ts)}); "
          f"y=sortrows([wn z real(pp) imag(pp)]).'(:).';",
          np.array(rows).ravel(), tol=1e-6)

def stepinfo_oracle(num, den):
    dc = num[-1] / den[-1]
    t = np.linspace(0, 60, 600001)
    _, y = sp.step(sp.TransferFunction(num, den), T=t)
    def cross(level):
        idx = np.where(np.diff(np.sign(y - level)) != 0)[0]
        i = idx[0]
        return t[i] + (level - y[i]) * (t[i + 1] - t[i]) / (y[i + 1] - y[i])
    rise = cross(0.9 * dc) - cross(0.1 * dc)
    outside = np.where(np.abs(y - dc) > 0.02 * abs(dc))[0]
    settle = t[outside[-1]] if len(outside) else 0.0
    peak = y.max() if dc > 0 else y.min()
    overshoot = max(0.0, (peak - dc) / abs(dc) * 100) if dc > 0 else \
        max(0.0, (dc - peak) / abs(dc) * 100)
    return rise, settle, overshoot, peak, t[np.argmax(y) if dc > 0 else np.argmin(y)]

for label, num, den in (SYS[0], SYS[2], SYS[7], SYS[9], SYS[3]):
    rise, settle, over, peak, _ = stepinfo_oracle(num, den)
    check("S05-char", f"stepinfo {label}",
          f"s=stepinfo({tf_src(num, den)}); "
          f"y=[s.RiseTime s.SettlingTime s.Overshoot s.Peak];",
          [rise, settle, over, peak], tol=0.02)
# peak time only where a genuine interior peak exists (underdamped)
_, _, _, _, ptime = stepinfo_oracle(*SYS[9][1:])
check("S05-char", "stepinfo PeakTime resonant",
      f"s=stepinfo({tf_src(*SYS[9][1:])}); y=s.PeakTime;", [ptime], tol=0.02)
check_inv("S05-char", "stepinfo PeakTime monotone (OU)",
          "s=stepinfo(tf(1,[1 2 1])); y=s.PeakTime;",
          lambda g: g.ravel()[0].real > 0,
          "OU: monotone response peak time depends on horizon choice")

def peak_oracle(num, den, ts=0.0):
    hi = np.pi / ts if ts > 0 else 1e6
    w = np.logspace(-8, np.log10(hi), 400001)
    mag = np.abs(resp(num, den, w, ts))
    k = int(np.argmax(mag))
    if k == 0:
        return mag[0], 0.0
    if k == len(w) - 1:
        return mag[k], np.inf
    a, b = np.log(w[k - 1]), np.log(w[k + 1])
    for _ in range(200):
        m1, m2 = a + 0.382 * (b - a), a + 0.618 * (b - a)
        if abs(resp(num, den, [np.exp(m1)], ts)[0]) < \
                abs(resp(num, den, [np.exp(m2)], ts)[0]):
            a = m1
        else:
            b = m2
    f = np.exp(0.5 * (a + b))
    return abs(resp(num, den, [f], ts)[0]), f

for label, num, den in (SYS[0], SYS[2], SYS[5], SYS[9]):
    g, f = peak_oracle(num, den)
    if len(num) == len(den):  # biproper HF gain may be the peak
        hf = abs(num[0] / den[0])
        if hf >= g:
            g, f = hf, np.inf
    check("S05-char", f"getPeakGain {label}",
          f"[g,f]=getPeakGain({tf_src(num, den)}); y=[g f];", [g, f], tol=1e-4)
    check("S05-char", f"norm inf {label}", f"y=norm({tf_src(num, den)},inf);",
          [g], tol=1e-4)
for label, num, den in (SYS[0], SYS[2], SYS[7]):
    A, B, C, D = sp.tf2ss(num, den)
    wc = sla.solve_continuous_lyapunov(A, -B @ B.T)
    check("S05-char", f"norm 2 {label}", f"y=norm({tf_src(num, den)},2);",
          [np.sqrt((C @ wc @ C.T)[0, 0])], tol=1e-6)
    # bandwidth: first frequency where gain drops below 70.79%
    # of DC -- the documented literal -3 dB (dbdrop default -3),
    # 10^(-3/20)=0.7079, NOT the half-power 1/sqrt(2)=0.7071
    # (-3.0103 dB) this oracle used until step 1298.
    dc = abs(num[-1] / den[-1])
    bw = brentq(lambda x: abs(resp(num, den, [x])[0]) - dc * 10 ** (-3 / 20),
                1e-6, 1e4)
    check("S05-char", f"bandwidth {label}", f"y=bandwidth({tf_src(num, den)});",
          [bw], tol=1e-4)
# gram controllability/observability
A3 = np.array([[-1.0, 1.0], [0.0, -2.0]])
B3 = np.array([[0.0], [1.0]])
C3 = np.array([[1.0, 0.0]])
wc = sla.solve_continuous_lyapunov(A3, -B3 @ B3.T)
wo = sla.solve_continuous_lyapunov(A3.T, -C3.T @ C3)
check("S05-char", "gram c",
      f"y=gram(ss({mmat(A3)},{mmat(B3)},{mmat(C3)},0),'c')(:).';",
      wc.ravel(order="F"), tol=1e-9)
check("S05-char", "gram o",
      f"y=gram(ss({mmat(A3)},{mmat(B3)},{mmat(C3)},0),'o')(:).';",
      wo.ravel(order="F"), tol=1e-9)

# ---------------------------------------------------------- S06 interconnections
PAIRS = [(SYS[0], SYS[1]), (SYS[2], SYS[3]), (SYS[4], SYS[0]), (SYS[5], SYS[2])]
for (l1, n1, d1), (l2, n2, d2) in PAIRS:
    n1a, d1a, n2a, d2a = map(lambda v: np.asarray(v, float), (n1, d1, n2, d2))
    check("S06-inter", f"series {l1}x{l2}",
          tfdata_src(f"series({tf_src(n1, d1)},{tf_src(n2, d2)})"),
          np.r_[np.polymul(n1a, n2a), np.polymul(d1a, d2a)], tol=1e-9)
    check("S06-inter", f"parallel {l1}+{l2}",
          tfdata_src(f"parallel({tf_src(n1, d1)},{tf_src(n2, d2)})"),
          np.r_[polyadd(np.polymul(n1a, d2a), np.polymul(n2a, d1a)),
                np.polymul(d1a, d2a)], tol=1e-9)
    for sign, sgn in ((-1, -1), (1, 1)):
        # feedback(sys1,sys2,sign): sys1/(1-sign*sys1*sys2) with
        # sign=-1 default negative feedback
        den_fb = polyadd(np.polymul(d1a, d2a),
                         -sign * np.polymul(n1a, n2a))
        check("S06-inter", f"feedback sign={sign} {l1},{l2}",
              tfdata_src(f"feedback({tf_src(n1, d1)},{tf_src(n2, d2)},{sign})"),
              np.r_[np.polymul(n1a, d2a), den_fb], tol=1e-9)
    check("S06-inter", f"operator * {l1}x{l2}",
          tfdata_src(f"{tf_src(n1, d1)}*{tf_src(n2, d2)}"),
          np.r_[np.polymul(n1a, n2a), np.polymul(d1a, d2a)], tol=1e-9)
    check("S06-inter", f"operator + {l1}+{l2}",
          tfdata_src(f"{tf_src(n1, d1)}+{tf_src(n2, d2)}"),
          np.r_[polyadd(np.polymul(n1a, d2a), np.polymul(n2a, d1a)),
                np.polymul(d1a, d2a)], tol=1e-9)
    check("S06-inter", f"operator - {l1}-{l2}",
          tfdata_src(f"{tf_src(n1, d1)}-{tf_src(n2, d2)}"),
          np.r_[polyadd(np.polymul(n1a, d2a), -np.polymul(n2a, d1a)),
                np.polymul(d1a, d2a)], tol=1e-9)
check("S06-inter", "feedback unity default",
      tfdata_src("feedback(tf(1,[1 1]),1)"), [1, 1, 2], tol=1e-12)
check("S06-inter", "scalar * sys", tfdata_src("2*tf(1,[1 1])"), [2, 1, 1], tol=1e-12)
check("S06-inter", "sys / scalar", tfdata_src("tf(1,[1 1])/2"), [0.5, 1, 1], tol=1e-12)
check("S06-inter", "scalar + sys", tfdata_src("1+tf(1,[1 1])"), [1, 2, 1, 1], tol=1e-12)
check("S06-inter", "inv sys", tfdata_src("inv(tf([1 2],[1 3]))"), [1, 3, 1, 2], tol=1e-12)
check("S06-inter", "sys/sys division",
      tfdata_src("tf(1,[1 1])/tf(2,[1 2])"), [1, 2, 2, 2], tol=1e-12)
check("S06-inter", "discrete feedback scalar",
      tfdata_src("feedback(tf(1,[1 -0.9],0.1),1)"), [1, 1, 0.1], tol=1e-9)
check("S06-inter", "discrete series scalar",
      tfdata_src("series(tf(1,[1 -0.9],0.1),2)"), [2, 1, -0.9], tol=1e-9)
check("S06-inter", "discrete parallel scalar",
      tfdata_src("parallel(tf(1,[1 -0.9],0.1),1)"), [1, 0.1, 1, -0.9], tol=1e-9)
check("S06-inter", "append size",
      "sys=append(tf(1,[1 1]),tf(2,[1 2])); y=size(sys);", [2, 2], tol=0)

# ---------------------------------------------------------- S07 design (lqr/place/...)
LQR_CASES = [
    (np.array([[-1.0]]), np.array([[1.0]]), np.eye(1), np.eye(1)),
    (np.array([[0.0, 1.0], [-2.0, -3.0]]), np.array([[0.0], [1.0]]),
     np.diag([10.0, 1.0]), np.array([[0.5]])),
    (np.array([[-1.0, 1.0], [0.0, -2.0]]), np.array([[1.0], [1.0]]),
     np.eye(2), np.eye(1)),
]
for i, (A, B, Q, R) in enumerate(LQR_CASES):
    S = sla.solve_continuous_are(A, B, Q, R)
    K = np.linalg.solve(R, B.T @ S)
    e = sorted_roots(np.linalg.eigvals(A - B @ K))
    check("S07-design", f"lqr {i}",
          f"[K,S,e]=lqr({mmat(A)},{mmat(B)},{mmat(Q)},{mmat(R)}); "
          f"y=[K S(:).' sortrows([real(e) imag(e)]).'(:).'];",
          np.r_[K.ravel(), S.ravel(order="F"),
                np.array([[v.real, v.imag] for v in e]).ravel()], tol=1e-6)
    check("S07-design", f"care {i}",
          f"[X,L,G]=care({mmat(A)},{mmat(B)},{mmat(Q)},{mmat(R)}); y=[X(:).' G];",
          np.r_[S.ravel(order="F"), K.ravel()], tol=1e-6)
check("S07-design", "lqr sys form",
      "[K,S,e]=lqr(ss(-1,1,1,0),1,1); y=[K S e];",
      [np.sqrt(2) - 1, np.sqrt(2) - 1, -np.sqrt(2)], tol=1e-9)
DLQR_CASES = [(np.array([[0.9]]), np.array([[0.1]]), np.eye(1), np.eye(1)),
              (np.array([[1.0, 0.1], [0.0, 1.0]]), np.array([[0.005], [0.1]]),
               np.eye(2), np.eye(1))]
for i, (A, B, Q, R) in enumerate(DLQR_CASES):
    S = sla.solve_discrete_are(A, B, Q, R)
    K = np.linalg.solve(R + B.T @ S @ B, B.T @ S @ A)
    e = sorted_roots(np.linalg.eigvals(A - B @ K))
    check("S07-design", f"dlqr {i}",
          f"[K,S,e]=dlqr({mmat(A)},{mmat(B)},{mmat(Q)},{mmat(R)}); "
          f"y=[K S(:).' sortrows([real(e) imag(e)]).'(:).'];",
          np.r_[K.ravel(), S.ravel(order="F"),
                np.array([[v.real, v.imag] for v in e]).ravel()], tol=1e-6)
    check("S07-design", f"dare {i}",
          f"[X,L,G]=dare({mmat(A)},{mmat(B)},{mmat(Q)},{mmat(R)}); y=[X(:).' G];",
          np.r_[S.ravel(order="F"), K.ravel()], tol=1e-6)
PLACE_CASES = [
    (np.diag([-1.0, -2.0]), np.array([[1.0], [1.0]]), [-3.0, -4.0]),
    (np.array([[0.0, 1.0], [-2.0, -3.0]]), np.array([[0.0], [1.0]]),
     [-2 + 2j, -2 - 2j]),
    (np.array([[0.0, 1.0, 0.0], [0.0, 0.0, 1.0], [-6.0, -11.0, -6.0]]),
     np.array([[0.0], [0.0], [1.0]]), [-2.0, -3.0, -4.0]),
]
for i, (A, B, poles) in enumerate(PLACE_CASES):
    K = sp.place_poles(A, B, poles).gain_matrix
    check("S07-design", f"place {i}",
          f"y=place({mmat(A)},{mmat(B)},{mcvec(poles)});", K.ravel(), tol=1e-6)
    # Ackermann closed form: K = [0..0 1] ctrb^-1 phi(A)
    n = len(A)
    ctrb = np.hstack([np.linalg.matrix_power(A, k) @ B for k in range(n)])
    phi = sum(c * np.linalg.matrix_power(A, n - k)
              for k, c in enumerate(np.poly(poles)))
    Kack = np.eye(n)[-1] @ np.linalg.inv(ctrb) @ phi
    check("S07-design", f"acker {i}",
          f"y=acker({mmat(A)},{mmat(B)},{mcvec(poles)});", Kack, tol=1e-6)
    check("S07-design", f"ctrb {i}", f"y=ctrb({mmat(A)},{mmat(B)})(:).';",
          ctrb.ravel(order="F"), tol=1e-9)
    C = np.eye(1, n)
    obsv = np.vstack([C @ np.linalg.matrix_power(A, k) for k in range(n)])
    check("S07-design", f"obsv {i}", f"y=obsv({mmat(A)},{mmat(C)})(:).';",
          obsv.ravel(order="F"), tol=1e-9)
check_inv("S07-design", "place MIMO closed-loop poles",
          "A=[-1 0;0 -2]; B=eye(2); K=place(A,B,[-3 -4]); "
          "e=eig(A-B*K); y=sort(e).';",
          lambda g: np.allclose(np.sort(g.ravel().real), [-4, -3], atol=1e-6),
          "closed-loop poles at -3,-4 (MIMO gain not unique)")
for i, (A, Q) in enumerate([(np.diag([-1.0, -2.0]), np.eye(2)),
                            (np.array([[-1.0, 1.0], [0.0, -2.0]]),
                             np.array([[2.0, 0.5], [0.5, 1.0]]))]):
    X = sla.solve_continuous_lyapunov(A, -Q)
    check("S07-design", f"lyap {i}", f"y=lyap({mmat(A)},{mmat(Q)})(:).';",
          X.ravel(order="F"), tol=1e-9)
    Ad = np.array([[0.9, 0.1], [0.0, 0.8]])
    Xd = sla.solve_discrete_lyapunov(Ad, Q)
    check("S07-design", f"dlyap {i}", f"y=dlyap({mmat(Ad)},{mmat(Q)})(:).';",
          Xd.ravel(order="F"), tol=1e-9)
check("S07-design", "esort", "y=esort([-1 -3 -2]);", [-1, -2, -3], tol=0)
check("S07-design", "dsort", "y=dsort([0.5 0.9 -0.2]);", [0.9, 0.5, -0.2], tol=0)

# ---------------------------------------------------------- S08 seeded random systems
for trial in range(12):
    order = int(rng.integers(1, 5))
    poles = []
    while len(poles) < order:
        if order - len(poles) >= 2 and rng.random() < 0.5:
            re, im = -rng.uniform(0.2, 3), rng.uniform(0.5, 4)
            poles += [re + 1j * im, re - 1j * im]
        else:
            poles.append(-rng.uniform(0.2, 4))
    den = np.real_if_close(np.poly(poles)).real
    nzero = int(rng.integers(0, order))
    num = rng.standard_normal(nzero + 1)
    if abs(num[-1]) < 0.2:
        num[-1] = 0.7
    label = f"rand{trial} ord{order}"
    check("S08-random", f"pole {label}",
          f"p=pole({tf_src(num, den)}); y=sortrows([real(p) imag(p)]).'(:).';",
          np.array([[v.real, v.imag] for v in sorted_roots(poles)]).ravel(), tol=1e-5)
    check("S08-random", f"dcgain {label}", f"y=dcgain({tf_src(num, den)});",
          [num[-1] / den[-1]], tol=1e-9)
    h = resp(num, den, W)
    check("S08-random", f"bode {label}",
          f"[m,p]=bode({tf_src(num, den)},{mvec(W)}); y=[squeeze(m).' squeeze(p).'];",
          np.r_[np.abs(h), bode_phase_deg(num, den, W, h=h)], tol=1e-5)
    _, ystep = sp.step(sp.TransferFunction(num, den), T=T)
    check("S08-random", f"step {label}",
          f"y=step({tf_src(num, den)},{mvec(T)});", ystep, tol=1e-5)
    den_fb = polyadd(den, num)
    check("S08-random", f"feedback unity {label}",
          tfdata_src(f"feedback({tf_src(num, den)},1)"),
          np.r_[num, den_fb], tol=1e-9)
    bd, ad, _ = sp.cont2discrete((num, den), 0.07, method="zoh")
    bd = np.trim_zeros(bd.ravel(), 'f')
    if len(bd) == 0:
        bd = np.array([0.0])
    check("S08-random", f"c2d zoh {label}",
          f"sys=c2d({tf_src(num, den)},0.07,'zoh'); [n,d]=tfdata(sys,'v'); y=[n d];",
          np.r_[bd.ravel(), ad], tol=1e-6)

# ---------------------------------------------------------- S09 gensig / edges
t_g = np.arange(0, 3.01, 0.5)
check("S09-edge", "gensig sin",
      "[u,t]=gensig('sin',6.283185307179586,3,0.5); y=[u.' t.'];",
      np.r_[np.sin(t_g), t_g], tol=1e-9)
check("S09-edge", "gensig pulse",
      "[u,t]=gensig('pulse',2,3,0.5); y=u.';",
      [1, 0, 0, 0, 1, 0, 0], tol=0)
check_inv("S09-edge", "gensig square (OU)",
          "[u,t]=gensig('square',2,3,0.5); y=u.';",
          lambda g: set(np.round(g.ravel().real, 9)) <= {-1.0, 0.0, 1.0},
          "OU: square phase/levels convention not pinned to an oracle here")
check_err("S09-edge", "c2d negative Ts", "y=c2d(tf(1,[1 1]),-0.1);")
check_err("S09-edge", "c2d discrete input", "y=c2d(tf(1,[1 1],0.1),0.1);")
check_err("S09-edge", "d2c continuous input", "y=d2c(tf(1,[1 1]));")
check_err("S09-edge", "feedback Ts mismatch",
      "y=feedback(tf(1,[1 1],0.1),tf(1,[1 2]));")
check_err("S09-edge", "tf zero denominator", "y=tf(1,[0 0]);")
check_err("S09-edge", "ss dimension mismatch",
      "y=ss([-1 0;0 -2],[1;1;1],[1 1],0);")
check_err("S09-edge", "place repeated pole SISO",
      "y=place([-1 0;0 -2],[1;1],[-3 -3]);")
check_err("S09-edge", "lqr R=0", "y=lqr(-1,1,1,0);")
check_err("S09-edge", "bode negative w", "y=bode(tf(1,[1 1]),[-1 1]);")
check_err("S09-edge", "step decreasing t", "y=step(tf(1,[1 1]),[2 1]);")
check_err("S09-edge", "c2d unknown method", "y=c2d(tf(1,[1 1]),0.1,'bogus');")
check_err("S09-edge", "feedback sign 2", "y=feedback(tf(1,[1 1]),1,2);")
check("S09-edge", "Ts=-1 unspecified discrete step",
      "y=step(tf(1,[1 1],-1),[0 1 2]);", [0, 1, 0], tol=1e-12)
check("S09-edge", "improper tf allowed, isproper false",
      "sys=tf([1 0 0],[1 1]); y=isproper(sys);", [0], tol=0)

if __name__ == "__main__":
    print(f"cases={CASES} invariant_cases={INVARIANT_CASES} "
          f"mismatches={len(MISMATCHES)}")
    for sec in sorted(TOTAL_BY_SEC):
        print(f"  {sec}: green {GREEN_BY_SEC.get(sec, 0)}/{TOTAL_BY_SEC[sec]}")
    from collections import Counter
    print("mismatch labels:", Counter(m[1].split(' ')[0] for m in MISMATCHES))
    for sec, label, src, got, want in MISMATCHES:
        print(f"MISMATCH {sec} {label}\n  src={src[:110]}\n  got ={got}\n  want={want}")
