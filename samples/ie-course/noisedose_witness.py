#!/usr/bin/env python3
"""Independent witness for noisedose.m (occupational
noise dose: OSHA 90 dBA/5 dB vs NIOSH 85 dBA/3 dB
dose and TWA over an eight-segment shift, source
addition, distance, engineering-control scenarios,
protector derating and wearing time, criterion /
exchange / threshold / level-error sensitivity).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script.  Beyond closed-form recomputation
of each block, dose and time-to-100-percent are
cross-checked by fine time-step simulation of the
shift (dt = 0.0002 h, dose rate integrated minute
by minute), Leq against the NIOSH TWA identity,
combined-source levels against power shares, and
the wearing-time benefit against its energy
definition.  Identities asserted, not assumed:
OSHA dose about 151 percent vs NIOSH about 864
on the same shift, Leq within 0.01 dB of the
NIOSH TWA, TWA depending only on exchange rate,
controls reaching OSHA but never NIOSH
compliance, half-time wearing delivering under
3 dB of a 9 dB protector.

Integers and booleans are compared exactly, other
values to 1e-6 relative (the script prints %.10g).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

C = [2.0, 1.5, 2.0, 1.0, 0.5, 0.5, 0.25, 0.25]
L = [95, 98, 82, 91, 78, 88, 102, 70]
CRIT_O, EXCH_O, CRIT_N, EXCH_N, THR = 90, 5, 85, 3, 80


def allow(lev, crit, exch):
    return 8.0 / 2.0 ** ((lev - crit) / exch)


def dose(c, lev, crit, exch, thr=THR):
    return sum(100.0 * ci / allow(li, crit, exch)
               for ci, li in zip(c, lev) if li >= thr)


def twa(d, crit, exch):
    return crit + (exch / math.log10(2.0)) \
        * math.log10(d / 100.0)


def leq(c, lev):
    return 10.0 * math.log10(
        sum(ci * 10.0 ** (li / 10.0)
            for ci, li in zip(c, lev)) / sum(c))


def combine(v):
    return 10.0 * math.log10(
        sum(10.0 ** (x / 10.0) for x in v))


def simulate(crit, exch, dt=0.0002):
    """Dose and time-to-100% by stepping the shift."""
    bounds = []
    t = 0.0
    for ci, li in zip(C, L):
        bounds.append((t, t + ci, li))
        t += ci
    total_dose = 0.0
    t100 = None
    t = 0.0
    while t < 8.0 - 1e-12:
        lev = next(li for a, b, li in bounds
                   if a <= t + dt / 2 < b)
        rate = (100.0 / allow(lev, crit, exch)
                if lev >= THR else 0.0)
        total_dose += rate * dt
        if t100 is None and total_dose >= 100.0:
            t100 = t + dt
        t += dt
    return total_dose, t100


def time_to_100(crit, exch):
    cum = t = 0.0
    for ci, li in zip(C, L):
        rate = (100.0 / allow(li, crit, exch)
                if li >= THR else 0.0)
        if rate and cum + rate * ci >= 100.0:
            return t + (100.0 - cum) / rate
        cum += rate * ci
        t += ci
    return -1.0


def top2(v):
    s = sorted(v, reverse=True)
    return s[0] + s[1]


def main():
    dose_o = dose(C, L, CRIT_O, EXCH_O)
    dose_n = dose(C, L, CRIT_N, EXCH_N)
    twa_o, twa_n = twa(dose_o, CRIT_O, EXCH_O), \
        twa(dose_n, CRIT_N, EXCH_N)
    leq8 = leq(C, L)
    # Cross-checks by unrelated methods.
    sim_o, sim_t_o = simulate(CRIT_O, EXCH_O)
    sim_n, sim_t_n = simulate(CRIT_N, EXCH_N)
    assert abs(sim_o - dose_o) < 0.05, (sim_o, dose_o)
    assert abs(sim_n - dose_n) < 0.3, (sim_n, dose_n)
    assert abs(sim_t_o - time_to_100(CRIT_O, EXCH_O)) < 0.01
    assert abs(sim_t_n - time_to_100(CRIT_N, EXCH_N)) < 0.01
    assert abs(leq8 - twa_n) < 0.01       # 3 dB = energy
    assert 150 < dose_o < 152 and 860 < dose_n < 868
    # TWA depends only on exchange rate, not criterion.
    for exch in (3, 4, 5):
        assert abs(twa(dose(C, L, 85, exch), 85, exch)
                   - twa(dose(C, L, 90, exch), 90, exch)) \
            < 1e-9

    with open(os.path.join(HERE, "noisedose.m")) as fh:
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

    def take_row(row, exact_cols=()):
        for k, v in enumerate(row):
            take(v, exact=(k in exact_cols))

    take_row([8, 8.0, CRIT_O, EXCH_O, CRIT_N, EXCH_N,
              THR, 40, dose_o, twa_o, dose_n, twa_n,
              leq8, 102],
             exact_cols=(0, 1, 2, 3, 4, 5, 6, 7, 13))

    seg_o = [100.0 * ci / allow(li, CRIT_O, EXCH_O)
             if li >= THR else 0.0 for ci, li in zip(C, L)]
    seg_n = [100.0 * ci / allow(li, CRIT_N, EXCH_N)
             if li >= THR else 0.0 for ci, li in zip(C, L)]
    e_tot = sum(ci * 10.0 ** (li / 10.0)
                for ci, li in zip(C, L))
    e_share = [100.0 * ci * 10.0 ** (li / 10.0) / e_tot
               for ci, li in zip(C, L)]
    cum_o = cum_n = 0.0
    for i in range(8):
        cum_o += seg_o[i]
        cum_n += seg_n[i]
        take_row([i + 1, C[i], L[i],
                  allow(L[i], CRIT_O, EXCH_O), seg_o[i],
                  allow(L[i], CRIT_N, EXCH_N), seg_n[i],
                  e_share[i], cum_o, cum_n],
                 exact_cols=(0, 2))
    assert abs(cum_o - dose_o) < 1e-9
    assert abs(cum_n - dose_n) < 1e-9
    assert abs(sum(e_share) - 100.0) < 1e-9

    t100_o = time_to_100(CRIT_O, EXCH_O)
    t100_n = time_to_100(CRIT_N, EXCH_N)
    take_row([sum(ci for ci, li in zip(C, L) if li >= 85),
              sum(ci for ci, li in zip(C, L) if li >= 90),
              sum(ci for ci, li in zip(C, L) if li >= 95),
              t100_o, t100_n, dose_n / dose_o,
              twa_n - twa_o, leq8 - twa_n, top2(e_share),
              100.0 * top2(seg_o) / dose_o,
              100.0 * top2(seg_n) / dose_n,
              (1 - dose_o / 100.0) * allow(90, CRIT_O, EXCH_O),
              (1 - dose_n / 100.0) * allow(85, CRIT_N, EXCH_N),
              100.0 * max(seg_n) / dose_n])
    assert t100_n < 1.0 < t100_o   # budget gone in press shop

    for lev in range(80, 116, 5):
        take_row([lev, allow(lev, CRIT_O, EXCH_O),
                  allow(lev, CRIT_N, EXCH_N),
                  allow(lev, CRIT_O, EXCH_O)
                  / allow(lev, CRIT_N, EXCH_N)],
                 exact_cols=(0,))

    src = [92, 88, 85, 78]
    comb = combine(src)
    for i, s in enumerate(src):
        without = combine([x for j, x in enumerate(src)
                           if j != i])
        take_row([i + 1, s,
                  100.0 * 10.0 ** (s / 10.0)
                  / sum(10.0 ** (x / 10.0) for x in src),
                  without, comb - without],
                 exact_cols=(0, 1))
    comb2 = combine(src + [92])
    take_row([comb, comb2, comb2 - comb,
              combine([90, 90]), combine([90] * 10),
              10.0 * math.log10(10.0 ** (comb / 10.0)
                                - 10.0 ** 7.8)])
    assert abs(combine([90, 90]) - 90.0
               - 10.0 * math.log10(2.0)) < 1e-12
    assert comb - combine([88, 85, 78]) > 4.0
    assert comb - combine([92, 88, 85]) < 0.2

    for r in (1, 2, 4, 8, 16):
        lev = 102.0 - 20.0 * math.log10(r)
        take_row([r, lev, allow(lev, CRIT_O, EXCH_O),
                  allow(lev, CRIT_N, EXCH_N),
                  25.0 / allow(lev, CRIT_O, EXCH_O),
                  25.0 / allow(lev, CRIT_N, EXCH_N)],
                 exact_cols=(0,))

    # Scenarios rebuilt segment by segment.
    scen = []
    c_rot = list(C)
    c_rot[1], c_rot[6], c_rot[2] = 0.75, 0.125, 2.875
    l_enc = list(L); l_enc[1] = 88
    l_mnt = list(L); l_mnt[0] = 89
    l_all = list(L); l_all[1] = 88; l_all[0] = 89
    l_sil = list(l_all); l_sil[6] = 87
    scen_defs = [(0, C, L), (18000, C, l_enc),
                 (4000, C, l_mnt), (2000, c_rot, L),
                 (24000, c_rot, l_all), (30000, C, l_sil)]
    for s, (cost, cs, ls) in enumerate(scen_defs):
        assert abs(sum(cs) - 8.0) < 1e-12
        d_o = dose(cs, ls, CRIT_O, EXCH_O)
        d_n = dose(cs, ls, CRIT_N, EXCH_N)
        removed = dose_o - d_o
        t_red = twa_o - twa(d_o, CRIT_O, EXCH_O)
        scen.append((d_o, d_n))
        take_row([s + 1, cost, d_o, twa(d_o, CRIT_O, EXCH_O),
                  d_n, twa(d_n, CRIT_N, EXCH_N), removed,
                  0.0 if s == 0 else cost / removed, t_red,
                  0.0 if s == 0 else cost / t_red,
                  1.0 if d_o <= 100 else 0.0,
                  1.0 if d_n <= 100 else 0.0],
                 exact_cols=(0, 1, 10, 11))
    assert scen[4][0] <= 100 < scen[4][1]     # OSHA yes, NIOSH no
    assert all(d_n > 100 for _, d_n in scen)  # never NIOSH-safe

    for nrr, meth, att in [(25, 0, 9.0), (31, 0, 12.0),
                           (25, 1, 12.5), (31, 1, 23.25)]:
        take_row([nrr, meth, att, twa_o - att, twa_n - att,
                  leq8 - att], exact_cols=(0, 1))

    benefits = []
    for f in (0.5, 0.8, 0.9, 0.95, 0.99, 1.0):
        eff = 10.0 * math.log10(
            f * 10.0 ** ((leq8 - 9.0) / 10.0)
            + (1 - f) * 10.0 ** (leq8 / 10.0))
        benefits.append(leq8 - eff)
        take_row([f, eff, leq8 - eff,
                  100.0 * 2.0 ** ((eff - CRIT_N) / EXCH_N),
                  100.0 * 2.0 ** ((eff - CRIT_O) / EXCH_O)])
    assert benefits[0] < 3.0 and abs(benefits[-1] - 9.0) < 1e-9
    assert benefits == sorted(benefits)

    for crit in (85, 90):
        for exch in (3, 4, 5):
            d = dose(C, L, crit, exch)
            take_row([crit, exch, d, twa(d, crit, exch)],
                     exact_cols=(0, 1))

    thr_o = []
    for th in (0, 80, 85, 90):
        d_o = dose(C, L, CRIT_O, EXCH_O, th)
        d_n = dose(C, L, CRIT_N, EXCH_N, th)
        thr_o.append(d_o)
        take_row([th, d_o, twa(d_o, CRIT_O, EXCH_O), d_n,
                  twa(d_n, CRIT_N, EXCH_N)], exact_cols=(0,))
    assert thr_o[3] < thr_o[1] - 10.0

    mult_n = []
    for s in (-2, -1, 0, 1, 2):
        ls = [li + s for li in L]
        d_o = dose(C, ls, CRIT_O, EXCH_O)
        d_n = dose(C, ls, CRIT_N, EXCH_N)
        mult_n.append(d_n / dose_n)
        take_row([s, d_o, twa(d_o, CRIT_O, EXCH_O), d_n,
                  twa(d_n, CRIT_N, EXCH_N), d_o / dose_o,
                  d_n / dose_n], exact_cols=(0,))
    assert mult_n[-1] > 1.5 and mult_n[0] < 0.7

    inc_n = []
    sens = []
    for i in range(8):
        ls = list(L); ls[i] += 3
        d_o = dose(C, ls, CRIT_O, EXCH_O)
        d_n = dose(C, ls, CRIT_N, EXCH_N)
        sens.append((d_o, d_n))
        inc_n.append(d_n - dose_n)
    for i in range(8):
        rank = 1 + sum(1 for x in inc_n if x > inc_n[i])
        take_row([i + 1, sens[i][0], sens[i][0] - dose_o,
                  sens[i][1], inc_n[i], rank],
                 exact_cols=(0, 5))
    assert inc_n[1] == max(inc_n) and inc_n[1] > 300

    for lev in (82, 88, 95, 102):
        r_o = 100.0 / allow(lev, CRIT_O, EXCH_O)
        r_n = 100.0 / allow(lev, CRIT_N, EXCH_N)
        take_row([lev, r_o, r_n, 50.0 / r_o, 50.0 / r_n],
                 exact_cols=(0,))

    take_row([5 * dose_o, 5 * dose_n, 4 * dose_o,
              4 * dose_n,
              5 * dose_o + 400.0 / allow(91, CRIT_O, EXCH_O),
              5 * dose_n + 400.0 / allow(91, CRIT_N, EXCH_N)])

    expected_bools = [
        dose_o > 100 and dose_n > 800,
        abs(leq8 - twa_n) < 0.01 and twa_n > twa_o + 1,
        t100_n < 1 and 3 < t100_o < 4,
        94 < comb < 94.3
        and comb - combine([88, 85, 78]) > 4,
        scen[4][0] <= 100 and scen[4][1] > 200,
        scen[5][1] > 100 and scen[5][0] < scen[4][0],
        benefits[0] < 3 and abs(benefits[-1] - 9) < 1e-9,
        thr_o[3] < thr_o[1] - 10,
        mult_n[-1] > 1.5 and mult_n[0] < 0.7,
        inc_n[1] == max(inc_n) and inc_n[1] > 300,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (dose and "
          f"time-to-100% cross-checked by time-step "
          f"simulation: OSHA {sim_o:.2f} vs {dose_o:.2f}, "
          f"NIOSH {sim_n:.2f} vs {dose_n:.2f}); same shift "
          f"OSHA dose {dose_o:.2f}% TWA {twa_o:.2f} vs "
          f"NIOSH {dose_n:.2f}% TWA {twa_n:.2f}, Leq "
          f"{leq8:.3f}, budget exhausted at {t100_n:.2f} h "
          f"(NIOSH) / {t100_o:.2f} h (OSHA), controls "
          f"reach OSHA {scen[4][0]:.2f}% but NIOSH "
          f"{scen[4][1]:.2f}%, half-time wearing benefit "
          f"{benefits[0]:.2f} dB of 9; integers and "
          f"booleans exact, other values rel. tol. 1e-6).")


if __name__ == "__main__":
    main()
