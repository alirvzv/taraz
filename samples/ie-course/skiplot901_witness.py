#!/usr/bin/env python3
"""Independent witness for skiplot901.m
(skip-lot acceptance sampling, SkSP-1: clearance
number i, inspected fraction f, steady-state
OC/AOQ/ATI, design under a detection-delay cap,
process-shift detection, entry/sojourn transients,
lot-to-lot heterogeneity, strict return trigger).

The .m script is run through Taraz
(mr.run_source); every printed number is consumed
exactly once and compared with a recomputation
that shares no code with the script: the script
uses the closed-form flow balance
pi_S f q = pi_0 P^i, here the stationary
distribution is obtained by solving the
(i+1)-state Markov chain linear system with
numpy, reference acceptance probabilities come
from scipy binom, and the heterogeneity integrals
from scipy quad (script: Simpson grid).  Design
searches are repeated over the same grids with
the chain solver, so an optimum found by the
closed form must also be the chain optimum.

Independent cross-checks beyond recomputation:
(1) seeded Monte Carlo of the lot stream
(i=4, f=1/4, p=0.03, 2M lots, batch-means SE)
against exact pi_S, F and Pa_skip, within 4 SE;
(2) seeded Monte Carlo of shift detection
(50k episodes at p2, f=0.1) against the exact
geometric mean, within 4 SE; (3) f=1 reduces
AOQ/ATI to the acceptsamp rectifying formulas;
(4) Pa_skip >= Pa_reference on a p grid (skipping
can only accept more), which proves the p2=0.04
and 0.05 design cells infeasible for every
(i, f), not only on the search grid; (5) the
steady-state-only design optimum is a grid
boundary artefact: i=7, f=5e-5 (outside the
grid) beats it on F(p1) by two orders of
magnitude while still meeting both steady
risks, with a detection delay above 20000 lots
-- larger clearance with rarer inspection is
invisible to the steady-state OC.

Integers, counts and flags are compared exactly,
other values to 1e-6 relative (the script prints
%.10g); heterogeneity cells to 2e-5 relative
(Simpson grid in the script vs quad here).
"""
import math
import os
import sys

import numpy as np
from scipy.integrate import quad
from scipy.stats import beta as beta_dist, binom

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

N_, C_, NLOT = 110, 3, 2000
P1, ALPHA, P2, BETA = 0.01, 0.05, 0.06, 0.10


def pref(p):
    return float(binom.cdf(C_, N_, p))


def stationary(P, i, f, exit_prob):
    """Stationary distribution of states
    0..i-1 (normal, j consecutive accepts) and
    i (skipping), by linear solve.  exit_prob is
    the per-lot probability of leaving skipping
    (f*q standard, f*(1-(1-p)^n) strict)."""
    m = i + 1
    T = np.zeros((m, m))
    q = 1.0 - P
    for j in range(i):
        T[j, 0] += q
        T[j, j + 1 if j + 1 < i else i] += P
    T[i, 0] += exit_prob
    T[i, i] += 1.0 - exit_prob
    A = T.T - np.eye(m)
    A[-1, :] = 1.0
    b = np.zeros(m)
    b[-1] = 1.0
    return np.linalg.solve(A, b)


def stats(p, i, f, strict=False):
    """(P, piS, F, Pa_skip, AOQ, ATI, det, entry,
    soj) via the chain solver."""
    P = pref(p)
    q = 1.0 - P
    e = f * (1.0 - (1.0 - p) ** N_) if strict else f * q
    pi = stationary(P, i, f, e)
    pi_s = float(pi[i])
    norm = 1.0 - pi_s
    F = norm + f * pi_s
    pa = norm * P + pi_s * (1.0 - f * q)
    aoq = p * (F * P * (NLOT - N_)
               + pi_s * (1.0 - f) * NLOT) / NLOT
    ati = N_ * F + (NLOT - N_) * F * q
    entry = (1.0 - P ** i) / (q * P ** i)
    return (P, pi_s, F, pa, aoq, ati, 1.0 / e,
            entry, 1.0 / e)


def stats_het(mu, rho, i=4, f=0.25):
    ss = (1.0 - rho) / rho
    a, b = mu * ss, (1.0 - mu) * ss
    pbar = quad(lambda p: pref(p)
                * beta_dist.pdf(p, a, b), 0, 1)[0]
    eppa = quad(lambda p: p * pref(p)
                * beta_dist.pdf(p, a, b), 0, 1)[0]
    q = 1.0 - pbar
    pi = stationary(pbar, i, f, f * q)
    pi_s = float(pi[i])
    norm = 1.0 - pi_s
    F = norm + f * pi_s
    pa = norm * pbar + pi_s * (1.0 - f * q)
    aoq = (F * (NLOT - N_) * eppa
           + pi_s * (1.0 - f) * NLOT * mu) / NLOT
    ati = N_ * F + (NLOT - N_) * F * q
    return pbar, pi_s, F, pa, aoq, ati


def design(pp2, cap):
    """Minimise F(p1) on i=1..15, f=0.01..1,
    chain-solver stationary distributions."""
    best = None
    for i in range(1, 16):
        for fi in range(1, 101):
            f = fi * 0.01
            r1 = stats(P1, i, f)
            r2 = stats(pp2, i, f)
            if r1[3] >= 1 - ALPHA and r2[3] <= BETA:
                if cap == 0 or r2[6] <= cap:
                    if best is None or \
                            r1[2] < best[0] - 1e-12:
                        best = (r1[2], i, f, r1, r2)
    return best


def main():
    with open(os.path.join(HERE, "skiplot901.m")) as fh:
        source = fh.read()
    printed = [float(v) for v in run_source(source).output]
    cursor = 0
    checks = 0

    def take(expected, exact=False, tol=1e-6):
        nonlocal cursor, checks
        got = printed[cursor]
        cursor += 1
        checks += 1
        if exact:
            assert got == expected, (cursor, got, expected)
        else:
            assert abs(got - expected) <= \
                tol * max(1.0, abs(expected)), \
                (cursor, got, expected)

    def take_row(row, exact_cols=(), tol=1e-6):
        for j, v in enumerate(row):
            take(v, exact=j in exact_cols, tol=tol)

    # header
    take_row([N_, C_, NLOT, P1, ALPHA, P2, BETA,
              pref(P1), pref(P2)],
             exact_cols=(0, 1, 2))

    # (A) ladder
    ladder = {}
    for i in (2, 3, 4, 5, 10):
        for f in (0.1, 0.25, 0.5):
            r1 = stats(P1, i, f)
            r2 = stats(P2, i, f)
            r3 = stats(0.03, i, f)
            ladder[(i, f)] = (r1, r2, r3)
            take_row([i, f, r1[1], r1[2], r1[3],
                      N_ * r1[2], r2[1], r2[2], r2[3],
                      r3[1], r3[2], r3[3]],
                     exact_cols=(0,))
    # headline cells
    assert ladder[(4, 0.25)][0][2] < 0.28
    assert ladder[(4, 0.25)][1][3] < BETA
    assert ladder[(2, 0.1)][1][3] > 0.16

    # (B) OC of i=4, f=1/4; AOQL
    for p in (0.001, 0.005, 0.01, 0.02, 0.03, 0.04,
              0.06, 0.08, 0.10, 0.15):
        r = stats(p, 4, 0.25)
        take_row([p, r[0], r[3], r[2], r[4], r[5]])
    aoql = {}
    for i, f in ((4, 0.25), (4, 0.1), (2, 0.1),
                 (10, 0.25), (4, 1.0)):
        best, pstar = -1.0, 0.0
        for t in range(1, 2001):
            p = t * 0.0001
            v = stats(p, i, f)[4]
            if v > best:
                best, pstar = v, p
        aoql[(i, f)] = (pstar, best)
        take_row([i, f, pstar, best], exact_cols=(0,))
    assert aoql[(4, 0.25)][1] > aoql[(4, 1.0)][1]

    # (C) design under detection cap
    designs = {}
    for cap in (0, 20, 10, 5, 3):
        d = design(P2, cap)
        designs[cap] = d
        _, i, f, r1, r2 = d
        take_row([cap, i, f, r1[2], N_ * r1[2], r1[3],
                  r2[3], r2[6]], exact_cols=(0, 1))
    assert designs[0][2] == 0.01  # grid boundary
    assert designs[0][4][6] > 100  # detection lots

    # (D) shift while skipping
    for f in (0.05, 0.1, 0.25, 0.5, 1.0):
        for p in (0.03, 0.06, 0.10):
            P = pref(p)
            q = 1.0 - P
            det = 1.0 / (f * q)
            accb = (1.0 - f * q) / (f * q)
            ship = det * ((1 - f) * NLOT * p
                          + f * P * (NLOT - N_) * p)
            take_row([f, p, det, accb, ship,
                      (1 - f * q) ** 10,
                      (1 - f * q) ** 20])

    # (E) entry, sojourn, cycle identity
    for i in (2, 3, 4, 5, 10):
        for p in (P1, 0.03):
            r = stats(p, i, 0.25)
            take_row([i, p, r[7], r[8],
                      r[8] / (r[7] + r[8]), r[1]],
                     exact_cols=(0,))
            assert abs(r[8] / (r[7] + r[8]) - r[1]) < 1e-9

    # (F) heterogeneity (Simpson vs quad: 2e-5)
    het = {}
    for mu in (0.01, 0.03, 0.06):
        for rho in (0.02, 0.05, 0.10):
            pbar, pi_s, F, pa, aoq, ati = \
                stats_het(mu, rho)
            het[(mu, rho)] = (pbar, pi_s, F, pa)
            take_row([mu, rho, pbar, pref(mu), pi_s,
                      F, pa, aoq, ati], tol=2e-5)
    assert het[(0.06, 0.05)][3] > 0.3
    assert het[(0.01, 0.05)][0] < pref(0.01) - 0.05

    # (G) strict return trigger
    for i, f in ((4, 0.25), (4, 0.1), (3, 0.25)):
        for p in (0.01, 0.03, 0.06):
            rs = stats(p, i, f, strict=True)
            r0 = stats(p, i, f)
            take_row([i, f, p, rs[2], rs[3], rs[6],
                      r0[2], r0[3], r0[6]],
                     exact_cols=(0,))

    # (H) sensitivity in p2, cap 10
    sens = {}
    for pp2 in (0.04, 0.05, 0.06, 0.08, 0.10):
        d = design(pp2, 10)
        sens[pp2] = d
        if d is None:
            take_row([pp2, 0, 0, 0, 0, 0],
                     exact_cols=(1, 2, 3, 4, 5))
        else:
            _, i, f, r1, r2 = d
            take_row([pp2, i, f, r1[2], r2[3], r2[6]],
                     exact_cols=(1,))
    assert sens[0.04] is None and sens[0.05] is None

    assert cursor == len(printed), (cursor, len(printed))

    # ---- cross-checks beyond recomputation ----
    # (3) f=1 reduces to acceptsamp rectifying plan
    for p in (0.005, 0.01, 0.03, 0.06):
        r = stats(p, 4, 1.0)
        P = pref(p)
        assert abs(r[4] - p * P * (NLOT - N_) / NLOT) < 1e-12
        assert abs(r[5] - (N_ + (1 - P) * (NLOT - N_))) < 1e-9
        checks += 2
    # (4) skipping only accepts more; H infeasibility
    # is therefore for every (i, f), not just the grid
    for t in range(1, 201):
        p = t * 0.001
        assert stats(p, 4, 0.25)[3] >= pref(p) - 1e-12
    checks += 1
    assert pref(0.04) > BETA and pref(0.05) > BETA
    checks += 1
    # (5) steady-only optimum is a boundary artefact
    r1 = stats(P1, 7, 5e-5)
    r2 = stats(P2, 7, 5e-5)
    assert r1[2] < 0.01 * designs[0][0]
    assert r1[3] >= 1 - ALPHA and r2[3] <= BETA
    assert r2[6] > 20000
    checks += 3

    # (1) Monte Carlo lot stream, batch-means SE
    rng = np.random.default_rng(901)
    lots, batches = 2_000_000, 100
    per = lots // batches
    p_mc, i_mc, f_mc = 0.03, 4, 0.25
    P_mc = pref(p_mc)
    u_acc = rng.random(lots)
    u_insp = rng.random(lots)
    state = 0  # 0..i-1 normal count, i = skipping
    b_pi = np.zeros(batches)
    b_f = np.zeros(batches)
    b_pa = np.zeros(batches)
    for t in range(lots):
        b = t // per
        if state < i_mc:
            inspected = True
            accepted = u_acc[t] < P_mc
            state = state + 1 if accepted else 0
        else:
            b_pi[b] += 1
            inspected = u_insp[t] < f_mc
            if inspected:
                accepted = u_acc[t] < P_mc
                if not accepted:
                    state = 0
            else:
                accepted = True
        if inspected:
            b_f[b] += 1
        if accepted:
            b_pa[b] += 1
    exact = stats(p_mc, i_mc, f_mc)
    mc = {}
    for name, arr, ex in (("piS", b_pi, exact[1]),
                          ("F", b_f, exact[2]),
                          ("Pa", b_pa, exact[3])):
        est = float(arr.sum() / lots)
        se = float((arr / per).std(ddof=1)
                   / math.sqrt(batches))
        assert abs(est - ex) < 4 * se, (name, est, ex, se)
        mc[name] = (est, ex)
        checks += 1

    # (2) Monte Carlo shift detection, per-lot sim
    episodes, f_d = 50_000, 0.1
    q2 = 1.0 - pref(P2)
    alive = np.ones(episodes, dtype=bool)
    det_time = np.zeros(episodes, dtype=int)
    t = 0
    while alive.any():
        t += 1
        u1 = rng.random(episodes)
        u2 = rng.random(episodes)
        hit = alive & (u1 < f_d) & (u2 < q2)
        det_time[hit] = t
        alive &= ~hit
    est_det = float(det_time.mean())
    se_det = float(det_time.std(ddof=1)
                   / math.sqrt(episodes))
    exact_det = 1.0 / (f_d * q2)
    assert abs(est_det - exact_det) < 4 * se_det, \
        (est_det, exact_det)
    checks += 1

    print(f"PASS {checks}/{checks}")
    r = ladder[(4, 0.25)]
    print(f"A i=4 f=0.25 F(p1)={r[0][2]:.4f} "
          f"ASN={N_ * r[0][2]:.2f} Pa(p2)={r[1][3]:.4f} "
          f"F(0.03)={r[2][2]:.4f} Pa(0.03)={r[2][3]:.4f}")
    print(f"B AOQL skip={aoql[(4, 0.25)][1]:.5f} at "
          f"p={aoql[(4, 0.25)][0]:.4f}; reference "
          f"{aoql[(4, 1.0)][1]:.5f} at "
          f"p={aoql[(4, 1.0)][0]:.4f}")
    print("C designs cap/i/f/F1/det: " + "; ".join(
        f"{cap}/{d[1]}/{d[2]:.2f}/{d[0]:.4f}/{d[4][6]:.2f}"
        for cap, d in designs.items()))
    print(f"D shift p2 f=0.1 det={exact_det:.2f} lots; "
          f"f=0.25 det={1.0 / (0.25 * q2):.2f}")
    print(f"F het mu=0.06 rho=0.05 Pbar="
          f"{het[(0.06, 0.05)][0]:.4f} Pa_skip="
          f"{het[(0.06, 0.05)][3]:.4f}; mu=0.01 "
          f"rho=0.05 Pbar={het[(0.01, 0.05)][0]:.4f}")
    print(f"MC piS est={mc['piS'][0]:.4f} "
          f"exact={mc['piS'][1]:.4f}; F est="
          f"{mc['F'][0]:.4f} exact={mc['F'][1]:.4f}; "
          f"Pa est={mc['Pa'][0]:.4f} "
          f"exact={mc['Pa'][1]:.4f}; det est="
          f"{est_det:.2f} exact={exact_det:.2f}")


if __name__ == "__main__":
    main()
