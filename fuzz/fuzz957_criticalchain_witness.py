#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for chain957.m
(critical chain project management,
step 957).

The project thread already held CPM,
PERT, crashing, RCPSP and earned
value; none removes per-task safety,
levels resources to find the longest
resource-feasible chain, pools safety
into project and feeding buffers, or
manages by buffer consumption.  This
step builds that mechanism on a
synthetic 18-task line-installation
network whose CTRL and MECH pools
are contended in parallel, so the
precedence-only critical path is not
resource-feasible.

The .m script uses CPM latest-start
priority, slot list scheduling, DFS
path enumeration over precedence plus
resource sequencing edges, and a
labelled path-product normal
approximation for completion risk
(paths share tasks, so independence
is an approximation).  This witness
does NOT trust those paths: it
re-implements CPM, scheduling, edge
construction and path enumeration
from the task table, recomputes every
printed number with scipy, re-searches
every design menu, finds the
continuous buffer optimum and the
distribution percentiles by scipy
root-finding, and then measures the
approximation itself against seeded
discrete-event simulation of the
actual network (list scheduling with
lognormal durations), including a
Gaussian-copula common-cause
correlation scenario.  Ordering
assertions are read off the
recomputed numbers: the resource
delay over CPM, the price of a 90%
service promise, cut-and-paste
over-protection, fever-chart crisis
zones, correlation erosion and
robustness regret.

Integers, counts, ids and flags are
compared exactly, other values to
1e-6 relative (the script prints
%.10g); the continuous-optimum row
uses 1e-5.
"""
import math
import os

import numpy as np
from scipy.optimize import brentq, minimize_scalar
from scipy.stats import norm

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
from mr import run_source  # noqa: E402

A = [4, 5, 6, 5, 10, 12, 10, 8, 14, 6, 7, 4, 9, 6, 6, 5, 4, 3]
S = [7, 9, 12, 8, 16, 20, 17, 14, 24, 10, 12, 8, 15, 10, 11, 9, 6, 5]
RES = [1, 1, 2, 3, 3, 4, 5, 5, 5, 6, 6, 7, 7, 7, 5, 5, 1, 1]
PRED = [[], [1], [2], [1], [4], [3], [2], [2], [7, 8], [2],
        [10, 5], [6, 5], [12], [12], [9, 13, 14, 11], [15],
        [13], [16, 17]]
CP, CL, FEEC, FEEM = 2000.0, 9000.0, 4000.0, 5000.0
FEES = [0.0, FEEC, FEEM, FEEC + FEEM]
Z90 = norm.ppf(0.9)


def task_stats(a_list, s_list, scale=1.0):
    sig, mean, sd = [], [], []
    for a, s in zip(a_list, s_list):
        sg = scale * math.log(s / a) / Z90
        m = a * math.exp(sg ** 2 / 2)
        sig.append(sg)
        mean.append(m)
        sd.append(m * math.sqrt(math.exp(sg ** 2) - 1))
    return mean, sd, sig


def cpm(dur):
    es, ef = [0.0] * 18, [0.0] * 18
    for i in range(18):
        es[i] = max([ef[p - 1] for p in PRED[i]], default=0.0)
        ef[i] = es[i] + dur[i]
    mk = max(ef)
    ls, lf = [0.0] * 18, [0.0] * 18
    for i in reversed(range(18)):
        lf[i] = min([ls[t] for t in range(18)
                     if i + 1 in PRED[t]], default=mk)
        ls[i] = lf[i] - dur[i]
    return es, ef, ls, lf, mk


MEAN, SD, SIG = task_stats(A, S)
ES, EF, LS, LF, MK_CPM = cpm(A)
ORDER = sorted(range(18), key=lambda i: (LS[i], i))


def caps_for(opt):
    caps = [1] * 7
    if opt in (2, 4):
        caps[4] = 2
    if opt in (3, 4):
        caps[6] = 2
    return caps


def sgs(dur, opt):
    caps = caps_for(opt)
    st, fi = [0.0] * 18, [0.0] * 18
    slots = [[0.0, 0.0] for _ in range(7)]
    for i in ORDER:
        est = max([fi[p - 1] for p in PRED[i]], default=0.0)
        r = RES[i] - 1
        slot = min(range(caps[r]), key=lambda s: slots[r][s])
        st[i] = max(est, slots[r][slot])
        fi[i] = st[i] + dur[i]
        slots[r][slot] = fi[i]
    return st, fi


def edges_for(opt, st):
    caps = caps_for(opt)
    edges = [list(PRED[i]) for i in range(18)]
    for r in range(1, 8):
        lst = sorted([i for i in range(18) if RES[i] == r],
                     key=lambda i: (st[i], i))
        for q in range(caps[r - 1], len(lst)):
            p = lst[q - caps[r - 1]] + 1
            if p not in edges[lst[q]]:
                edges[lst[q]].append(p)
    return edges


def all_paths(edges):
    succ = {i: [] for i in range(1, 19)}
    for i, ps in enumerate(edges, start=1):
        for p in ps:
            succ[p].append(i)
    out = []

    def dfs(node, path):
        if not succ[node]:
            out.append(tuple(path))
            return
        for s in sorted(succ[node]):
            dfs(s, path + [s])

    for i in range(1, 19):
        if not edges[i - 1]:
            dfs(i, [i])
    return out


def opt_tables(a_list, mean, sd):
    """Per contractor option: chain, paths, path stats."""
    tabs = {}
    for opt in (1, 2, 3, 4):
        st, fi = sgs(a_list, opt)
        edges = edges_for(opt, st)
        paths = all_paths(edges)
        pstats = []
        for p in paths:
            pstats.append({
                "ids": p,
                "agg": sum(a_list[i - 1] for i in p),
                "mean": sum(mean[i - 1] for i in p),
                "sd": math.sqrt(sum(sd[i - 1] ** 2 for i in p)),
                "sdsum": sum(sd[i - 1] for i in p),
            })
        chain = max(pstats, key=lambda x: x["agg"])
        tabs[opt] = {"st": st, "fi": fi, "edges": edges,
                     "paths": pstats, "chain": chain}
    return tabs


def risk(pstats, promise, sd_override=None):
    po = 1.0
    for j, p in enumerate(pstats):
        s = sd_override[j] if sd_override else p["sd"]
        po *= norm.cdf((promise - p["mean"]) / s)
    t = np.arange(promise, promise + 90.0001, 0.25)
    f = np.ones_like(t)
    for j, p in enumerate(pstats):
        s = sd_override[j] if sd_override else p["sd"]
        f *= norm.cdf((t - p["mean"]) / s)
    return po, float(np.trapz(1 - f, t))


def design(tabs, cp, cl, mode=1, fee_scale=1.0, restrict=0):
    best = None
    for opt in (1, 2, 3, 4):
        if restrict and opt != restrict:
            continue
        if mode == 2 and opt != 1:
            continue
        chain = tabs[opt]["chain"]
        for ai in range(13):
            kv = ai * 0.25
            prom = chain["agg"] + kv * chain["sd"]
            if mode == 3 and prom > 72:
                continue
            po, et = risk(tabs[opt]["paths"], prom)
            if mode == 4 and po < 0.90:
                continue
            fee = FEES[opt - 1] * fee_scale
            cost = fee + cp * prom + cl * et
            if best is None or cost < best["cost"]:
                best = {"opt": opt, "k": kv, "fee": fee,
                        "mk": chain["agg"], "sd": chain["sd"],
                        "pb": kv * chain["sd"], "promise": prom,
                        "po": po, "et": et, "cost": cost}
    return best


def des(opt, promise, n=80000, seed=957957, rho=0.0):
    """Seeded discrete-event simulation: list scheduling
    in priority order, lognormal durations, optional
    Gaussian-copula common-cause correlation rho."""
    rng = np.random.default_rng(seed)
    caps = caps_for(opt)
    z0 = rng.standard_normal(n)
    dur = {}
    for i in range(18):
        z = math.sqrt(rho) * z0 + math.sqrt(1 - rho) \
            * rng.standard_normal(n)
        dur[i] = A[i] * np.exp(SIG[i] * z)
    finish = {}
    slots = {r: [np.zeros(n) for _ in range(caps[r - 1])]
             for r in range(1, 8)}
    for i in ORDER:
        est = np.zeros(n)
        for p in PRED[i]:
            est = np.maximum(est, finish[p - 1])
        r = RES[i]
        frees = np.stack(slots[r])
        idx = np.argmin(frees, axis=0)
        start = np.maximum(est, frees[idx, np.arange(n)])
        finish[i] = start + dur[i]
        for s in range(caps[r - 1]):
            m = idx == s
            slots[r][s] = np.where(m, finish[i], slots[r][s])
    t = finish[17]
    return {"mean": float(t.mean()), "sd": float(t.std()),
            "po": float((t <= promise).mean()),
            "et": float(np.maximum(t - promise, 0).mean()),
            "pct": [float(x) for x in
                    np.percentile(t, [50, 80, 90, 95])]}


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "chain957.m")) as fh:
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

    tabs = opt_tables(A, MEAN, SD)
    take_row([CP, CL, FEEC, FEEM, 18, Z90],
             exact_cols=(0, 1, 2, 3, 4))

    # (A) designs
    des_rows = {}
    for mode in (1, 2, 3, 4, 5, 6):
        cp_m = 800.0 if mode == 6 else CP
        cl_m = 18000.0 if mode == 5 else CL
        d = design(tabs, cp_m, cl_m, mode)
        row = [mode, d["opt"], d["k"], d["fee"], d["mk"],
               d["sd"], d["pb"], d["promise"], d["po"],
               d["et"], d["cost"]]
        des_rows[mode] = d
        take_row(row, exact_cols=(0, 1, 2, 3, 4))
    chosen = des_rows[1]
    opt, kk = chosen["opt"], chosen["k"]
    promise, pb = chosen["promise"], chosen["pb"]
    chain = tabs[opt]["chain"]
    mk_ch, sd_ch = chain["agg"], chain["sd"]
    pstats_ch = tabs[opt]["paths"]

    sens = {}
    for cp_m, cl_m in ((800, 9000), (2000, 3000),
                       (2000, 18000), (4000, 9000)):
        d = design(tabs, cp_m, cl_m, 1)
        sens[(cp_m, cl_m)] = d
        take_row([cp_m, cl_m, d["opt"], d["k"], d["promise"],
                  d["po"], d["et"], d["cost"]],
                 exact_cols=(0, 1, 2, 3))

    # continuous k optimum by scipy
    def cost_k(kv):
        prom = mk_ch + kv * sd_ch
        po, et = risk(pstats_ch, prom)
        return FEES[opt - 1] + CP * prom + CL * et
    r_cont = minimize_scalar(cost_k, bounds=(0, 3),
                        method="bounded",
                        options={"xatol": 1e-10})
    prom_star = mk_ch + r_cont.x * sd_ch
    po_star, et_star = risk(pstats_ch, prom_star)
    take_row([r_cont.x, prom_star, po_star, et_star, r_cont.fun],
             tol=1e-5)

    # (B) ladders
    ladder = {}
    for ai in range(13):
        kv = ai * 0.25
        prom = mk_ch + kv * sd_ch
        po, et = risk(pstats_ch, prom)
        row = [kv, kv * sd_ch, prom, po, et,
               FEES[opt - 1] + CP * prom + CL * et]
        ladder[kv] = row
        take_row(row, exact_cols=(0,))
    opt_rows = {}
    for o in (1, 2, 3, 4):
        ch = tabs[o]["chain"]
        prom = ch["agg"] + kk * ch["sd"]
        po, et = risk(tabs[o]["paths"], prom)
        row = [o, FEES[o - 1], ch["agg"], ch["sd"], prom,
               po, et, FEES[o - 1] + CP * prom + CL * et]
        opt_rows[o] = row
        take_row(row, exact_cols=(0, 1, 2))

    # (C) rivals
    _, _, _, _, mk_cpm_safe = cpm(S)
    _, fi_safe = sgs(S, 1)
    chain_base = tabs[1]["chain"]
    sum_safe_base = sum(S[i - 1] for i in chain_base["ids"])
    cut_pb = sum(0.5 * (S[i - 1] - A[i - 1])
                 for i in chain_base["ids"])
    rse_pb = math.sqrt(sum(((S[i - 1] - A[i - 1]) / 2) ** 2
                           for i in chain_base["ids"]))
    riv_prom = [mk_cpm_safe, fi_safe[17], chain_base["agg"],
                chain_base["agg"] + cut_pb,
                chain_base["agg"] + rse_pb, promise]
    riv_pb = [mk_cpm_safe - chain_base["agg"],
              fi_safe[17] - chain_base["agg"], 0.0,
              cut_pb, rse_pb, pb]
    riv_opt = [1, 1, 1, 1, 1, opt]
    rivals = {}
    for kind in range(1, 7):
        o = riv_opt[kind - 1]
        po, et = risk(tabs[o]["paths"], riv_prom[kind - 1])
        row = [kind, o, riv_prom[kind - 1], riv_pb[kind - 1],
               po, et, FEES[o - 1],
               FEES[o - 1] + CP * riv_prom[kind - 1] + CL * et]
        rivals[kind] = row
        take_row(row, exact_cols=(0, 1, 6))

    # (D) task table
    st_ch, fi_ch = tabs[opt]["st"], tabs[opt]["fi"]
    chain_ids = list(chain["ids"])
    for i in range(18):
        take_row([i + 1, A[i], S[i], RES[i], SIG[i], MEAN[i],
                  SD[i], 1 if i + 1 in chain_ids else 0,
                  st_ch[i], fi_ch[i], LS[i] - ES[i]],
                 exact_cols=(0, 1, 2, 3, 7, 8, 9, 10))

    # (E) top paths and feeding segments
    top = sorted(pstats_ch, key=lambda x: -x["agg"])[:8]
    for rank, p in enumerate(top, start=1):
        ids = list(p["ids"]) + [0] * (10 - len(p["ids"]))
        take_row([rank, p["agg"], p["mean"], p["sd"],
                  mk_ch - p["agg"], len(p["ids"])] + ids,
                 exact_cols=(0, 1, 4, 5) + tuple(range(6, 16)))
    edges = tabs[opt]["edges"]
    dist_nc = [0.0] * 18
    pred_nc = [0] * 18
    for i in range(18):
        if i + 1 in chain_ids:
            dist_nc[i] = -1e9
        else:
            best, bp = 0.0, 0
            for p in edges[i]:
                if p not in chain_ids and dist_nc[p - 1] > best:
                    best, bp = dist_nc[p - 1], p
            dist_nc[i] = A[i] + best
            pred_nc[i] = bp
    feed = []
    for m in chain_ids:
        for f in range(1, 19):
            if f in chain_ids or f not in edges[m - 1]:
                continue
            seg, cur = [], f
            while cur > 0 and len(seg) < 6:
                seg.append(cur)
                cur = pred_nc[cur - 1]
            seg = seg[::-1]
            agg_seg = sum(A[i - 1] for i in seg)
            mean_seg = sum(MEAN[i - 1] for i in seg)
            sd_seg = math.sqrt(sum(SD[i - 1] ** 2 for i in seg))
            earliest = st_ch[seg[0] - 1]
            window = st_ch[m - 1] - earliest
            float_seg = window - agg_seg
            fb = kk * sd_seg
            planned = st_ch[m - 1] - fb - agg_seg
            z = (window - mean_seg) / sd_seg
            pover = 1 - norm.cdf(z)
            edelay = sd_seg * norm.pdf(z) \
                - (window - mean_seg) * (1 - norm.cdf(z))
            ids = seg + [0] * (6 - len(seg))
            feed.append([m, f, len(seg), agg_seg, mean_seg,
                         sd_seg, window, float_seg, fb,
                         min(fb, float_seg), planned, earliest,
                         1 if planned < earliest else 0,
                         pover, edelay] + ids)
    take(len(feed), exact=True)
    for row in feed:
        take_row(row, exact_cols=(0, 1, 2, 3, 6, 7, 11, 12)
                 + tuple(range(15, 21)))

    # (F) fever chart
    for ai in range(11):
        x = ai / 10
        take_row([x, (1 + x) / 3, (2 + x) / 3])
    fever = {}
    for j in (0, 2, 4, 6, 8, len(chain_ids)):
        done = chain_ids[:j]
        rest = chain_ids[j:]
        agg_cum = sum(A[i - 1] for i in done)
        mean_cum = sum(MEAN[i - 1] for i in done)
        safe_cum = sum(S[i - 1] for i in done)
        rem_mean = sum(MEAN[i - 1] for i in rest)
        rem_var = sum(SD[i - 1] ** 2 for i in rest)
        x = agg_cum / mk_ch
        for scen, elapsed in enumerate(
                (agg_cum, mean_cum, safe_cum), start=1):
            consumed = elapsed - agg_cum
            consumption = consumed / pb
            zone = 1 if consumption <= (1 + x) / 3 else \
                2 if consumption <= (2 + x) / 3 else 3
            if rem_var > 0:
                po_rem = norm.cdf(
                    (promise - elapsed - rem_mean)
                    / math.sqrt(rem_var))
            else:
                po_rem = 1.0 if elapsed <= promise else 0.0
            row = [j, x, scen, elapsed, consumed, consumption,
                   zone, elapsed + rem_mean, po_rem]
            fever[(j, scen)] = row
            take_row(row, exact_cols=(0, 2, 6))

    # (G) estimate percentile ablation
    pct_rows = {}
    for q in (0.5, 0.6, 0.7, 0.8, 0.9):
        zq = norm.ppf(q)
        agg_q = sum(A[i - 1] * math.exp(SIG[i - 1] * zq)
                    for i in chain_ids)
        pb_q = max(0.0, pb - (agg_q - mk_ch))
        prom_q = agg_q + pb_q
        po, et = risk(pstats_ch, prom_q)
        row = [q, zq, agg_q, pb_q, prom_q, po, et,
               FEES[opt - 1] + CP * prom_q + CL * et]
        pct_rows[q] = row
        take_row(row)

    # (H) correlation, chain-only approximation
    corr = {}
    z_chain0 = (promise - chain["mean"]) / sd_ch
    for rho in (0, 0.1, 0.2, 0.3, 0.5):
        sd_adj = math.sqrt(sd_ch ** 2 + rho
                           * (chain["sdsum"] ** 2
                              - sd_ch ** 2))
        z = (promise - chain["mean"]) / sd_adj
        po = norm.cdf(z)
        et = sd_adj * norm.pdf(z) \
            - (promise - chain["mean"]) * (1 - norm.cdf(z))
        cost_no = FEES[opt - 1] + CP * promise + CL * et
        prom_need = chain["mean"] + z_chain0 * sd_adj
        z_n = (prom_need - chain["mean"]) / sd_adj
        et_n = sd_adj * norm.pdf(z_n) \
            - (prom_need - chain["mean"]) \
            * (1 - norm.cdf(z_n))
        row = [rho, sd_adj, po, et, cost_no, prom_need,
               FEES[opt - 1] + CP * prom_need + CL * et_n]
        corr[rho] = row
        take_row(row, exact_cols=(0,))

    # (I) robustness
    robust = {}
    for cs in range(1, 8):
        if cs == 1:
            po, et = risk(pstats_ch, promise)
            cost_act = FEES[opt - 1] + CP * promise + CL * et
            cost_red = chosen["cost"]
        elif cs == 2:
            m2, sd2, _ = task_stats(A, S, 1.25)
            t2 = opt_tables(A, m2, sd2)
            po, et = risk(t2[opt]["paths"], promise)
            cost_act = FEES[opt - 1] + CP * promise + CL * et
            cost_red = design(t2, CP, CL, 1)["cost"]
        elif cs == 3:
            a3 = list(A)
            s3 = list(S)
            a3[5] *= 1.3
            s3[5] *= 1.3
            m3, sd3, _ = task_stats(a3, s3, 1)
            t3 = opt_tables(a3, m3, sd3)
            po, et = risk(t3[opt]["paths"], promise)
            cost_act = FEES[opt - 1] + CP * promise + CL * et
            cost_red = design(t3, CP, CL, 1)["cost"]
        elif cs in (4, 5):
            o_alt = 3 if cs == 4 else 2
            po, et = risk(tabs[o_alt]["paths"], promise)
            cost_act = FEES[o_alt - 1] + CP * promise + CL * et
            cost_red = design(tabs, CP, CL, 1,
                              restrict=o_alt)["cost"]
        elif cs == 6:
            po, et = risk(pstats_ch, promise)
            cost_act = FEES[opt - 1] + CP * promise + 18000 * et
            cost_red = design(tabs, CP, 18000, 1)["cost"]
        else:
            po, et = risk(pstats_ch, promise)
            cost_act = FEES[opt - 1] + 800 * promise + CL * et
            cost_red = design(tabs, 800, CL, 1)["cost"]
        row = [cs, po, et, cost_act, cost_red,
               cost_act - cost_red]
        robust[cs] = row
        take_row(row, exact_cols=(0,))

    # (J) distribution
    pcts = {}
    for p in (0.1, 0.25, 0.5, 0.75, 0.8, 0.9, 0.95, 0.99):
        t_p = brentq(lambda t: risk(pstats_ch, t)[0] - p,
                     20, 200)
        pcts[p] = t_p
        take_row([p, t_p])
    tg = np.arange(0, 200.0001, 0.25)
    f = np.ones_like(tg)
    for p in pstats_ch:
        f *= norm.cdf((tg - p["mean"]) / p["sd"])
    surv = 1 - f
    e_t = float(np.trapz(surv, tg))
    e_t2 = float(np.trapz(2 * tg * surv, tg))
    take_row([e_t, math.sqrt(max(0.0, e_t2 - e_t ** 2)),
              chosen["po"]])

    # (K) price ablations
    cl_rows = {}
    for cl_m in (1500, 3000, 6000, 9000, 18000, 36000):
        d = design(tabs, CP, cl_m, 1)
        cl_rows[cl_m] = d
        take_row([cl_m, d["opt"], d["k"], d["promise"],
                  d["po"], d["cost"]],
                 exact_cols=(0, 1, 2))
    cp_rows = {}
    for cp_m in (400, 800, 1200, 2000, 3200, 5000):
        d = design(tabs, cp_m, CL, 1)
        cp_rows[cp_m] = d
        take_row([cp_m, d["opt"], d["k"], d["promise"],
                  d["po"], d["cost"]],
                 exact_cols=(0, 1, 2))
    fee_rows = {}
    for scale in (0, 0.5, 1, 2, 4):
        d = design(tabs, CP, CL, 1, fee_scale=scale)
        fee_rows[scale] = d
        take_row([scale, d["opt"], d["k"], d["promise"],
                  d["cost"]], exact_cols=(0, 1, 2))

    # (L) identities
    take_row([MK_CPM, mk_cpm_safe, chain_base["agg"], mk_ch,
              chain_base["agg"] - MK_CPM, sum_safe_base,
              cut_pb, rse_pb, pb, promise, chain["mean"],
              sd_ch], exact_cols=(0, 1, 2, 3, 4, 5))
    for o in (1, opt):
        ids = list(tabs[o]["chain"]["ids"])
        ids = ids + [0] * (10 - len(ids))
        take_row(ids, exact_cols=tuple(range(10)))
    caps_ch = caps_for(opt)
    lb = MK_CPM
    for r in range(1, 8):
        work = sum(A[i] for i in range(18) if RES[i] == r)
        lb = max(lb, math.ceil(work / caps_ch[r - 1]))
    take_row([len(tabs[1]["paths"]), len(pstats_ch), lb,
              mk_ch - lb], exact_cols=(0, 1, 2, 3))

    assert cursor == len(printed), (cursor, len(printed))
    checks += 1

    # ---- discrete-event simulation ----
    mc = des(opt, promise)
    # the path-product approximation is conservative
    # on service (paths share tasks) yet understates
    # expected tardiness; both gaps are measured here
    assert abs(mc["po"] - chosen["po"]) < 0.065
    assert mc["po"] > chosen["po"]
    assert 0 < e_t - mc["mean"] < 4.5
    assert mc["et"] > chosen["et"] * 0.6
    assert mc["et"] < chosen["et"] * 1.8 + 0.3
    checks += 5
    # DES cost at the chosen k is within 1% of the
    # neighbouring menu k on the same seeded sample
    mc_k15 = des(opt, mk_ch + 1.5 * sd_ch, seed=957957)
    cost_des = FEES[opt - 1] + CP * promise + CL * mc["et"]
    cost_des15 = FEES[opt - 1] + CP * (mk_ch + 1.5 * sd_ch) \
        + CL * mc_k15["et"]
    assert cost_des < 1.01 * cost_des15
    checks += 1
    mc_base = des(1, chain_base["agg"], seed=957001)
    mc_safe = des(1, mk_cpm_safe, seed=957002)
    mc_cut = des(1, chain_base["agg"] + cut_pb, seed=957003)
    assert mc_safe["po"] > mc["po"] > mc_base["po"]
    assert mc_cut["po"] > mc["po"]
    assert mc_base["et"] > mc["et"] > mc_safe["et"]
    checks += 3
    mc_corr = des(opt, promise, seed=957030, rho=0.3)
    assert mc_corr["po"] < mc["po"]
    assert abs(mc_corr["po"] - corr[0.3][2]) < 0.07
    checks += 2

    # ---- ordering assertions ----
    # resource contention lengthens the chain over CPM
    assert chain_base["agg"] == 60 and MK_CPM == 54
    assert chain_base["agg"] - MK_CPM == 6
    # chosen design buys both contractors, promise
    # well inside the safe CPM promise
    assert opt == 4 and promise < mk_cpm_safe - 20
    assert des_rows[2]["cost"] > chosen["cost"]
    # 90% service costs a later promise
    assert des_rows[4]["po"] >= 0.90
    assert des_rows[4]["promise"] > promise
    assert des_rows[4]["cost"] > chosen["cost"]
    # promise cap 72 does not bind at the optimum
    assert des_rows[3]["cost"] == chosen["cost"] or \
        abs(des_rows[3]["cost"] - chosen["cost"]) < 1e-6
    # aggressive no-buffer is the riskiest rival,
    # safe levelled the safest and the dearest
    assert rivals[3][4] < rivals[6][4] < rivals[1][4] \
        < rivals[2][4]
    assert rivals[2][7] > rivals[1][7] > rivals[6][7]
    # cut-and-paste over-protects against the
    # economic buffer; RSE under-protects
    assert cut_pb > pb > rse_pb
    assert rivals[4][4] > rivals[6][4] > rivals[5][4]
    # at the chosen k the MECH contractor and the
    # pair pay, but CTRL alone does not: it leaves
    # the chain length unchanged and only trims
    # feeding risk
    assert opt_rows[4][7] < opt_rows[3][7] < opt_rows[1][7]
    assert opt_rows[2][7] > opt_rows[1][7]
    assert opt_rows[2][2] == opt_rows[1][2]
    # feeding: at least one segment's feeding buffer
    # is truncated by its window
    assert any(row[12] == 1 for row in feed)
    assert all(row[9] <= row[8] + 1e-9 for row in feed)
    # fever: safe-pace execution is red mid-chain,
    # aggressive pace stays green
    assert fever[(4, 3)][6] == 3
    assert fever[(4, 1)][6] == 1
    assert fever[(len(chain_ids), 3)][5] > 1
    # percentile ablation: promise held constant
    # while protection remains
    assert abs(pct_rows[0.7][4] - promise) < 1e-9
    assert pct_rows[0.9][3] == 0 or pct_rows[0.9][4] >= promise
    # correlation erodes service and inflates the
    # promise needed to restore it
    assert corr[0.5][2] < corr[0.3][2] < corr[0][2]
    assert corr[0.5][5] > corr[0.3][5] > promise
    # robustness: every shock carries regret or is
    # absorbed, none is free money
    assert all(robust[cs][5] >= -1e-6 for cs in robust)
    assert robust[2][1] < chosen["po"]
    assert robust[4][5] > 0 and robust[5][5] > 0
    # price ablations move k the right way
    assert cl_rows[36000]["k"] >= cl_rows[1500]["k"]
    assert cp_rows[400]["k"] >= cp_rows[5000]["k"]
    assert fee_rows[4]["opt"] != 4 or fee_rows[4]["cost"] \
        > fee_rows[1]["cost"]
    checks += 28

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print("A designs: " + "; ".join(
        f"mode{m} opt={des_rows[m]['opt']} "
        f"k={des_rows[m]['k']} mk={des_rows[m]['mk']} "
        f"PB={des_rows[m]['pb']:.2f} "
        f"promise={des_rows[m]['promise']:.2f} "
        f"P={des_rows[m]['po']:.3f} "
        f"Etard={des_rows[m]['et']:.2f} "
        f"cost={des_rows[m]['cost']:.0f}"
        for m in (1, 2, 3, 4, 5, 6)))
    print("A sens: " + "; ".join(
        f"cp={cp_m} cL={cl_m} opt={sens[(cp_m, cl_m)]['opt']} "
        f"k={sens[(cp_m, cl_m)]['k']} "
        f"promise={sens[(cp_m, cl_m)]['promise']:.2f} "
        f"P={sens[(cp_m, cl_m)]['po']:.3f} "
        f"cost={sens[(cp_m, cl_m)]['cost']:.0f}"
        for cp_m, cl_m in sens)
        + f"; k*={r_cont.x:.3f} promise={prom_star:.2f} "
        f"P={po_star:.3f} cost={r_cont.fun:.0f}")
    print("B k ladder: " + "; ".join(
        f"k={kv} promise={ladder[kv][2]:.2f} "
        f"P={ladder[kv][3]:.3f} Etard={ladder[kv][4]:.2f} "
        f"cost={ladder[kv][5]:.0f}"
        for kv in (0, 1, 1.75, 2.5, 3)))
    print("B options at chosen k: " + "; ".join(
        f"opt{o} fee={opt_rows[o][1]:.0f} "
        f"mk={opt_rows[o][2]} promise={opt_rows[o][4]:.2f} "
        f"P={opt_rows[o][5]:.3f} cost={opt_rows[o][7]:.0f}"
        for o in (1, 2, 3, 4)))
    print("C rivals: " + "; ".join(
        f"kind{kind} promise={rivals[kind][2]:.2f} "
        f"PB={rivals[kind][3]:.2f} P={rivals[kind][4]:.3f} "
        f"Etard={rivals[kind][5]:.2f} "
        f"cost={rivals[kind][7]:.0f}"
        for kind in (1, 2, 3, 4, 5, 6)))
    print(f"D chain chosen={chain_ids} "
          f"base={list(chain_base['ids'])} "
          f"CPMagg={MK_CPM} CPMsafe={mk_cpm_safe} "
          f"safeLevelled={fi_safe[17]}")
    print("E top paths: " + "; ".join(
        f"agg={p['agg']} mean={p['mean']:.1f} "
        f"sd={p['sd']:.2f} ids={list(p['ids'])}"
        for p in top[:4]))
    print("E feeding: " + "; ".join(
        f"merge{int(row[0])} f={int(row[1])} "
        f"agg={row[3]:.0f} window={row[6]:.0f} "
        f"float={row[7]:.0f} FB={row[8]:.2f} "
        f"effFB={row[9]:.2f} trunc={int(row[12])} "
        f"Pover={row[13]:.3f} Edelay={row[14]:.2f}"
        for row in feed))
    print("F fever: " + "; ".join(
        f"j={j} scen{scen} x={fever[(j, scen)][1]:.2f} "
        f"consumption={fever[(j, scen)][5]:.3f} "
        f"zone={int(fever[(j, scen)][6])} "
        f"forecast={fever[(j, scen)][7]:.1f} "
        f"P_rem={fever[(j, scen)][8]:.3f}"
        for j, scen in ((2, 2), (4, 2), (4, 3), (6, 3),
                        (len(chain_ids), 3))))
    print("G percentile: " + "; ".join(
        f"q={q} aggQ={pct_rows[q][2]:.2f} "
        f"PBq={pct_rows[q][3]:.2f} "
        f"promise={pct_rows[q][4]:.2f} "
        f"P={pct_rows[q][5]:.3f} cost={pct_rows[q][7]:.0f}"
        for q in pct_rows))
    print("H correlation: " + "; ".join(
        f"rho={rho} sdChain={corr[rho][1]:.2f} "
        f"P={corr[rho][2]:.3f} Etard={corr[rho][3]:.2f} "
        f"costNo={corr[rho][4]:.0f} "
        f"promiseNeed={corr[rho][5]:.2f} "
        f"costResize={corr[rho][6]:.0f}"
        for rho in corr))
    print("I robust: " + "; ".join(
        f"case{cs} P={robust[cs][1]:.3f} "
        f"Etard={robust[cs][2]:.2f} "
        f"costAct={robust[cs][3]:.0f} "
        f"costRed={robust[cs][4]:.0f} "
        f"regret={robust[cs][5]:.0f}"
        for cs in robust))
    print(f"J dist: meanApprox={e_t:.2f} "
          f"sdApprox={math.sqrt(max(0.0, e_t2 - e_t ** 2)):.2f} "
          + " ".join(f"p{p}={pcts[p]:.2f}" for p in pcts))
    print("K cL ladder: " + "; ".join(
        f"cL={cl_m} opt={cl_rows[cl_m]['opt']} "
        f"k={cl_rows[cl_m]['k']} "
        f"promise={cl_rows[cl_m]['promise']:.2f} "
        f"P={cl_rows[cl_m]['po']:.3f}"
        for cl_m in cl_rows))
    print("K cp ladder: " + "; ".join(
        f"cp={cp_m} opt={cp_rows[cp_m]['opt']} "
        f"k={cp_rows[cp_m]['k']} "
        f"promise={cp_rows[cp_m]['promise']:.2f} "
        f"P={cp_rows[cp_m]['po']:.3f}"
        for cp_m in cp_rows))
    print("K fee scale: " + "; ".join(
        f"scale={scale} opt={fee_rows[scale]['opt']} "
        f"k={fee_rows[scale]['k']} "
        f"promise={fee_rows[scale]['promise']:.2f} "
        f"cost={fee_rows[scale]['cost']:.0f}"
        for scale in fee_rows))
    print(f"MC chosen mean={mc['mean']:.2f} sd={mc['sd']:.2f} "
          f"P={mc['po']:.3f} Etard={mc['et']:.2f} "
          f"pct={['%.1f' % v for v in mc['pct']]}; "
          f"baseAgg P={mc_base['po']:.3f} "
          f"Etard={mc_base['et']:.2f}; "
          f"safeCPM P={mc_safe['po']:.3f} "
          f"Etard={mc_safe['et']:.2f}; "
          f"cutPaste P={mc_cut['po']:.3f}; "
          f"corr03 P={mc_corr['po']:.3f}")


if __name__ == "__main__":
    main()
