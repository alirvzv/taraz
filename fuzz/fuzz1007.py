#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1007 differential fuzzer: cumulative + moving-window family (Lane 2).

Domain choice: notes/fuzz/ titles checked 2026-12-29 -- interp
(step 298), FFT (302) and date/duration (354) are already covered;
no note covers cumsum/cumprod/cummax/cummin or the mov* family
(grep for movmean/cummax over notes/fuzz/ is empty).

Oracle: documented MATLAB semantics computed independently in pure
Python (GNU Octave is not installed on this machine).  Key rules:
  * cumsum/cumprod default 'includenan' (NaN poisons the rest);
    'omitnan' treats NaN as the identity (0 / 1), so a leading NaN
    yields 0 / 1 and a mid NaN repeats the running total
    (MathWorks cumsum example: [3 5 NaN 4;...] omitnan -> the NaN
    column reads 0,0,5).
  * cummax/cummin default 'omitnan'; index output is the first
    position attaining the running extremum.
  * mov* window k: odd k centred, even k has k/2 elements before
    and k/2-1 after; [kb kf] explicit.  Endpoints 'shrink'
    (default), 'fill' (NaN), a numeric fill value, or 'discard'.
  * movmean/movsum/movprod/movmedian/movstd/movvar default
    'includenan'; movmax/movmin default 'omitnan'.  With
    'omitnan' an all-NaN window gives movsum 0, movprod 1,
    movmean/movmax/movmin/movmedian/movstd/movvar NaN.
  * movstd/movvar weight w: 0 -> n-1 normalisation (single
    element window -> 0), 1 -> n normalisation.

Seeded random cases, batched 50 assignments per mr.run_source
call; exact shape + value comparison (NaN == NaN, tol 1e-9 rel).
Mismatches print their source for minimisation.
"""
import math
import random

import mr

SEED = 1007007
rng = random.Random(SEED)

VALS = [-3, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 3, 4, 7]
SPECIAL = [float("nan"), float("inf"), float("-inf")]


def rand_val(p_special=0.12):
    if rng.random() < p_special:
        return rng.choice(SPECIAL)
    return rng.choice(VALS)


def lit(v):
    if math.isnan(v):
        return "NaN"
    if math.isinf(v):
        return "Inf" if v > 0 else "-Inf"
    return repr(v)


def mat_lit(rows):
    return "[" + ";".join(" ".join(lit(v) for v in r) for r in rows) + "]"


# ---------- oracle (pure python, lists of rows) ----------

def lines_of(rows, dim):
    """Return (lines, rebuild): lines are lists along dim."""
    if dim == 1:
        cols = [[rows[r][c] for r in range(len(rows))]
                for c in range(len(rows[0]))]
        return cols, lambda ls: [[ls[c][r] for c in range(len(ls))]
                                  for r in range(len(ls[0]))] if ls and ls[0] else [[] for _ in rows]
    return [list(r) for r in rows], lambda ls: ls


def cum_line(a, fn, direction, nanflag):
    idx = list(range(len(a)))
    if direction == "reverse":
        idx = idx[::-1]
    out = [None] * len(a)
    if fn in ("cumsum", "cumprod"):
        ident = 0.0 if fn == "cumsum" else 1.0
        acc = ident
        poisoned = False
        for i in idx:
            v = a[i]
            if math.isnan(v):
                if nanflag == "omitnan":
                    out[i] = acc
                    continue
                poisoned = True
            if poisoned:
                out[i] = float("nan")
                continue
            acc = acc + v if fn == "cumsum" else acc * v
            out[i] = acc
    else:  # cummax / cummin
        best = None
        poisoned = False
        for i in idx:
            v = a[i]
            if math.isnan(v):
                if nanflag == "includenan":
                    poisoned = True
                    out[i] = float("nan")
                    continue
                out[i] = best if best is not None else float("nan")
                continue
            if poisoned:
                out[i] = float("nan")
                continue
            if best is None or (v > best if fn == "cummax" else v < best):
                best = v
            out[i] = best
    return out


def cum_index_line(a, fn, direction):
    # index cases are generated NaN-free (leading-NaN index rule
    # not asserted); first position attaining the extremum.
    idx = list(range(len(a)))
    if direction == "reverse":
        idx = idx[::-1]
    out = [None] * len(a)
    best = None
    best_i = None
    for i in idx:
        v = a[i]
        if best is None or (v > best if fn == "cummax" else v < best):
            best, best_i = v, i
        out[i] = float(best_i + 1)
    return out


def window_stat(vals, fn, w):
    """vals: window contents after endpoint/nan handling decision
    is made by caller; here vals may contain NaN only when the
    caller wants includenan semantics."""
    if any(math.isnan(v) for v in vals):
        return float("nan")
    n = len(vals)
    if fn == "movsum":
        return float(sum(vals)) if n else 0.0
    if fn == "movprod":
        p = 1.0
        for v in vals:
            p *= v
        return p
    if fn == "movmean":
        return sum(vals) / n if n else float("nan")
    if fn == "movmax":
        return max(vals) if n else float("nan")
    if fn == "movmin":
        return min(vals) if n else float("nan")
    if fn == "movmedian":
        if not n:
            return float("nan")
        s = sorted(vals)
        m = n // 2
        return s[m] if n % 2 else (s[m - 1] + s[m]) / 2
    if fn in ("movstd", "movvar"):
        if not n:
            return float("nan")
        if n == 1:
            # finite scalar -> 0 (documented); Inf scalar follows
            # the formula (Inf-Inf) -> NaN, docs do not qualify
            return float("nan") if math.isinf(vals[0]) else 0.0
        mu = sum(vals) / n
        ss = sum((v - mu) ** 2 for v in vals)
        var = ss / (n - 1) if w == 0 else ss / n
        return math.sqrt(var) if fn == "movstd" else var
    raise AssertionError(fn)


def mov_line(a, fn, kb, kf, endpoints, nanflag, w):
    n = len(a)
    out = []
    for i in range(n):
        lo, hi = i - kb, i + kf
        if endpoints == "discard" and (lo < 0 or hi >= n):
            continue
        vals = []
        for j in range(lo, hi + 1):
            if 0 <= j < n:
                vals.append(a[j])
            elif endpoints == "shrink":
                continue
            elif endpoints == "fill":
                vals.append(float("nan"))
            else:  # numeric fill
                vals.append(float(endpoints))
        if nanflag == "omitnan":
            vals = [v for v in vals if not math.isnan(v)]
        out.append(window_stat(vals, fn, w))
    return out


# ---------- case generation ----------

CUM = ["cumsum", "cumprod", "cummax", "cummin"]
MOV = ["movmean", "movsum", "movprod", "movmax", "movmin",
       "movmedian", "movstd", "movvar"]
MOV_OMIT_DEFAULT = {"movmax", "movmin"}


def gen_case():
    """Return (source_expr, expected_rows, also_index_rows|None)."""
    kind = rng.random()
    # shape: row vector, column vector, or matrix
    shape = rng.choice(["row", "col", "mat", "mat"])
    if shape == "row":
        rows = [[rand_val() for _ in range(rng.randint(1, 8))]]
        dim_default = 2
    elif shape == "col":
        rows = [[rand_val()] for _ in range(rng.randint(1, 8))]
        dim_default = 1
    else:
        nr, nc = rng.randint(2, 4), rng.randint(2, 5)
        rows = [[rand_val() for _ in range(nc)] for _ in range(nr)]
        dim_default = 1
    A = mat_lit(rows)

    if kind < 0.45:  # cumulative
        fn = rng.choice(CUM)
        dim = rng.choice([None, 1, 2]) if shape == "mat" else None
        eff_dim = dim if dim else dim_default
        direction = rng.choice([None, "forward", "reverse"])
        nanflag = rng.choice([None, "omitnan", "includenan"])
        eff_nan = nanflag or ("omitnan" if fn in ("cummax", "cummin")
                              else "includenan")
        args = [A]
        if dim:
            args.append(str(dim))
        if direction:
            args.append("'%s'" % direction)
        if nanflag:
            args.append("'%s'" % nanflag)
        lines, rebuild = lines_of(rows, eff_dim)
        exp = rebuild([cum_line(l, fn, direction or "forward", eff_nan)
                       for l in lines])
        return "%s(%s)" % (fn, ",".join(args)), exp, None

    if kind < 0.55:  # cummax/cummin index, NaN-free
        fn = rng.choice(["cummax", "cummin"])
        rows = [[rng.choice(VALS) for _ in range(rng.randint(1, 8))]]
        direction = rng.choice([None, "reverse"])
        args = [mat_lit(rows)] + (["'reverse'"] if direction else [])
        exp = [cum_line(rows[0], fn, direction or "forward", "omitnan")]
        expi = [cum_index_line(rows[0], fn, direction or "forward")]
        return "%s(%s)" % (fn, ",".join(args)), exp, expi

    # moving window
    fn = rng.choice(MOV)
    if rng.random() < 0.5:
        k = rng.randint(1, 7)
        kb, kf = (k // 2, k // 2 - 1) if k % 2 == 0 else ((k - 1) // 2,) * 2
        karg = str(k)
    else:
        kb, kf = rng.randint(0, 3), rng.randint(0, 3)
        karg = "[%d %d]" % (kb, kf)
    dim = rng.choice([None, 1, 2]) if shape == "mat" else None
    eff_dim = dim if dim else dim_default
    w = rng.choice([0, 1]) if fn in ("movstd", "movvar") else 0
    nanflag = rng.choice([None, "omitnan", "includenan"])
    eff_nan = nanflag or ("omitnan" if fn in MOV_OMIT_DEFAULT
                          else "includenan")
    endpoints = rng.choice([None, "shrink", "fill", "discard", 0, 2])
    eff_ep = endpoints if endpoints is not None else "shrink"
    args = [A, karg]
    if fn in ("movstd", "movvar"):
        if dim or rng.random() < 0.7:
            args.append(str(w))
        else:
            w = 0
    if dim:
        args.append(str(dim))
    if nanflag:
        args.append("'%s'" % nanflag)
    if endpoints is not None:
        args += ["'Endpoints'", lit(float(endpoints))
                 if isinstance(endpoints, int) else "'%s'" % endpoints]
    lines, rebuild = lines_of(rows, eff_dim)
    exp_lines = [mov_line(l, fn, kb, kf, eff_ep, eff_nan, w) for l in lines]
    if eff_ep == "discard":
        # rebuild manually: discard shrinks the operating dim
        if eff_dim == 2:
            exp = exp_lines
        else:
            exp = [[exp_lines[c][r] for c in range(len(exp_lines))]
                   for r in range(len(exp_lines[0]))] if exp_lines[0] else []
    else:
        exp = rebuild(exp_lines)
    return "%s(%s)" % (fn, ",".join(args)), exp, None


def close(got, exp):
    if len(got) != len(exp):
        return False
    for gr, er in zip(got, exp):
        if len(gr) != len(er):
            return False
        for g, e in zip(gr, er):
            if math.isnan(g) or math.isnan(e):
                if not (math.isnan(g) and math.isnan(e)):
                    return False
                continue
            if math.isinf(g) or math.isinf(e):
                if g != e:
                    return False
                continue
            if abs(g - e) > 1e-9 * max(1.0, abs(e)):
                return False
    return True


def to_rows(v):
    import numpy as np
    a = np.asarray(v, dtype=float)
    if a.ndim == 0:
        return [[float(a)]]
    if a.ndim == 1:
        return [list(a)] if a.size else [[]]
    return [list(r) for r in a]


def main(n_cases=900):
    cases = [gen_case() for _ in range(n_cases)]
    mismatches = []
    B = 50
    for start in range(0, n_cases, B):
        batch = cases[start:start + B]
        src_lines = []
        for j, (expr, exp, expi) in enumerate(batch):
            if expi is not None:
                src_lines.append("[x%d,i%d]=%s;" % (j, j, expr))
            else:
                src_lines.append("x%d=%s;" % (j, expr))
        try:
            env = mr.run_source("\n".join(src_lines)).env
        except Exception as e:  # isolate the failing case
            env = None
            for j, (expr, exp, expi) in enumerate(batch):
                try:
                    r = mr.run_source(("x=%s;" % expr) if expi is None
                                      else ("[x,i]=%s;" % expr))
                    got = to_rows(r.env["x"])
                    if not close(got, exp):
                        mismatches.append((expr, exp, got))
                    elif expi is not None and not close(to_rows(r.env["i"]), expi):
                        mismatches.append((expr + " (index)", expi,
                                           to_rows(r.env["i"])))
                except Exception as e2:
                    mismatches.append((expr, exp,
                                       "ERROR %s: %s" % (type(e2).__name__, e2)))
            continue
        for j, (expr, exp, expi) in enumerate(batch):
            got = to_rows(env["x%d" % j])
            # discard-to-empty: oracle [] vs any empty shape
            if exp == [] and all(len(r) == 0 for r in got):
                continue
            if not close(got, exp):
                mismatches.append((expr, exp, got))
            elif expi is not None:
                goti = to_rows(env["i%d" % j])
                if not close(goti, expi):
                    mismatches.append((expr + " (index)", expi, goti))
    print("seed %d: %d cases, %d mismatches" % (SEED, n_cases, len(mismatches)))
    for expr, exp, got in mismatches[:40]:
        print("MISMATCH %s\n  exp %s\n  got %s" % (expr, exp, got))
    return mismatches


if __name__ == "__main__":
    main()
