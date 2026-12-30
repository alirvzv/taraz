"""Step 1068 (speed lane): sortrows via np.lexsort delegation.

Measured gap (notes/COMPETITOR-REMEASURE-2026-12-29g-fa.md,
step 1065, same-script interleaved CPU medians): sortrows on
100000x3 took 1.7247 s against 0.0536 s for the NumPy lexsort
equivalent (32.2x) and 0.0206 s for Julia sortslices. The core
_sortrows_builtin materialises the matrix as a list of Python
rows and runs one Python-key stable sort per column
(_order_indices), so every element pays Python float/complex
conversion and tuple-key construction per sorted column.

This module seats one wrapper on BUILTINS["sortrows"] over the
captured predecessor (the ext_speed1052 pattern; mr.py itself
is not touched, Lane 1 owns it) and registers no new name. It
takes only the plain numeric-matrix case -- type(v) is
np.ndarray, 2-D, dtype kind in fiubc -- and computes the row
permutation with a single np.lexsort whose keys replicate the
core's successive stable sorts exactly:

- The core sorts last column first, each pass stable, keyed by
  (missing group, sign*primary, sign*tie) per _order_indices.
  Successive stable sorts equal one lexicographic sort on the
  concatenated per-column keys, most significant column
  first; np.lexsort is a stable indirect sort taking keys
  least significant first, so the keys are fed reversed:
  per column (tie, primary, group) from the last sorted
  column to the first. Equal rows keep original order in
  both, descending included (negation, never reversal).
- primary/tie are _order_indices' own: ComparisonMethod
  'real' (and 'auto' on real input) is (real, imag) -- the
  imag tie is the constant 0 on real input and is omitted;
  'abs' (and 'auto' on complex input) is (|z|, angle(z) in
  (-pi, pi], -pi mapped to pi). Descending multiplies both
  by -1, exactly the core's sign*primary / sign*tie, so -0
  and +0 stay tied and stable in both paths.
- NaN is the missing class: a complex entry with NaN real or
  imag part is missing whole, as in the core. Missing rows
  form one group pinned by MissingPlacement ('auto' is last
  ascending, first descending -- _missing_first), primary
  and tie zeroed inside the group so later columns break
  ties among missing rows exactly as the successive stable
  passes do. A column without NaN carries no group key.
- Values convert to float64/complex128 before keying, the
  same conversion the core's complex(values[i]) performs, so
  int64/uint64 entries past 2**53 tie identically in both
  paths. The result is v[order] (same dtype, a copy, as the
  core's rebuilt array) and the index (order+1) as a float64
  column, sliced by the same _multi_out.

Argument parsing mirrors the core's trailing-argument loop
(column spec with negative-means-descending, 'ascend'/
'descend', direction cellstr, MissingPlacement and
ComparisonMethod name-values), but every deviation delegates
whole to the captured predecessor instead of raising here:
no argument, char/cellstr/string/categorical/datetime/table/
timetable/tall/sparse input, ND or non-numeric dtype, a
complex or non-numeric column spec (the core warns/errors
there itself), a non-finite, non-integer, zero or
out-of-range column, explicit direction over negative
columns, a direction cell of the wrong length, an unknown
option or bad option value. Delegation re-parses in the
core, so error type, message and order are the core's own.
Parsing here is pure inspection, so delegating after it is
unobservable.

TARAZ_NO_SPEED1068=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed as
mr._speed1068_originals / mr._speed1068_patched so
fuzz/bench1068.py can interleave pre/post arms in one process
by swapping the one BUILTINS entry. The durable fix belongs
in mr.py (_sortrows_builtin there); this module then becomes
a no-op and can be deleted.
"""

import math
import os

ORIGINALS = {}
PATCHED = {}


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1068") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    if getattr(_mr.BUILTINS["sortrows"], "_speed1068", False):
        return {}
    prev = _mr.BUILTINS["sortrows"]
    ORIGINALS.update({"sortrows": prev})
    _text_of = H["text_of"]
    _multi_out = H["multi_out"]
    _CellArray = H["CellArray"]
    _nd = np.ndarray
    _isfinite = math.isfinite

    def sortrows_fast(it, a):
        if not a:
            return prev(it, a)
        v = a[0]
        if type(v) is not _nd or v.ndim != 2 \
                or v.dtype.kind not in "fiubc":
            return prev(it, a)
        # Trailing arguments, mirroring the core loop; any
        # deviation delegates so the core raises its own error.
        column, directions, missing = None, None, "auto"
        comparison, directions_cell = "auto", False
        rest = a[1:]
        i = 0
        while i < len(rest):
            arg = rest[i]
            text = _text_of(arg)
            if text is not None:
                flag = text.strip().lower()
                if flag in ("ascend", "descend"):
                    directions = [flag == "descend"]
                    directions_cell = False
                elif flag in ("comparisonmethod",
                              "missingplacement"):
                    value = _text_of(rest[i + 1]) \
                        if i + 1 < len(rest) else None
                    allowed = ("auto", "real", "abs") \
                        if flag == "comparisonmethod" \
                        else ("auto", "first", "last")
                    if value is None or value.strip().lower() \
                            not in allowed:
                        return prev(it, a)
                    if flag == "comparisonmethod":
                        comparison = value.strip().lower()
                    else:
                        missing = value.strip().lower()
                    i += 1
                else:
                    return prev(it, a)
            elif isinstance(arg, _CellArray):
                flags = [_text_of(x)
                         for x in arg.flat_column_major()]
                if not all(x is not None
                           and x.strip().lower()
                           in ("ascend", "descend")
                           for x in flags):
                    return prev(it, a)
                directions = [x.strip().lower() == "descend"
                              for x in flags]
                directions_cell = True
            elif type(arg) is _nd and column is None:
                if arg.dtype.kind not in "fiub":
                    return prev(it, a)
                column = [float(x)
                          for x in arg.ravel(order="F")]
            else:
                return prev(it, a)
            i += 1
        ncols = v.shape[1]
        if column is None:
            cols = list(range(1, ncols + 1))
            signs = [False] * ncols
        else:
            cols, signs = [], []
            for c in column:
                if not _isfinite(c) or c != int(c) or c == 0 \
                        or abs(c) > ncols:
                    return prev(it, a)
                cols.append(abs(int(c)))
                signs.append(c < 0)
        if directions is not None:
            if any(signs):
                return prev(it, a)
            if directions_cell:
                if len(directions) != len(cols):
                    return prev(it, a)
                signs = directions
            elif len(directions) == 1:
                signs = directions * len(cols)
            elif len(directions) == len(cols):
                signs = directions
            else:
                return prev(it, a)
        if cols and v.dtype.kind != "c" and comparison != "abs":
            # Step 1090 seated the durable native row-sort in the
            # core (_sortrows_numeric_order in mr.py); real input
            # under 'auto'/'real' goes there, and this wrapper now
            # only carries complex and ComparisonMethod 'abs'.
            return prev(it, a)
        if not cols:
            order = np.arange(v.shape[0])
        else:
            # Keys least significant first for np.lexsort:
            # last sorted column first, and within a column
            # tie, then primary, then the missing group.
            keys = []
            kind = v.dtype.kind
            for c, descend in reversed(list(zip(cols, signs))):
                col = v[:, c - 1]
                if kind == "c":
                    z = col.astype(np.complex128, copy=False)
                    nanmask = np.isnan(z.real) \
                        | np.isnan(z.imag)
                    if comparison == "real":
                        primary, tie = z.real, z.imag
                    else:  # 'abs', and 'auto' on complex
                        primary = np.abs(z)
                        tie = np.angle(z)
                        tie = np.where(tie == -np.pi, np.pi, tie)
                else:
                    x = col.astype(np.float64, copy=False)
                    nanmask = np.isnan(x) if kind == "f" \
                        else None
                    if comparison == "abs":
                        primary = np.abs(x)
                        tie = np.where(x < 0, np.pi, 0.0)
                    else:  # 'real', and 'auto' on real
                        primary, tie = x, None
                if nanmask is not None and nanmask.any():
                    # Missing class: group pinned by placement,
                    # primary/tie zeroed so later columns break
                    # ties among missing rows, as the core's
                    # successive stable passes leave them.
                    primary = np.where(nanmask, 0.0, primary)
                    if tie is not None:
                        tie = np.where(nanmask, 0.0, tie)
                    if descend:
                        primary = -primary
                        if tie is not None:
                            tie = -tie
                    first = missing == "first" or (
                        missing == "auto" and descend)
                    if tie is not None:
                        keys.append(tie)
                    keys.append(primary)
                    keys.append(np.where(
                        nanmask, 0 if first else 1,
                        1 if first else 0))
                else:
                    if descend:
                        primary = -primary
                        if tie is not None:
                            tie = -tie
                    if tie is not None:
                        keys.append(tie)
                    keys.append(primary)
            order = np.lexsort(tuple(keys))
        result = v[order]
        index = (order.astype(np.float64) + 1.0).reshape(-1, 1)
        return _multi_out(it, [result, index])

    sortrows_fast._speed1068 = True
    PATCHED.update({"sortrows": sortrows_fast})
    _mr.BUILTINS["sortrows"] = sortrows_fast
    _mr._speed1068_originals = ORIGINALS
    _mr._speed1068_patched = PATCHED
    return {}
