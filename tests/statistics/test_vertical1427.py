#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1427 guard: Statistics vertical depth, runstest.

All 14 named candidates exist (exist()=5); runstest was the
shallow/wrong one against its documented semantics (MathWorks
runstest page): the default reference is the MEAN (core used the
median), the 'ud' runs-up/down form was rejected, the 'Method'
name-value pair was rejected and p was always the normal
approximation (documented default is 'exact' for runs
above/below, and for 'ud' when length(x)<=50; 'exact' is not
available for 'ud' above 50), and stats carried n2 where the
documented field is n0.  Octave is not installed on this machine
(which octave fails), so no Octave differential; its published
runstest doc (median default, normal approximation, stats
nruns/n1/n0/z) is the older contract the core copied.

Oracles are independent of the implementation path: exact
above/below p by enumerating every sign sequence with the given
n1/n0 in this guard (implementation: Swed-Eisenhart pmf); exact
'ud' p by enumerating every permutation for n<=8 and by seeded
Monte Carlo at n=20 (implementation: relative-rank DP);
approximate p from the hand mean/variance formulas through
scipy's normal CDF.  Each check() is one case.  Fixes live in
ext/statistics/ext_compat1427.py (ext_compat override mechanism,
since runstest is a core builtin and a plain ext_vertical module
redefining it is a loader error); mr.py untouched.
"""
import itertools
import unittest

import numpy as np
from scipy import stats as st

import mr

CASES = [0, 0]
FAILURES = []
SECTION = ["?"]
SECTION_COUNTS = {}


def run(src):
    v = mr.run_source(src).env["y"]
    return np.asarray(getattr(v, "data", v), dtype=float)


def check(name, src, expected, tol=1e-9):
    CASES[0] += 1
    SECTION_COUNTS.setdefault(SECTION[0], [0, 0])[0] += 1
    exp = np.asarray(expected, dtype=float)
    try:
        got = run(src)
    except Exception as e:  # noqa: BLE001 - recorded as a case
        FAILURES.append(f"{SECTION[0]} {name}: ERROR {e} :: {src[:120]}")
        return
    if exp.size == got.size:
        exp = exp.reshape(got.shape)
    if got.shape != exp.shape or not np.allclose(
            got, exp, atol=tol, rtol=max(tol, 1e-9), equal_nan=True):
        FAILURES.append(f"{SECTION[0]} {name}: got {got.tolist()} "
                        f"want {exp.tolist()} :: {src[:120]}")
        return
    CASES[1] += 1
    SECTION_COUNTS[SECTION[0]][1] += 1


def check_err(name, src):
    CASES[0] += 1
    SECTION_COUNTS.setdefault(SECTION[0], [0, 0])[0] += 1
    try:
        run(src)
    except Exception:  # noqa: BLE001 - any named error counts
        CASES[1] += 1
        SECTION_COUNTS[SECTION[0]][1] += 1
        return
    FAILURES.append(f"{SECTION[0]} {name}: no error :: {src[:120]}")


def fmt(v):
    return "[" + " ".join(repr(float(t)) for t in v) + "]"


def enum_above_below(n1, n0, r_obs, tail):
    """Exact p by enumerating all sign sequences (oracle)."""
    n = n1 + n0
    le = ge = tot = 0
    for pos in itertools.combinations(range(n), n1):
        s = np.full(n, -1)
        s[list(pos)] = 1
        r = 1 + int(np.sum(s[1:] != s[:-1]))
        tot += 1
        le += r <= r_obs
        ge += r >= r_obs
    if tail == "left":
        return le / tot
    if tail == "right":
        return ge / tot
    return min(1.0, 2 * min(le, ge) / tot)


def enum_ud(x, tail):
    """Exact 'ud' p by enumerating all permutations (oracle)."""
    n = len(x)
    d = np.sign(np.diff(x))
    r_obs = 1 + int(np.sum(d[1:] != d[:-1]))
    le = ge = tot = 0
    for p in itertools.permutations(range(n)):
        dd = np.sign(np.diff(p))
        r = 1 + int(np.sum(dd[1:] != dd[:-1]))
        tot += 1
        le += r <= r_obs
        ge += r >= r_obs
    if tail == "left":
        return le / tot
    if tail == "right":
        return ge / tot
    return min(1.0, 2 * min(le, ge) / tot)


def approx_above_below(n1, n0, r_obs, tail):
    n = n1 + n0
    mu = 2 * n1 * n0 / n + 1
    var = 2 * n1 * n0 * (2 * n1 * n0 - n) / (n ** 2 * (n - 1))
    z = (r_obs - mu) / np.sqrt(var)
    if tail == "left":
        return float(st.norm.cdf(z)), z
    if tail == "right":
        return float(st.norm.sf(z)), z
    return float(2 * st.norm.sf(abs(z))), z


# ---- S01 default reference is the mean, exact default -----------
SECTION[0] = "S01"
# mean 1.25 (median 1): n1=1, n0=3, R=2; old core errored here
check("mean default counts",
      "[h,p,s]=runstest([1 1 1 2]); y=[h s.nruns s.n1 s.n0]",
      [[0, 2, 1, 3]])
check("mean default exact p",
      "[h,p]=runstest([1 1 1 2],'Tail','left'); y=p",
      [enum_above_below(1, 3, 2, "left")])
# alternating about mean=median=5.5: R=6, n1=n0=3, exact p=0.2,
# not the old normal-approximation 0.0679
check("exact default alternating",
      "[h,p,s]=runstest([1 10 2 9 3 8]); y=[h p s.nruns s.z]",
      [[0, enum_above_below(3, 3, 6, "both"), 6,
        approx_above_below(3, 3, 6, "both")[1]]])
check("exact default clustered",
      "[h,p]=runstest([1 2 3 8 9 10]); y=p",
      [enum_above_below(3, 3, 2, "both")])
# explicit v, values equal to v discarded: signs + - + R=3? x-v:
# -4 +5 0 -3 +4 -> + - + after dropping 0? sequence 1,10,5,2,9
# about 5: -,+,0,-,+ -> -,+,-,+ R=4, n1=n0=2
check("explicit v discards equals",
      "[h,p,s]=runstest([1 10 5 2 9],5); y=[s.nruns s.n1 s.n0 p]",
      [[4, 2, 2, enum_above_below(2, 2, 4, "both")]])
# NaN ignored (documented): same as without the NaN
check("NaN ignored",
      "[h,p,s]=runstest([1 nan 10 2 9 3 8]); y=[s.nruns p]",
      [[6, enum_above_below(3, 3, 6, "both")]])
# column vector accepted, same answer
check("column vector",
      "[h,p]=runstest([1;10;2;9;3;8]); y=p",
      [enum_above_below(3, 3, 6, "both")])
# stats.n2 kept as a compatibility alias of documented n0
check("n2 alias", "[h,p,s]=runstest([1 10 2 9 3 8]); y=s.n2-s.n0",
      [0])

# ---- S02 exact tails vs enumeration, asymmetric counts ----------
SECTION[0] = "S02"
# signs about v=0: + + - + - - +  (n1=4, n0=3, R=5)
X = [3, 1, -2, 4, -1, -5, 2]
for tail in ("both", "left", "right"):
    check(f"exact tail {tail}",
          f"[h,p]=runstest({fmt(X)},0,'Tail','{tail}'); y=p",
          [enum_above_below(4, 3, 5, tail)])
    check(f"exact tail {tail} explicit Method",
          f"[h,p]=runstest({fmt(X)},0,'Method','exact',"
          f"'Tail','{tail}'); y=p",
          [enum_above_below(4, 3, 5, tail)])
# clustered asymmetric: n1=2, n0=5, R=2
X2 = [5, 6, -1, -2, -3, -4, -5]
for tail in ("both", "left", "right"):
    check(f"clustered exact {tail}",
          f"[h,p]=runstest({fmt(X2)},0,'Tail','{tail}'); y=p",
          [enum_above_below(2, 5, 2, tail)])
# h follows alpha on the exact p (0.2 here): rejects at 0.25 only
check("alpha on exact p",
      "[h1,p]=runstest([1 10 2 9 3 8],'Alpha',0.25); "
      "[h2,p]=runstest([1 10 2 9 3 8],'Alpha',0.05); y=[h1 h2]",
      [[1, 0]])

# ---- S03 approximate method --------------------------------------
SECTION[0] = "S03"
for tail in ("both", "left", "right"):
    p_exp, z_exp = approx_above_below(3, 3, 6, tail)
    check(f"approx {tail} (old core p)",
          f"[h,p,s]=runstest([1 10 2 9 3 8],'Method',"
          f"'approximate','Tail','{tail}'); y=[p s.z]",
          [[p_exp, z_exp]])
p_exp, z_exp = approx_above_below(4, 3, 5, "both")
check("approx asymmetric",
      f"[h,p,s]=runstest({fmt(X)},0,'Method','Approximate'); "
      "y=[p s.z]", [[p_exp, z_exp]])
# exact and approximate one-sided p converge for a long run:
# n1=n0=240, R=240 (blocks of 2; measured exact 0.4818 against
# approximate 0.4636, the gap being about half the point mass
# at R).  Two-sided exact p near the centre differs by about
# the full point mass, so the one-sided tail is the honest
# convergence check.
seq = []
for i in range(120):
    seq += [10, 11, -10, -11]
check("exact vs approx large n",
      f"[h,pe]=runstest({fmt(seq)},0,'Tail','left'); "
      f"[h,pa]=runstest({fmt(seq)},0,'Method','approximate',"
      "'Tail','left'); y=abs(pe-pa)<0.02", [1])

# ---- S04 'ud' form ------------------------------------------------
SECTION[0] = "S04"
# monotone: R=1, exact left p = 2/n! two-sided double
check("ud monotone",
      "[h,p,s]=runstest([1 2 3 4 5 6 7 8],'ud'); "
      "y=[h p s.nruns s.n1 s.n0]",
      [[1, enum_ud(list(range(8)), "both"), 1, 7, 0]])
# alternating: R=n-1
alt = [1, 10, 2, 9, 3, 8, 4, 7]
check("ud alternating",
      f"[h,p,s]=runstest({fmt(alt)},'ud'); y=[p s.nruns]",
      [[enum_ud(alt, "both"), 7]])
# mixed, all tails vs permutation enumeration
mix = [3, 1, 4, 1.5, 5, 2, 6]
for tail in ("both", "left", "right"):
    check(f"ud exact {tail}",
          f"[h,p]=runstest({fmt(mix)},'ud','Tail','{tail}'); y=p",
          [enum_ud(mix, tail)])
# equal to preceding discarded: [1 2 2 3 1] -> [1 2 3 1], diffs
# + + - R=2, n1=2 up, n0=1 down
check("ud equal-to-preceding discarded",
      "[h,p,s]=runstest([1 2 2 3 1],'ud'); y=[s.nruns s.n1 s.n0 p]",
      [[2, 2, 1, enum_ud([1, 2, 3, 1], "both")]])
# ud approximate: mu=(2n-1)/3, var=(16n-29)/90, n=8, R=7
mu, var = (2 * 8 - 1) / 3, (16 * 8 - 29) / 90
z = (7 - mu) / np.sqrt(var)
check("ud approximate",
      f"[h,p,s]=runstest({fmt(alt)},'ud','Method',"
      "'approximate'); y=[p s.z]",
      [[2 * st.norm.sf(abs(z)), z]])
# ud exact vs seeded Monte Carlo at n=20 (independent simulation)
rng = np.random.default_rng(1427)
x20 = rng.normal(size=20)
d20 = np.sign(np.diff(x20))
r20 = 1 + int(np.sum(d20[1:] != d20[:-1]))
sims = rng.permuted(np.tile(np.arange(20.0), (60000, 1)), axis=1)
ds = np.sign(np.diff(sims, axis=1))
rs = 1 + np.sum(ds[:, 1:] != ds[:, :-1], axis=1)
mc_left = float(np.mean(rs <= r20))
check("ud exact vs Monte Carlo n=20",
      f"[h,p]=runstest({fmt(x20)},'ud','Tail','left'); y=p",
      [mc_left], tol=0.01)
# default method switch at length 50/51 for 'ud': alternating
# sequence, exact p at 50 is far below approximate p; at 51 the
# default must equal the explicit approximate p
alt50 = [float((i % 2) * 10 + i // 2) for i in range(50)]
alt51 = [float((i % 2) * 10 + i // 2) for i in range(51)]
check("ud default exact at 50",
      f"[h,pd]=runstest({fmt(alt50)},'ud'); "
      f"[h,pa]=runstest({fmt(alt50)},'ud','Method',"
      "'approximate'); y=pd<pa", [1])
check("ud default approximate at 51",
      f"[h,pd]=runstest({fmt(alt51)},'ud'); "
      f"[h,pa]=runstest({fmt(alt51)},'ud','Method',"
      "'approximate'); y=pd-pa", [0], tol=1e-12)
check_err("ud exact unavailable above 50",
          f"y=runstest({fmt(alt51)},'ud','Method','exact')")

# ---- S05 validation errors ---------------------------------------
SECTION[0] = "S05"
check_err("no argument", "y=runstest()")
check_err("one observation", "y=runstest(5)")
check_err("all equal", "y=runstest([5 5 5 5])")
check_err("all one side of v", "y=runstest([1 2 3],10)")
check_err("bad Method", "y=runstest([1 10 2 9],'Method','fast')")
check_err("bad Tail", "y=runstest([1 10 2 9],'Tail','up')")
check_err("bad Alpha", "y=runstest([1 10 2 9],'Alpha',1.5)")
check_err("unknown option", "y=runstest([1 10 2 9],'Foo',1)")
check_err("odd options", "y=runstest([1 10 2 9],'Alpha')")
check_err("matrix x", "y=runstest([1 10;2 9])")
check_err("bad second argument", "y=runstest([1 10 2 9],'xx')")
check_err("ud constant", "y=runstest([3 3 3],'ud')")
check_err("Inf in x", "y=runstest([1 inf 2 9])")

# ---- S06 regression ----------------------------------------------
SECTION[0] = "S06"
# neighbours untouched: signtest/signrank keep p-first order
check("signtest p-first", "[p,h]=signtest([1 2 3 -1]); y=[p h]",
      [[0.625, 0]])
check("candidates still present",
      "y=exist('lillietest')+exist('jbtest')+exist('kstest')"
      "+exist('kstest2')+exist('adtest')+exist('chi2gof')"
      "+exist('signrank')+exist('ranksum')+exist('friedman')"
      "+exist('kruskalwallis')+exist('anova2')+exist('manova1')",
      [60])
check("help example runs",
      "[h,p]=runstest([1 10 2 9 3 8 4 7]); y=[h p<1]", [[0, 1]])


class Vertical1427(unittest.TestCase):
    def test_all_cases(self):
        self.assertEqual(FAILURES, [])


if __name__ == "__main__":
    for sec in sorted(SECTION_COUNTS):
        total, passed = SECTION_COUNTS[sec]
        print(f"{sec}: {passed}/{total}")
    print(f"TOTAL: {CASES[1]}/{CASES[0]}")
    for f in FAILURES:
        print("FAIL", f)
