"""Step 1017 (speed lane): small-fft dispatch, second cut.

Step 1012 left the n=1024 builtin at 0.0241 ms against NumPy's
0.0146 same-run (1.65x), the remainder being the _snap_tiny scan
itself, whose removal is a product decision not taken here.
Profiled this step (interleaved medians, process_time, row
sin(1:1024), loaded machine; notes/bench/speed1017-fa.md): of the
~0.024 ms, snap is ~0.0095 (abs 1.3 us, max 2.1, compare 1.7,
copyto-where 1.9, plus np.isfinite 0.8 and reshape/view/flags
~0.8), the scipy.fft wrapper layer above pocketfft is ~0.0034
(scipy.fft.fft 0.0130 vs the pocketfft c2c it wraps 0.0096), and
the 1012 fast-path checks ~0.0006 (the per-call dtype tuple
construction alone 0.39 us). Raw NumPy fft is 0.0142: the engine
path without snap is already faster than NumPy; snap is the
whole remaining gap and more.

This module seats two replacements on top of step 1012's (load
order is by basename, so ext_speed1012 registers first and is
captured here as the delegation target), registers no new name,
and changes no output bit on the fast path:

1. _snap_tiny with bound locals (default-arg binding for np.abs /
   np.copyto / float64 / inf), the float view taken directly
   (z.view(float64), no reshape(-1) round trip on the C-contiguous
   path), and the finite test as comparisons (m == 0, m != m,
   m == inf; m is a max of absolute values, so -inf cannot occur)
   instead of an np.isfinite ufunc call. Same four passes, same
   threshold, same -0.0 normalisation; bit-identical to the 1012
   snap, including its documented sqrt(2) tolerance band against
   the core original. Non-contiguous output delegates to the 1012
   snap (which delegates to the core). Rejected by measurement:
   preallocated abs buffer via threading.local (0.0099 vs 0.0090
   ms, confirming step 1012), putmask (0.0096), bool multiply
   (4.3 us for the pass alone, and it would write -0.0), BLAS
   idamax / norm-inf for the scale (2.8 / 4.9 us and the abs array
   is still needed for the mask), early exit on the component
   minimum (the sin spectrum's minimum component is 0, so the
   exit never fires and the extra reduction is pure cost).

2. The fft fast path (same narrow form as 1012: one argument,
   2-D float64/complex128 under 2048 elements, dtype checked by
   identity against the interned dtype objects -- a non-identical
   dtype such as big-endian delegates) calls pocketfft's c2c
   directly, skipping the scipy.fft Python wrapper. c2c is a
   private scipy API, so it is probed lazily on first use --
   never at register() time, keeping cold start untouched --
   against two known DFTs; any import failure, signature drift
   or wrong probe answer disables it permanently and the path
   delegates to the 1012 fft. Verified bit-identical to
   scipy.fft.fft on real/complex, row/column/matrix, odd and
   prime lengths, strided and Fortran-ordered inputs. Everything
   outside the narrow form delegates to the 1012 fft untouched.

Measured after (same script, interleaved, medians; see the note
for the session numbers): the remaining gap is the snap scan,
owned by the product decision step 1012 already flagged; the
next dispatch cost above the builtin is the interpreter's own
call path in mr.py, measured in the note and not touched here.
"""

ORIGINALS = {}


def register(H):
    np = H["np"]
    import mr as _mr

    if getattr(_mr._snap_tiny, "_speed1017", False):
        return {}
    prev_snap = _mr._snap_tiny
    prev_fft = _mr.BUILTINS["fft"]
    ORIGINALS["snap"] = prev_snap
    ORIGINALS["fft"] = prev_fft

    def snap_tiny(z, _abs=np.abs, _copyto=np.copyto,
                  _f64=np.float64, _inf=float("inf"),
                  _prev=prev_snap):
        if z.size == 0:
            return z
        if z.flags.c_contiguous:
            v = z.view(_f64)
        elif z.flags.f_contiguous:
            v = z.T.reshape(-1).view(_f64)
        else:
            return _prev(z)
        av = _abs(v)
        m = av.max()
        if m == 0.0 or m != m or m == _inf:
            _copyto(v, 0.0, where=v == 0.0)
            return z
        _copyto(v, 0.0, where=av <= 1e-12 * m)
        return z

    snap_tiny._speed1017 = True
    _mr._snap_tiny = snap_tiny

    _c2c = [None]  # None = unprobed, False = unavailable, else c2c

    def _probe_c2c():
        try:
            from scipy.fft._pocketfft import pypocketfft
            c2c = pypocketfft.c2c
            ones = c2c(np.array([[1.0, 0.0, 0.0, 0.0]]), (1,),
                       True, 0)
            pair = c2c(np.array([[1j, 0j]]), (1,), True, 0)
            if not (np.array_equal(ones, np.ones((1, 4),
                                                 dtype=complex))
                    and np.array_equal(pair,
                                       np.array([[1j, 1j]]))):
                return False
            return c2c
        except Exception:
            return False

    def fft_fast(it, a, _snap=snap_tiny, _prev=prev_fft,
                 _nd=np.ndarray, _f64=np.dtype(np.float64),
                 _c128=np.dtype(np.complex128),
                 _ax0=(0,), _ax1=(1,)):
        if len(a) == 1:
            arr = a[0]
            if (type(arr) is _nd and arr.ndim == 2
                    and 0 < arr.size < 2048
                    and (arr.dtype is _f64
                         or arr.dtype is _c128)):
                c2c = _c2c[0]
                if c2c is None:
                    c2c = _c2c[0] = _probe_c2c()
                if c2c:
                    axis = _ax1 if arr.shape[0] == 1 < arr.shape[1] \
                        else _ax0
                    return _snap(c2c(arr, axis, True, 0))
        return _prev(it, a)

    fft_fast._speed1017 = True
    _mr.BUILTINS["fft"] = fft_fast
    _mr._speed1017_originals = ORIGINALS
    return {}
