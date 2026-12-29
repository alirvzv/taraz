"""Step 1052 (speed lane): small-fft dispatch, redundant-length
forms.

Re-measured this step (interleaved medians, process_time, row
sin(1:n); notes/aot/aot1052-fa.md): the one-argument builtin
already beats the NumPy engine call it wraps -- pocketfft c2c
direct (step 1017) is 0.0022 ms at n=64 against NumPy fft's
0.0028, and 0.0099 against 0.0148 at n=1024 -- so the whole
remaining gap to NumPy (builtin 0.0093 / 0.0118 / 0.0198 ms at
n=64 / 256 / 1024 against NumPy 0.0028 / 0.0052 / 0.0144) is
_snap_tiny, the zeroing of numerically-tiny components that
MATLAB-style display semantics require and NumPy does not do.
Snap variants measured and rejected this step: np.where form,
bool multiply, heaviside fuse, mask assignment, r2c + mirror
for real input, a Python-loop snap, and a unified one-layer
wrapper over steps 1017+1022 -- none beat the seated snap
(bit-exactness held for all; numbers in the note). Removing
snap is a product decision, not a dispatch cut, and is not
taken here.

What dispatch remained is the redundant-length argument forms,
which steps 1012/1017/1022/1027 never fast-pathed because
their narrow form is one argument: fft(x, n) with n equal to
the transform length, fft(x, [], dim), fft(x, n, dim),
ifft(x, n), fft2(x, m, n) / ifft2 with m, n equal to the
shape, fftn(x, siz) / ifftn with siz equal to the shape. All
of them delegate through every seated layer into the core
builtin and pay the scipy.fft Python wrapper plus the core
argument machinery: measured fft(x, n) 0.0200 ms at n=64
against fft(x) 0.0093 (2.15x), 0.0301 against 0.0198 at
n=1024; ifft(x, n) 0.0310 against ifft(x) 0.0162 at n=64;
fft2(x, 1, n) 0.0265 against fft2(x) 0.0097. These are the
forms real scripts write (fft(x, length(x)), fft(x, NFFT)
with NFFT == length(x), fft2(x, m, n) size guards).

This module seats one wrapper per name on top of the captured
predecessors (load order is by basename, so steps
1012/1017/1022/1027 register first), registers no new name,
and changes no output bit: when the length arguments are
provably redundant it calls the predecessor with the single
argument, which is exactly the transform the core computes
for the redundant form (the core's _fft_pad returns the input
unchanged at equal shape and the same engine path runs; the
guard test pins bit-equality against the predecessor called
with the original arguments). Everything else delegates
untouched, so errors and edge semantics stay the core's:

- fft/ifft: two or three arguments, 2-D float64/complex128
  by dtype identity, non-empty. The length is [] or a 1x1
  float64/int64 scalar equal to the length along the
  transform dimension; an explicit dim is [] or a 1x1 scalar
  naming the first non-singleton dimension (dim naming the
  other dimension transforms a different axis than the
  one-argument form and delegates, as does a 'symmetric' /
  'nonsymmetric' flag, a complex or non-scalar length, and
  any other dtype or shape).
- fft2/ifft2: m and n each [] or a 1x1 scalar equal to the
  row / column count.
- fftn/ifftn: siz a two-entry float64/int64 vector equal to
  the shape.

TARAZ_NO_SPEED1052=1 disables the patch entirely, so the same
benchmark script can measure pre/post in fresh subprocesses;
the bench in notes/bench/speed1052.py instead interleaves
the captured predecessors against the seated wrappers in one
process. The durable fix belongs in mr.py's fft builtins
(fast-path the redundant forms there); this module then
becomes a no-op and can be deleted.
"""

import os

ORIGINALS = {}

_NAMES = ("fft", "ifft", "fft2", "ifft2", "fftn", "ifftn")


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1052") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    if getattr(_mr.BUILTINS["fft"], "_speed1052", False):
        return {}
    prev = {name: _mr.BUILTINS[name] for name in _NAMES}
    ORIGINALS.update(prev)

    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _c128 = np.dtype(np.complex128)
    _i64 = np.dtype(np.int64)

    # The checks are inlined in each wrapper (no helper call
    # on the fast path): [] keeps the default length in the
    # core; a 1x1 float64/int64 scalar equal to the target is
    # the redundant form. Anything else (complex, logical,
    # non-scalar, other dtype) delegates so the core's
    # validation and errors stand.
    def _make_1d(name):
        prev_fn = prev[name]

        def run(it, a, _prev=prev_fn, _nd=_nd, _f64=_f64,
                _c128=_c128, _i64=_i64):
            if len(a) == 2 or len(a) == 3:
                arr = a[0]
                if (type(arr) is _nd and arr.ndim == 2
                        and arr.size > 0
                        and (arr.dtype is _f64
                             or arr.dtype is _c128)):
                    rows, cols = arr.shape
                    # First non-singleton dimension, 1-based:
                    # the dimension the one-argument form
                    # transforms. An explicit dim naming the
                    # other axis is a different transform and
                    # delegates (the 1x1 case transforms a
                    # length-1 axis either way, same result).
                    dim = 2 if rows == 1 < cols else 1
                    if len(a) == 3:
                        d = a[2]
                        if not (type(d) is _nd and (
                                d.size == 0 or (
                                    d.ndim == 2 and d.size == 1
                                    and (d.dtype is _f64
                                         or d.dtype is _i64)
                                    and (d[0, 0] == dim or (
                                        rows == 1 and cols == 1
                                        and d[0, 0]
                                        == 3 - dim))))):
                            return _prev(it, a)
                    v = a[1]
                    if type(v) is _nd and (
                            v.size == 0 or (
                                v.ndim == 2 and v.size == 1
                                and (v.dtype is _f64
                                     or v.dtype is _i64)
                                and v[0, 0] == (cols if dim == 2
                                                else rows))):
                        return _prev(it, [arr])
            return _prev(it, a)

        run._speed1052 = True
        return run

    def _make_2d(name):
        prev_fn = prev[name]

        def run(it, a, _prev=prev_fn, _nd=_nd, _f64=_f64,
                _c128=_c128, _i64=_i64):
            if len(a) == 2 or len(a) == 3:
                arr = a[0]
                if (type(arr) is _nd and arr.ndim == 2
                        and arr.size > 0
                        and (arr.dtype is _f64
                             or arr.dtype is _c128)):
                    m = a[1]
                    if type(m) is _nd and (
                            m.size == 0 or (
                                m.ndim == 2 and m.size == 1
                                and (m.dtype is _f64
                                     or m.dtype is _i64)
                                and m[0, 0] == arr.shape[0])):
                        if len(a) == 2:
                            return _prev(it, [arr])
                        v = a[2]
                        if type(v) is _nd and (
                                v.size == 0 or (
                                    v.ndim == 2 and v.size == 1
                                    and (v.dtype is _f64
                                         or v.dtype is _i64)
                                    and v[0, 0] == arr.shape[1])):
                            return _prev(it, [arr])
            return _prev(it, a)

        run._speed1052 = True
        return run

    def _make_nd(name):
        prev_fn = prev[name]

        def run(it, a, _prev=prev_fn, _nd=_nd, _f64=_f64,
                _c128=_c128, _i64=_i64):
            if len(a) == 2:
                arr, siz = a
                if (type(arr) is _nd and arr.ndim == 2
                        and arr.size > 0
                        and (arr.dtype is _f64
                             or arr.dtype is _c128)
                        and type(siz) is _nd
                        and siz.size == 2 and siz.ndim == 2
                        and (siz.dtype is _f64
                             or siz.dtype is _i64)
                        and min(siz.shape) == 1
                        and siz.flat[0] == arr.shape[0]
                        and siz.flat[1] == arr.shape[1]):
                    return _prev(it, [arr])
            return _prev(it, a)

        run._speed1052 = True
        return run

    _mr.BUILTINS["fft"] = _make_1d("fft")
    _mr.BUILTINS["ifft"] = _make_1d("ifft")
    _mr.BUILTINS["fft2"] = _make_2d("fft2")
    _mr.BUILTINS["ifft2"] = _make_2d("ifft2")
    _mr.BUILTINS["fftn"] = _make_nd("fftn")
    _mr.BUILTINS["ifftn"] = _make_nd("ifftn")
    _mr._speed1052_originals = ORIGINALS
    return {}
