"""Step 1022 (speed lane): medium-fft dispatch, pocketfft direct.

Step 1017 seated a direct pocketfft c2c fast path for one-argument
fft under 2048 elements and left the n=1024 builtin at 0.0186 ms
against NumPy's 0.0142 same-run (1.31x); the remainder there is
the _snap_tiny scan (a product decision, not taken here) and the
interpreter call path in mr.py (lane 1's file, not touched here).

Above 2048 elements the core path is single-threaded until the
65536-element workers threshold in mr._fft_workers: scipy.fft.rfft
(real input) plus conjugate-mirror expansion, or scipy.fft.fft
(complex), then the same snap. Profiled this step (interleaved
medians, wall clock, loaded machine; notes/bench/speed1022-fa.md):
the scipy.fft Python wrapper and core dispatch checks cost
roughly 0.008-0.013 ms per call at these sizes, which is most of
the gap to NumPy at 64x64 (builtin 0.045-0.068 ms across runs
against NumPy 0.026) and a visible slice at 1x4096 and 1024x8.
Rejected by measurement this step: threaded snap (1.03 ms against
0.57 single-threaded on the 1024x200 output, pool overhead plus
contention), preallocated abs/mask buffers (0.61 against 0.57),
float32 abs scan (0.81), BLAS idamax for the snap scale (the pass
alone 0.56-1.19 ms), a min-first snap skip (1.15 against 0.79 on
random spectra; the extra reduction costs more than the compare
and copyto it saves under load), and c2c with nthreads for the
batched matrix (1.44-1.58 ms against the builtin's 1.23-1.34 at
1024x200, where the core workers path already matches or beats
NumPy). The batched form is therefore left to the core.

This module extends 1017's narrow form upward: one argument,
2-D float64/complex128, 2048 <= size < 65536 (below the workers
threshold, so nothing threaded is displaced), dtype checked by
identity against the interned dtype objects -- a non-identical
dtype such as big-endian delegates. Real input calls pocketfft
r2c directly and expands the half spectrum by conjugate mirror,
exactly the core's _rfft_expand construction; complex input
calls c2c directly. Output is bit-identical to the captured
predecessor fft on every probed form (real/complex, row/column/
matrix, odd and prime lengths, strided and Fortran-ordered
inputs; guard test tests/core/test_speed1022.py). r2c/c2c are
private scipy APIs, so they are probed lazily on first use --
never at register() time, keeping cold start untouched --
against known DFTs; any import failure, signature drift or
wrong probe answer disables the path permanently and delegates
to the predecessor fft. Everything outside the narrow form
(smaller, larger, other dtypes, extra arguments, ifft) delegates
untouched. Load order is by basename, so ext_speed1012 and
ext_speed1017 register first and are captured here as the
delegation target; no new name is registered and help, arity
and contract are unchanged.
"""

ORIGINALS = {}


def register(H):
    np = H["np"]
    import mr as _mr

    if getattr(_mr.BUILTINS["fft"], "_speed1022", False):
        return {}
    prev_fft = _mr.BUILTINS["fft"]
    snap = _mr._snap_tiny
    ORIGINALS["fft"] = prev_fft

    _pp = [None]  # None = unprobed, False = unavailable, else module

    def _probe():
        try:
            from scipy.fft._pocketfft import pypocketfft
            r2c, c2c = pypocketfft.r2c, pypocketfft.c2c
            half = r2c(np.array([[1.0, 0.0, 0.0, 0.0]]), (1,),
                       True, 0)
            odd = r2c(np.array([[1.0, 0.0, 0.0]]), (1,), True, 0)
            pair = c2c(np.array([[1j, 0j]]), (1,), True, 0)
            if not (np.array_equal(half, np.ones((1, 3),
                                                 dtype=complex))
                    and np.array_equal(odd, np.ones((1, 2),
                                                    dtype=complex))
                    and np.array_equal(pair,
                                       np.array([[1j, 1j]]))):
                return False
            return pypocketfft
        except Exception:
            return False

    def fft_medium(it, a, _snap=snap, _prev=prev_fft,
                   _nd=np.ndarray, _f64=np.dtype(np.float64),
                   _c128=np.dtype(np.complex128),
                   _ax0=(0,), _ax1=(1,), _empty=np.empty,
                   _conj=np.conj, _complex=complex):
        if len(a) == 1:
            arr = a[0]
            if (type(arr) is _nd and arr.ndim == 2
                    and 2048 <= arr.size < 65536
                    and (arr.dtype is _f64
                         or arr.dtype is _c128)):
                pp = _pp[0]
                if pp is None:
                    pp = _pp[0] = _probe()
                if pp:
                    rows, cols = arr.shape
                    if rows == 1:
                        axis, ax = _ax1, 1
                    else:
                        axis, ax = _ax0, 0
                    if arr.dtype is _c128:
                        return _snap(pp.c2c(arr, axis, True, 0))
                    half = pp.r2c(arr, axis, True, 0)
                    n = arr.shape[ax]
                    keep = half.shape[ax]
                    out = _empty(arr.shape, dtype=_complex)
                    if ax == 0:
                        out[:keep] = half
                        if keep < n:
                            out[keep:] = _conj(
                                half[n - keep:0:-1])
                    else:
                        out[:, :keep] = half
                        if keep < n:
                            out[:, keep:] = _conj(
                                half[:, n - keep:0:-1])
                    return _snap(out)
        return _prev(it, a)

    fft_medium._speed1022 = True
    _mr.BUILTINS["fft"] = fft_medium
    _mr._speed1022_originals = ORIGINALS
    return {}
