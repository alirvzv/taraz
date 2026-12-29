"""Small-fft dispatch, third cut: one layer, inline snap.

Step 1017 seated a direct pocketfft c2c path for one-argument
fft under 2048 elements and left the n=1024 builtin at 0.0186 ms
against NumPy's 0.0142 same-run (1.31x); step 1022 then seated a
medium-size layer on top, so a small vector now pays two Python
dispatch layers (1022's range check, then 1017's) plus a separate
_snap_tiny function call with its contiguity-flag checks before
the four NumPy snap passes run. The snap scan itself (~0.008 ms
of the 0.019) is the remaining gap and more: without it the same
direct path measures below raw NumPy. Removing or deferring the
snap changes displayed/stored values, so that stays a product
decision, not taken here; notes/bench/speed-fft1024-fa.md
separates its cost and the options with numbers.

This module seats one replacement on top of step 1022 (load
order is by basename, so ext_speed1012/1017/1022 register first
and are captured here as the delegation target), registers no
new name, and changes no output bit: the narrow form is one
argument, a 2-D row/column vector (scalar included), float64 or
complex128 checked by dtype identity, under 2048 elements. A
vector transform's output is C-contiguous, so the snap runs
inline on the float view with no flag checks and no extra call;
its write is boolean-index assignment instead of copyto-where
(measured faster at this size, same mask, same +0.0 written,
including the -0.0 normalisation branch). Everything outside
the narrow form -- matrices, larger sizes, other dtypes, extra
arguments, errors -- delegates to the captured predecessor
untouched. c2c is a private scipy API, probed lazily on first
use against two known DFTs and never at register() time, so
cold start is untouched; any import failure, signature drift or
wrong probe answer disables the path permanently and delegates.
"""

ORIGINALS = {}


def register(H):
    np = H["np"]
    import mr as _mr

    if getattr(_mr.BUILTINS["fft"], "_speed_fft1024", False):
        return {}
    prev_fft = _mr.BUILTINS["fft"]
    ORIGINALS["fft"] = prev_fft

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

    def fft_small(it, a, _prev=prev_fft, _nd=np.ndarray,
                  _f64=np.dtype(np.float64),
                  _c128=np.dtype(np.complex128), _abs=np.abs,
                  _ax0=(0,), _ax1=(1,), _inf=float("inf"),
                  _vf=np.float64):
        if len(a) == 1:
            arr = a[0]
            if type(arr) is _nd and (arr.dtype is _f64
                                     or arr.dtype is _c128):
                try:
                    rows, cols = arr.shape
                except ValueError:
                    return _prev(it, a)
                if rows == 1:
                    axis, n = (_ax1 if cols > 1 else _ax0), cols
                elif cols == 1:
                    axis, n = _ax0, rows
                else:
                    return _prev(it, a)
                if 0 < n < 2048:
                    c2c = _c2c[0]
                    if c2c is None:
                        c2c = _c2c[0] = _probe_c2c()
                    if c2c:
                        z = c2c(arr, axis, True, 0)
                        v = z.view(_vf)
                        av = _abs(v)
                        m = av.max()
                        if 0.0 < m < _inf:
                            v[av <= 1e-12 * m] = 0.0
                        else:
                            v[v == 0.0] = 0.0
                        return z
        return _prev(it, a)

    fft_small._speed_fft1024 = True
    _mr.BUILTINS["fft"] = fft_small
    _mr._speed_fft1024_originals = ORIGINALS
    return {}
