#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1159 differential fuzzer: control systems, uncovered forms (Lane 2).

Family choice, with coverage evidence: control was deeply fuzzed at step
246 (9,102 cases) and step 330 (36,465 elements), its D1-D13 catalogue
closed at step 333, and the remaining documented names fuzzed at step 710
(icare/gcare/genss/sumblk/...).  Repeating that surface would recount old
witnesses.  This pass therefore fuzzes the forms those passes did not
assert, in the manner of step 1153 (financial uncovered sub-surfaces):
continuous-time delay in time responses, stepinfo/lsiminfo option forms
and struct fields, the documented lsim x0=[] placeholder with a method,
modred's default method, frd frequency responses, extra documented
outputs (zero gain, norm peak frequency), hinfnorm tolerance, one-argument
loopsens, MIMO tf cell form and system concatenation, system forms of
ctrb/obsv/dlqr, pidtuneOptions, LTI property defaults, freqresp at Inf,
gensig square phase, and documented names still absent (plot family,
iopzmap, gangof4, robust/uncertain names).  The core asserted at steps
246/330/333 (dcgain/pole/zero/damp/bode/margin/c2d methods/feedback/
series/parallel/lqr/lyap/place/gram/step/impulse without delay/rlocus/
getPeakGain/bandwidth/pid data/conversions) is re-asserted only as a
green control.

Oracle-proven (independent computation in this script): scipy.signal
cont2discrete for lsim zoh/foh, closed forms for first/second-order step,
impulse, stepinfo thresholds, margins of K/(s(s+a)), peak gain of a
resonant second order, balanced-truncation DC gain via grammians
(square-root balancing), Hankel singular values, c2d zoh/tustin/matched
coefficients, pid parallel coefficients.
Doc-assumed (documented MathWorks forms from memory, no live MATLAB on
this machine; labelled as such in the note): existence of the named
functions, stepinfo/lsiminfo field lists, modred default 'truncate',
loopsens(L) one-argument form, [z,gain]=zero, [ninf,fpeak]=norm(sys,inf),
hinfnorm(sys,tol), ctrb(sys)/obsv(sys)/dlqr(sys,Q,R) system forms,
pidtuneOptions, LTI property defaults (Name/Notes/TimeUnit/UserData),
MIMO tf cell form, [sys1 sys2] concatenation semantics, gensig square
starting at 1, freqresp(sys,Inf)=0 for strictly proper sys.

Not asserted: exact error text, class/isa representation (struct, known),
place repeated poles (documented multiplicity restriction), parallel
unequal delays (named error, honest remainder of step 333), margin phase
margin Inf convention, damp pole ordering, size(frd,3).
"""
from collections import Counter

import numpy as np
from scipy import signal
from scipy.linalg import solve_continuous_lyapunov

import mr

SEED = 11591159
CASES = 0
ELEMENTS = 0
MISMATCHES = []
rng = np.random.default_rng(SEED)


def fmt(x):
    return "%.17g" % float(x)


def vec(v, col=False):
    v = np.asarray(v, dtype=float).ravel()
    return "[" + (";" if col else " ").join(fmt(x) for x in v) + "]"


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


def check_pred(cls, src, pred, want_desc, elements=1):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += elements
    try:
        got = run_y(src)
    except Exception as e:  # noqa: BLE001
        record(cls, src, "ERR " + str(e)[:100], want_desc)
        return None
    try:
        ok = bool(pred(got))
    except Exception as e:  # noqa: BLE001
        ok = False
        got = "pred ERR " + str(e)[:60]
    if not ok:
        record(cls, src, got.tolist() if isinstance(got, np.ndarray) else got,
               want_desc)
    return got


# ------------------------------------------- A. documented names absent
PLOTNAMES = ("iopzmap gangof4 pzplot rlocusplot stepplot bodeplot "
             "nyquistplot nicholsplot marginplot lsimplot initialplot "
             "impulseplot sigmaplot").split()
ROBUSTNAMES = ("TuningGoal hinfstruct diskgain usample usubs ucover "
               "getNominal getUncertainty coprimefact balancmr dlqe").split()
for name in PLOTNAMES:
    check_num("missing-plot-names", f"y=exist('{name}');", [[5.0]])
for name in ROBUSTNAMES:
    check_num("missing-robust-names", f"y=exist('{name}');", [[5.0]])

# ------------------------------------------- B. continuous delay in time
# sys = K*a/(s+a) with InputDelay tau: step/lsim(unit) = K(1-exp(-a(t-tau)))
# for t>=tau else 0; impulse = K*a*exp(-a(t-tau)) for t>=tau else 0.
for _ in range(80):
    a = float(rng.uniform(0.3, 3.0))
    K = float(rng.uniform(0.5, 4.0))
    tau = float(rng.uniform(0.2, 1.5))
    t = np.array([0.0, tau / 2, tau, tau + 0.3 / a, tau + 1.0 / a,
                  tau + 3.0 / a])
    tt = np.maximum(t - tau, 0.0)
    step_want = np.where(t < tau, 0.0, K * (1 - np.exp(-a * tt)))
    imp_want = np.where(t < tau, 0.0, K * a * np.exp(-a * tt))
    base = (f"sys=tf([{fmt(K * a)}],[1 {fmt(a)}],'InputDelay',{fmt(tau)}); ")
    check_num("delay-time-response",
              base + f"[y,t]=step(sys,{vec(t, col=True)});", step_want[:, None],
              tol=1e-6)
    check_num("delay-time-response",
              base + f"[y,t]=impulse(sys,{vec(t, col=True)});",
              imp_want[:, None], tol=1e-6)
    check_num("delay-time-response",
              base + f"[y,t]=lsim(sys,ones({len(t)},1),{vec(t, col=True)});",
              step_want[:, None], tol=1e-6)
# feedback with internal delay: y=0 before tau, dc K/(1+K) at the end
for _ in range(40):
    a = float(rng.uniform(0.5, 2.0))
    K = float(rng.uniform(0.5, 3.0))
    tau = float(rng.uniform(0.3, 1.0))
    src = (f"sys=tf([{fmt(K * a)}],[1 {fmt(a)}],'InputDelay',{fmt(tau)}); "
           f"cl=feedback(sys,1); [y,t]=step(cl,[0;{fmt(tau / 2)};"
           f"{fmt(tau + 30 / a)}]); y=[y(1) y(2) y(3)];")
    check_num("delay-feedback-step", src,
              [[0.0, 0.0, K / (1 + K)]], tol=1e-5)

# ------------------------------------------- C. stepinfo options
for _ in range(60):
    a = float(rng.uniform(0.3, 3.0))
    K = float(rng.uniform(0.5, 4.0))
    lo = float(rng.uniform(0.02, 0.3))
    hi = float(rng.uniform(0.7, 0.98))
    th = float(rng.uniform(0.005, 0.2))
    base = f"sys=tf([{fmt(K * a)}],[1 {fmt(a)}]); "
    check_num("stepinfo-options",
              base + f"S=stepinfo(sys,'RiseTimeLimits',[{fmt(lo)} {fmt(hi)}]);"
                     " y=S.RiseTime;",
              [[(-np.log(1 - hi) + np.log(1 - lo)) / a]], tol=1e-5)
    check_num("stepinfo-options",
              base + f"S=stepinfo(sys,'SettlingTimeThreshold',{fmt(th)});"
                     " y=S.SettlingTime;",
              [[-np.log(th) / a]], tol=1e-5)

# ------------------------------------------- D. lsim x0=[] + method
for i in range(80):
    a = float(rng.uniform(0.3, 3.0))
    K = float(rng.uniform(0.5, 3.0))
    dt = float(rng.uniform(0.05, 0.5))
    n = 6
    u = rng.uniform(-1, 2, n)
    t = dt * np.arange(n)
    method = "zoh" if i % 2 == 0 else "foh"
    # oracle: exact discretisation of ss(-a, K*a, 1, 0), x0 = 0
    dsys = signal.cont2discrete((np.array([[-a]]), np.array([[K * a]]),
                                 np.array([[1.0]]), np.array([[0.0]])), dt,
                                 method=method)
    Ad, Bd, Cd, Dd = (float(np.asarray(x).ravel()[0]) for x in dsys[:4])
    x = 0.0
    want = []
    for uk in u:
        want.append(Cd * x + Dd * uk)
        x = Ad * x + Bd * uk
    if i % 4 < 2:
        mk = f"sys=ss({fmt(-a)},{fmt(K * a)},1,0); "
    else:
        mk = f"sys=tf([{fmt(K * a)}],[1 {fmt(a)}]); "
    check_num("lsim-method-placeholder",
              mk + f"[y,t]=lsim(sys,{vec(u, col=True)},{vec(t, col=True)},"
                   f"[],'{method}');",
              np.asarray(want)[:, None], tol=1e-6)

# ------------------------------------------- E. stepinfo/lsiminfo fields
STEP_FIELDS = ["RiseTime", "TransientTime", "SettlingTime", "SettlingMin",
               "SettlingMax", "Overshoot", "Undershoot", "Peak", "PeakTime"]
LSIM_FIELDS = ["SettlingTime", "TransientTime", "SteadyState",
               "SettlingMin", "SettlingMax", "Undershoot", "Overshoot",
               "Peak", "PeakTime"]
for _ in range(30):
    a = float(rng.uniform(0.5, 2.0))
    fields = " ".join(f"isfield(S,'{f}')" for f in STEP_FIELDS)
    check_num("stepinfo-fields",
              f"S=stepinfo(tf([{fmt(a)}],[1 {fmt(a)}])); y=[{fields}];",
              [[1.0] * len(STEP_FIELDS)])
    fields = " ".join(f"isfield(S,'{f}')" for f in LSIM_FIELDS)
    check_num("lsiminfo-fields",
              f"[yy,tt]=step(tf([{fmt(a)}],[1 {fmt(a)}]),0:0.05:8); "
              f"S=lsiminfo(yy,tt,1); y=[{fields}];",
              [[1.0] * len(LSIM_FIELDS)])

# ------------------------------------------- F. modred default method
def balanced_truncate_dc(A, B, C, elim):
    """DC gain after balanced truncation (square-root balancing)."""
    Wc = solve_continuous_lyapunov(A, -B @ B.T)
    Wo = solve_continuous_lyapunov(A.T, -C.T @ C)
    # Cholesky factors Wc = Lc Lc', Wo = Lo Lo'
    Lc = np.linalg.cholesky(Wc)
    Lo = np.linalg.cholesky(Wo)
    U, s, Vt = np.linalg.svd(Lo.T @ Lc)
    keep = [i for i in range(len(s)) if i not in elim]
    # balancing transform T: x_bal = T x, T = s^-1/2 U' Lo'
    T = np.diag(s ** -0.5) @ U.T @ Lo.T
    Ti = Lc @ Vt.T @ np.diag(s ** -0.5)
    Ab = T @ A @ Ti
    Bb = T @ B
    Cb = C @ Ti
    Ak = Ab[np.ix_(keep, keep)]
    Bk = Bb[keep]
    Ck = Cb[:, keep]
    return float((-Ck @ np.linalg.solve(Ak, Bk)).ravel()[0])


for _ in range(60):
    a = float(rng.uniform(0.5, 2.0))
    b = float(rng.uniform(8.0, 20.0))
    A = np.diag([-a, -b])
    B = np.ones((2, 1))
    C = np.ones((1, 2))
    want_dc = balanced_truncate_dc(A, B, C, elim=[1])
    check_num("modred-default",
              f"sys=ss([{fmt(-a)} 0;0 {fmt(-b)}],[1;1],[1 1],0); "
              "r=modred(sys,2); y=[order(r) dcgain(r)];",
              [[1.0, want_dc]], tol=1e-6)

# ------------------------------------------- G. frd frequency responses
for _ in range(60):
    a = float(rng.uniform(0.3, 3.0))
    K = float(rng.uniform(0.5, 3.0))
    w = np.sort(rng.uniform(0.05, 20.0, 3))
    H = K * a / (1j * w + a)
    base = (f"sys=frd(tf([{fmt(K * a)}],[1 {fmt(a)}]),{vec(w)}); ")
    check_num("frd-response", base + "[mag,ph,ww]=bode(sys); y=[mag ph];",
              np.column_stack([np.abs(H), np.degrees(np.angle(H))]),
              tol=1e-6)
    check_num("frd-response", base + "[re,im,ww]=nyquist(sys); y=[re im];",
              np.column_stack([H.real, H.imag]), tol=1e-6)
    check_num("frd-response", base + "[sv,ww]=sigma(sys); y=sv;",
              np.abs(H)[:, None], tol=1e-6)

# ------------------------------------------- H. extra documented outputs
for _ in range(60):
    z = float(rng.uniform(-3, 3))
    p1 = float(rng.uniform(-4, -0.5))
    p2 = float(rng.uniform(-4, -0.5))
    g = float(rng.uniform(0.5, 5.0))
    num = g * np.array([1.0, -z])
    den = np.poly([p1, p2])
    check_num("zero-gain-output",
              f"sys=tf({vec(num)},{vec(den)}); [zz,gg]=zero(sys); y=[zz gg];",
              [[z, g]], tol=1e-8)
for _ in range(60):
    wn = float(rng.uniform(0.5, 4.0))
    zeta = float(rng.uniform(0.03, 0.5))
    peak = 1.0 / (2 * zeta * wn ** 2 * np.sqrt(1 - zeta ** 2))
    fpeak = wn * np.sqrt(1 - 2 * zeta ** 2)
    base = f"sys=tf([1],[1 {fmt(2 * zeta * wn)} {fmt(wn ** 2)}]); "
    check_num("norm-peak-output", base + "[n,f]=norm(sys,inf); y=[n f];",
              [[peak, fpeak]], tol=1e-5)
    check_num("hinfnorm-tol", base + "y=hinfnorm(sys,1e-6);",
              [[peak]], tol=1e-5)
for _ in range(40):
    a = float(rng.uniform(0.5, 3.0))
    K = float(rng.uniform(0.5, 5.0))
    # L = K/(s(s+a)): So = 1/(1+L) dc 0, To = L/(1+L) dc 1
    check_num("loopsens-one-arg",
              f"L=tf([{fmt(K)}],[1 {fmt(a)} 0]); S=loopsens(L); "
              "y=[dcgain(S.So) dcgain(S.To)];",
              [[0.0, 1.0]], tol=1e-8)

# ------------------------------------------- I. MIMO tf / concatenation
for _ in range(40):
    a = float(rng.uniform(0.5, 3.0))
    b = float(rng.uniform(0.5, 3.0))
    # 1x2 MIMO tf cell form: [1/(s+a), 2/(s+b)] dc = [1/a, 2/b]
    check_num("mimo-tf-cell",
              f"sys=tf({{1 2}},{{[1 {fmt(a)}] [1 {fmt(b)}]}}); y=dcgain(sys);",
              [[1 / a, 2 / b]], tol=1e-8)
    check_num("sys-concat",
              f"s1=tf([1],[1 {fmt(a)}]); s2=tf([2],[1 {fmt(b)}]); "
              "y=dcgain([s1 s2]);",
              [[1 / a, 2 / b]], tol=1e-8)

# ------------------------------------------- J. system forms ctrb/obsv/dlqr
for _ in range(40):
    a = float(rng.uniform(0.5, 3.0))
    b = float(rng.uniform(0.5, 3.0))
    if abs(a - b) < 0.2:
        b = a + 0.7
    A = np.diag([-a, -b])
    B = np.ones((2, 1))
    C = np.ones((1, 2))
    ctrb_want = np.hstack([B, A @ B])
    obsv_want = np.vstack([C, C @ A])
    mk = f"sys=ss([{fmt(-a)} 0;0 {fmt(-b)}],[1;1],[1 1],0); "
    check_num("ctrb-obsv-sysform", mk + "y=ctrb(sys);", ctrb_want, tol=1e-8)
    check_num("ctrb-obsv-sysform", mk + "y=obsv(sys);", obsv_want, tol=1e-8)
for _ in range(40):
    ad = float(rng.uniform(0.1, 0.9))
    # scalar DARE: S = ad^2 S - ad^2 S^2/(1+S) + 1 ; K = ad S/(1+S)
    from scipy.linalg import solve_discrete_are
    S = float(solve_discrete_are([[ad]], [[1.0]], [[1.0]], [[1.0]])[0, 0])
    K = ad * S / (1 + S)
    check_num("dlqr-sysform",
              f"sys=ss({fmt(ad)},1,1,0,0.1); [K,S,e]=dlqr(sys,1,1); y=K;",
              [[K]], tol=1e-8)

# ------------------------------------------- K. pidtuneOptions / properties
for _ in range(20):
    pm = float(rng.uniform(30, 80))
    check_pred("pidtune-options",
               f"sys=tf([1],[1 1]); opts=pidtuneOptions('PhaseMargin',"
               f"{fmt(pm)}); c=pidtune(sys,'PI',opts); y=dcgain(c);",
               lambda g: np.isfinite(np.asarray(g, dtype=float)).all()
               or np.isinf(np.asarray(g, dtype=float)).all(),
               "pidtune with pidtuneOptions returns a controller")
for _ in range(20):
    a = float(rng.uniform(0.5, 3.0))
    check_pred("lti-property-defaults",
               f"sys=tf([1],[1 {fmt(a)}]); y=sys.Name;",
               lambda g: g == "" or (isinstance(g, np.ndarray) and g.size == 0),
               "Name default ''")
    check_pred("lti-property-defaults",
               f"sys=tf([1],[1 {fmt(a)}]); y=sys.TimeUnit;",
               lambda g: g == "seconds",
               "TimeUnit default 'seconds'")

# ------------------------------------------- L. freqresp Inf / gensig square
for _ in range(20):
    a = float(rng.uniform(0.5, 3.0))
    check_num("freqresp-inf", f"y=freqresp(tf([1],[1 {fmt(a)}]),Inf);",
              [[0.0]], tol=1e-12)
for _ in range(60):
    period = float(rng.choice([1.0, 2.0, 4.0]))
    dt = period / 8
    t = dt * np.arange(9)
    want = np.where((t % period) < period / 2, 1.0, 0.0)
    check_num("gensig-square",
              f"[u,tt]=gensig('square',{fmt(period)},{fmt(period)},"
              f"{fmt(dt)}); y=u;",
              want[:, None], tol=1e-12)

# ------------------------------------------- M. green control (steps 246/330)
for _ in range(50):
    a = float(rng.uniform(0.3, 3.0))
    K = float(rng.uniform(0.5, 4.0))
    base = f"sys=tf([{fmt(K * a)}],[1 {fmt(a)}]); "
    check_num("green", base + "y=[dcgain(sys) pole(sys) order(sys)];",
              [[K, -a, 1.0]], tol=1e-8)
    w = float(rng.uniform(0.05, 10.0))
    H = K * a / (1j * w + a)
    check_num("green", base + f"[mag,ph]=bode(sys,{fmt(w)}); y=[mag ph];",
              [[abs(H), np.degrees(np.angle(H))]], tol=1e-8)
    check_num("green", base + f"y=freqresp(sys,{fmt(w)});", [[H]], tol=1e-8)
    t = np.array([0.0, 0.5 / a, 2.0 / a])
    check_num("green", base + f"[y,tt]=step(sys,{vec(t, col=True)});",
              (K * (1 - np.exp(-a * t)))[:, None], tol=1e-8)
    check_num("green", base + f"[y,tt]=impulse(sys,{vec(t, col=True)});",
              (K * a * np.exp(-a * t))[:, None], tol=1e-8)
    # bandwidth -3 dB: |H(jw)| = K/sqrt(2) at w=a (approx, dbdrop -3.0103)
    check_num("green", base + "y=bandwidth(sys,-3.010299956639812);",
              [[a]], tol=1e-5)
    check_num("green", base + "[g,f]=getPeakGain(sys); y=[g f];",
              [[K, 0.0]], tol=1e-6)
for _ in range(40):
    a = float(rng.uniform(0.5, 3.0))
    K = float(rng.uniform(0.5, 5.0))
    # margin of K/(s(s+a)): phase crossover none (Gm inf);
    # gain crossover solves w^2(w^2+a^2)=K^2, Pm = 90 - atan(w/a) deg... 
    # phase = -90 - atan(w/a), Pm = 180-90-atan(w/a) = 90-atan(w/a)
    w2 = (-a ** 2 + np.sqrt(a ** 4 + 4 * K ** 2)) / 2
    wcp = np.sqrt(w2)
    pm = 90 - np.degrees(np.arctan(wcp / a))
    check_num("green",
              f"sys=tf([{fmt(K)}],[1 {fmt(a)} 0]); "
              "[Gm,Pm,Wcg,Wcp]=margin(sys); y=[Pm Wcp];",
              [[pm, wcp]], tol=1e-5)
    # feedback / series / parallel dc gains
    check_num("green",
              f"s1=tf([{fmt(K)}],[1 {fmt(a)}]); s2=tf([1],[1 2]); "
              "y=[dcgain(feedback(s1,1)) dcgain(series(s1,s2)) "
              "dcgain(parallel(s1,s2))];",
              [[(K / a) / (1 + K / a), (K / a) * 0.5, K / a + 0.5]], tol=1e-8)
    # c2d zoh/tustin coefficients for K*a/(s+a)
    Ts = 0.1
    ez = np.exp(-a * Ts)
    check_num("green",
              f"d=c2d(tf([{fmt(K * a)}],[1 {fmt(a)}]),{Ts},'zoh'); "
              "[n,dn]=tfdata(d,'v'); y=[n dn];",
              [[K * (1 - ez), 1.0, -ez]], tol=1e-8)
    # tustin: s -> 2/Ts (z-1)/(z+1)
    c = 2 / Ts
    num = K * a * np.array([1.0, 1.0])
    den = np.array([c + a, -c + a])
    check_num("green",
              f"d=c2d(tf([{fmt(K * a)}],[1 {fmt(a)}]),{Ts},'tustin'); "
              "[n,dn]=tfdata(d,'v'); y=[n dn];",
              [np.concatenate([num / den[0], den / den[0]])], tol=1e-8)
for _ in range(40):
    wn = float(rng.uniform(0.5, 4.0))
    zeta = float(rng.uniform(0.05, 0.9))
    # stepinfo default: overshoot % and peak time of 1/(s^2+2z wn s+wn^2)
    overshoot = 100 * np.exp(-np.pi * zeta / np.sqrt(1 - zeta ** 2))
    peak_time = np.pi / (wn * np.sqrt(1 - zeta ** 2))
    check_num("green",
              f"S=stepinfo(tf([{fmt(wn ** 2)}],[1 {fmt(2 * zeta * wn)} "
              f"{fmt(wn ** 2)}])); y=[S.Overshoot S.PeakTime];",
              [[overshoot, peak_time]], tol=1e-4)
    # damp
    check_num("green",
              f"[wnn,zz]=damp(tf([1],[1 {fmt(2 * zeta * wn)} "
              f"{fmt(wn ** 2)}])); y=[wnn(1) zz(1)];",
              [[wn, zeta]], tol=1e-8)
for _ in range(40):
    a = float(rng.uniform(0.5, 3.0))
    b = float(rng.uniform(0.5, 3.0))
    if abs(a - b) < 0.2:
        b = a + 0.7
    A = np.diag([-a, -b])
    B = np.ones((2, 1))
    C = np.ones((1, 2))
    Wc = solve_continuous_lyapunov(A, -B @ B.T)
    check_num("green",
              f"sys=ss([{fmt(-a)} 0;0 {fmt(-b)}],[1;1],[1 1],0); "
              "y=gram(sys,'c');",
              Wc, tol=1e-8)
    # lqr scalar: K = sqrt(a^2+1)-a for A=-a,B=1,Q=R=1... CARE: -2aS-S^2+1=0
    S = -a + np.sqrt(a ** 2 + 1)
    check_num("green", f"[K,S,e]=lqr({fmt(-a)},1,1,1); y=[K S e];",
              [[S, S, -a - S]], tol=1e-8)
    # lyap(A,Q): A X + X A' = -Q, so lyap(a,2) = -1/a
    check_num("green", f"y=lyap({fmt(a)},2);", [[-1.0 / a]], tol=1e-8)
    # rlocus at given k: roots of s+a+k=0 for 1/(s+a)
    k = float(rng.uniform(0, 10))
    check_num("green", f"y=rlocus(tf([1],[1 {fmt(a)}]),{fmt(k)});",
              [[-a - k]], tol=1e-8)
    # pid parallel coefficients: Kp+Ki/s+Kd s/(Tf s+1)
    Kp, Ki, Kd, Tf = (float(rng.uniform(0.1, 3)) for _ in range(4))
    check_num("green",
              f"c=pid({fmt(Kp)},{fmt(Ki)},{fmt(Kd)},{fmt(Tf)}); "
              "[n,d]=tfdata(c,'v'); y=[n d];",
              [[Kp * Tf + Kd, Kp + Ki * Tf, Ki, Tf, 1.0, 0.0]], tol=1e-8)
    # conversions tf->ss->tf dc and order; zpk data
    check_num("green",
              f"sys=tf([{fmt(a)}],[1 {fmt(a)}]); s2=ss(sys); "
              "y=[order(s2) dcgain(s2) isstable(sys)];",
              [[1.0, 1.0, 1.0]], tol=1e-8)
    # initial ss analytic
    x0 = float(rng.uniform(0.5, 3.0))
    check_num("green",
              f"sys=ss({fmt(-a)},1,1,0); [y,t]=initial(sys,{fmt(x0)},"
              "[0;1;2]);",
              (x0 * np.exp(-a * np.array([0.0, 1.0, 2.0])))[:, None],
              tol=1e-8)
    # nyquist/nichols/sigma values
    w = float(rng.uniform(0.1, 5.0))
    H = a / (1j * w + a)
    check_num("green",
              f"sys=tf([{fmt(a)}],[1 {fmt(a)}]); [re,im]=nyquist(sys,"
              f"{fmt(w)}); y=[re im];",
              [[H.real, H.imag]], tol=1e-8)
    check_num("green",
              f"sys=tf([{fmt(a)}],[1 {fmt(a)}]); [sv,ww]=sigma(sys,"
              f"{fmt(w)}); y=sv;",
              [[abs(H)]], tol=1e-8)

# ------------------------------------------- report
counts = Counter(cls for cls, *_ in MISMATCHES)
print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
      f"mismatches={len(MISMATCHES)} classes={len(counts)}")
for cls, n in counts.most_common():
    first = next(m for m in MISMATCHES if m[0] == cls)
    print(f"  {cls}: {n}")
    print(f"    e.g. {first[1][:130]}")
    print(f"         got {first[2]} want {first[3]}")
