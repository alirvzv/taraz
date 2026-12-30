"""Step 1079 (speed lane): single-output sort delegation.

Measured gap (step 1076 re-measure,
notes/COMPETITOR-REMEASURE-2026-12-29h-fa.md): sort of a
1M uniform vector took 0.2127 s CPU in Taraz against
0.0144 s for NumPy np.sort (14.8x), while Taraz was already
0.93x Octave. The cost is in mr.py's _sort_builtin fast
path: even when one output is requested it computes a
stable argsort (timsort, ~0.21 s at 1M), gathers through
take_along_axis and materialises the float index matrix,
then _multi_out discards the indices. The values alone
need none of that: np.sort is 0.0139 s on the same data.

This module patches one Interpreter method (the
ext_speed1058/1063/1074 precedent; mr.py itself is not
touched, Lane 1 owns it): _call_named is wrapped so a
single-output sort call on a large exact numeric ndarray
is answered directly, and everything else delegates whole
to the captured predecessor. Patching BUILTINS["sort"]
instead would not survive the lazy registry: ext_compat262
and ext_compat289 own the sort chain after this module in
load order, and the final owner's lazy install replaces
any wrapper seated here, while an Interpreter patch is a
side-effect preload that stays seated. The wrapper first
replicates _call_named's own shadowing checks (nested
function, frame locals, class, current-class static
method, user function, import, plain file on the path --
the ClassObject method case cannot arise, the argument is
an exact ndarray), so a user sort still wins exactly as
before; only a call that would reach the builtin is taken.

Taken, with MATLAB semantics kept exact:
- real float/integer/logical arrays, any shape, dim
  argument or MATLAB's default first non-singleton dim,
  'ascend'/'descend', 'MissingPlacement' auto/first/last,
  'ComparisonMethod' auto/real. Ascending is np.sort
  (NumPy puts NaN last, MATLAB's auto/last placement);
  descending float is -np.sort(-A) (NaN stays last, then
  a stable partition moves NaNs to the front for auto/
  first placement; ascending 'first' partitions likewise).
  Integer/logical descending flips the ascending sort and
  copies. Dtype and MATLAB shape (trailing singletons
  trimmed) are preserved; the input is never mutated.
- complex vectors (one slice along the sort dim) with
  'ComparisonMethod' auto/abs and auto missing placement:
  argsort by magnitude, then each equal-magnitude group
  (usually none) is ordered by phase in (-pi, pi] with
  original index as the final tiebreak, so identical
  magnitude+phase values keep input order in both
  directions, as MATLAB's stable sort requires.

Delegated whole to the predecessor, so its exact result
or error stands: two-output [B, I] = sort(...) (the
indices path stays as it was, correct and slower), small
arrays (below _MIN_SIZE the general path is already
cheap and the wrapper adds no shadow-check overhead to
ordinary calls), char/string/cell/table/sparse/categorical
and every non-ndarray input, complex matrices and complex
with NaN or 'ComparisonMethod' 'real', real
'ComparisonMethod' 'abs', dim past the last dimension,
unrecognised option shapes (StringArray flags, bad dim,
unknown flag -- the predecessor raises its exact error),
and float arrays holding both +0 and -0: MATLAB sort is
stable and -0 == +0, so their relative order is input
order, which np.sort's unstable default does not
guarantee (measured: random signbit positions scramble);
those delegate to the stable-argsort path. One documented
deviation beyond MATLAB's documented contract: NaN
payload bits are not preserved (np.sort canonicalises
them); NaN values and placement are exact.

TARAZ_NO_SPEED1079=1 disables the patch entirely. The
captured predecessor and the seated wrapper are exposed as
mr._speed1079_originals / mr._speed1079_patched so
notes/bench/sort1079.py can interleave pre/post arms in
one process by swapping the one method on the class. The
durable fix belongs in mr.py (_sort_builtin there, taking
the requested-output count into account); this module then
becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}
PATCHED = {}

# Below this many elements the general path (stable argsort
# plus index materialisation) costs well under a
# millisecond and the shadow checks are not worth paying on
# every sort call; the measured gap is at 1M.
_MIN_SIZE = 4096


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1079") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._call_named, "_speed1079", False):
        return {}
    prev_call = interp._call_named
    ORIGINALS.update({"_call_named": prev_call})
    _matlab_shape = _mr._matlab_shape
    _trim_nd = _mr._trim_nd

    def _parse_options(args):
        """(dim, descend, missing, comparison) for the option
        shapes taken here, else None to delegate. Mirrors
        _sort_options for plain-str flags and a 1x1 numeric
        dim; anything else (StringArray flags, repeated dim,
        unknown flag, bad values) delegates so the general
        path raises its exact error."""
        dim, descend, missing, comparison = None, False, \
            "auto", "auto"
        i = 0
        while i < len(args):
            arg = args[i]
            if type(arg) is str:
                flag = arg.strip().lower()
                if flag in ("ascend", "descend"):
                    descend = flag == "descend"
                elif flag in ("missingplacement",
                              "comparisonmethod"):
                    if i + 1 >= len(args) \
                            or type(args[i + 1]) is not str:
                        return None
                    value = args[i + 1].strip().lower()
                    if flag == "missingplacement":
                        if value not in ("auto", "first",
                                         "last"):
                            return None
                        missing = value
                    else:
                        if value not in ("auto", "real",
                                         "abs"):
                            return None
                        comparison = value
                    i += 1
                else:
                    return None
            elif dim is None and type(arg) is np.ndarray \
                    and arg.size == 1 \
                    and arg.dtype.kind in "fiub":
                value = float(arg.item())
                if not np.isfinite(value) \
                        or value != int(value) or value < 1:
                    return None
                dim = int(value)
            else:
                return None
            i += 1
        return dim, descend, missing, comparison

    def _shadowed(self):
        # _call_named's own resolution order, minus the
        # ClassObject method case (exact ndarray argument).
        if self._find_nested("sort") is not None:
            return True
        if self._frames:
            if self._frames[-1].get("locals", {}).get(
                    "sort") is not None:
                return True
            cur = self._current_class()
            if cur is not None and "sort" in cur.methods \
                    and cur.methods["sort"].static:
                return True
        if "sort" in self.classes \
                or "sort" in self.functions:
            return True
        if self._resolve_import("sort") is not None:
            return True
        return self._find_plain_cached("sort") is not None

    def _nan_first(out, axis):
        order = np.argsort(~np.isnan(out), axis=axis,
                           kind="stable")
        return np.take_along_axis(out, order, axis=axis)

    def _sort_real(arr, axis, descend, missing):
        if arr.dtype.kind == "f":
            if np.any(arr == 0):
                signbits = np.signbit(arr[arr == 0])
                if signbits.any() and not signbits.all():
                    return None  # mixed +0/-0: delegate
            if descend:
                out = -np.sort(-arr, axis=axis)
                if missing in ("auto", "first") \
                        and np.isnan(arr).any():
                    out = _nan_first(out, axis)
            else:
                out = np.sort(arr, axis=axis)
                if missing == "first" \
                        and np.isnan(arr).any():
                    out = _nan_first(out, axis)
            return out
        out = np.sort(arr, axis=axis)
        if descend:
            out = np.flip(out, axis=axis).copy()
        return out

    def _sort_complex(flat, descend):
        # hypot, not np.abs: the general path orders by
        # Python abs(z) (C hypot), and np.abs differs from
        # it by an ulp on ~30% of equal-magnitude values,
        # which would reorder magnitude ties.
        mag = np.hypot(flat.real, flat.imag)
        ang = np.angle(flat)
        ang[ang == -np.pi] = np.pi
        order = np.argsort(-mag if descend else mag)
        sorted_mag = mag[order]
        bounds = np.flatnonzero(np.concatenate((
            [True], sorted_mag[1:] != sorted_mag[:-1],
            [True])))
        sizes = np.diff(bounds)
        for group in np.flatnonzero(sizes > 1):
            start, end = bounds[group], bounds[group + 1]
            members = np.sort(order[start:end])
            key = -ang[members] if descend else ang[members]
            order[start:end] = members[
                np.argsort(key, kind="stable")]
        return flat[order]

    def call_named(self, name, args, requested=1):
        if name != "sort" or not args \
                or not isinstance(requested, int) \
                or requested > 1 \
                or self._nout_stack[-1] > 1:
            return prev_call(self, name, args, requested)
        v = args[0]
        if type(v) is not np.ndarray \
                or v.size < _MIN_SIZE \
                or v.dtype.kind not in "fiubc":
            return prev_call(self, name, args, requested)
        options = _parse_options(args[1:])
        if options is None:
            return prev_call(self, name, args, requested)
        dim, descend, missing, comparison = options
        shape = _matlab_shape(v.shape)
        arr = v.reshape(shape)
        if dim is None:
            dim = next((i + 1 for i, d in enumerate(shape)
                        if d != 1), 1)
        if dim > len(shape) or _shadowed(self):
            return prev_call(self, name, args, requested)
        axis = dim - 1
        if arr.dtype.kind == "c":
            if comparison == "real" or missing != "auto" \
                    or arr.size != arr.shape[axis] \
                    or np.isnan(arr).any():
                return prev_call(self, name, args, requested)
            result = _sort_complex(
                arr.ravel(), descend).reshape(shape)
        else:
            if comparison == "abs":
                return prev_call(self, name, args, requested)
            result = _sort_real(arr, axis, descend, missing)
            if result is None:
                return prev_call(self, name, args, requested)
        return _trim_nd(result)

    call_named._speed1079 = True
    PATCHED.update({"_call_named": call_named})
    interp._call_named = call_named
    _mr._speed1079_originals = ORIGINALS
    _mr._speed1079_patched = PATCHED
    return {}
