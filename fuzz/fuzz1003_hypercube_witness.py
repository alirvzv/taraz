#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for hypercube1003.m (exact Larson
hypercube ambulance stationing, step 1003).

The .m script enumerates busy subsets as bit integers,
builds the generator and solves pi*Q = 0 by replacing
one balance equation with sum(pi) = 1.  This witness
does not reuse that code: states are tuples of busy
flags from itertools.product, transitions are added by
flipping one flag at a time, and the stationary vector
is the eigenvector of Q^T for the eigenvalue nearest
zero (NumPy eig), normalised -- a different construction
and a different solver.  Dispatch probabilities, busy
fractions, response times and coverage are then rebuilt
from that vector.  The script itself is run through the
public CLI (taraz_cli.py) and every printed number is
compared: counts exactly, floats to 1e-6 relative
(the script prints %.10g).

Outside identities, independent of both solvers: the
all-busy probability equals Erlang-B B(a, n) and the
busy fractions sum to a*(1-B); dispatch columns sum to
1 - block; first-choice share of zone j equals
1 - rho(first preference); each zone's expected
response lies between its fastest and slowest travel
times.  Ordering assertions are read off the recomputed
numbers: relocation worsens mean and coverage but
improves the worst zone; +30% demand and one unit down
both raise the all-busy probability; the independence
approximation understates the all-busy probability by
more than a factor of two.
"""
import itertools
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))

LAM = np.array([0.55, 0.42, 0.38, 0.30, 0.22, 0.15])
MU = 1.2
TA = np.array([[4, 7, 10, 14, 18, 22],
               [8, 5, 8, 12, 15, 19],
               [13, 10, 6, 8, 11, 15],
               [19, 16, 13, 9, 7, 10]], float)
TB = TA.copy()
TB[3] = [16, 14, 11, 12, 10, 6]

checks = 0


def ok(cond, label):
    global checks
    checks += 1
    if not cond:
        raise AssertionError(label)


def close(got, want, label):
    ok(abs(got - want) <= 1e-6 * max(1.0, abs(want)),
       f"{label}: printed {got} vs witness {want}")


def solve(T, lam):
    """Exact hypercube metrics via tuple states + eig."""
    n, m = T.shape
    states = list(itertools.product([False, True],
                                     repeat=n))
    idx = {s: i for i, s in enumerate(states)}
    pref = [sorted(range(n), key=lambda i: T[i, j])
            for j in range(m)]
    Q = np.zeros((len(states), len(states)))
    for s in states:
        for j in range(m):
            for i in pref[j]:
                if not s[i]:
                    t = list(s)
                    t[i] = True
                    Q[idx[s], idx[tuple(t)]] += lam[j]
                    break
        for i in range(n):
            if s[i]:
                t = list(s)
                t[i] = False
                Q[idx[s], idx[tuple(t)]] += MU
    for i in range(len(states)):
        Q[i, i] = -Q[i].sum()
    vals, vecs = np.linalg.eig(Q.T)
    k = int(np.argmin(np.abs(vals)))
    pi = np.real(vecs[:, k])
    pi = pi / pi.sum()
    ok(np.all(pi > -1e-9), "stationary vector nonnegative")
    ok(abs(pi.sum() - 1) < 1e-12, "stationary sums to 1")
    ok(np.max(np.abs(pi @ Q)) < 1e-9,
       "balance pi Q = 0 residual")
    rho = np.array([sum(pi[idx[s]] for s in states
                         if s[i]) for i in range(n)])
    block = pi[idx[tuple([True] * n)]]
    f = np.zeros((n, m))
    for s in states:
        for j in range(m):
            for i in pref[j]:
                if not s[i]:
                    f[i, j] += pi[idx[s]]
                    break
    ET = (f * T).sum(0) / (1 - block)
    cov8 = (f * (T <= 8)).sum(0) / (1 - block)
    return {
        "rho": rho, "block": block, "f": f, "ET": ET,
        "cov8": cov8, "pref": pref,
        "mean": float((lam * ET).sum() / lam.sum()),
        "worst": float(ET.max()),
        "cov8sys": float((lam * cov8).sum() / lam.sum()),
        "f1": np.array([f[pref[j][0], j]
                        for j in range(m)]),
    }


def erlang_b(a, n):
    b = 1.0
    for k in range(1, n + 1):
        b = a * b / (k + a * b)
    return b


def main():
    out = subprocess.run(
        [sys.executable, "taraz_cli.py",
         "samples/ie-course/hypercube1003.m"],
        cwd=ROOT, capture_output=True, text=True,
        timeout=300)
    ok(out.returncode == 0,
       f"taraz_cli exit {out.returncode}: {out.stderr}")
    toks = out.stdout.split()

    def numbers_after(tag, scen, count):
        for i in range(len(toks) - 1):
            if toks[i] == tag and toks[i + 1] == str(scen):
                return [float(x) for x in
                        toks[i + 2:i + 2 + count]]
        raise AssertionError(f"missing {tag} {scen}")

    def kv(tag, pairs):
        i = toks.index(tag)
        return {toks[i + 1 + 2 * k]:
                float(toks[i + 2 + 2 * k])
                for k in range(pairs)}

    scen = [solve(TA, LAM), solve(TB, LAM),
            solve(TA, 1.3 * LAM), solve(TA[:3], LAM)]
    lams = [LAM, LAM, 1.3 * LAM, LAM]
    for s in range(4):
        w = scen[s]
        nact = len(w["rho"])
        # tokens: SCEN s nact <n> block <b> mean <m>
        #         worst <w> cov8 <c>  (labels interleaved)
        i = next(i for i in range(len(toks) - 1)
                 if toks[i] == "SCEN"
                 and toks[i + 1] == str(s + 1))
        ok(toks[i + 2] == "nact"
           and int(toks[i + 3]) == nact,
           f"scen{s+1} nact exact")
        close(float(toks[i + 5]), w["block"],
              f"scen{s+1} block")
        close(float(toks[i + 7]), w["mean"],
              f"scen{s+1} mean")
        close(float(toks[i + 9]), w["worst"],
              f"scen{s+1} worst")
        close(float(toks[i + 11]), w["cov8sys"],
              f"scen{s+1} cov8")
        for k, v in enumerate(
                numbers_after("RHO", s + 1, nact)):
            close(v, w["rho"][k], f"scen{s+1} rho{k}")
        for j, v in enumerate(
                numbers_after("ET", s + 1, 6)):
            close(v, w["ET"][j], f"scen{s+1} ET{j}")
        for j, v in enumerate(
                numbers_after("COV8", s + 1, 6)):
            close(v, w["cov8"][j], f"scen{s+1} cov8-{j}")
        for j, v in enumerate(
                numbers_after("F1", s + 1, 6)):
            close(v, w["f1"][j], f"scen{s+1} f1-{j}")
        # outside identities on the witness numbers
        a = lams[s].sum() / MU
        ok(abs(w["block"] - erlang_b(a, nact)) < 1e-9,
           f"scen{s+1} block = Erlang-B")
        ok(abs(w["rho"].sum()
               - a * (1 - erlang_b(a, nact))) < 1e-9,
           f"scen{s+1} sum rho = a(1-B)")
        ok(np.max(np.abs(w["f"].sum(0)
                         - (1 - w["block"]))) < 1e-9,
           f"scen{s+1} dispatch columns sum to 1-block")
        T = [TA, TB, TA, TA[:3]][s]
        for j in range(6):
            ok(T[:, j].min() - 1e-9 <= w["ET"][j]
               <= T[:, j].max() + 1e-9,
               f"scen{s+1} ET{j} within travel bounds")
            ok(abs(w["f1"][j]
                   - (1 - w["rho"][w["pref"][j][0]]))
               < 1e-9,
               f"scen{s+1} first-choice = 1-rho pref")

    er = kv("ERLANG", 4)
    a = LAM.sum() / MU
    close(er["a"], a, "offered load a")
    close(er["B"], erlang_b(a, 4), "Erlang-B printed")
    close(er["meanBusy"], a * (1 - erlang_b(a, 4)),
          "mean busy printed")
    close(er["sumRhoA"], scen[0]["rho"].sum(),
          "sum rho A printed")

    rhobar = scen[0]["rho"].mean()
    ind = kv("IND", 3)
    close(ind["rhobar"], rhobar, "rhobar")
    close(ind["block"], rhobar ** 4, "independence block")
    i = toks.index("ETIND")
    for j in range(6):
        acc = sum(rhobar ** r * (1 - rhobar)
                  * TA[scen[0]["pref"][j][r], j]
                  for r in range(4))
        close(float(toks[i + 1 + j]),
              acc / (1 - rhobar ** 4), f"ETIND{j}")
    ok(ind["block"] < 0.5 * scen[0]["block"],
       "independence understates all-busy >2x")

    dec = kv("DECIDE", 6)
    close(dec["meanA"], scen[0]["mean"], "decide meanA")
    close(dec["meanB"], scen[1]["mean"], "decide meanB")
    close(dec["worstA"], scen[0]["worst"], "decide worstA")
    close(dec["worstB"], scen[1]["worst"], "decide worstB")
    close(dec["covA"], scen[0]["cov8sys"], "decide covA")
    close(dec["covB"], scen[1]["cov8sys"], "decide covB")
    ok(scen[1]["mean"] > scen[0]["mean"],
       "relocation worsens mean")
    ok(scen[1]["cov8sys"] < scen[0]["cov8sys"],
       "relocation worsens 8-min coverage")
    ok(scen[1]["worst"] < scen[0]["worst"],
       "relocation improves worst zone")
    ok(scen[2]["block"] > scen[0]["block"],
       "+30% demand raises all-busy")
    ok(scen[3]["block"] > scen[2]["block"],
       "one unit down raises all-busy most")
    ok(scen[3]["worst"] > scen[0]["worst"] + 4,
       "one unit down blows up worst zone")

    print(f"PASS {checks}/{checks}")
    print("A mean", round(scen[0]["mean"], 4),
          "worst", round(scen[0]["worst"], 4),
          "cov8", round(scen[0]["cov8sys"], 4),
          "block", round(scen[0]["block"], 5))
    print("B mean", round(scen[1]["mean"], 4),
          "worst", round(scen[1]["worst"], 4),
          "cov8", round(scen[1]["cov8sys"], 4))
    print("rhoA", np.round(scen[0]["rho"], 4).tolist(),
          "indBlock", round(rhobar ** 4, 5),
          "growBlock", round(scen[2]["block"], 5),
          "downBlock", round(scen[3]["block"], 5),
          "downWorst", round(scen[3]["worst"], 4))


if __name__ == "__main__":
    main()
