"""Step 1404 (speed lane): fused Rust radix-2 fft+snap
for power-of-two vectors n in {2,4,8,16,32,64}, one
lean top _exec seat above step 1396 taking that form
plus step 1396's ready sum/mean form verbatim (flat
control, so the sum form pays no extra seat traversal).

Why, measured before any change at HEAD step1401
(batch medians, process_time, loadavg ~1.0-1.8 on 4
cores): y=fft(x); n=16 through step 1396 costs
~7.0-7.2 us against NumPy fft 2.33 us (~3.1x). Its
parts: pocketfft c2c 1.70 us, c2c + Rust snap 2.98 us
(ctypes call floor ~0.55 us, addressof(from_buffer)
0.40 us), shadow fft.m probe os.access 1.19-1.23 us
(syscall floor, re-measured; bytes path no better),
guards without the probe 0.59 us, run-loop ~0.8 us.
So the transform+snap block is the closable piece:
one Rust kernel doing the radix-2 transform and step
1206's tiny-component snap in a single ctypes call,
taking the input/output arrays by id() and acquiring
them with PyObject_GetBuffer inside the kernel
(PyDLL, so the GIL is held; CDLL would release it and
the C-API call would crash -- verified by prototype
segfault). Prototype before landing: np.empty +
kernel 1.88 us at n=16 and 2.83 us at n=64 against
c2c+snap 2.98/3.55 us; GetBuffer x2 + ctypes floor
0.98 us of that.

Accuracy contract, stated not hidden: this is NOT
bit-identical to pocketfft. Worst componentwise
difference against c2c + step 1206 snap over 300
random vectors per n (scales 1e-100..1e100, real and
complex) measured 0 at n<=4, 4.4e-16 relative to the
largest component at n=16, 1.2e-15 at n=64 -- the
same order as pocketfft-vs-MATLAB fft differences.
The snap semantics after the transform are step
1206's verbatim (same threshold, same +-0 branch),
so a component near the snap boundary can differ by
at most the snap tolerance 1e-12 * max. Guard
tolerance: |z - predecessor| <= 1e-11 * max|component|
on taken forms, bit-identical on everything delegated.
Non-finite input, non-finite output (overflow), and
non-contiguous input make the kernel return a delegate
code and the whole statement goes to the predecessor
stack untouched, so inf/NaN/overflow/strided results
stay bit-exact. Read-only input is taken (buffer
without PyBUF_WRITABLE), same result class as c2c.

Scope: top-level assign y = fft(var), plain string
target, one plain variable, exact 2-D float64/
complex128 vector (row or column), n in {2..64}
power of two, with step 1396's frame/profile/echo
and shadow guards verbatim (env, functions, classes,
imports, fft.m in the current folder and each _path
entry, re-tested every call). Predecessor flags keep
their meaning: if step 1396 or 1381 is flag-disabled
the fft form is not taken here, likewise 1396/1388/
1359 for sum/mean; if step 1396 is absent (killswitch)
no seat is registered at all. Sum/mean branch is step
1396's verbatim in effect, reusing the step 1359
kernel. mr.py is untouched.

Kernel lifecycle mirrors step 1381: nothing compiles
at register; first eligible fft call starts a daemon
build (rustc from PATH or ~/.cargo/bin, cache under
$XDG_CACHE_HOME/taraz or ~/.cache/taraz, keyed by
source + Python + NumPy + machine + cpu flags) and
delegates until ready; failure marks the kernel
failed for the process and the seat passes fft
through. Calibration before enabling: accuracy
against NumPy fft + snap on probes (incl. delegate
codes for inf/NaN/overflow/strided), then interleaved
timing of empty+kernel against c2c + step 1381 snap
when that dll is ready (else c2c + NumPy snap);
enable only on a clear win. TARAZ_NO_SPEED1404=1
disables the patch, TARAZ_SPEED1404_SYNC=1 builds
synchronously on first eligible use,
TARAZ_SPEED1404_FORCE=1 skips calibration.
mr._speed1404_enabled / _hits / _state as usual;
predecessor hit counters are incremented too.

Maintenance constraint, same class as steps 1381/
1396: if core _exec's assign branch, step 1206's snap
contract or a seat between 1396 and this one grows a
new effect on these forms, this layer must be
re-audited. When mr.py grows its own fast small-fft
path, delete this module together with 1381/1396.
"""

import hashlib
import os
import threading

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]
HITS = [0]
STATE = {"status": "idle", "error": None, "dll": None,
         "calib": None}

_MIN_N = 16  # sum/mean window, as step 1388/1396
_FFT_NS = (2, 4, 8, 16, 32, 64)

_RUST_SRC = r"""
// غلام: FFT رادیکس-۲ و اسنپ گام ۱۲۰۶ در یک کرنل؛
// آرایه‌ها با id میان و با PyBuffer گرفته می‌شن تا
// استخراج پوینتر سمت پایتون (~۰٫۴µs هرکدام) حذف شه.
// کد برگشت: ۰ گرفته شد، ۱ غیرمتناهی (واگذار)،
// ۲ بافر نامناسب/گام‌دار (واگذار).
#[repr(C)]
pub struct PyBuffer {
    buf: *mut core::ffi::c_void,
    obj: *mut core::ffi::c_void,
    len: isize,
    itemsize: isize,
    readonly: i32,
    ndim: i32,
    format: *mut core::ffi::c_char,
    shape: *mut isize,
    strides: *mut isize,
    suboffsets: *mut isize,
    internal: *mut core::ffi::c_void,
}
extern "C" {
    fn PyObject_GetBuffer(obj: *mut core::ffi::c_void,
        view: *mut PyBuffer, flags: i32) -> i32;
    fn PyBuffer_Release(view: *mut PyBuffer);
    fn PyErr_Clear();
}
const PYBUF_WRITABLE: i32 = 0x0001;
const PYBUF_ANY_CONTIGUOUS: i32 = 0x0080 | 0x0010 | 0x0008;

// wlen = exp(-2*pi*i/len), len 8..64; len 2 and 4 use
// exact twiddles in code below.
fn wlen(len: usize) -> (f64, f64) {
    match len {
        8 => (0.7071067811865476, -0.7071067811865475),
        16 => (0.9238795325112867, -0.3826834323650898),
        32 => (0.9807852804032304, -0.19509032201612825),
        _ => (0.9951847266721969, -0.0980171403295606),
    }
}

unsafe fn fft_snap_n<const N: usize>(
    x: *const f64, z: *mut f64, complex_in: bool) -> i32 {
    let bits = N.trailing_zeros();
    for i in 0..N {
        let j = i.reverse_bits() >> (usize::BITS - bits);
        let (re, im) = if complex_in {
            (*x.add(2 * i), *x.add(2 * i + 1))
        } else {
            (*x.add(i), 0.0)
        };
        if !re.is_finite() || !im.is_finite() {
            return 1;
        }
        *z.add(2 * j) = re;
        *z.add(2 * j + 1) = im;
    }
    // len = 2: exact twiddle 1
    let mut base = 0;
    while base < N {
        let (ur, ui) = (*z.add(2 * base), *z.add(2 * base + 1));
        let (vr, vi) = (*z.add(2 * base + 2), *z.add(2 * base + 3));
        *z.add(2 * base) = ur + vr;
        *z.add(2 * base + 1) = ui + vi;
        *z.add(2 * base + 2) = ur - vr;
        *z.add(2 * base + 3) = ui - vi;
        base += 2;
    }
    // len = 4: exact twiddles 1, -i
    if N >= 4 {
        let mut base = 0;
        while base < N {
            for k in 0..2 {
                let a = base + k;
                let b = a + 2;
                let (ur, ui) = (*z.add(2 * a), *z.add(2 * a + 1));
                let (vr, vi) = (*z.add(2 * b), *z.add(2 * b + 1));
                let (tr, ti) = if k == 0 { (vr, vi) } else { (vi, -vr) };
                *z.add(2 * a) = ur + tr;
                *z.add(2 * a + 1) = ui + ti;
                *z.add(2 * b) = ur - tr;
                *z.add(2 * b + 1) = ui - ti;
            }
            base += 4;
        }
    }
    let mut len = 8usize;
    while len <= N {
        let (wlen_re, wlen_im) = wlen(len);
        let half = len / 2;
        let mut base = 0;
        while base < N {
            let (mut w_re, mut w_im) = (1.0f64, 0.0f64);
            for k in 0..half {
                let a = base + k;
                let b = a + half;
                let (ur, ui) = (*z.add(2 * a), *z.add(2 * a + 1));
                let (vr, vi) = (*z.add(2 * b), *z.add(2 * b + 1));
                let tr = vr * w_re - vi * w_im;
                let ti = vr * w_im + vi * w_re;
                *z.add(2 * a) = ur + tr;
                *z.add(2 * a + 1) = ui + ti;
                *z.add(2 * b) = ur - tr;
                *z.add(2 * b + 1) = ui - ti;
                let nwr = w_re * wlen_re - w_im * wlen_im;
                w_im = w_re * wlen_im + w_im * wlen_re;
                w_re = nwr;
            }
            base += len;
        }
        len *= 2;
    }
    // غلام: اسنپ گام ۱۲۰۶ عیناً؛ خروجی غیرمتناهی یعنی
    // واگذاری تا نتیجهٔ دقیق پیشینی بایسته.
    let s = std::slice::from_raw_parts_mut(z, 2 * N);
    let mut m = 0.0f64;
    for &v in s.iter() {
        if !v.is_finite() {
            return 1;
        }
        let a = v.abs();
        if a > m {
            m = a;
        }
    }
    if m > 0.0 {
        let tol = 1e-12 * m;
        for v in s.iter_mut() {
            if v.abs() <= tol {
                *v = 0.0;
            }
        }
    } else {
        for v in s.iter_mut() {
            if *v == 0.0 {
                *v = 0.0;
            }
        }
    }
    0
}

#[no_mangle]
pub extern "C" fn fft1404(
    xobj: *mut core::ffi::c_void,
    zobj: *mut core::ffi::c_void,
    n: usize,
    complex_in: i32,
) -> i32 {
    unsafe {
        let mut xv: PyBuffer = core::mem::zeroed();
        let mut zv: PyBuffer = core::mem::zeroed();
        if PyObject_GetBuffer(xobj, &mut xv,
                              PYBUF_ANY_CONTIGUOUS) != 0 {
            PyErr_Clear();
            return 2;
        }
        if PyObject_GetBuffer(zobj, &mut zv,
                PYBUF_ANY_CONTIGUOUS | PYBUF_WRITABLE) != 0 {
            PyErr_Clear();
            PyBuffer_Release(&mut xv);
            return 2;
        }
        let need_x = (if complex_in != 0 { 16 } else { 8 }
                      * n) as isize;
        let rc = if xv.len < need_x || zv.len < 16 * n as isize {
            2
        } else {
            let x = xv.buf as *const f64;
            let z = zv.buf as *mut f64;
            let cx = complex_in != 0;
            match n {
                2 => fft_snap_n::<2>(x, z, cx),
                4 => fft_snap_n::<4>(x, z, cx),
                8 => fft_snap_n::<8>(x, z, cx),
                16 => fft_snap_n::<16>(x, z, cx),
                32 => fft_snap_n::<32>(x, z, cx),
                64 => fft_snap_n::<64>(x, z, cx),
                _ => 2,
            }
        };
        PyBuffer_Release(&mut zv);
        PyBuffer_Release(&mut xv);
        rc
    }
}
"""


def _cpu_flags():
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith("flags"):
                    return line.strip()
    except OSError:
        pass
    return ""


def _snap_numpy(np, z):
    # غلام: اسنپ نامپای گام ۱۲۰۶، مرجع کالیبراسیون.
    v = z.view(np.float64)
    if v.flags.c_contiguous:
        v = v.ravel()
    av = np.abs(v)
    m = np.maximum.reduce(av)
    if 0.0 < m < float("inf"):
        v[av <= 1e-12 * m] = 0.0
    else:
        v[v == 0.0] = 0.0
    return z


def _build_kernel(np, state1381):
    """Compile (or reuse cached) cdylib, calibrate
    accuracy and speed; raise on failure. Returns the
    dll, or None when calibration says the predecessor
    already wins."""
    import ctypes
    import platform
    import shutil
    import statistics
    import subprocess
    import sys
    import tempfile
    import time

    key = hashlib.sha256(
        (_RUST_SRC + sys.version + np.__version__
         + platform.machine() + _cpu_flags()).encode()
    ).hexdigest()[:16]
    cache = os.environ.get("TARAZ_SPEED1404_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1404-{key}.so")
    if not os.path.exists(lib):
        rustc = shutil.which("rustc") or os.path.expanduser(
            "~/.cargo/bin/rustc")
        if not os.path.exists(rustc):
            raise RuntimeError("rustc absent")
        fd, src = tempfile.mkstemp(prefix="speed1404-",
                                   suffix=".rs", dir=cache)
        tmp_lib = f"{lib}.{os.getpid()}.tmp"
        try:
            with os.fdopen(fd, "w") as f:
                f.write(_RUST_SRC)
            subprocess.run(
                [rustc, "-O", "-C", "target-cpu=native",
                 "--crate-type", "cdylib", src, "-o", tmp_lib],
                check=True, capture_output=True, text=True,
                timeout=300)
            os.replace(tmp_lib, lib)
        finally:
            for p in (src, tmp_lib):
                try:
                    os.unlink(p)
                except OSError:
                    pass
    # غلام: PyDLL نه CDLL؛ کرنل C-API پایتون صدا می‌زنه
    # و گیل باید دستش بمونه.
    dll = ctypes.PyDLL(lib)
    dll.fft1404.restype = ctypes.c_int
    dll.fft1404.argtypes = [ctypes.c_void_p, ctypes.c_void_p,
                            ctypes.c_size_t, ctypes.c_int]
    if os.environ.get("TARAZ_SPEED1404_FORCE") == "1":
        STATE["calib"] = "forced"
        return dll
    fn = dll.fft1404
    rng = np.random.default_rng(1404)
    worst = 0.0
    for n in _FFT_NS:
        for t in range(40):
            scale = 10.0 ** int(rng.integers(-100, 100))
            x = (rng.standard_normal(n) * scale).reshape(1, -1)
            if t % 3 == 0:
                x = x + 1j * rng.standard_normal(n).reshape(
                    1, -1) * scale
            ref = _snap_numpy(np, np.fft.fft(x))
            z = np.empty((1, n), dtype=complex)
            rc = fn(id(x), id(z), n,
                    1 if np.iscomplexobj(x) else 0)
            if rc != 0:
                raise RuntimeError(
                    f"kernel rc={rc} on finite probe n={n}")
            m = float(np.max(np.abs(ref))) or 1.0
            worst = max(worst, float(
                np.max(np.abs(z - ref))) / m)
    if worst > 1e-12:
        raise RuntimeError(
            f"kernel accuracy {worst:.3e} over tolerance")
    # Delegate codes: non-finite in, overflow out,
    # strided in must not be taken.
    for x, want in (
            (np.array([[np.inf] + [1.0] * 15]), 1),
            (np.array([[np.nan] + [1.0] * 15]), 1),
            (np.ones((1, 16)) * 1e308, 1),
            (np.sin(np.arange(1, 33, dtype=float))[::2]
             .reshape(1, -1), 2)):
        z = np.empty((1, 16), dtype=complex)
        if fn(id(x), id(z), 16, 0) != want:
            raise RuntimeError("kernel delegate code wrong")
    # Timing gate at n=16: empty+kernel vs predecessor
    # transform block (c2c + step 1381 snap when ready,
    # else c2c + NumPy snap, else NumPy fft + snap).
    x = np.sin(np.arange(1, 17, dtype=float)).reshape(1, -1)
    try:
        from scipy.fft._pocketfft import pypocketfft
        c2c = pypocketfft.c2c
    except Exception:
        c2c = None
    snap1381 = None
    if state1381 is not None \
            and state1381.get("status") == "ready":
        snap1381 = state1381["dll"].snap1381
    from_buffer = ctypes.c_double.from_buffer
    addressof = ctypes.addressof

    def kernel_arm():
        z = np.empty((1, 16), dtype=complex)
        fn(id(x), id(z), 16, 0)
        return z

    def pred_arm():
        if c2c is not None:
            z = c2c(x, (1,), True, 0)
            if snap1381 is not None:
                snap1381(addressof(from_buffer(z)), 32)
            else:
                _snap_numpy(np, z)
            return z
        return _snap_numpy(np, np.fft.fft(x))

    times = {"pred": [], "kernel": []}
    for rep in range(19):
        arms = (("pred", pred_arm), ("kernel", kernel_arm)) \
            if rep % 2 == 0 else (("kernel", kernel_arm),
                                  ("pred", pred_arm))
        for arm, f in arms:
            t0 = time.process_time()
            for _ in range(2000):
                f()
            dt = (time.process_time() - t0) / 2000
            if rep >= 4:
                times[arm].append(dt)
    t_pred = statistics.median(times["pred"])
    t_ke = statistics.median(times["kernel"])
    STATE["calib"] = {"worst_rel": worst,
                      "pred_us": t_pred * 1e6,
                      "kernel_us": t_ke * 1e6}
    if t_ke >= 0.92 * t_pred:
        return None
    return dll


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1404") == "1":
        return {}
    np = H["np"]
    import ctypes
    import math

    import mr as _mr

    state1396 = getattr(_mr, "_speed1396_state", None)
    if state1396 is None:
        # غلام: پیشینی ۱۳۹۶ غایبه؛ صندلی ثبت نمی‌شه تا
        # killswitch اون معنا نگه داره.
        return {}
    state1381 = getattr(_mr, "_speed1381_state", None)
    state1388 = getattr(_mr, "_speed1388_state", None)
    state1359 = getattr(_mr, "_speed1359_state", None)
    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1404", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    # غلام: ارجاع‌های داغ در closure کشن؛ گاردها عین
    # ۱۳۹۶ن و پنجرهٔ fft فقط بردار توان‌دویی تا ۶۴.
    _access = os.access
    _F_OK = os.F_OK
    _join = os.path.join
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _c128 = np.dtype(np.complex128)
    _empty = np.empty
    _from_buffer = ctypes.c_double.from_buffer
    _addressof = ctypes.addressof
    _isfinite = math.isfinite
    _enabled1396 = _mr._speed1396_enabled
    _hits1396 = _mr._speed1396_hits
    _enabled1381 = getattr(_mr, "_speed1381_enabled", None)
    _hits1381 = getattr(_mr, "_speed1381_hits", None)
    _enabled1388 = getattr(_mr, "_speed1388_enabled", None)
    _hits1388 = getattr(_mr, "_speed1388_hits", None)
    _enabled1359 = getattr(_mr, "_speed1359_enabled", None)
    _hits1359 = getattr(_mr, "_speed1359_hits", None)
    _fftk = [None]   # cached kernel fn once ready
    _sumk = [None]   # cached step-1359 sum kernel fn
    _lock = threading.Lock()

    def _ensure_kernel():
        if STATE["status"] == "ready":
            return STATE["dll"]
        with _lock:
            if STATE["status"] == "ready":
                return STATE["dll"]
            if STATE["status"] in ("building", "failed",
                                   "disabled"):
                return None
            STATE["status"] = "building"

        def build():
            try:
                dll = _build_kernel(np, state1381)
            except Exception as e:  # noqa: BLE001
                STATE.update(
                    status="failed",
                    error=f"{type(e).__name__}: {e}")
            else:
                if dll is None:
                    STATE.update(status="disabled", dll=None)
                else:
                    STATE.update(status="ready", dll=dll)

        if os.environ.get("TARAZ_SPEED1404_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1404-build").start()
        return None

    def exec_top1404(self, st):
        # غلام: هر دو شاخه اینلاین؛ fft کرنل ترکیبی،
        # sum/mean عین ۱۳۹۶ تا مالیات صندلی نده.
        if not ENABLED[0] or not _enabled1396[0] \
                or st[0] != "assign" \
                or type(st[1]) is not str:
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call":
            return prev_exec(self, st)
        name = rhs[1]
        if name == "fft":
            argnodes = rhs[2]
            if len(argnodes) != 1:
                return prev_exec(self, st)
            a0 = argnodes[0]
            if a0[0] != "var" or a0[1] == "end":
                return prev_exec(self, st)
            env = self.env
            arr = env.get(a0[1])
            if type(arr) is not _nd:
                return prev_exec(self, st)
            shape = arr.shape
            if len(shape) != 2:
                return prev_exec(self, st)
            rows, cols = shape
            if rows == 1:
                n = cols
            elif cols == 1:
                n = rows
            else:
                return prev_exec(self, st)
            # غلام: چک توان‌دویی با بیت، ارزان‌تر از اسکن تاپل
            if n < 2 or n > 64 or n & (n - 1) \
                    or (arr.dtype is not _f64
                        and arr.dtype is not _c128) \
                    or state1381 is None \
                    or not _enabled1381[0] \
                    or self._frames or self._profile_on \
                    or (self._echo_results
                        and st[-1] is not True):
                return prev_exec(self, st)
            if "fft" in env or "fft" in self.functions \
                    or "fft" in self.classes \
                    or self._imports \
                    or self._import_wildcards \
                    or _access("fft.m", _F_OK) \
                    or (self._path and any(
                        _access(_join(entry, "fft.m"), _F_OK)
                        for entry in self._path)):
                return prev_exec(self, st)
            fn = _fftk[0]
            if fn is None:
                dll = _ensure_kernel()
                if dll is None:
                    return prev_exec(self, st)
                fn = dll.fft1404
                _fftk[0] = fn
            z = _empty(shape, _c128)
            rc = fn(id(arr), id(z), n,
                    1 if arr.dtype is _c128 else 0)
            if rc != 0:
                # غلام: غیرمتناهی/گام‌دار؛ نتیجهٔ دقیق
                # پیشینی بی‌کم‌وکاست می‌ایسته.
                return prev_exec(self, st)
            target = st[1]
            old = env.get(target)
            if old is None or type(old) is _nd:
                env[target] = z
            else:
                self._set_var(target, z)
            _hits1381[0] += 1
            _hits1396[0] += 1
            HITS[0] += 1
            return None
        if name == "sum" or name == "mean":
            argnodes = rhs[2]
            if len(argnodes) != 1:
                return prev_exec(self, st)
            a0 = argnodes[0]
            if a0[0] != "var" or a0[1] == "end":
                return prev_exec(self, st)
            env = self.env
            arr = env.get(a0[1])
            if type(arr) is not _nd:
                return prev_exec(self, st)
            shape = arr.shape
            if len(shape) != 2:
                return prev_exec(self, st)
            rows, cols = shape
            if rows == 1:
                n = cols
            elif cols == 1:
                n = rows
            else:
                return prev_exec(self, st)
            if n < _MIN_N or arr.dtype is not _f64 \
                    or state1388 is None or state1359 is None \
                    or not _enabled1388[0] \
                    or not _enabled1359[0] \
                    or self._frames or self._profile_on \
                    or (self._echo_results
                        and st[-1] is not True):
                return prev_exec(self, st)
            if name in env \
                    or name in self.functions \
                    or name in self.classes \
                    or self._imports \
                    or self._import_wildcards \
                    or _access(name + ".m", _F_OK) \
                    or (self._path and any(
                        _access(_join(entry, name + ".m"),
                                _F_OK)
                        for entry in self._path)):
                return prev_exec(self, st)
            fn = _sumk[0]
            if fn is None:
                if state1359["status"] != "ready":
                    return prev_exec(self, st)
                fn = state1359["dll"].sum1359
                _sumk[0] = fn
            try:
                ptr = _addressof(_from_buffer(arr))
            except TypeError:
                return prev_exec(self, st)
            val = fn(ptr, n, n if name == "mean" else 1)
            if not _isfinite(val):
                return prev_exec(self, st)
            out = _empty((1, 1))
            out[0, 0] = val
            target = st[1]
            old = env.get(target)
            if old is None or type(old) is _nd:
                env[target] = out
            else:
                self._set_var(target, out)
            _hits1359[0] += 1
            _hits1388[0] += 1
            _hits1396[0] += 1
            HITS[0] += 1
            return None
        return prev_exec(self, st)

    exec_top1404._speed1404 = True
    PATCHED.update({"_exec": exec_top1404})
    interp._exec = exec_top1404
    _mr._speed1404_originals = ORIGINALS
    _mr._speed1404_patched = PATCHED
    _mr._speed1404_enabled = ENABLED
    _mr._speed1404_hits = HITS
    _mr._speed1404_state = STATE
    return {}
