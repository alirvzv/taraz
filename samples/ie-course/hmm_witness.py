#!/usr/bin/env python3
"""Independent witness for hmm.m (two-state hidden
Markov model for machine-health monitoring:
forward-backward smoothing, Viterbi and posterior
decoding, naive iid classification, Baum-Welch
estimation, a12 sensitivity and mis-specification).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script.  The script uses the scaled
forward-backward and log-space Viterbi recursions;
here nothing recurses:

  * All 2^16 = 65536 state paths are enumerated.
    Path log-weights are assembled directly from pi,
    A and B; the likelihood, smoothed posteriors,
    expected transition counts, Viterbi path and its
    posterior share are exact sums and maxima over
    the enumeration.  Filtered posteriors come from
    prefix weights over the same enumeration (the
    duplicated futures cancel in the normalisation).
  * For the generating parameters the enumeration is
    repeated in exact integer arithmetic (probabilities
    scaled by 100, path weights integers, denominator
    100^32): likelihood, every smoothed P(degraded)
    and the Viterbi share must match the float
    enumeration to 1e-12.  This is the exact leg.
  * Baum-Welch is re-run with the enumeration as its
    E-step, so the whole log-likelihood trajectory
    and the degenerate fitted parameters are checked
    without any forward-backward code.
  * The stationary distribution is a linear solve,
    not the script's closed form; sensitivity and
    mis-specification rows are fresh enumerations at
    the altered parameters.
  * Identities and findings are asserted, not
    assumed: Baum-Welch log-likelihood is monotone
    and ends above the generating parameters' (the
    overfit), the fitted A(2,1) is below 0.01
    (absorbing degraded state), the Viterbi share is
    below one half, naive accuracy is below Viterbi
    accuracy, the a12 profile peaks at 0.32 on the
    grid, no-persistence decodes better than the
    truth while losing 2.19 log-likelihood points,
    and swapped emissions decode at 0.125.

Integers, tabulated inputs, paths and booleans are
compared exactly, other values to 1e-6 relative (the
script prints %.10g).
"""
import math
import os
import sys
from fractions import Fraction

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

T = 16
OBS = [1, 1, 1, 1, 3, 1, 3, 3, 3, 2, 2, 3, 3, 3, 2, 3]
TRUE = [1] * 6 + [2] * 10
PI = np.array([0.9, 0.1])
A = np.array([[0.92, 0.08], [0.15, 0.85]])
B = np.array([[0.70, 0.25, 0.05], [0.10, 0.35, 0.55]])
A12_LIST = [0.01, 0.02, 0.04, 0.08, 0.12, 0.16,
            0.24, 0.32, 0.48]

# All state paths, states 0/1, shape (65536, 16).
PATHS = ((np.arange(2 ** T)[:, None]
          >> np.arange(T - 1, -1, -1)[None, :]) & 1)
OBS0 = np.array(OBS) - 1


def enumerate_paths(a, b, pi):
    """Exact enumeration: returns log-likelihood,
    normalised path weights, path log-weights,
    smoothed gamma, filtered distributions and
    expected transition counts.  No recursion."""
    with np.errstate(divide="ignore"):
        log_pi = np.log(pi)
        log_a = np.log(a)
        log_b = np.log(b)
    emit = log_b[PATHS, OBS0[None, :]]          # (P, T)
    trans = log_a[PATHS[:, :-1], PATHS[:, 1:]]  # (P, T-1)
    logw = log_pi[PATHS[:, 0]] + emit.sum(axis=1) \
        + trans.sum(axis=1)
    top = logw.max()
    w = np.exp(logw - top)
    loglik = top + math.log(w.sum())
    w = w / w.sum()
    gamma = np.zeros((T, 2))
    for t in range(T):
        gamma[t] = np.bincount(PATHS[:, t], weights=w,
                               minlength=2)
    # Filtered: prefix weights, futures duplicated.
    prefix = log_pi[PATHS[:, 0]][:, None] \
        + np.cumsum(emit, axis=1)
    prefix[:, 1:] += np.cumsum(trans, axis=1)
    filt = np.zeros((T, 2))
    for t in range(T):
        pw = np.exp(prefix[:, t] - prefix[:, t].max())
        filt[t] = np.bincount(PATHS[:, t], weights=pw,
                              minlength=2)
        filt[t] /= filt[t].sum()
    xi = np.zeros((2, 2))
    for t in range(T - 1):
        xi += np.bincount(PATHS[:, t] * 2 + PATHS[:, t + 1],
                          weights=w, minlength=4).reshape(2, 2)
    return loglik, w, logw, gamma, filt, xi


def decode(gamma):
    return [int(np.argmax(gamma[t])) + 1 for t in range(T)]


def accuracy(path):
    return sum(p == q for p, q in zip(path, TRUE)) / T


def exact_leg(loglik, gamma, vit_share):
    """Integer-weight enumeration at the generating
    parameters; probabilities scaled by 100."""
    pi_i = [90, 10]
    a_i = [[92, 8], [15, 85]]
    b_i = [[70, 25, 5], [10, 35, 55]]
    factors = np.empty((2 ** T, 2 * T), dtype=object)
    factors[:, 0] = [pi_i[s] for s in PATHS[:, 0]]
    for t in range(T):
        factors[:, 1 + t] = [b_i[s][OBS0[t]]
                             for s in PATHS[:, t]]
    for t in range(T - 1):
        factors[:, 1 + T + t] = [a_i[s][u] for s, u
                                 in zip(PATHS[:, t],
                                        PATHS[:, t + 1])]
    weights = np.prod(factors, axis=1, dtype=object)
    total = int(weights.sum())
    like = Fraction(total, 100 ** (2 * T))
    assert abs(math.log(float(like)) - loglik) < 1e-12
    for t in range(T):
        num = int(weights[PATHS[:, t] == 1].sum())
        exact = float(Fraction(num, total))
        assert abs(exact - gamma[t, 1]) < 1e-12, t
    share = float(Fraction(int(weights.max()), total))
    assert abs(share - vit_share) < 1e-12


def main():
    loglik, w, logw, gamma, filt, xi = \
        enumerate_paths(A, B, PI)
    vit_idx = int(np.argmax(logw))
    vit_path = [int(s) + 1 for s in PATHS[vit_idx]]
    vit_logp = float(logw[vit_idx])
    vit_share = math.exp(vit_logp - loglik)
    exact_leg(loglik, gamma, vit_share)

    # Stationary distribution by linear solve.
    m = np.vstack([A.T - np.eye(2), np.ones(2)])
    stat = np.linalg.lstsq(m, np.array([0.0, 0.0, 1.0]),
                           rcond=None)[0]
    dwell = [1.0 / (1.0 - A[0, 0]), 1.0 / (1.0 - A[1, 1])]
    mix = stat @ B

    post_path = decode(gamma)
    exp_acc = float(gamma.max(axis=1).sum())
    naive_path, naive_post2, naive_ll = [], [], 0.0
    for t in range(T):
        naive_ll += math.log(mix[OBS0[t]])
        naive_post2.append(stat[1] * B[1, OBS0[t]]
                           / mix[OBS0[t]])
        naive_path.append(
            int(np.argmax(stat * B[:, OBS0[t]])) + 1)
    gamma2, filt2 = gamma[:, 1], filt[:, 1]
    entropy = [-(g * math.log(g)
                 + (1 - g) * math.log(1 - g))
               for g in gamma2]
    max_diff = float(np.abs(gamma2 - filt2).max())
    vit_acc = accuracy(vit_path)
    post_acc = accuracy(post_path)
    naive_acc = accuracy(naive_path)

    p_next_state = gamma[T - 1] @ A
    p_next_sym = p_next_state @ B
    ahead = [float((gamma[T - 1]
                    @ np.linalg.matrix_power(A, k))[1])
             for k in (2, 3, 4, 8)]

    # Baum-Welch with enumeration E-step.
    aw = np.array([[0.8, 0.2], [0.3, 0.7]])
    bw = np.array([[0.5, 0.3, 0.2], [0.2, 0.3, 0.5]])
    piw = np.array([0.5, 0.5])
    bw_ll = []
    for it in range(16):
        llw, _, logw_w, gw, _, xiw = \
            enumerate_paths(aw, bw, piw)
        bw_ll.append(llw)
        if it < 15:
            piw = gw[0].copy()
            aw = xiw / xiw.sum(axis=1, keepdims=True)
            bnew = np.zeros((2, 3))
            for t in range(T):
                bnew[:, OBS0[t]] += gw[t]
            bw = bnew / bnew.sum(axis=1, keepdims=True)
    assert all(bw_ll[i + 1] >= bw_ll[i] - 1e-12
               for i in range(15))          # EM monotone
    assert bw_ll[-1] > loglik               # overfit
    assert aw[1, 0] < 0.01                  # absorbing
    bw_post_acc = accuracy(decode(gw))
    bw_vit_path = [int(s) + 1
                   for s in PATHS[int(np.argmax(logw_w))]]
    bw_vit_acc = accuracy(bw_vit_path)

    sens = []
    for a12 in A12_LIST:
        a_s = np.array([[1 - a12, a12], [0.15, 0.85]])
        ll_s, _, _, g_s, _, _ = enumerate_paths(a_s, B, PI)
        sens.append([a12, ll_s, g_s[5, 1], g_s[T - 1, 1]])
    assert max(range(9), key=lambda i: sens[i][1]) == 7

    mis = []
    for a_m, b_m, pi_m in (
            (np.array([[0.5, 0.5], [0.5, 0.5]]), B, stat),
            (A, B[::-1].copy(), PI)):
        ll_m, _, logw_m, g_m, _, _ = \
            enumerate_paths(a_m, b_m, pi_m)
        v_m = [int(s) + 1
               for s in PATHS[int(np.argmax(logw_m))]]
        mis.append([ll_m, accuracy(v_m),
                    accuracy(decode(g_m)), g_m[T - 1, 1]])
    assert mis[0][0] < loglik and mis[0][1] > vit_acc
    assert mis[1][1] == 0.125
    assert vit_share < 0.5 and naive_acc < vit_acc
    assert naive_ll < loglik and gamma2[T - 1] > 0.95
    assert max_diff > 0.05

    with open(os.path.join(HERE, "hmm.m")) as fh:
        source = fh.read()
    printed = [float(v) for v in run_source(source).output]
    cursor = 0
    checks = 0

    def take(expected, exact=False):
        nonlocal cursor, checks
        value = printed[cursor]
        cursor += 1
        checks += 1
        if exact:
            assert value == expected, (cursor, value, expected)
        else:
            tol = 1e-6 * max(1.0, abs(expected))
            assert abs(value - expected) <= tol, \
                (cursor, value, expected)

    def take_row(row, exact=False):
        for v in row:
            take(float(v), exact=exact)

    take(T, exact=True)
    take_row(OBS, exact=True)
    take_row(TRUE, exact=True)
    take_row(PI, exact=True)
    take_row(A[0], exact=True)
    take_row(A[1], exact=True)
    take_row(B[0], exact=True)
    take_row(B[1], exact=True)
    take_row(stat)
    take_row(dwell)
    take_row(mix)
    take_row([loglik, naive_ll, vit_logp, vit_share,
              exp_acc / T, T - exp_acc])
    take_row(xi[0])
    take_row(xi[1])
    take(xi[0, 1] + xi[1, 0])
    take_row(vit_path, exact=True)
    take_row(post_path, exact=True)
    take_row(naive_path, exact=True)
    take_row(gamma2)
    take_row(filt2)
    take_row(entropy)
    take_row(naive_post2)
    take(max_diff)
    take_row([vit_acc, post_acc, naive_acc])
    take_row(p_next_state)
    take_row(p_next_sym)
    take_row(ahead)
    take_row(bw_ll)
    take_row(piw)
    take_row(aw[0])
    take_row(aw[1])
    take_row(bw[0])
    take_row(bw[1])
    take_row([bw_post_acc, bw_vit_acc])
    for row in sens:
        take(row[0], exact=True)
        take_row(row[1:])
    for row in mis:
        take_row(row)
    for expected in (vit_acc > naive_acc,
                     bw_ll[15] > bw_ll[0],
                     bw_ll[15] > loglik,
                     aw[1, 0] < 0.01,
                     gamma2[T - 1] > 0.95,
                     max_diff > 0.05,
                     sens[7][1] > sens[0][1],
                     naive_ll < loglik):
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked against enumeration of all "
          f"2^16 = 65536 state paths (exact integer "
          f"weights for likelihood, smoothed posteriors "
          f"and Viterbi share to 1e-12; Baum-Welch "
          f"E-step by enumeration, no forward-backward "
          f"anywhere); loglik {loglik:.4f} vs naive iid "
          f"{naive_ll:.4f}; Viterbi/posterior accuracy "
          f"{vit_acc:.3f}/{post_acc:.3f} vs naive "
          f"{naive_acc:.3f}, Viterbi share "
          f"{vit_share:.4f}, expected errors "
          f"{T - exp_acc:.4f}, expected switches "
          f"{xi[0, 1] + xi[1, 0]:.4f}, max filter/smooth "
          f"gap {max_diff:.4f}; Baum-Welch "
          f"{bw_ll[0]:.4f} -> {bw_ll[-1]:.4f} (above the "
          f"generating {loglik:.4f}), fitted A(2,1) "
          f"{aw[1, 0]:.3g}, in-sample accuracy "
          f"{bw_post_acc:.3f}; a12 profile peaks at "
          f"0.32 ({sens[7][1]:.4f} vs {sens[3][1]:.4f} "
          f"at the true 0.08); no-persistence ll "
          f"{mis[0][0]:.4f} acc {mis[0][1]:.4f}, swapped "
          f"emissions ll {mis[1][0]:.4f} acc "
          f"{mis[1][1]:.3f}; inputs, paths and booleans "
          f"exact, other values rel. tol. 1e-6).")


if __name__ == "__main__":
    main()
