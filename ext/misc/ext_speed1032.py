"""Step 1032 (speed lane): ifft finish/snap, imag-first scan.

Step 1027 seated direct pocketfft dispatch for the ifft family
and rebuilt the inverse finish from one shared abs scan of the
interleaved float view: abs over 2n components, two strided
maxima (real and imag), then the real branch copies the real
part and rescans it for the snap, or the complex branch snaps
from the shared scan. Hermitian 1x1024 landed at 0.0295 ms
against NumPy's 0.0143 same-script, the remainder being that
finish scan, which NumPy does not perform at all (no real-output
test, no snap; removing snap is a product decision not taken
here).

This module wraps ifft/ifft2/ifftn again in the same narrow form
-- one argument, 2-D float64/complex128 by dtype identity,
0 < size < 65536 -- with the same direct c2c inverse call, and
reorders only the finish scan, bit-identically:

- Scan abs(imag) first (n components, contiguous result) and
  take imag_max. The core's real-output test is
  imag_max <= 1e-12 * max(1, comp); whenever imag_max <= 1e-12
  the test is already decided true, because max(1, comp) >= 1
  and IEEE multiplication by 1e-12 is monotone, so the 2n abs
  scan and both strided maxima are skipped entirely. That is
  the common Hermitian round-trip: imag residual at rounding
  level, far under 1e-12 for unit-scale spectra.
- The real branch then copies the real part, scans abs(real)
  once, and reuses that scan for both real_max and the snap
  mask (step 1027 computed abs(real) only for the mask, its
  real_max coming from the strided scan). A non-finite
  real_max delegates to the predecessor, exactly as 1027
  delegated on any non-finite maximum.
- Only when imag_max > 1e-12 is abs(real) scanned too, giving
  real_max and comp = max(real_max, imag_max) -- the same value
  as 1027's max of the two strided maxima -- for the identical
  branch test. The real branch reuses the abs(real) scan as its
  snap mask; the complex branch snaps each part from its own
  abs scan. A non-finite real_max delegates, before any output
  element is written.

Every branch decision, threshold, snap mask and -0.0 handling is
therefore the predecessor's, including zero, Inf, NaN and
subnormal-scale inputs (guard test
tests/core/test_speed1032.py). Profiled this step (finish only,
out.copy() included in both, medians): Hermitian 1x1024 finish
0.0160 -> 0.0134 ms, Hermitian x1e6 0.0154 -> 0.0145, ifft2
Hermitian 64x64 0.0279 -> 0.0230, real-input 64x64
0.0265 -> 0.0255; complex-output 64x64 regresses
0.0239 -> 0.0260, the two strided part-snaps costing more than
1027's one interleaved copyto -- accepted, the Hermitian and
real branches are the round-trip path and win more. Rejected
by measurement: threading.local scratch buffers for the
abs/mask arrays (0.0162/0.0266/0.0276, confirming steps
1012/1017 -- fresh allocations win at these sizes), and the
interleaved-scan-first ordering (Hermitian 0.0184, worse than
1027, though complex 0.0216 was its best).

c2c is a private scipy API, probed lazily on first use -- never
at register() time, keeping cold start untouched -- against
known inverse DFTs; any import failure, signature drift or
wrong probe answer disables the path permanently and delegates.
Load order is by basename, so ext_speed1027 registers first and
is captured here as the delegation target; fft2/fftn are not
wrapped. No new name is registered and help, arity and contract
are unchanged.
"""

ORIGINALS = {}


def register(H):
    np = H["np"]
    import mr as _mr

    if getattr(_mr.BUILTINS["ifft"], "_speed1032", False):
        return {}
    prev = {name: _mr.BUILTINS[name]
            for name in ("ifft", "ifft2", "ifftn")}
    ORIGINALS.update(prev)

    _pp = [None]  # None = unprobed, False = unavailable, else module

    def _probe():
        try:
            from scipy.fft._pocketfft import pypocketfft
            c2c = pypocketfft.c2c
            inv = c2c(np.array([[4.0 + 0j, 0j, 0j, 0j]]), (1,),
                      False, 2)
            inv2 = c2c(np.array([[4.0 + 0j, 0j], [0j, 0j]]),
                       (0, 1), False, 2)
            if not (np.array_equal(inv, np.ones((1, 4),
                                                dtype=complex))
                    and np.array_equal(inv2, np.ones((2, 2),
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
                _copyto=np.copyto, _inf=float("inf")):
        """1027's inverse finish, bit-identical, imag scanned first."""
        if not out.flags.c_contiguous:
            return prev_fn(it, a)
        ia = _abs(out.imag)
        imag_max = ia.max()
        if imag_max != imag_max or imag_max == _inf:
            return prev_fn(it, a)
        if imag_max <= 1e-12:
            # Real-output test already true: max(1, comp) >= 1.
            real = out.real.copy()
            ar = _abs(real)
            real_max = ar.max()
            if real_max != real_max or real_max == _inf:
                return prev_fn(it, a)
            if real_max:
                _copyto(real, 0.0, where=ar <= 1e-12 * real_max)
            return real
        ra = _abs(out.real)
        real_max = ra.max()
        if real_max != real_max or real_max == _inf:
            return prev_fn(it, a)
        comp = real_max if real_max >= imag_max else imag_max
        if imag_max <= 1e-12 * (comp if comp > 1.0 else 1.0):
            real = out.real.copy()
            if real_max:
                _copyto(real, 0.0, where=ra <= 1e-12 * real_max)
            return real
        thr = 1e-12 * comp
        _copyto(out.real, 0.0, where=ra <= thr)
        _copyto(out.imag, 0.0, where=ia <= thr)
        return out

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

    for name, maker in (("ifft", _make_ifft),
                        ("ifft2", _make_ifft2),
                        ("ifftn", _make_ifft2)):
        fn = maker(prev[name])
        fn._speed1032 = True
        _mr.BUILTINS[name] = fn
    _mr._speed1032_originals = ORIGINALS
    return {}
