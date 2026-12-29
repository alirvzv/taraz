#!/usr/bin/env python3
"""Step 1030 bench: logical-mask indexing, before / after / NumPy.

One script, one process, identical inputs, interleaved rounds,
median of 25. Output equality (shape + values) of all three arms
is asserted before any timing.

Method for "before": the pre-1030 algorithm copied verbatim into
this script (old_read / old_write below) -- a Python listcomp over
the mask to build the index list, then np.unravel_index on that
LIST, then the fancy gather/scatter, exactly as mr.py did before
step 1030. It runs directly on NumPy arrays, so it omits the
interpreter overhead the old path also paid; the before numbers
are therefore a lower bound and the speedup is understated, never
overstated. "After" runs the real Taraz interpreter on pre-parsed
statements (parse excluded, interpreter included), with the input
arrays seeded in env. NumPy is the same-operation equivalent;
for the matrix mask the NumPy arm flattens column-major
(ravel(order="F")) because MATLAB linear order is column-major
and plain A[mask] would select in C order -- same elements,
different order, which is not the same operation. In the write
bench the before/NumPy arms reuse a precomputed mask while the
Taraz arm recomputes x > 0 inside the timed statement -- again
conservative against "after".
"""
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import numpy as np  # noqa: E402
import mr  # noqa: E402

ROUNDS = 25
rng = np.random.default_rng(1)
x = rng.standard_normal(100_000).reshape(1, -1)   # row vector
A = rng.standard_normal((400, 250))              # 100k matrix
print("loadavg", [round(v, 2) for v in os.getloadavg()],
      "numpy", np.__version__, "rounds", ROUNDS)


# --- the pre-1030 algorithm, verbatim -------------------------------
def old_read(arr, mask):
    dim = arr.size
    flat = mask.ravel(order="F")
    idx = [i for i, keep in enumerate(flat[:dim]) if keep]
    if not idx:
        return np.empty((len(idx), 1), dtype=arr.dtype)
    pos = np.unravel_index(idx, arr.shape, order="F")
    ishape = (len(idx), 1)
    if arr.ndim == 2 and 1 in arr.shape and arr.size > 1:
        ishape = (len(idx), 1) if arr.shape[1] == 1 else (1, len(idx))
    return arr[pos].reshape(ishape)


def old_write(arr, mask):
    dim = arr.size
    flat = mask.ravel(order="F")
    idx = [i for i, keep in enumerate(flat[:dim]) if keep]
    pos = np.unravel_index(idx, arr.shape, order="F")
    arr[pos] = 0.0
    return arr


# --- arms -------------------------------------------------------------
it = mr.Interpreter()
STMTS = {code: mr.parse_source(code) for code in
         ("y = x(x > 0);", "s = sum(x(x > 0));",
          "x(x > 0) = 0;", "y = A(A > 0);")}


def taraz(code, env):
    it.env = {"pi": mr._PI, "true": mr._TRUE, "false": mr._FALSE,
              "inf": mr._INF, "Inf": mr._INF, "nan": mr._NAN,
              "NaN": mr._NAN, "i": mr._I, "j": mr._I}
    it.env.update(env)
    it.run(STMTS[code])
    return it.env


# equality first: shape and values, all arms, before timing
m_x, m_a = x > 0, A > 0
assert np.array_equal(old_read(x, m_x),
                      taraz("y = x(x > 0);", {"x": x})["y"])
assert np.array_equal(old_read(x, m_x), x[m_x].reshape(1, -1))
# sums: exact element equality above already pins the selection;
# the reductions themselves differ in summation order, so compare
# to 1e-9 relative, not bitwise
_s_old = old_read(x, m_x).sum()
assert abs(_s_old - float(
    taraz("s = sum(x(x > 0));", {"x": x})["s"].ravel()[0])) \
    <= 1e-9 * abs(_s_old)
assert abs(_s_old - x[m_x].sum()) <= 1e-9 * abs(_s_old)
assert np.array_equal(old_read(A, m_a),
                      taraz("y = A(A > 0);", {"A": A})["y"])
assert np.array_equal(old_read(A, m_a),
                      A.ravel(order="F")[m_a.ravel(order="F")]
                      .reshape(-1, 1))
_w_old = old_write(x.copy(), m_x)
_w_new = taraz("x(x > 0) = 0;", {"x": x.copy()})["x"]
_w_np = x.copy()
_w_np[m_x] = 0.0
assert np.array_equal(_w_old, _w_new) and np.array_equal(_w_old, _w_np)
print("equality: old == taraz == numpy (shape + values), all arms")


def bench(name, arms):
    """arms: {label: fn}; interleaved rounds, median ms."""
    times = {k: [] for k in arms}
    for _ in range(ROUNDS):
        for label, fn in arms.items():
            t0 = time.perf_counter()
            fn()
            times[label].append(time.perf_counter() - t0)
    med = {k: statistics.median(v) * 1e3 for k, v in times.items()}
    print(f"{name}: before {med['before']:.3f} ms | "
          f"after {med['after']:.3f} ms | numpy {med['numpy']:.3f} ms | "
          f"speedup {med['before'] / med['after']:.1f}x | "
          f"after/numpy {med['after'] / med['numpy']:.2f}")
    return med


bench("read  x(x>0)      100k row", {
    "before": lambda: old_read(x, x > 0),
    "after": lambda: taraz("y = x(x > 0);", {"x": x}),
    "numpy": lambda: x[x > 0],
})
bench("sum   sum(x(x>0)) 100k row", {
    "before": lambda: old_read(x, x > 0).sum(),
    "after": lambda: taraz("s = sum(x(x > 0));", {"x": x}),
    "numpy": lambda: x[x > 0].sum(),
})
# write arms consume a fresh copy per round; copies are prepared
# outside the timed section, one pool per arm
pools = {k: [x.copy() for _ in range(ROUNDS)]
         for k in ("before", "after", "numpy")}


def write_before():
    old_write(pools["before"].pop(), m_x)


def write_after():
    taraz("x(x > 0) = 0;", {"x": pools["after"].pop()})


def write_numpy():
    arr = pools["numpy"].pop()
    arr[m_x] = 0.0


bench("write x(x>0)=0    100k row", {
    "before": write_before, "after": write_after,
    "numpy": write_numpy})
bench("read  A(A>0)      400x250", {
    "before": lambda: old_read(A, A > 0),
    "after": lambda: taraz("y = A(A > 0);", {"A": A}),
    "numpy": lambda: A.ravel(order="F")[(A > 0).ravel(order="F")],
})
print("loadavg end", [round(v, 2) for v in os.getloadavg()])
