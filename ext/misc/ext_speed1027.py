"""Step 1027 (speed lane): ifft/fft2-family dispatch, pocketfft direct.

Steps 1017/1022 seated direct pocketfft paths for one-argument
fft (small and medium) and left its siblings paying the scipy.fft
Python wrapper plus the core dispatch checks on every call:
ifft, ifft2, ifftn, fft2 and fftn, one argument, below the
65536-element workers threshold. Step 1022's note named ifft as
the remaining owner of that layer. Profiled this step (loaded
machine, sequential medians; the interleaved same-script numbers
are in notes/bench/speed1027-fa.md): the wrapper and core checks
are the same ~0.008-0.013 ms slice 1022 measured, and the ifft
finish in the core additionally scans abs(imag) and abs(real) in
two allocating passes, then rescans in _snap_tiny (complex
output) or _fft_real (real output).

This module wraps the five siblings in the same narrow form as
1017/1022 -- one argument, 2-D float64/complex128 by dtype
identity, 0 < size < 65536 -- and delegates everything else
untouched:

- fft2/fftn: complex input, and real input under 2048 elements,
  call pocketfft c2c over axes (0, 1) directly, which is what
  scipy.fft.fft2 wraps. Real input at 2048+ elements calls r2c
  over (0, 1) and expands the half spectrum by conjugate mirror,
  exactly the core's rfft2 + _rfft_expand construction, but the
  mirror block is assigned in two conj-slice writes (row 0, then
  rows 1.. reading source rows m-1..1) instead of the core's
  flip + roll temporaries. Then the captured _snap_tiny.
- ifft: c2c inverse (inorm=2, divide by N) along the first
  non-singleton axis, bit-identical to scipy.fft.ifft.
- ifft2/ifftn: c2c inverse over axes (0, 1), bit-identical to
  scipy.fft.ifft2.
- The inverse finish replicates _fft_finish_inverse +
  _fft_real/_snap_tiny bit for bit from one shared abs scan of
  the interleaved float view: real_max/imag_max are the strided
  maxima of that scan, the real-output test keeps the core's
  1e-12 * max(1, comp) threshold, the real branch snaps with
  1e-12 * real_max exactly as _fft_real, and the complex branch
  is the 1017 snap with m = comp = av.max() reusing the scan.
  Non-finite maxima delegate to the predecessor, preserving the
  core's exact Hermitian-test fallback for Inf/NaN inputs; a
  non-C-contiguous transform output (never observed from
  pocketfft) delegates likewise.

c2c/r2c are private scipy APIs, probed lazily on first use --
never at register() time, keeping cold start untouched --
against known DFTs including the inverse normalization; any
import failure, signature drift or wrong probe answer disables
the path permanently and delegates. Load order is by basename,
so ext_speed1012/1017/1022 register first and are captured here
as delegation targets; no new name is registered and help,
arity and contract are unchanged. Output is bit-identical to
the captured predecessors on every probed form (guard test
tests/core/test_speed1027.py).
"""

ORIGINALS = {}


def register(H):
    np = H["np"]
    import mr as _mr

    if getattr(_mr.BUILTINS["ifft"], "_speed1027", False):
        return {}
    snap = _mr._snap_tiny
    prev = {name: _mr.BUILTINS[name]
            for name in ("fft2", "ifft", "ifft2", "fftn", "ifftn")}
    ORIGINALS.update(prev)

    _pp = [None]  # None = unprobed, False = unavailable, else module

    def _probe():
        try:
            from scipy.fft._pocketfft import pypocketfft
            c2c, r2c = pypocketfft.c2c, pypocketfft.r2c
            inv = c2c(np.array([[4.0 + 0j, 0j, 0j, 0j]]), (1,),
                      False, 2)
            inv2 = c2c(np.array([[4.0 + 0j, 0j], [0j, 0j]]),
                       (0, 1), False, 2)
            half = r2c(np.array([[1.0, 0.0], [0.0, 0.0]]),
                       (0, 1), True, 0)
            if not (np.array_equal(inv, np.ones((1, 4),
                                                dtype=complex))
                    and np.array_equal(inv2, np.ones((2, 2),
                                                     dtype=complex))
                    and np.array_equal(half, np.ones((2, 2),
                                                     dtype=complex))):
                return False
            return pypocketfft
        except Exception:
            return False

    def _get_pp():
        pp = _pp[0]
        if pp is None:
            pp = _pp[0] = _probe()
        return pp

    def _finish(out, prev_fn, it, a, _abs=np.abs,
                _copyto=np.copyto, _f64=np.float64,
                _inf=float("inf")):
        """_fft_finish_inverse, bit-identical, one abs scan."""
        if not out.flags.c_contiguous:
            return prev_fn(it, a)
        v = out.view(_f64)
        av = _abs(v)
        real_max = av[:, 0::2].max()
        imag_max = av[:, 1::2].max()
        comp = real_max if real_max >= imag_max else imag_max
        if imag_max != imag_max or real_max != real_max \
                or comp == _inf:
            return prev_fn(it, a)
        if imag_max <= 1e-12 * (comp if comp > 1.0 else 1.0):
            real = out.real.copy()
            if real_max:
                _copyto(real, 0.0,
                        where=_abs(real) <= 1e-12 * real_max)
            return real
        _copyto(v, 0.0, where=av <= 1e-12 * comp)
        return out

    def _make_fft2(prev_fn):
        def fft2_fast(it, a, _prev=prev_fn, _snap=snap,
                      _nd=np.ndarray, _f64=np.dtype(np.float64),
                      _c128=np.dtype(np.complex128),
                      _empty=np.empty, _conj=np.conj,
                      _complex=complex):
            if len(a) == 1:
                arr = a[0]
                if (type(arr) is _nd and arr.ndim == 2
                        and 0 < arr.size < 65536
                        and (arr.dtype is _f64
                             or arr.dtype is _c128)):
                    pp = _get_pp()
                    if pp:
                        if arr.dtype is _c128 or arr.size < 2048:
                            return _snap(pp.c2c(arr, (0, 1),
                                                True, 0))
                        half = pp.r2c(arr, (0, 1), True, 0)
                        rows, cols = arr.shape
                        keep = half.shape[1]
                        out = _empty(arr.shape, dtype=_complex)
                        out[:, :keep] = half
                        if keep < cols:
                            src = half[:, cols - keep:0:-1]
                            out[0, keep:] = _conj(src[0])
                            if rows > 1:
                                out[1:, keep:] = _conj(src[:0:-1])
                        return _snap(out)
            return _prev(it, a)
        return fft2_fast

    def _make_ifft(prev_fn):
        def ifft_fast(it, a, _prev=prev_fn,
                      _nd=np.ndarray, _f64=np.dtype(np.float64),
                      _c128=np.dtype(np.complex128),
                      _ax0=(0,), _ax1=(1,)):
            if len(a) == 1:
                arr = a[0]
                if (type(arr) is _nd and arr.ndim == 2
                        and 0 < arr.size < 65536
                        and (arr.dtype is _f64
                             or arr.dtype is _c128)):
                    pp = _get_pp()
                    if pp:
                        axis = _ax1 if arr.shape[0] == 1 \
                            < arr.shape[1] else _ax0
                        return _finish(
                            pp.c2c(arr, axis, False, 2),
                            _prev, it, a)
            return _prev(it, a)
        return ifft_fast

    def _make_ifft2(prev_fn):
        def ifft2_fast(it, a, _prev=prev_fn,
                       _nd=np.ndarray, _f64=np.dtype(np.float64),
                       _c128=np.dtype(np.complex128)):
            if len(a) == 1:
                arr = a[0]
                if (type(arr) is _nd and arr.ndim == 2
                        and 0 < arr.size < 65536
                        and (arr.dtype is _f64
                             or arr.dtype is _c128)):
                    pp = _get_pp()
                    if pp:
                        return _finish(
                            pp.c2c(arr, (0, 1), False, 2),
                            _prev, it, a)
            return _prev(it, a)
        return ifft2_fast

    for name, maker in (("fft2", _make_fft2), ("fftn", _make_fft2),
                        ("ifft", _make_ifft),
                        ("ifft2", _make_ifft2),
                        ("ifftn", _make_ifft2)):
        fn = maker(prev[name])
        fn._speed1027 = True
        _mr.BUILTINS[name] = fn
    _mr._speed1027_originals = ORIGINALS
    return {}
