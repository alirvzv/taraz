#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for chain953.m
(retrial queue, step 953).

The queueing thread already held
M/M/1 and Erlang C, Erlang A/C,
M/G/1, vacations, priorities,
polling, finite capacity, Naor
admission, machine repair, Jackson
networks and MVA; in all of them a
customer who cannot be served waits
in line or is lost.  The retrial
queue is the absent mechanism: the
customer who finds the agent busy
hangs up, joins an invisible orbit
and redials at rate theta per
orbiting customer.

The .m script uses the closed-form
mean orbit size, the p0n negative-
binomial recurrence, dense truncated
chain solves and expm of a truncated
generator.  This witness does NOT
trust any of those paths: orbit
statistics come from scipy.stats
nbinom sums and from sparse
Markov-chain stationary solves on
larger truncations, designs are
re-searched on the menus and against
the continuous optimum by scipy
optimisation, transients come from
sparse expm_multiply on a wider
truncation, the constant-retrial
means are asserted against the
closed form A + (lam^2/2)/(theta0 -
lam^2/(mu-lam)) derived from the
sparse solves, and three seeded
Gillespie discrete-event simulations
(chosen design, constant-rate
scheduler, finite orbit) check mean
orbit, wasted idle time and blocking
within 4 batch-means standard
errors.

Ordering assertions are read off the
recomputed numbers, not assumed:
retrial penalty equals the M/M/1
queue at the chosen design, the
etiquette cap costs more than a
third extra, constant-rate polling
at the same attempt budget holds a
larger orbit, abandonment trades
orbit for lost customers, and the
theta-to-infinity limit recovers
M/M/1.

Integers, counts and flags are
compared exactly, other values to
1e-6 relative (the script prints
%.10g); truncated-chain and
transient rows use 5e-6 to 2e-5 for
the truncation difference between
the script and this witness.
"""
import heapq
import math
import os

import numpy as np
from scipy import sparse
from scipy.optimize import minimize
from scipy.sparse.linalg import expm_multiply, spsolve
from scipy.stats import nbinom

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
from mr import run_source  # noqa: E402

LAM, H, CA, LOST = 24.0, 20.0, 0.5, 60.0
MUS = [26, 28, 30, 32, 34]
THS = [2, 3, 4, 6, 8, 12, 16, 24, 32, 48]


def price(mu):
    return 170 + 15.25 * (mu - 26) + 0.875 * (mu - 26) ** 2


def en_ret(lam, mu, th):
    rho = lam / mu
    return rho ** 2 / (1 - rho) + lam ** 2 / (th * (mu - lam))


def cost_ret(lam, mu, th, h=H, ca=CA):
    e = en_ret(lam, mu, th)
    return price(mu) + h * e + ca * th * e


def dist_stats(lam, mu, th):
    """Orbit law from scipy nbinom:
    idle-orbit is (1-rho) * NB(a, 1-rho),
    busy-orbit from the balance ratio."""
    rho = lam / mu
    a = lam / th
    n = np.arange(0, 4000)
    p0 = (1 - rho) * nbinom.pmf(n, a, 1 - rho)
    p1 = (lam + n * th) / mu * p0
    pm = p0 + p1
    en = float(n @ pm)
    var = float((n ** 2) @ pm) - en ** 2
    pidle = float(p0.sum())
    return {
        "EN": en, "var": var, "Pidle": pidle,
        "PidleOrbit": float(p0[1:].sum()),
        "ENidle": float(n @ p0) / pidle,
        "ENbusy": float(n @ p1) / (1 - pidle),
        "Pge10": float(pm[10:].sum()),
        "Pge20": float(pm[20:].sum()),
        "p00": float(p0[0]), "Pbusy": 1 - pidle,
        "ENidleMass": float(n @ p0), "pm": pm,
        "p0": p0, "p1": p1,
    }


def build_q(lam, mu, th, N, mode="linear", gamma=0.0):
    """Sparse truncated generator; states
    idle n then busy n, n = 0..N.  Mode
    const: total retrial rate th.  Mode
    finite: N is the orbit capacity,
    arrivals finding busy and full are
    lost.  Gamma: abandonment rate."""
    M = 2 * (N + 1)
    rows, cols, vals = [], [], []

    def idx(i, n):
        return i * (N + 1) + n

    def add(a, b, r):
        if r > 0 and a != b:
            rows.append(a)
            cols.append(b)
            vals.append(r)

    for n in range(N + 1):
        ai, bi = idx(0, n), idx(1, n)
        add(ai, bi, lam)
        if n > 0:
            r = th if mode == "const" else n * th
            add(ai, idx(1, n - 1), r)
            add(ai, idx(0, n - 1), n * gamma)
            add(bi, idx(1, n - 1), n * gamma)
        add(bi, ai, mu)
        if n < N:
            add(bi, idx(1, n + 1), lam)
    Q = sparse.csr_matrix((vals, (rows, cols)), shape=(M, M))
    Q = Q - sparse.diags(np.asarray(Q.sum(axis=1)).ravel())
    return Q


def chain_solve(lam, mu, th, mode="linear", gamma=0.0, N=400):
    Q = build_q(lam, mu, th, N, mode, gamma)
    M = Q.shape[0]
    A = Q.T.tolil()
    A[-1, :] = 1.0
    rhs = np.zeros(M)
    rhs[-1] = 1.0
    pi = spsolve(A.tocsc(), rhs)
    p0, p1 = pi[:N + 1], pi[N + 1:]
    n = np.arange(N + 1)
    en = float(n @ (p0 + p1))
    lost_rate = 0.0
    block = 0.0
    if mode == "finite":
        block = float(p1[N])
        lost_rate = lam * block
    if gamma > 0:
        lost_rate = gamma * en
    attempts = th * (1 - float(p0[0])) if mode == "const" \
        else th * en
    return {"EN": en, "Pidle": float(p0.sum()),
            "lost": lost_rate, "attempts": attempts,
            "block": block, "p0": p0, "p1": p1, "pi": pi}


def design(lam, h, ca, mode):
    best = None
    for mu in MUS:
        for th in THS:
            if mu <= lam:
                continue
            if mode == 2 and th > 6:
                continue
            if mode == 3 and mu != 30:
                continue
            e = en_ret(lam, mu, th)
            if mode == 4 and e > 4:
                continue
            if mode == 5 and th * e > 100:
                continue
            c = cost_ret(lam, mu, th, h, ca)
            if best is None or c < best[0]:
                best = (c, mu, th)
    return best[1], best[2]


def gillespie(lam, mu, th, T, seed, mode="linear", K=None):
    """Seeded discrete-event simulation by
    Gillespie steps on (busy, orbit).
    Returns time-weighted means with
    batch-means standard errors."""
    rng = np.random.default_rng(seed)
    busy, n, t = 0, 0, 0.0
    warm = 0.1 * T
    nb = 50
    batch_len = (T - warm) / nb
    b_en = np.zeros(nb)
    b_pio = np.zeros(nb)
    b_time = np.zeros(nb)
    b_att = np.zeros(nb)
    attempts = 0
    arrivals = 0
    lost = 0
    att_time = 0.0
    block = rng.random((200000, 2))
    bi = 0
    log = math.log
    while t < T:
        if bi >= 200000:
            block = rng.random((200000, 2))
            bi = 0
        u1 = block[bi, 0]
        u2 = block[bi, 1]
        bi += 1
        r_ret = (th if n > 0 else 0.0) if mode == "const" \
            else n * th
        rates = lam + (mu if busy else 0.0) + r_ret
        dt = -log(1.0 - u1) / rates
        t2 = min(t + dt, T)
        if t2 > warm:
            lo = max(t, warm)
            b = min(int((lo - warm) / batch_len), nb - 1)
            span = t2 - lo
            b_en[b] += n * span
            b_pio[b] += (1.0 if (not busy and n > 0)
                         else 0.0) * span
            b_time[b] += span
            att_time += span
        t = t + dt
        if t >= T:
            break
        u = u2 * rates
        if u < lam:
            if t > warm:
                arrivals += 1
            if not busy:
                busy = 1
            elif K is not None and n >= K:
                if t > warm:
                    lost += 1
            else:
                n += 1
        elif u < lam + (mu if busy else 0.0):
            busy = 0
        else:
            if t > warm:
                attempts += 1
                b_att[min(int((t - warm) / batch_len),
                          nb - 1)] += 1
            if not busy and n > 0:
                n -= 1
                busy = 1
    en_b = b_en / b_time
    pio_b = b_pio / b_time
    return {
        "EN": float(en_b.mean()),
        "EN_se": float(en_b.std(ddof=1) / math.sqrt(nb)),
        "PidleOrbit": float(pio_b.mean()),
        "PidleOrbit_se": float(
            pio_b.std(ddof=1) / math.sqrt(nb)),
        "attempt_rate": attempts / att_time,
        "attempt_se": float(
            (b_att / b_time).std(ddof=1) / math.sqrt(nb)),
        "block": (lost / arrivals) if arrivals else 0.0,
        "block_se": math.sqrt(
            max(lost / max(arrivals, 1), 1e-12)
            * (1 - lost / max(arrivals, 1))
            / max(arrivals, 1)),
    }


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "chain953.m")) as fh:
        source = fh.read()
    printed = [float(v)
               for v in run_source(source).output]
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

    take_row([LAM, H, CA, LOST, 6, 4],
             exact_cols=(0, 1, 3, 4, 5))

    # (A) designs on the menus
    des = {}
    for mode in (1, 2, 3, 4, 5):
        mu, th = design(LAM, H, CA, mode)
        s = dist_stats(LAM, mu, th)
        row = [mode, mu, th, price(mu), s["EN"],
               th * s["EN"], cost_ret(LAM, mu, th),
               60 * s["EN"] / LAM, LAM / mu,
               s["PidleOrbit"], s["Pge10"]]
        des[mode] = row
        take_row(row, exact_cols=(0, 1, 2))
    mu, th = int(des[1][1]), int(des[1][2])
    rho = LAM / mu
    aq = rho ** 2 / (1 - rho)
    bq = LAM ** 2 / (mu - LAM)

    # continuous optimum nearby: the menu
    # design loses less than 1 percent
    r = minimize(lambda x: cost_ret(LAM, x[0], x[1]),
                 [mu, th], bounds=[(24.5, 40), (0.5, 200)])
    assert r.fun <= des[1][6] <= 1.01 * r.fun
    assert abs(r.x[0] - mu) < 1.0 and abs(r.x[1] - th) < 8.0
    checks += 2

    sens = {}
    for h, ca in ((10, 0.5), (40, 0.5), (20, 0.1), (20, 2)):
        dmu, dth = design(LAM, h, ca, 1)
        e = en_ret(LAM, dmu, dth)
        row = [h, ca, dmu, dth, e,
               cost_ret(LAM, dmu, dth, h, ca), dth * e]
        sens[(h, ca)] = row
        take_row(row, exact_cols=(2, 3))

    # (B) load curves; EN also from sparse
    # chain solves at three loads
    curves = {}
    for la in (12, 16, 20, 22, 24, 26, 28, 29, 30, 31):
        s = dist_stats(la, mu, th)
        row = [la, la / mu, s["EN"], s["var"],
               s["PidleOrbit"], s["ENidle"],
               s["ENbusy"], s["Pge10"], s["Pge20"],
               th * s["EN"], 60 * s["EN"] / la,
               60 * (s["EN"] / la + 1 / mu)]
        curves[la] = row
        take_row(row, exact_cols=(0,))
    for la in (20, 24, 28):
        cs = chain_solve(la, mu, th, N=500)
        assert abs(cs["EN"] - curves[la][2]) < 1e-8
        checks += 1

    # (C) rivals
    rivals = {}
    bl = rho / (1 + rho)
    e_ch = en_ret(LAM, mu, th)
    e_slow = en_ret(LAM, mu, 6)
    cs_const = chain_solve(LAM, mu, 144, mode="const", N=700)
    rival_rows = [
        [1, aq, 60 * aq / LAM, 0, 0, LAM,
         price(mu) + H * aq, price(mu), H * aq, 0],
        [2, bl, 0, 0, LAM * bl, LAM * (1 - bl),
         price(mu) + LOST * LAM * bl,
         price(mu), 0, LOST * LAM * bl],
        [3, e_ch, 60 * e_ch / LAM, th * e_ch, 0, LAM,
         cost_ret(LAM, mu, th), price(mu), H * e_ch,
         CA * th * e_ch],
        [4, e_slow, 60 * e_slow / LAM, 6 * e_slow, 0, LAM,
         cost_ret(LAM, mu, 6), price(mu), H * e_slow,
         CA * 6 * e_slow],
        [5, cs_const["EN"], 60 * cs_const["EN"] / LAM,
         cs_const["attempts"], 0, LAM,
         price(mu) + H * cs_const["EN"]
         + CA * cs_const["attempts"],
         price(mu), H * cs_const["EN"],
         CA * cs_const["attempts"]],
    ]
    for row in rival_rows:
        rivals[row[0]] = row
        take_row(row, exact_cols=(0,), tol=5e-6)

    # (D) transients, sparse expm_multiply
    # on a wider truncation
    NN = 280
    ts = [0, 0.25, 0.5, 1, 1.5, 2, 3, 4, 6, 8]
    trans = {}
    for sc in (1, 2, 3, 4):
        if sc == 1:
            la = LAM
            v0 = np.zeros(2 * NN + 2)
            v0[0] = 1.0
        elif sc == 2:
            la = 29.0
            s0 = dist_stats(LAM, mu, th)
            v0 = np.concatenate(
                [s0["p0"][:NN + 1], s0["p1"][:NN + 1]])
            v0 = v0 / v0.sum()
        elif sc == 3:
            la = LAM
            s0 = dist_stats(29.0, mu, th)
            v0 = np.concatenate(
                [s0["p0"][:NN + 1], s0["p1"][:NN + 1]])
            v0 = v0 / v0.sum()
        else:
            la = 29.0
            v0 = np.zeros(2 * NN + 2)
            v0[0] = 1.0
        Q = build_q(la, mu, th, NN)
        n = np.arange(NN + 1)
        for t in ts:
            v = expm_multiply(Q.T * t, v0) if t > 0 else v0
            en = float(n @ (v[:NN + 1] + v[NN + 1:]))
            pb = float(v[NN + 1:].sum())
            pio = float(v[1:NN + 1].sum())
            row = [sc, t, en, pb, pio, en_ret(la, mu, th)]
            trans[(sc, t)] = row
            take_row(row, exact_cols=(0,), tol=5e-6)

    # (E) price of redial speed
    ladder = {}
    for t_ in (2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 96):
        e = en_ret(LAM, mu, t_)
        row = [t_, e, t_ * e, H * e, CA * t_ * e,
               cost_ret(LAM, mu, t_)]
        ladder[t_] = row
        take_row(row, exact_cols=(0,))
    tstar = math.sqrt(H * bq / (CA * aq))
    take_row([tstar, en_ret(LAM, mu, tstar),
              cost_ret(LAM, mu, tstar)])

    # (F) constant retrial rate; sparse
    # solves asserted against the closed
    # form A + (lam^2/2)/(theta0 - wall)
    wall = LAM ** 2 / (mu - LAM)
    const_rows = {}
    for th0 in (90, 110, 144, 200, 288, 576):
        cs = chain_solve(LAM, mu, th0, mode="const", N=700)
        closed = aq + (LAM ** 2 / 2) / (th0 - wall)
        assert abs(cs["EN"] - closed) < 1e-7
        checks += 1
        row = [th0, cs["EN"], cs["attempts"], cs["Pidle"],
               price(mu) + H * cs["EN"] + CA * cs["attempts"],
               th0 / wall]
        const_rows[th0] = row
        take_row(row, exact_cols=(0,), tol=2e-5)

    # (G) finite orbit
    finite = {}
    for K in (3, 5, 8, 12, 20, 30):
        cs = chain_solve(LAM, mu, th, mode="finite", N=K)
        row = [K, cs["EN"], cs["block"], cs["lost"],
               LAM - cs["lost"], cs["Pidle"],
               price(mu) + H * cs["EN"] + CA * th * cs["EN"]
               + LOST * cs["lost"]]
        finite[K] = row
        take_row(row, exact_cols=(0,))

    # (H) abandonment
    aband = {}
    for gam in (0, 0.25, 0.5, 1, 2, 4):
        cs = chain_solve(LAM, mu, th, gamma=gam, N=400)
        row = [gam, cs["EN"], cs["lost"], LAM - cs["lost"],
               cs["Pidle"],
               price(mu) + H * cs["EN"] + CA * th * cs["EN"]
               + LOST * cs["lost"]]
        aband[gam] = row
        take_row(row, tol=5e-6)

    # (I) robustness
    robust = {}
    cases = [(24, 32, 32), (20, 32, 32), (28, 32, 32),
             (24, 16, 32), (24, 64, 32), (24, 32, 30),
             (28, 16, 32)]
    for a, (la, ta, ma) in enumerate(cases, start=1):
        e = en_ret(la, ma, ta)
        cact = price(mu) + H * e + CA * ta * e
        dmu, dth = design(la, H, CA, 1)
        cred = cost_ret(la, dmu, dth)
        row = [a, la, ta, ma, e, cact, cred, cact - cred]
        robust[a] = row
        take_row(row, exact_cols=(0, 1, 2, 3))

    # (J) distribution
    s = dist_stats(LAM, mu, th)
    pm = s["pm"]
    cdf = np.cumsum(pm)
    for n in range(26):
        row = [n, float(pm[n]), float(cdf[n]),
               float(pm[n:].sum())]
        take_row(row, exact_cols=(0,))
    pct = [int(np.searchsorted(cdf, q))
           for q in (0.5, 0.9, 0.95, 0.99)]
    take_row(pct + [s["var"] / s["EN"], s["ENidle"],
                    s["ENbusy"]],
             exact_cols=(0, 1, 2, 3))

    # (K) ablations
    mulad = {}
    for m_ in MUS:
        e = en_ret(LAM, m_, th)
        row = [m_, e, cost_ret(LAM, m_, th), th * e]
        mulad[m_] = row
        take_row(row, exact_cols=(0,))
    hlad = {}
    for h_ in (5, 10, 20, 40, 80):
        ts2 = math.sqrt(h_ * bq / (CA * aq))
        row = [h_, ts2, en_ret(LAM, mu, ts2),
               cost_ret(LAM, mu, ts2, h_, CA)]
        hlad[h_] = row
        take_row(row, exact_cols=(0,))

    # (L) identities
    ident = {}
    for t_ in (32, 320, 3200, 32000):
        e = en_ret(LAM, mu, t_)
        row = [t_, e, aq, e - aq]
        ident[t_] = row
        take_row(row, exact_cols=(0,))
    take_row([s["Pidle"], 1 - rho, th * s["ENidleMass"],
              LAM * rho, mu * s["Pbusy"], LAM, s["p00"],
              (1 - rho) ** (1 + LAM / th)],
             exact_cols=(5,))

    assert cursor == len(printed), (cursor, len(printed))
    checks += 1

    # ---- discrete-event Monte Carlo ----
    mc = gillespie(LAM, mu, th, T=4000, seed=953953)
    assert abs(mc["EN"] - e_ch) <= 4 * mc["EN_se"]
    assert abs(mc["PidleOrbit"] - s["PidleOrbit"]) \
        <= 4 * mc["PidleOrbit_se"]
    assert abs(mc["attempt_rate"] - th * e_ch) \
        <= 4 * mc["attempt_se"]
    checks += 3
    mc_const = gillespie(LAM, mu, 144, T=4000, seed=953144,
                         mode="const")
    assert abs(mc_const["EN"] - cs_const["EN"]) \
        <= 4 * mc_const["EN_se"]
    checks += 1
    mc_fin = gillespie(LAM, mu, th, T=4000, seed=953008,
                       K=8)
    assert abs(mc_fin["EN"] - finite[8][1]) \
        <= 4 * mc_fin["EN_se"]
    assert abs(mc_fin["block"] - finite[8][2]) \
        <= 4 * mc_fin["block_se"]
    checks += 2

    # ---- ordering assertions ----
    # retrial penalty equals the M/M/1
    # queue at the chosen design
    assert abs((e_ch - aq) - aq) < 1e-12
    # etiquette cap costs over a third more
    assert des[2][6] > 1.33 * des[1][6]
    # service target EN <= 4 is one menu
    # step of theta away
    assert des[4][4] <= 4 < des[1][4]
    # hold queue is the unattainable floor,
    # loss system is the most expensive
    assert rivals[1][6] < rivals[3][6] < rivals[2][6]
    assert rivals[4][6] > rivals[3][6]
    # constant-rate polling at the same
    # attempt budget holds a larger orbit
    assert rivals[5][1] > rivals[3][1]
    assert const_rows[200][1] == e_ch or \
        abs(const_rows[200][1] - e_ch) < 1e-9
    assert const_rows[90][1] > 4 * e_ch
    # finite orbit: blocking falls in K,
    # and shedding the tail at K = 12 is
    # cheaper than the infinite orbit at
    # this lost-customer price, while a
    # small orbit is far more expensive
    assert finite[3][2] > finite[8][2] > finite[30][2]
    assert finite[12][6] < des[1][6] < finite[3][6]
    assert finite[12][6] < finite[20][6] < finite[30][6]
    # abandonment trades orbit for losses
    assert aband[4][1] < aband[0][1]
    assert aband[4][2] > 4.0
    assert aband[0][3] == LAM or abs(aband[0][3] - LAM) < 1e-9
    # load shift: orbit still climbing at
    # t = 8 toward the new steady state,
    # recovery overshoots the old one
    assert trans[(2, 8)][2] < trans[(2, 8)][5]
    assert trans[(2, 1)][2] > e_ch
    assert trans[(3, 8)][2] > e_ch
    assert trans[(1, 8)][2] < e_ch
    # robustness: half-speed redial and
    # load growth both carry regret
    assert robust[4][7] > 0 and robust[3][7] > 0
    assert robust[1][7] == 0 or abs(robust[1][7]) < 1e-9
    # theta to infinity recovers M/M/1
    assert ident[32000][3] < 0.01 * aq
    assert ident[32][3] > ident[320][3] > ident[3200][3]
    # wasted idle time is most of idle time
    assert s["PidleOrbit"] > 0.6 * s["Pidle"]
    checks += 23

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print("A designs: " + "; ".join(
        f"mode{m} mu={int(des[m][1])} th={int(des[m][2])} "
        f"EN={des[m][4]:.4f} att={des[m][5]:.1f} "
        f"cost={des[m][6]:.2f} wait={des[m][7]:.2f}min "
        f"PidleOrb={des[m][9]:.4f} Pge10={des[m][10]:.4f}"
        for m in (1, 2, 3, 4, 5)))
    print("A sens: " + "; ".join(
        f"h={h} ca={ca} mu={int(sens[(h, ca)][2])} "
        f"th={int(sens[(h, ca)][3])} "
        f"EN={sens[(h, ca)][4]:.3f} "
        f"cost={sens[(h, ca)][5]:.2f}"
        for h, ca in sens))
    print(f"A continuous optimum mu={r.x[0]:.3f} "
          f"th={r.x[1]:.3f} cost={r.fun:.2f} "
          f"menu cost={des[1][6]:.2f}")
    print("B curves: " + "; ".join(
        f"lam={la} EN={curves[la][2]:.3f} "
        f"var={curves[la][3]:.2f} "
        f"PidleOrb={curves[la][4]:.4f} "
        f"ENidle={curves[la][5]:.3f} "
        f"ENbusy={curves[la][6]:.3f} "
        f"Pge10={curves[la][7]:.4f} "
        f"att={curves[la][9]:.1f} "
        f"wait={curves[la][10]:.2f}min"
        for la in (20, 24, 28, 30)))
    print("C rivals: " + "; ".join(
        f"kind{k} EN/block={rivals[k][1]:.4f} "
        f"wait={rivals[k][2]:.2f}min "
        f"att={rivals[k][3]:.1f} lost={rivals[k][4]:.3f} "
        f"served={rivals[k][5]:.3f} cost={rivals[k][6]:.2f}"
        for k in (1, 2, 3, 4, 5)))
    print("D transient: " + "; ".join(
        f"sc{sc} EN(t=0.25)={trans[(sc, 0.25)][2]:.3f} "
        f"EN(t=1)={trans[(sc, 1)][2]:.3f} "
        f"EN(t=8)={trans[(sc, 8)][2]:.3f} "
        f"steady={trans[(sc, 8)][5]:.3f} "
        f"PidleOrb(t=1)={trans[(sc, 1)][4]:.4f}"
        for sc in (1, 2, 3, 4)))
    print("E theta ladder: " + "; ".join(
        f"th={t_} EN={ladder[t_][1]:.3f} "
        f"att={ladder[t_][2]:.1f} cost={ladder[t_][5]:.2f}"
        for t_ in (6, 16, 32, 96))
        + f"; theta*={tstar:.3f} "
        f"EN={en_ret(LAM, mu, tstar):.4f} "
        f"cost={cost_ret(LAM, mu, tstar):.2f}")
    print("F const: " + "; ".join(
        f"th0={t_} EN={const_rows[t_][1]:.4f} "
        f"att={const_rows[t_][2]:.2f} "
        f"cost={const_rows[t_][4]:.2f} "
        f"th0/wall={const_rows[t_][5]:.3f}"
        for t_ in const_rows))
    print("G finite: " + "; ".join(
        f"K={K} EN={finite[K][1]:.4f} "
        f"block={finite[K][2]:.5f} "
        f"lost={finite[K][3]:.4f} "
        f"Pidle={finite[K][5]:.4f} "
        f"cost={finite[K][6]:.2f}"
        for K in finite))
    print("H abandon: " + "; ".join(
        f"g={g} EN={aband[g][1]:.4f} "
        f"lost={aband[g][2]:.4f} "
        f"served={aband[g][3]:.4f} "
        f"Pidle={aband[g][4]:.4f} "
        f"cost={aband[g][5]:.2f}"
        for g in aband))
    print("I robust: " + "; ".join(
        f"case{a} lam={int(robust[a][1])} "
        f"th={int(robust[a][2])} mu={int(robust[a][3])} "
        f"EN={robust[a][4]:.3f} cost={robust[a][5]:.2f} "
        f"redesign={robust[a][6]:.2f} "
        f"regret={robust[a][7]:.2f}"
        for a in robust))
    print(f"J dist: pct50={pct[0]} pct90={pct[1]} "
          f"pct95={pct[2]} pct99={pct[3]} "
          f"Fano={s['var'] / s['EN']:.4f} "
          f"ENidle={s['ENidle']:.4f} "
          f"ENbusy={s['ENbusy']:.4f} "
          f"var={s['var']:.4f}")
    print("K mu ladder: " + "; ".join(
        f"mu={m_} EN={mulad[m_][1]:.3f} "
        f"cost={mulad[m_][2]:.2f} att={mulad[m_][3]:.1f}"
        for m_ in MUS))
    print("K h ladder: " + "; ".join(
        f"h={h_} th*={hlad[h_][1]:.3f} "
        f"EN={hlad[h_][2]:.4f} cost={hlad[h_][3]:.2f}"
        for h_ in hlad))
    print("L identity: " + "; ".join(
        f"th={t_} EN={ident[t_][1]:.6f} "
        f"diff={ident[t_][3]:.6f}"
        for t_ in ident)
        + f"; Pidle={s['Pidle']:.6f} "
        f"PidleOrbit={s['PidleOrbit']:.6f} "
        f"p00={s['p00']:.6f}")
    print(f"MC chosen EN={mc['EN']:.4f} "
          f"(SE {mc['EN_se']:.4f}) "
          f"PidleOrbit={mc['PidleOrbit']:.4f} "
          f"(SE {mc['PidleOrbit_se']:.4f}) "
          f"att={mc['attempt_rate']:.2f}; "
          f"const144 EN={mc_const['EN']:.4f} "
          f"(SE {mc_const['EN_se']:.4f}); "
          f"finiteK8 EN={mc_fin['EN']:.4f} "
          f"block={mc_fin['block']:.5f} "
          f"(SE {mc_fin['block_se']:.5f})")


if __name__ == "__main__":
    main()
