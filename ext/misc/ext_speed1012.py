"""Step 1012 (speed lane): small-fft dispatch overhead.

Measured decomposition (2026-12-29, notes/FRICTION-MEASURE and
notes/COMPETITOR-STARTUP, re-measured this step, interleaved
medians, process_time, n=1024 row sin(1:1024)): the builtin cost
0.0312 ms/call against NumPy's 0.0140, of which _snap_tiny alone
was 0.0134 -- as much as the transform. The original snap pays a
complex abs (a sqrt per element) to get max|z|, then a second abs
over the interleaved float view, a comparison and a masked copy:
five passes. This module installs, from register(), two narrow
replacements and registers no new name (the loader only lets
ext_compat* redefine a builtin through the registry, so the
replacement is seated directly and documented here; help text and
arity stay the core's, the contract is unchanged):

1. A faster _snap_tiny for contiguous output: one abs over the
   float view, its max, one comparison, one masked copy -- four
   passes, no sqrt. The tolerance is 1e-12 times the largest
   component magnitude instead of 1e-12 times the largest modulus;
   the two differ by a factor of at most sqrt(2), so a component
   in the band (1e-12*m, sqrt(2)*1e-12*m] that the original would
   zero may survive here. That band is the explicit tolerance of
   this step, pinned in tests/core/test_speed1012.py; every other
   value, including -0.0 normalisation on zero/non-finite output,
   is bit-identical. Non-contiguous output delegates to the
   original. Because _snap_tiny is the shared helper, fft, ifft,
   fft2, fftn and their inverses all take the faster snap.

2. A fast path for the common fft call -- one argument, a 2-D
   float64/complex128 array under 2048 elements -- straight to the
   same engine mr._fft_engine() selects, along the first
   non-singleton dimension, then the fast snap. Everything else
   (n, dim, empty, logical, large input with its rfft/workers
   path, wrong arity or type) delegates to the captured original
   builtin untouched, so errors and edge semantics are the core's.

Measured after (same script, interleaved, medians of 11 rounds
x 2000 calls): snap 0.0143 -> 0.0103 ms (-28%), fft builtin
0.0287 -> 0.0241 ms at n=1024 (-16%); NumPy same run 0.0146,
so the ratio narrows 1.97x -> 1.65x. The remaining gap is the snap
itself, which MATLAB does not do; removing it would change
displayed values and is not done here. See
notes/bench/speed1012-fa.md.
"""

ORIGINALS = {}


def register(H):
    np = H["np"]
    import mr as _mr

    if getattr(_mr._snap_tiny, "_speed1012", False):
        return {}
    orig_snap = _mr._snap_tiny
    orig_fft = _mr.BUILTINS["fft"]
    ORIGINALS["snap"] = orig_snap
    ORIGINALS["fft"] = orig_fft

    def snap_tiny(z):
        if z.size == 0:
            return z
        if z.flags.c_contiguous:
            v = z.reshape(-1).view(np.float64)
        elif z.flags.f_contiguous:
            v = z.T.reshape(-1).view(np.float64)
        else:
            return orig_snap(z)
        av = np.abs(v)
        m = av.max()
        if m == 0 or not np.isfinite(m):
            np.copyto(v, 0.0, where=v == 0.0)
            return z
        np.copyto(v, 0.0, where=av <= 1e-12 * m)
        return z

    snap_tiny._speed1012 = True
    _mr._snap_tiny = snap_tiny

    _engine_fft = []

    def fft_fast(it, a):
        if len(a) == 1:
            arr = a[0]
            if (type(arr) is np.ndarray and arr.ndim == 2
                    and 0 < arr.size < 2048
                    and arr.dtype in (np.dtype(np.float64),
                                      np.dtype(np.complex128))):
                if not _engine_fft:
                    _engine_fft.append(_mr._fft_engine().fft)
                axis = 1 if arr.shape[0] == 1 < arr.shape[1] else 0
                return snap_tiny(_engine_fft[0](arr, axis=axis))
        return orig_fft(it, a)

    fft_fast._speed1012 = True
    _mr.BUILTINS["fft"] = fft_fast
    _mr._speed1012_originals = ORIGINALS
    return {}
