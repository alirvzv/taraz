#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 997 differential fuzzer: deletion with [] (Lane 2).

Witness: GNU Octave 8.4.0 (same .m snippets, batch oracle below)
for dimension deletion, char deletion, empty shapes and short
logical masks; independent Python computation of documented
MATLAB semantics for linear deletion (remaining elements reshape
into a ROW vector, MathWorks Answers 82530 -- Octave reshapes
into a column instead, a known Octave/MATLAB divergence, so
Octave is NOT the oracle there).  Seeded random small matrices,
random deletion index sets (unsorted, with duplicates), exact
shape+value comparison.  Known core defects are counted in the
'defects' section, never silently dropped.
"""
import random
import shutil
import subprocess
import tempfile

import numpy as np

import mr

SEED = 997997
rng = random.Random(SEED)
stats = {}
defects = []


def rec(section, cases, elems, bad):
    c, e, b = stats.get(section, (0, 0, 0))
    stats[section] = (c + cases, e + elems, b + bad)


def lit(a):
    return "[" + ";".join(" ".join(str(int(v)) for v in row)
                           for row in np.atleast_2d(a)) + "]"


def idx_lit(idxs):
    return "[" + " ".join(str(i + 1) for i in idxs) + "]"


def run(src):
    return mr.run_source(src).env["x"]


def check(section, src, expected):
    """expected: ndarray. Exact shape and values."""
    try:
        got = run(src)
    except Exception as exc:  # noqa: BLE001 - counted, reported
        rec(section, 1, int(expected.size), 1)
        defects.append((section, src, f"raised {exc}"))
        return
    ok = (isinstance(got, np.ndarray) and got.shape == expected.shape
          and np.array_equal(np.asarray(got, dtype=float),
                             np.asarray(expected, dtype=float)))
    rec(section, 1, int(expected.size), 0 if ok else 1)
    if not ok:
        defects.append((section, src,
                        f"got shape={getattr(got, 'shape', type(got))} "
                        f"want shape={expected.shape}"))


def rand_mat():
    r, c = rng.randint(1, 5), rng.randint(1, 5)
    return np.arange(1, r * c + 1).reshape(r, c) * rng.choice([1, 3]) \
        + rng.randint(0, 9)


def rand_subset(n, allow_all=True):
    k = rng.randint(0, n if allow_all else max(0, n - 1))
    idx = [rng.randrange(n) for _ in range(k)]  # unsorted, duplicates
    return idx


# --- dimension deletion: A(:,idx)=[] and A(idx,:)=[] -------------
for _ in range(60):
    a = rand_mat()
    idx = rand_subset(a.shape[1])
    check("cols", f"A={lit(a)}; A(:,{idx_lit(idx)})=[]; x=A;",
          np.delete(a, sorted(set(idx)), axis=1))
    idx = rand_subset(a.shape[0])
    check("rows", f"A={lit(a)}; A({idx_lit(idx)},:)=[]; x=A;",
          np.delete(a, sorted(set(idx)), axis=0))

# --- 3-D slice deletion ------------------------------------------
for _ in range(15):
    shp = (rng.randint(1, 3), rng.randint(1, 3), rng.randint(2, 4))
    # MATLAB reshape fills column-major
    a = np.arange(1, int(np.prod(shp)) + 1).reshape(shp, order="F")
    axis = rng.randrange(3)
    idx = rand_subset(shp[axis])
    subs = [":", ":", ":"]
    subs[axis] = idx_lit(idx)
    src = (f"A=reshape(1:{a.size},{shp[0]},{shp[1]},{shp[2]}); "
           f"A({','.join(subs)})=[]; x=A;")
    exp = np.delete(a, sorted(set(idx)), axis=axis)
    # MATLAB drops trailing singleton dimensions beyond the second
    while exp.ndim > 2 and exp.shape[-1] == 1:
        exp = exp[..., 0]
    check("3d", src, exp)

# --- linear deletion: MATLAB row reshape (col vector stays col) --
for _ in range(50):
    a = rand_mat()
    idx = rand_subset(a.size, allow_all=False)
    flat = a.ravel(order="F")
    kept = [v for k, v in enumerate(flat) if k not in set(idx)]
    if a.shape[1] == 1 and a.shape[0] > 1:
        exp = np.array(kept).reshape(-1, 1)
    else:
        exp = np.array(kept).reshape(1, -1)
    check("linear", f"A={lit(a)}; A({idx_lit(idx)})=[]; x=A;", exp)

# --- full-length logical masks, dimension and linear -------------
for _ in range(30):
    a = rand_mat()
    mask = [rng.random() < 0.5 for _ in range(a.shape[1])]
    m = "logical([" + " ".join("1" if b else "0" for b in mask) + "])"
    check("mask-dim", f"A={lit(a)}; A(:,{m})=[]; x=A;",
          np.delete(a, [i for i, b in enumerate(mask) if b], axis=1))
    flat_mask = [rng.random() < 0.4 for _ in range(a.size)]
    if all(flat_mask):
        flat_mask[0] = False
    m = "logical([" + " ".join("1" if b else "0"
                                for b in flat_mask) + "])"
    kept = [v for v, b in zip(a.ravel(order="F"), flat_mask) if not b]
    exp = (np.array(kept).reshape(-1, 1)
           if a.shape[1] == 1 and a.shape[0] > 1
           else np.array(kept).reshape(1, -1))
    check("mask-linear", f"A={lit(a)}; A({m})=[]; x=A;", exp)

# --- end-index deletion and growth after deletion ----------------
fixed = [
    ("A=[1 2 3;4 5 6;7 8 9]; A(:,end)=[]; x=A;",
     np.array([[1, 2], [4, 5], [7, 8]])),
    ("A=[1 2 3;4 5 6]; A(:,[1 end])=[]; x=A;", np.array([[2], [5]])),
    ("A=[1 2 3 4 5]; A(end-1:end)=[]; x=A;", np.array([[1, 2, 3]])),
    ("A=[1 2 3;4 5 6;7 8 9]; A(1:2:end,:)=[]; x=A;",
     np.array([[4, 5, 6]])),
    ("A=[1 2 3;4 5 6]; A(:,2)=[]; A(:,3)=[7;8]; x=A;",
     np.array([[1, 3, 7], [4, 6, 8]])),
    ("A=[1 2 3;4 5 6]; A(2,:)=[]; A(3,:)=[7 8 9]; x=A;",
     np.array([[1, 2, 3], [0, 0, 0], [7, 8, 9]])),
    ("A=[1 2 3;4 5 6]; A(:,[])=[]; x=A;",
     np.array([[1, 2, 3], [4, 5, 6]])),
    ("A=[1 2 3;4 5 6]; A(:,:)=[]; x=A;", np.empty((0, 0))),
    ("A=[1 2 3;4 5 6]; A(:,[1 2 3])=[]; x=A;", np.empty((2, 0))),
    ("A=[1 2 3;4 5 6]; A([1 2],:)=[]; x=A;", np.empty((0, 3))),
]
for src, exp in fixed:
    check("fixed", src, exp)

# --- cell / struct / logical deletion (shape pins) ---------------
cell_cases = [
    ("C={1,'a',3;4,'b',6}; C(:,[1 3])=[]; x=size(C);", (2, 1)),
    ("C={1,2,3,4}; C([2 4])=[]; x=size(C);", (1, 2)),
    ("s(1).a=1; s(2).a=2; s(3).a=3; s([1 3])=[]; x=size(s);", (1, 1)),
    ("L=logical([1 0 1 0]); L([1 3])=[]; x=size(L);", (1, 2)),
    ("s.a=1; s.b=2; s.b=[]; x=s.b;", (0, 0)),
]
for src, shp in cell_cases:
    got = run(src)
    ok = tuple(int(v) for v in np.asarray(got).ravel()) == shp \
        if "size" in src else np.asarray(got).shape == shp
    rec("containers", 1, 2, 0 if ok else 1)
    if not ok:
        defects.append(("containers", src, f"got {got!r} want {shp}"))

# --- error cases: must raise, like Octave/MATLAB ------------------
err_cases = [
    "A=[1 2;3 4]; A(1,1)=[]; x=A;",          # two non-colon indices
    "A=[1 2 3;4 5 6]; A(1,[1 2])=[]; x=A;",  # submatrix
    "A=[1 2 3;4 5 6]; A(:,4)=[]; x=A;",      # out of bounds
    "A=[1 2 3]; A(0)=[]; x=A;",
    "A=[1 2 3]; A(-1)=[]; x=A;",
    "A=[1 2 3]; A(1.5)=[]; x=A;",
]
for src in err_cases:
    try:
        run(src)
        rec("errors", 1, 0, 1)
        defects.append(("errors", src, "no error raised"))
    except Exception:  # noqa: BLE001 - any EvalError counts
        rec("errors", 1, 0, 0)

# --- known core defects (counted, catalogued in the note) --------
defect_cases = [
    # D1 char deletion (Octave: 'acef')
    ("D1", "t='abcdef'; t([2 4])=[]; x=t;", "acef"),
    # D2 empty shape after deleting all of a row/col vector,
    #    cell row, struct array (Octave/MATLAB: 1x0 / 0x1)
    ("D2", "A=[1 2]; A([1 2])=[]; x=size(A);", (1, 0)),
    ("D2", "A=[1;2]; A([1 2])=[]; x=size(A);", (0, 1)),
    ("D2", "C={1,2}; C([1 2])=[]; x=size(C);", (1, 0)),
    ("D2", "s(1).a=1; s(2).a=2; s([1 2])=[]; x=size(s);", (1, 0)),
    # D3 short logical mask pads with false (Octave-measured)
    ("D3", "A=[1 2 3]; A([true false])=[]; x=A;", np.array([[2, 3]])),
    ("D3", "A=[1 2 3;4 5 6]; A(:,[true false])=[]; x=A;",
     np.array([[2, 3], [5, 6]])),
    # D4 all-false logical deletion must not reshape (Octave and
    #    MATLAB before R2026b keep 2x3; R2026b reshapes to row)
    ("D4", "A=[1 2 3;4 5 6]; A(A<0)=[]; x=size(A);", (2, 3)),
]
for tag, src, want in defect_cases:
    try:
        got = run(src)
        if isinstance(want, tuple):
            ok = tuple(int(v) for v in np.asarray(got).ravel()) == want
        elif isinstance(want, np.ndarray):
            ok = isinstance(got, np.ndarray) and got.shape == want.shape \
                and np.array_equal(got, want)
        else:
            ok = got == want
    except Exception as exc:  # noqa: BLE001
        ok, got = False, f"raised {exc}"
    rec("defects", 1, 0, 0 if ok else 1)
    print(f"{tag} {'FIXED' if ok else 'DEFECT'} {src} -> {got!r} "
          f"(want {want!r})")

# --- Octave batch oracle (dimension deletion + defect wants) -----
octave = shutil.which("octave")
if octave:
    script = """
A=[1 2 3;4 5 6;7 8 9]; A(:,[1 3])=[]; printf('cols %s\\n', mat2str(A));
A=[1 2 3;4 5 6;7 8 9]; A([1 3],:)=[]; printf('rows %s\\n', mat2str(A));
t='abcdef'; t([2 4])=[]; printf('char %s\\n', t);
A=[1 2]; A([1 2])=[]; printf('allrow %s\\n', mat2str(size(A)));
A=[1;2]; A([1 2])=[]; printf('allcol %s\\n', mat2str(size(A)));
A=[1 2 3]; A([true false])=[]; printf('shortmask %s\\n', mat2str(A));
A=[1 2 3;4 5 6]; A(A<0)=[]; printf('allfalse %s\\n', mat2str(size(A)));
printf('version %s\\n', version);
"""
    with tempfile.NamedTemporaryFile("w", suffix=".m",
                                     delete=False) as fh:
        fh.write(script)
        path = fh.name
    out = subprocess.run([octave, "--no-gui", "--quiet", path],
                         capture_output=True, text=True, timeout=120)
    print("--- Octave oracle ---")
    print(out.stdout.strip())
else:
    print("--- Octave oracle: NOT INSTALLED, skipped ---")

print("--- summary (seed %d) ---" % SEED)
tot_c = tot_e = tot_b = 0
for section, (c, e, b) in sorted(stats.items()):
    print(f"{section:12s} cases={c:4d} elements={e:5d} mismatches={b}")
    tot_c += c
    tot_e += e
    tot_b += b
print(f"{'TOTAL':12s} cases={tot_c:4d} elements={tot_e:5d} "
      f"mismatches={tot_b}")
for section, src, why in defects:
    print(f"MISMATCH [{section}] {src} :: {why}")
