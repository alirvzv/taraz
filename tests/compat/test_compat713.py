#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 713 Control System compatibility
(Lane 1).

Closes/half-closes D1-D8 of fuzz710-fa.md in
ext_compat713.py: 10 new documented names (absence
verified against mr.BUILTINS at 5628 before building)
and 27 overrides.  Contracts from official MathWorks
pages: icare/idare info Sx/Sr/U/V/W and Report 0-4 with
invertible E and R, gcare/gdare 'factor' identity
X=D*(X2/X1)*D, lqgtrack inputs [Ud;r;y]/[Ud;e] with
forward-Euler discrete integrators and current/delayed
estimators, delay2z for discrete and FRD models,
genmat arithmetic from realp with Blocks and
getValue/setValue/replaceBlock/nblocks, opening
arguments of getIOTransfer/getLoopTransfer/
getSensitivity/getCompSensitivity, pid2(sys)
conversion with IFormula/DFormula and pidstd2,
name-based connect with sumblk and APs.
Labelled guesses: power-of-ten Sx/Sr and factor D
equilibration (documented identities exact), info W
sign convention, tunableSS initial values, SISO name
shape as string and AP channels appended to name
lists in connect, discrete delays in seconds (the
existing Taraz/fuzz710 convention; MATLAB counts
samples).  Seeded fuzz (three seeds) against SciPy
Riccati solvers, closed-form transfer evaluation and
direct equation solves.  In test_fuzz710.py the
D2/D4/D5/D7/D8 pins were removed (they now pass;
fuzz710 basket re-run below: cases=360
elements=29308 mismatches=0) and the D1/D3/D6 pins
remain: singular E contradicts the documented
invertible-E requirement, the 1dof D term is 0 from
u=-K[xhat;xi] with Du=0 (not 1), and opening 'r' is
not an analysis point.  Remainder pins D1-D8 below.
"""
import math
import random
import unittest

import numpy as np
from scipy.linalg import solve_continuous_are

import mr

NEW = ("setValue getBlockValue setBlockValue "
       "replaceBlock nblocks showTunable showBlockValue "
       "getCompSensitivity pidstd2 connectOptions").split()
OVERRIDES = ("icare idare gcare gdare lqgreg lqgtrack "
             "delay2z genss genmat realp tunableSS "
             "getIOTransfer getLoopTransfer "
             "getSensitivity getPoints pid2 connect "
             "feedback series parallel tf ss horzcat "
             "vertcat cat getValue systune").split()
REJECTED = ("setvalue getblockvalue setblockvalue "
            "replaceblock nBlocks showtunable "
            "showblockvalue getcompsensitivity pidStd2 "
            "connectoptions getLFTmodel sampleblock").split()


def env(src):
    return mr.run_source(src).env


def get(e, key="s"):
    return np.asarray(e[key], dtype=float)


def lit(a):
    a = np.asarray(a, dtype=float)
    if a.size == 0:
        return "[]"
    rows = []
    for row in np.atleast_2d(a):
        rows.append(" ".join(repr(float(v)) for v in row))
    return "[" + ";".join(rows) + "]"


def tf_eval(A, B, C, D, s):
    A, B, C, D = (np.asarray(x, dtype=float)
                  for x in (A, B, C, D))
    if A.shape[0] == 0:
        return D.astype(complex)
    return C @ np.linalg.solve(
        s * np.eye(A.shape[0]) - A, B) + D


class TestCompat713(unittest.TestCase):
    def test_new_names_present(self):
        self.assertEqual(len(NEW), 10)
        for n in NEW + OVERRIDES:
            self.assertIn(n, mr.BUILTINS)

    def test_rejected_absent(self):
        self.assertEqual(len(REJECTED), 12)
        for n in REJECTED:
            self.assertNotIn(n, mr.BUILTINS)

    def test_help_examples_run(self):
        for n in NEW + OVERRIDES:
            ex = [l for l in mr.BUILTIN_HELP[n].splitlines()
                  if l.startswith("مثال:")]
            self.assertEqual(len(ex), 1, n)
            e = env(ex[0][len("مثال:"):].strip())
            self.assertIn("s", e, n)

    def test_d1_icare_idare_info(self):
        # documented icare example + info shapes
        e = env("A=[-1 2 3;4 5 -6;7 -8 9]; B=[5;6;-7];"
                " C=[7 -8 9]; G=-B*B'; Q=C'*C;"
                " [X,K,L,info]=icare(A,[],Q,[],[],[],G);"
                " s=[X(1,1) info.Report numel(info.Sx)"
                " numel(info.U) numel(info.V)"
                " numel(info.W)];")
        np.testing.assert_allclose(
            get(e).ravel(), [15.3201, 0, 3, 9, 9, 0],
            atol=1e-3)
        # noscaling sets Sx/Sr to 1 (documented)
        e = env("[X,K,L,info]=icare(-100,1,1,1,[],[],"
                "[],'noscaling');"
                " s=[info.Sx info.Sr X];")
        np.testing.assert_allclose(
            get(e).ravel(),
            [1, 1, -100 + math.sqrt(10001)], atol=1e-9)
        # anti documented example
        e = env("A=[-1 2 3;4 5 -6;7 -8 9]; B=[5;6;-7];"
                " C=[7 -8 9]; R=blkdiag(1,-1);"
                " BB=[B zeros(3,1)]; S=[zeros(3,1) C'];"
                " [X,K,L]=icare(A,BB,0,R,S,[],[],'anti');"
                " s=[X(1,1) K(1,1) max(real(L))];")
        np.testing.assert_allclose(
            get(e).ravel(), [-18.0978, -12.1085, 76.9693],
            atol=1e-3)
        # singular pencil: Report 4, X empty, L NaN
        e = env("[X,K,L,info]=icare(-1,[1 2],1,"
                "[1 2;2 4]);"
                " s=[numel(X) numel(K) info.Report"
                " isnan(L)];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [0, 0, 4, 1])
        # axis eigenvalues: Report 3, X empty
        e = env("[X,K,L,info]=icare(0,1,0,1);"
                " s=[numel(X) info.Report real(L)];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [0, 3, 0], atol=1e-9)
        # idare anti closed form x=2-sqrt(5)
        e = env("[X,K,L]=idare(2,1,1,1,[],[],'anti');"
                " s=[X K real(L)];")
        x = 2 - math.sqrt(5)
        np.testing.assert_allclose(
            get(e).ravel(), [x, 2 * x / (1 + x),
                             2 - 2 * x / (1 + x)],
            atol=1e-9)
        # idare anti with singular A: infinite
        # anti-stable eigenvalue, documented Report 2
        # (solution not finite), X empty
        e = env("A=[0 1;0 0]; B=[0;1];"
                " [X,K,L,info]=idare(A,B,eye(2),1,[],[],"
                "'anti'); s=[numel(X) info.Report];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [0, 2])

    def test_d2_factor(self):
        e = env("[X1,X2,D,L]=gcare([-1 0 100;-1 1 0;"
                "0 100 1],[1 0 0;0 1 0;0 0 0],1,"
                "'factor'); s=[D(1,1) D*(X2/X1)*D];")
        # CARE -2X-10000X^2+1=0 closed form
        x = (-2 + math.sqrt(4 + 40000)) / 20000
        np.testing.assert_allclose(get(e).ravel(),
                                   [0.1, x], atol=1e-12)
        e = env("[X1,X2,D,L]=gdare([0.5 0 1;1 1 0;"
                "0 0 1],[1 0 0;0 0.5 0;0 1 0],1,"
                "'factor'); [Xd,Ld,r]=gdare([0.5 0 1;"
                "1 1 0;0 0 1],[1 0 0;0 0.5 0;0 1 0],1);"
                " s=[D*(X2/X1)*D-Xd r];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [0, 0], atol=1e-12)

    def test_d3_lqg_ud_and_estimator(self):
        # kest inputs [Ud u y], controls=2: inputs of
        # the controller are [Ud;r;y]
        e = env("kest=ss(-1.5,[0.3 1 0.4],[1;1],"
                "zeros(2,3));"
                " o=lqgtrack(kest,[1 2],2);"
                " s=[size(o.B,2) o.B(1,1)];")
        self.assertEqual(get(e).ravel()[0], 3)
        # discrete current estimator detection
        e = env("kest=ss(0.5,[1 0.2],[1;1],"
                "[0 0.3;0 0.3],0.1);"
                " o=lqgreg(kest,1);"
                " s=strcmp(o.EstimatorType,'current');")
        np.testing.assert_allclose(get(e).ravel(), [1])
        e = env("kest=ss(0.5,[1 0.2],[1;1],"
                "zeros(2,2),0.1);"
                " o=lqgreg(kest,1);"
                " s=strcmp(o.EstimatorType,'delayed');")
        np.testing.assert_allclose(get(e).ravel(), [1])

    def test_d4_delay2z(self):
        # FRD phase absorption
        e = env("o=frd([2],[3]); o.InputDelay=0.5;"
                " o=delay2z(o);"
                " s=[real(o.ResponseData(1))"
                " imag(o.ResponseData(1))"
                " o.InputDelay];")
        np.testing.assert_allclose(
            get(e).ravel(),
            [2 * math.cos(1.5), -2 * math.sin(1.5), 0],
            atol=1e-12)
        # ioDelay matrix: pair delays in steps
        e = env("H=ss(0.5,[1 0],[1;0],[0 1;1 0],0.1);"
                " H.ioDelay=[0.1 0.2;0 0.3];"
                " o=delay2z(H); s=size(o.A,1);")
        self.assertGreater(get(e).ravel()[0], 1)
        # internal zero mixed with positive delay
        e = env("H=ss(-0.5,[0.2 0.1 1],[1;0.5;1],"
                "[0.1 0 0;0 0 0;0.3 0 0],0.1);"
                " sys=setDelayModel(H,[0;0.2]);"
                " o=delay2z(sys); s=o.D;")
        self.assertTrue(np.all(np.isfinite(get(e))))

    # step1525: RED on purpose -- real code bug, not a stale pin.
    # Documented genmat example sets M.Blocks.a.Value = -3; the
    # assignment currently errors as opc.ua.QualityID read-only
    # Value (dispatch collision). See
    # notes/compat/step1525-redtests-fa.md. Do not weaken.
    def test_d5_blocks(self):
        # documented genmat example via horzcat/vertcat
        e = env("a=realp('a',-1); b=realp('b',3);"
                " M=vertcat(horzcat(1,a+b),"
                "horzcat(0,a*b));"
                " s=[M.Value(1,2) M.Value(2,2)"
                " nblocks(M)];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [2, -3, 2])
        # Blocks mutation + getValue recomputes
        e = env("a=realp('a',-1); b=realp('b',3);"
                " M=genmat(a+b); M.Blocks.a.Value=-3;"
                " s=getValue(M);")
        np.testing.assert_allclose(get(e).ravel(), [0])
        # setBlockValue / replaceBlock / getBlockValue
        e = env("a=realp('a',2); M=genmat(a+1);"
                " M=setBlockValue(M,'a',5);"
                " v=getBlockValue(M);"
                " M=replaceBlock(M,'a',realp('a',7));"
                " s=[v.a M.Value];")
        np.testing.assert_allclose(get(e).ravel(), [5, 8])
        # tf with realp coefficient -> genss
        e = env("a=realp('a',10); F=tf(a,horzcat(1,a));"
                " F=setBlockValue(F,'a',5);"
                " s=[F.A F.C];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [-5, 5])
        # systune on genss Blocks reduces Hinf peak
        e = env("a=realp('a',0.5);"
                " CL0=genss(-1,1,a,0);"
                " [CL,f]=systune(CL0); s=f;")
        self.assertLess(get(e).ravel()[0], 0.5)

    def test_d6_opening(self):
        # two analysis points u,v; opening v changes
        # the r->y transfer (closed-form check in fuzz)
        e = env("T=genss(-2,[1 1 1],[1;1;1],"
                "[0 0 0;0 1 0;0 0 1],"
                "'InputName',{'r','u','v'},"
                "'OutputName',{'y','u','v'});"
                " H=getIOTransfer(T,'r','y','v');"
                " s=H.D;")
        self.assertTrue(np.all(np.isfinite(get(e))))
        # complementary sensitivity T = I - S
        e = env("T=genss(-2,[1 1],[1;1],[0 0;0 1],"
                "'InputName',{'r','u'},"
                "'OutputName',{'y','u'});"
                " o=getCompSensitivity(T,'u');"
                " s=[o.A o.B o.C o.D];")
        # S=(s+3)/(s+2), I-S=-1/(s+2)
        np.testing.assert_allclose(
            get(e).ravel(), [-2, 1, -1, 0], atol=1e-12)
        # singular-D sensitivity: L=s+1 improper form
        e = env("T=genss(-2,[1 1],[1;1],[0 0;0 0],"
                "'InputName',{'r','u'},"
                "'OutputName',{'y','u'});"
                " o=getLoopTransfer(T,'u',-1);"
                " s=[o.Numerator o.Denominator];")
        np.testing.assert_allclose(
            get(e).ravel(), [1, 1, 1], atol=1e-9)

    def test_d7_pid2(self):
        # documented discrete conversion example
        e = env("A=[1 0;0 0.99]; B=[0.1 -0.1;"
                "-0.005 0.01]; C=[3 0.2];"
                " D=[2.6 -5.2]; sys=ss(A,B,C,D,0.1);"
                " o=pid2(sys);"
                " s=[o.Kp o.Ki o.Kd o.Tf o.b o.c];")
        np.testing.assert_allclose(
            get(e).ravel(), [5, 3, 2, 10, 0.5, 0.5],
            atol=1e-9)
        e = env("A=[1 0;0 0.99]; B=[0.1 -0.1;"
                "-0.005 0.01]; C=[3 0.2];"
                " D=[2.6 -5.2]; sys=ss(A,B,C,D,0.1);"
                " o=pid2(sys,'IFormula','Trapezoidal',"
                "'DFormula','Trapezoidal');"
                " s=[o.Kp o.Ki o.Kd o.Tf o.b o.c];")
        np.testing.assert_allclose(
            get(e).ravel(),
            [4.85, 3, 2, 9.95, 0.485, 0.5], atol=6e-4)
        # pidstd2 standard form: Ki=Kp/Ti, Kd=Kp*Td
        e = env("o=pidstd2(2,1,0.5,10,1,1);"
                " s=[o.Ki o.Kd o.Tf];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [2, 1, 0.05])
        # ForwardEuler Tf>Ts/2 documented constraint
        with self.assertRaises(Exception):
            env("o=pid2(1,1,1,0.01,1,1,0.1); s=1;")

    def test_d8_connect(self):
        # APs form + getPoints
        e = env("G=tf([1],[1 1],'InputName','u',"
                "'OutputName','y');"
                " C=tf([2],[1],'InputName','e',"
                "'OutputName','u');"
                " T=connect(G,C,sumblk('e = r - y'),"
                "'r','y',{'u'});"
                " pts=getPoints(T);"
                " H=getIOTransfer(T,'u','y');"
                " s=[numel(pts) H.A];")
        np.testing.assert_allclose(get(e).ravel(),
                                   [1, -3], atol=1e-12)
        # feedback with AnalysisPoint in feedback path
        e = env("G=tf([1],[1 1]); C=tf([2],[1]);"
                " X=AnalysisPoint('u');"
                " T=feedback(G*C,X);"
                " S=getSensitivity(T,'u');"
                " s=[S.A S.D];")
        # S=1/(1+2/(s+1))=(s+1)/(s+3)
        np.testing.assert_allclose(
            get(e).ravel(), [-3, 1], atol=1e-9)
        # connectOptions accepted
        e = env("G=tf([1],[1 1],'InputName','u',"
                "'OutputName','y');"
                " T=connect(G,'u','y',"
                "connectOptions('Simplify',false));"
                " s=T.A;")
        np.testing.assert_allclose(get(e).ravel(), [-1])

    def test_fuzz_three_seeds(self):
        cases = elements = mismatches = 0
        for seed in (713, 1713, 2713):
            rng = random.Random(seed)
            for _case in range(120):
                # --- icare info identity ---
                A = np.array(
                    [[-rng.uniform(0.5, 2),
                      rng.uniform(-1, 1)],
                     [rng.uniform(-1, 1),
                      -rng.uniform(0.5, 2)]])
                B = np.array([[rng.uniform(-1.5, 1.5)],
                              [rng.uniform(-1.5, 1.5)]])
                Cq = np.array([[rng.uniform(-1, 1),
                                rng.uniform(-1, 1)]])
                Q = Cq.T @ Cq + 0.2 * np.eye(2)
                R = np.array([[rng.uniform(0.5, 2)]])
                Xc = solve_continuous_are(A, B, Q, R)
                Kc = np.linalg.solve(R, B.T @ Xc)
                # --- lqgtrack with Ud ---
                Ak = np.array(
                    [[-rng.uniform(0.5, 2),
                      rng.uniform(-0.5, 0.5)],
                     [0.0, -rng.uniform(0.5, 2)]])
                Bud = np.array([[rng.uniform(-1, 1)],
                                [rng.uniform(-1, 1)]])
                Bu = np.array([[rng.uniform(-1, 1)],
                               [rng.uniform(-1, 1)]])
                By = np.array([[rng.uniform(-1, 1)],
                               [rng.uniform(-1, 1)]])
                Bk = np.hstack([Bud, Bu, By])
                Ck = np.vstack([np.eye(2),
                                [[rng.uniform(-1, 1),
                                  rng.uniform(-1, 1)]]])
                Dk = np.zeros((3, 3))
                Ktrk = np.array(
                    [[rng.uniform(-1, 1),
                      rng.uniform(-1, 1),
                      rng.uniform(-1, 1)]])
                s0 = 1j * rng.uniform(0.2, 3)
                # equation solve [Ud;r;y] -> u
                trk_want = []
                for wvec in ([1, 0, 0], [0, 1, 0],
                             [0, 0, 1]):
                    ud_, r_, y_ = wvec
                    Mt = np.zeros((4, 4), dtype=complex)
                    Mt[:2, :2] = s0 * np.eye(2) - Ak
                    Mt[:2, 3] = -Bu.ravel()
                    Mt[2, 2] = s0
                    Mt[3, :2] = Ktrk[0, :2]
                    Mt[3, 2] = Ktrk[0, 2]
                    Mt[3, 3] = 1.0
                    rhs = np.array(
                        [Bud[0, 0] * ud_ + By[0, 0] * y_,
                         Bud[1, 0] * ud_ + By[1, 0] * y_,
                         r_ - y_, 0.0], dtype=complex)
                    trk_want.append(
                        np.linalg.solve(Mt, rhs)[3])
                # --- delay2z ioDelay MIMO ---
                Ad = np.array(
                    [[rng.uniform(-0.7, 0.7),
                      rng.uniform(-0.4, 0.4)],
                     [0.0, rng.uniform(-0.7, 0.7)]])
                Bd = np.array([[rng.uniform(-1, 1)
                                for _j in range(2)]
                               for _i in range(2)])
                Cd = np.array([[rng.uniform(-1, 1)
                                for _j in range(2)]
                               for _i in range(2)])
                Dd = np.array([[rng.uniform(-0.5, 0.5)
                                for _j in range(2)]
                               for _i in range(2)])
                io_steps = np.array(
                    [[rng.randint(0, 2), rng.randint(0, 2)],
                     [rng.randint(0, 2),
                      rng.randint(0, 2)]])
                z0 = np.exp(1j * rng.uniform(0.1, 2.5))
                Hd = Cd @ np.linalg.solve(
                    z0 * np.eye(2) - Ad, Bd) + Dd
                dz_want = Hd * z0 ** (-io_steps)
                # --- genmat arithmetic ---
                av, bv = rng.uniform(-3, 3), \
                    rng.uniform(-3, 3)
                av2 = rng.uniform(-3, 3)
                # --- connect + AP ---
                gp = rng.uniform(0.2, 3)
                gg = rng.uniform(0.5, 3)
                kk = rng.uniform(0.5, 3)
                w0 = rng.uniform(0.2, 3)
                sc0 = 1j * w0
                ry_want = kk * gg / (sc0 + gp + kk * gg)
                uy_want = gg / (sc0 + gp + kk * gg)
                sens_want = (sc0 + gp) / (sc0 + gp + kk * gg)
                loop_want = kk * gg / (sc0 + gp)
                # --- pid2 conversion roundtrip ---
                Kp, Ki, Kd2 = (rng.uniform(0.2, 2),
                               rng.uniform(0.1, 2),
                               rng.uniform(0.1, 1))
                Tf = rng.uniform(0.05, 0.5)
                bw, cw = rng.uniform(0, 1), \
                    rng.uniform(0, 1)
                formula = rng.choice(
                    ["ForwardEuler", "BackwardEuler",
                     "Trapezoidal"])
                # --- opening two points ---
                aa = rng.uniform(0.5, 3)
                Brow = np.array([rng.uniform(-2, 2)
                                 for _i in range(3)])
                Crow = np.array([rng.uniform(-2, 2)
                                 for _i in range(3)])
                Dmat = np.diag([0.0, 1.0, 1.0]) + 0.1 * \
                    np.array([[rng.uniform(-1, 1)
                               for _j in range(3)]
                              for _i in range(3)])
                Dmat[0, 0] = 0.0
                Tmat = Dmat + np.outer(Crow, Brow) / \
                    (sc0 + aa)
                Emat = np.zeros((3, 3))
                Emat[1, 1] = Emat[2, 2] = 1.0
                Pmat = Tmat @ np.linalg.inv(
                    np.eye(3) + Emat @ Tmat)
                Ec = np.zeros((3, 3))
                Ec[1, 1] = 1.0  # u stays closed, v open
                opened = np.linalg.solve(
                    np.eye(3) - Pmat @ Ec, Pmat)
                open_want = opened[0, 0]
                src = (
                    f"[X,K,L,info]=icare({lit(A)},"
                    f"{lit(B)},{lit(Q)},{lit(R)}); "
                    f"kest=ss({lit(Ak)},{lit(Bk)},"
                    f"{lit(Ck)},{lit(Dk)}); "
                    f"trk=lqgtrack(kest,{lit(Ktrk)},2); "
                    f"Hd=ss({lit(Ad)},{lit(Bd)},"
                    f"{lit(Cd)},{lit(Dd)},0.1); "
                    f"Hd.ioDelay={lit(io_steps * 0.1)}; "
                    f"dz=delay2z(Hd); "
                    f"a=realp('a',{av!r}); "
                    f"b=realp('b',{bv!r}); "
                    f"M=genmat((a+b)*(a-b)); "
                    f"M2=setBlockValue(M,'a',{av2!r}); "
                    f"G=tf([{gg!r}],[1 {gp!r}],"
                    "'InputName','u','OutputName','y'); "
                    f"C=tf([{kk!r}],[1],"
                    "'InputName','e','OutputName','u'); "
                    "T=connect(G,C,"
                    "sumblk('e = r - y'),'r','y',{'u'}); "
                    "Hry=getIOTransfer(T,'r','y'); "
                    "Huy=getIOTransfer(T,'u','y'); "
                    "Hs=getSensitivity(T,'u'); "
                    "Hl=getLoopTransfer(T,'u',-1); "
                    f"pidc=pid2({Kp!r},{Ki!r},{Kd2!r},"
                    f"{Tf!r},{bw!r},{cw!r},0.1,"
                    f"'IFormula','{formula}',"
                    f"'DFormula','{formula}'); "
                    f"pidr=pid2(pidc,'IFormula',"
                    f"'{formula}','DFormula',"
                    f"'{formula}'); "
                    f"To=genss({-aa!r},{lit(Brow.reshape(1, 3))},"
                    f"{lit(Crow.reshape(3, 1))},"
                    f"{lit(Dmat)},"
                    "'InputName',{'r','u','v'},"
                    "'OutputName',{'y','u','v'}); "
                    "Ho=getIOTransfer(To,'r','y','v'); "
                    "s=[X(:)' K info.Sx' info.Sr "
                    "reshape(info.V,1,[]) "
                    "reshape(info.W,1,[]) info.Report "
                    "trk.A(:)' trk.B(:)' trk.C trk.D "
                    "dz.A(:)' dz.B(:)' dz.C(:)' dz.D(:)' "
                    "M.Value M2.Value nblocks(M) "
                    "Hry.A Hry.B Hry.C Hry.D "
                    "Huy.A Huy.B Huy.C Huy.D "
                    "Hs.A Hs.B Hs.C Hs.D "
                    "Hl.A Hl.B Hl.C Hl.D "
                    "pidr.Kp pidr.Ki pidr.Kd pidr.Tf "
                    "pidr.b pidr.c "
                    "Ho.A Ho.B Ho.C Ho.D];")
                e = env(src)
                got = get(e).ravel()
                pos = 0

                def take(n):
                    nonlocal pos
                    v = got[pos:pos + n]
                    pos += n
                    return v

                head = np.concatenate([
                    Xc.ravel(order="F"), Kc.ravel(),
                    [1, 1, 1], Xc.ravel(order="F"),
                    (-Kc).ravel(), [0]])
                got_head = take(head.size)
                trkA = take(9).reshape(3, 3, order="F")
                trkB = take(9).reshape(3, 3, order="F")
                trkC = take(3).reshape(1, 3)
                trkD = take(3).reshape(1, 3)
                trk_got = tf_eval(trkA, trkB, trkC,
                                  trkD, s0).ravel()
                nd = int(round(math.sqrt(
                    (got.size - pos - 2 - 1 - 16 - 6 - 4)
                    ))) if False else None
                # dz block size from state count: solve
                # remaining = nd^2+2*nd+2*nd+4 +2+1+16+6+4
                rem = got.size - pos - 29
                nd = int(round(-2 + math.sqrt(4 + rem - 4)))
                dzA = take(nd * nd).reshape(nd, nd,
                                            order="F")
                dzB = take(nd * 2).reshape(nd, 2,
                                           order="F")
                dzC = take(2 * nd).reshape(2, nd,
                                           order="F")
                dzD = take(4).reshape(2, 2, order="F")
                dz_got = tf_eval(dzA, dzB, dzC, dzD, z0)
                gen_got = take(3)
                blocks4 = []
                for _i in range(4):
                    a1 = take(1).reshape(1, 1)
                    b_ = take(1).reshape(1, 1)
                    c_ = take(1).reshape(1, 1)
                    d_ = take(1).reshape(1, 1)
                    blocks4.append(
                        tf_eval(a1, b_, c_, d_, sc0)[0, 0])
                pid_got = take(6)
                hoA = take(1).reshape(1, 1)
                hoB = take(1).reshape(1, 1)
                hoC = take(1).reshape(1, 1)
                hoD = take(1).reshape(1, 1)
                ho_got = tf_eval(hoA, hoB, hoC, hoD,
                                 sc0)[0, 0]
                cases += 1
                elements += head.size + 3 + 4 + 3 + 4 + \
                    6 + 1
                ok = (
                    got.size == pos
                    and np.allclose(got_head, head,
                                    rtol=1e-6, atol=1e-7)
                    and np.allclose(trk_got, trk_want,
                                    atol=1e-8)
                    and np.allclose(dz_got, dz_want,
                                    atol=1e-8)
                    and np.allclose(
                        gen_got,
                        [(av + bv) * (av - bv),
                         (av2 + bv) * (av2 - bv), 2],
                        atol=1e-9)
                    and abs(blocks4[0] - ry_want) < 1e-9
                    and abs(blocks4[1] - uy_want) < 1e-9
                    and abs(blocks4[2] - sens_want) < 1e-9
                    and abs(blocks4[3] - loop_want) < 1e-9
                    and np.allclose(
                        pid_got,
                        [Kp, Ki, Kd2, Tf, bw, cw],
                        atol=1e-7)
                    and abs(ho_got - open_want) < 1e-8)
                if not ok:
                    mismatches += 1
                    if mismatches <= 3:
                        print("mismatch", seed, _case,
                              "head",
                              np.max(np.abs(
                                  got_head - head)),
                              "trk", trk_got, trk_want,
                              "dz", dz_got, dz_want,
                              "gen", gen_got,
                              "blocks", blocks4,
                              [ry_want, uy_want,
                               sens_want, loop_want],
                              "pid", pid_got,
                              [Kp, Ki, Kd2, Tf, bw, cw],
                              "open", ho_got, open_want,
                              "pos", pos, got.size)
        print(f"fuzz713 cases={cases} elements={elements} "
              f"mismatches={mismatches}")
        self.assertEqual(mismatches, 0)
        self.assertGreaterEqual(cases, 300)
        self.assertGreaterEqual(elements, 3000)

    def test_fuzz710_corpus_rerun(self):
        import test_fuzz710
        test_fuzz710.TestFuzz710(
            "test_fuzz_three_seeds").test_fuzz_three_seeds()

    # ---- remainder pins (documented ideal / unverified)
    @unittest.expectedFailure
    def test_d1_remainder_singular_e(self):
        # MATLAB docs require invertible E; a finite
        # descriptor solution is not documented
        e = env("[X,K,L]=icare([-1 0;0 -1],[0;1],"
                "eye(2),1,[],[1 0;0 0]); s=X(1,1);")
        self.assertTrue(np.all(np.isfinite(get(e))))

    @unittest.expectedFailure
    def test_d2_remainder_exact_scaling(self):
        # exact MATLAB factor scaling D unverified;
        # ours is power-of-ten equilibration (0.1)
        e = env("[X1,X2,D,L]=gcare([-1 0 100;-1 1 0;"
                "0 100 1],[1 0 0;0 1 0;0 0 0],1,"
                "'factor'); [X,L2,r]=gcare([-1 0 100;"
                "-1 1 0;0 100 1],[1 0 0;0 1 0;0 0 0],1);"
                " s=[D(1,1) sqrt(X)];")
        got = get(e).ravel()
        self.assertAlmostEqual(got[0], got[1], places=12)

    @unittest.expectedFailure
    def test_d3_remainder_1dof_d(self):
        # u=-K[xhat;xi] with Du=0 gives D=0, not 1
        e = env("kest=kalman(ss(-1,1,1,0),1,1);"
                " o=lqgtrack(kest,[1 1],'1dof'); s=o.D;")
        np.testing.assert_allclose(get(e).ravel(), [1.0],
                                   atol=1e-12)

    @unittest.expectedFailure
    def test_d4_remainder_delay_units(self):
        # MATLAB discrete delays count samples; Taraz
        # convention (fuzz710) counts seconds
        e = env("o=delay2z(tf([1],[1 -0.5],0.1,"
                "'InputDelay',2));"
                " s=numel(o.Denominator);")
        np.testing.assert_allclose(get(e).ravel(), [4])

    @unittest.expectedFailure
    def test_d5_remainder_concat(self):
        # [1 a+b;0 a*b] matrix concatenation syntax
        # has no engine hook; horzcat/vertcat work
        e = env("a=realp('a',-1); b=realp('b',3);"
                " M=[1 a+b;0 a*b]; s=M.Value(1,2);")
        np.testing.assert_allclose(get(e).ravel(), [2])

    @unittest.expectedFailure
    def test_d6_remainder_opening_r(self):
        # opening must be an analysis point; 'r' is
        # only an external input here
        e = env("T=genss(-2,[1 1],[1;1],[0 0;0 1],"
                "'InputName',{'r','u'},"
                "'OutputName',{'y','u'});"
                " o=getLoopTransfer(T,'u',-1,'r');"
                " s=o.A;")
        self.assertNotAlmostEqual(get(e).ravel()[0], -3.0)

    @unittest.expectedFailure
    def test_d7_remainder_improper_pid2(self):
        # Tf=0, Kd~=0 continuous pid2 is improper:
        # polynomial form only, no state realization
        e = env("o=pid2(1,1,1,0); s=o.A(1,1);")
        self.assertTrue(np.all(np.isfinite(get(e))))

    @unittest.expectedFailure
    def test_d8_remainder_name_shape(self):
        # MATLAB InputName is a cell array even for
        # SISO; Taraz stores a string
        e = env("G=tf([1],[1 1],'InputName','u',"
                "'OutputName','y');"
                " T=connect(G,'u','y');"
                " s=iscell(T.InputName);")
        np.testing.assert_allclose(get(e).ravel(), [1])


if __name__ == "__main__":
    unittest.main()
