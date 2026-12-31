"""Step 1421 (speed lane): CPython METH_FASTCALL fft
kernel (fused fft.m shadow probe + output allocation +
radix-2 transform + step 1206 snap in one builtin
call), one lean top _exec seat above step 1414 taking
the fft form with it plus step 1414's ready sum/mean
form verbatim in effect (flat control, so sum pays no
extra seat traversal).

Why, measured before any change at HEAD step1418
(batch medians, process_time, loadavg ~1.2-1.4 on 4
cores): y=fft(x); n=16 costs 5.84 us against NumPy
fft 2.31 us (2.53x this process; 2.57-2.58x in step
1414's runs). Its closable block is dispatch, not
arithmetic: os.access('fft.m') 1.20 us (syscall floor
in this VM, ~1.1 us whoever issues it) + np.empty
0.22 us + step 1404 ctypes kernel (call floor ~0.55
us, two PyObject_GetBuffer inside) = 3.19 us for
access+empty+kernel. Prototype measured this step: a
METH_FASTCALL C function doing access(2) probe,
PyArray_SimpleNew allocation, GetBuffer, transform
and snap in one builtin call costs 1.72 us with the
probe (0.47 us without it, so the syscall still
dominates what is left) -- ~1.47 us under the current
block. The seat guards and run loop (~1.4 us) and the
probe syscall (~1.2 us) are what remain; closing
those needs core dispatch or a shadow-contract
decision, not another ext layer.

Accuracy contract, stated not hidden: same class as
step 1404, NOT bit-identical to pocketfft. Twiddle
constants and snap are step 1404's verbatim, so the
difference against c2c + step 1206 snap stays at
rounding order: prototype worst componentwise
difference against NumPy fft + snap over n=2..64
real/complex probes was 6.3e-16 relative to the
largest component (n=64); calibration over 240
probes measured worst 1.1e-15 and rejects over
1e-12. Guard
tolerance: |z - predecessor| <= 1e-11 * max|component|
on taken forms, bit-identical on everything
delegated. Non-finite input, non-finite output
(overflow), strided input and a cwd fft.m shadow all
make the kernel return None and the whole statement
goes to the predecessor stack untouched, so those
results stay bit-exact. Read-only input is taken.

Scope: top-level assign y = fft(var), plain string
target, one plain variable, exact 2-D float64/
complex128 vector (row or column), n in {2..64}
power of two, step 1414's frame/profile/echo and
env/functions/classes/imports guards verbatim, cwd
shadow re-tested every call inside the kernel. When
self._path is non-empty the seat delegates fft whole
to step 1414 (which probes each entry); path users
keep the old kernel, correctness unchanged. Sum/mean
branch is step 1414's verbatim in effect, reusing its
kernel; if that kernel is not ready the seat delegates
so step 1414 triggers its own build. Predecessor
flags keep their meaning: 1414 or 1404 flag off
delegates everything (so A/B toggling of either still
measures the whole stack below), 1396/1381 off
delegates fft, 1396/1388/1359 off delegates sum/mean;
if step 1414 is absent (killswitch) no seat is
registered. Hit counters of every predecessor are
incremented too. mr.py is untouched.

Kernel lifecycle mirrors step 1414: nothing compiles
at register; first eligible fft call starts a daemon
build (cc/gcc/clang from PATH, Python.h from sysconfig
and NumPy headers from np.get_include(), cache under
$XDG_CACHE_HOME/taraz or ~/.cache/taraz, keyed by
source + Python + NumPy + machine + cpu flags) and
delegates until ready; failure (no compiler, no
headers) marks the kernel failed for the process and
fft passes through to step 1414. Calibration before
enabling: accuracy against NumPy fft + snap on probes
(probe bypassed there), delegate codes for
inf/NaN/overflow/strided, then interleaved timing of
the fastcall kernel with probe against os.access +
np.empty + step 1404 kernel when ready (else os.access
+ c2c + snap, the actual predecessor block); enable only on a clear win.
TARAZ_NO_SPEED1421=1 disables the patch,
TARAZ_SPEED1421_SYNC=1 builds synchronously on first
eligible use, TARAZ_SPEED1421_FORCE=1 skips
calibration. mr._speed1421_enabled / _hits / _state.

Maintenance constraint, same class as steps 1404/1414:
if core _exec's assign branch, step 1206's snap
contract or a seat between 1414 and this one grows a
new effect on these forms, this layer must be
re-audited. When mr.py grows its own fast small-fft
path, delete this module together with 1381/1396/
1404/1414.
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

_MIN_N = 16  # sum/mean window, as step 1414
_FFT_NS = (2, 4, 8, 16, 32, 64)

_C_SRC = r"""
// غلام: کرنل fastcall گام ۱۴۲۱ — پروب سایهٔ fft.m و
// تخصیص خروجی و FFT رادیکس-۲ و اسنپ گام ۱۲۰۶ در یک
// فراخوان builtin؛ ctypes و os.access و np.empty سمت
// پایتون حذف می‌شن، خود syscall پروب (~۱٫۱µs) می‌مونه.
// برگشت: آرایهٔ گرفته‌شده یا None یعنی واگذاری کامل
// (سایه، غیرمتناهی، سرریز، گام‌دار) به پشتهٔ پیشینی.
// flags: بیت۰ ورودی پیچیده، بیت۱ خروجی ستونی،
// بیت۲ پروب سایهٔ cwd (کالیبراسیون خاموشش می‌کنه).
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <numpy/arrayobject.h>
#include <math.h>
#include <unistd.h>

// wlen = exp(-2*pi*i/len), len 8..64; len 2 and 4 use
// exact twiddles in code below. Constants verbatim
// from step 1404.
static void wlen_c(int len, double *re, double *im) {
    switch (len) {
    case 8:  *re = 0.7071067811865476;
             *im = -0.7071067811865475; break;
    case 16: *re = 0.9238795325112867;
             *im = -0.3826834323650898; break;
    case 32: *re = 0.9807852804032304;
             *im = -0.19509032201612825; break;
    default: *re = 0.9951847266721969;
             *im = -0.0980171403295606; break;
    }
}

static int fft_snap_c(const double *x, double *z,
                      const int n, int cx) {
    int bits = 0;
    while ((1 << bits) < n) bits++;
    for (int i = 0; i < n; i++) {
        int j = 0;
        for (int b = 0; b < bits; b++)
            if ((i >> b) & 1) j |= 1 << (bits - 1 - b);
        double re = cx ? x[2 * i] : x[i];
        double im = cx ? x[2 * i + 1] : 0.0;
        if (!isfinite(re) || !isfinite(im)) return 1;
        z[2 * j] = re;
        z[2 * j + 1] = im;
    }
    for (int base = 0; base < n; base += 2) {
        double ur = z[2 * base], ui = z[2 * base + 1];
        double vr = z[2 * base + 2], vi = z[2 * base + 3];
        z[2 * base] = ur + vr;
        z[2 * base + 1] = ui + vi;
        z[2 * base + 2] = ur - vr;
        z[2 * base + 3] = ui - vi;
    }
    if (n >= 4) {
        for (int base = 0; base < n; base += 4) {
            for (int k = 0; k < 2; k++) {
                int a = base + k, b = a + 2;
                double ur = z[2 * a], ui = z[2 * a + 1];
                double vr = z[2 * b], vi = z[2 * b + 1];
                double tr = k ? vi : vr;
                double ti = k ? -vr : vi;
                z[2 * a] = ur + tr;
                z[2 * a + 1] = ui + ti;
                z[2 * b] = ur - tr;
                z[2 * b + 1] = ui - ti;
            }
        }
    }
    for (int len = 8; len <= n; len *= 2) {
        double wlr, wli;
        wlen_c(len, &wlr, &wli);
        int half = len / 2;
        for (int base = 0; base < n; base += len) {
            double wr = 1.0, wi = 0.0;
            for (int k = 0; k < half; k++) {
                int a = base + k, b = a + half;
                double ur = z[2 * a], ui = z[2 * a + 1];
                double vr = z[2 * b], vi = z[2 * b + 1];
                double tr = vr * wr - vi * wi;
                double ti = vr * wi + vi * wr;
                z[2 * a] = ur + tr;
                z[2 * a + 1] = ui + ti;
                z[2 * b] = ur - tr;
                z[2 * b + 1] = ui - ti;
                double nwr = wr * wlr - wi * wli;
                wi = wr * wli + wi * wlr;
                wr = nwr;
            }
        }
    }
    // غلام: اسنپ گام ۱۲۰۶ عیناً؛ خروجی غیرمتناهی یعنی
    // واگذاری تا نتیجهٔ دقیق پیشینی بایسته.
    double m = 0.0;
    for (int i = 0; i < 2 * n; i++) {
        if (!isfinite(z[i])) return 1;
        double a = fabs(z[i]);
        if (a > m) m = a;
    }
    if (m > 0.0) {
        double tol = 1e-12 * m;
        for (int i = 0; i < 2 * n; i++)
            if (fabs(z[i]) <= tol) z[i] = 0.0;
    } else {
        for (int i = 0; i < 2 * n; i++)
            if (z[i] == 0.0) z[i] = 0.0;
    }
    return 0;
}

// fft1421(arr, n, flags) -> z or None (delegate)
static PyObject *fft1421(PyObject *self,
                         PyObject *const *args,
                         Py_ssize_t nargs) {
    (void)self;
    if (nargs != 3) {
        PyErr_SetString(PyExc_TypeError, "3 args");
        return NULL;
    }
    long n = PyLong_AsLong(args[1]);
    long flags = PyLong_AsLong(args[2]);
    if (n < 2 || n > 64 || (n & (n - 1)) != 0)
        Py_RETURN_NONE;
    int cx = (flags & 1) != 0;
    if ((flags & 4) && access("fft.m", F_OK) == 0)
        Py_RETURN_NONE;
    Py_buffer xv;
    if (PyObject_GetBuffer(args[0], &xv,
                           PyBUF_ANY_CONTIGUOUS) != 0) {
        PyErr_Clear();
        Py_RETURN_NONE;
    }
    if (xv.len < (cx ? 16 : 8) * n) {
        PyBuffer_Release(&xv);
        Py_RETURN_NONE;
    }
    npy_intp dims[2];
    if (flags & 2) { dims[0] = n; dims[1] = 1; }
    else { dims[0] = 1; dims[1] = n; }
    PyObject *z = PyArray_SimpleNew(2, dims,
                                    NPY_COMPLEX128);
    if (!z) {
        PyBuffer_Release(&xv);
        return NULL;
    }
    double *zp = (double *)PyArray_DATA((PyArrayObject *)z);
    const double *x = (const double *)xv.buf;
    int rc;
    switch (n) {
    case 2:  rc = fft_snap_c(x, zp, 2, cx); break;
    case 4:  rc = fft_snap_c(x, zp, 4, cx); break;
    case 8:  rc = fft_snap_c(x, zp, 8, cx); break;
    case 16: rc = fft_snap_c(x, zp, 16, cx); break;
    case 32: rc = fft_snap_c(x, zp, 32, cx); break;
    default: rc = fft_snap_c(x, zp, 64, cx); break;
    }
    PyBuffer_Release(&xv);
    if (rc != 0) {
        Py_DECREF(z);
        Py_RETURN_NONE;
    }
    return z;
}

static PyMethodDef methods1421[] = {
    {"fft1421", (PyCFunction)(void *)fft1421,
     METH_FASTCALL, ""},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef module1421 = {
    PyModuleDef_HEAD_INIT, "taraz_speed1421", NULL, -1,
    methods1421, NULL, NULL, NULL, NULL
};
PyMODINIT_FUNC PyInit_taraz_speed1421(void) {
    import_array();
    return PyModule_Create(&module1421);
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


def _build_kernel(np, state1404, state1381):
    """Compile (or reuse cached) CPython extension,
    calibrate accuracy and speed; raise on failure.
    Returns the fastcall fn, or None when calibration
    says the predecessor already wins."""
    import ctypes
    import importlib.machinery
    import importlib.util
    import platform
    import shutil
    import statistics
    import subprocess
    import sys
    import sysconfig
    import tempfile
    import time

    key = hashlib.sha256(
        (_C_SRC + sys.version + np.__version__
         + platform.machine() + _cpu_flags()).encode()
    ).hexdigest()[:16]
    cache = os.environ.get("TARAZ_SPEED1421_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1421-{key}.so")
    if not os.path.exists(lib):
        cc = shutil.which("cc") or shutil.which("gcc") \
            or shutil.which("clang")
        if cc is None:
            raise RuntimeError("no C compiler")
        fd, src = tempfile.mkstemp(prefix="speed1421-",
                                   suffix=".c", dir=cache)
        tmp_lib = f"{lib}.{os.getpid()}.tmp"
        try:
            with os.fdopen(fd, "w") as f:
                f.write(_C_SRC)
            cmd = [cc, "-O3", "-fPIC", "-shared",
                   "-I" + sysconfig.get_paths()["include"],
                   "-I" + np.get_include(), src,
                   "-o", tmp_lib]
            # غلام: اول native، نشد ساده؛ کالیبراسیون
            # سرعت در هر حال گیت نهاییه.
            r = subprocess.run(
                cmd[:2] + ["-march=native"] + cmd[2:],
                capture_output=True, text=True, timeout=300)
            if r.returncode != 0:
                subprocess.run(cmd, check=True,
                               capture_output=True,
                               text=True, timeout=300)
            os.replace(tmp_lib, lib)
        finally:
            for p in (src, tmp_lib):
                try:
                    os.unlink(p)
                except OSError:
                    pass
    loader = importlib.machinery.ExtensionFileLoader(
        "taraz_speed1421", lib)
    spec = importlib.util.spec_from_loader(
        "taraz_speed1421", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    fn = mod.fft1421
    if os.environ.get("TARAZ_SPEED1421_FORCE") == "1":
        STATE["calib"] = "forced"
        return fn
    rng = np.random.default_rng(1421)
    worst = 0.0
    for n in _FFT_NS:
        for t in range(40):
            scale = 10.0 ** int(rng.integers(-100, 100))
            x = (rng.standard_normal(n) * scale).reshape(1, -1)
            cx = 0
            if t % 3 == 0:
                x = x + 1j * rng.standard_normal(n).reshape(
                    1, -1) * scale
                cx = 1
            col = 2 if t % 5 == 4 else 0
            if col:
                x = np.ascontiguousarray(x.T)
            # غلام: مرجع ستونی روی محور بلند؛ پیش‌فرض
            # نامپای محور آخره و برای ستون طولش یکه.
            ref = _snap_numpy(np, np.fft.fft(
                x, axis=0 if col else -1))
            z = fn(x, n, cx | col)  # probe bypassed
            if z is None:
                raise RuntimeError(
                    f"kernel delegated finite probe n={n}")
            if z.shape != ref.shape \
                    or z.dtype != ref.dtype:
                raise RuntimeError("kernel shape/dtype wrong")
            m = float(np.max(np.abs(ref))) or 1.0
            worst = max(worst, float(
                np.max(np.abs(z - ref))) / m)
    if worst > 1e-12:
        raise RuntimeError(
            f"kernel accuracy {worst:.3e} over tolerance")
    # Delegate codes: non-finite in, overflow out,
    # strided in must not be taken.
    for x in (np.array([[np.inf] + [1.0] * 15]),
              np.array([[np.nan] + [1.0] * 15]),
              np.ones((1, 16)) * 1e308,
              np.sin(np.arange(1, 33, dtype=float))[::2]
              .reshape(1, -1)):
        if fn(x, 16, 0) is not None:
            raise RuntimeError("kernel delegate code wrong")
    # Timing gate at n=16: fastcall with probe against
    # predecessor block (os.access + np.empty + step
    # 1404 kernel when ready, else os.access + NumPy
    # fft + snap). If fft.m sits in the cwd the new arm
    # delegates at once; the seat delegates then anyway,
    # so the gate passing is harmless.
    x = np.sin(np.arange(1, 17, dtype=float)).reshape(1, -1)
    old = None
    if state1404 is not None \
            and state1404.get("status") == "ready":
        old = state1404["dll"].fft1404
    # غلام: ۱۴۰۴ آماده نیست یعنی پیشینی واقعی c2c+اسنپه؛
    # گیت با همون سنجیده شه نه با اسنپ نامپای کند.
    c2c = None
    snap1381 = None
    if old is None:
        try:
            from scipy.fft._pocketfft import pypocketfft
            c2c = pypocketfft.c2c
        except Exception:
            c2c = None
        if state1381 is not None \
                and state1381.get("status") == "ready":
            snap1381 = state1381["dll"].snap1381
    from_buffer = ctypes.c_double.from_buffer
    addressof = ctypes.addressof
    _access = os.access
    _F_OK = os.F_OK
    _empty = np.empty
    _c128 = np.dtype(np.complex128)
    _id = id

    def kernel_arm():
        return fn(x, 16, 4)

    def pred_arm():
        _access("fft.m", _F_OK)
        if old is not None:
            z = _empty((1, 16), _c128)
            old(_id(x), _id(z), 16, 0)
            return z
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
    return fn


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1421") == "1":
        return {}
    np = H["np"]
    import ctypes
    import math

    import mr as _mr

    state1414 = getattr(_mr, "_speed1414_state", None)
    if state1414 is None:
        # غلام: پیشینی ۱۴۱۴ غایبه؛ صندلی ثبت نمی‌شه تا
        # killswitch اون معنا نگه داره.
        return {}
    state1404 = getattr(_mr, "_speed1404_state", None)
    state1396 = getattr(_mr, "_speed1396_state", None)
    state1381 = getattr(_mr, "_speed1381_state", None)
    state1388 = getattr(_mr, "_speed1388_state", None)
    state1359 = getattr(_mr, "_speed1359_state", None)
    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1421", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    # غلام: ارجاع‌های داغ در closure کشن؛ گاردها عین
    # ۱۴۱۴ن، فقط fft کرنل fastcall و پروب فیوز داره.
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _c128 = np.dtype(np.complex128)
    _empty = np.empty
    _from_buffer = ctypes.c_double.from_buffer
    _addressof = ctypes.addressof
    _isfinite = math.isfinite
    _enabled1414 = _mr._speed1414_enabled
    _hits1414 = _mr._speed1414_hits
    _enabled1404 = getattr(_mr, "_speed1404_enabled", None)
    _hits1404 = getattr(_mr, "_speed1404_hits", None)
    _enabled1396 = getattr(_mr, "_speed1396_enabled", None)
    _hits1396 = getattr(_mr, "_speed1396_hits", None)
    _enabled1381 = getattr(_mr, "_speed1381_enabled", None)
    _hits1381 = getattr(_mr, "_speed1381_hits", None)
    _enabled1388 = getattr(_mr, "_speed1388_enabled", None)
    _hits1388 = getattr(_mr, "_speed1388_hits", None)
    _enabled1359 = getattr(_mr, "_speed1359_enabled", None)
    _hits1359 = getattr(_mr, "_speed1359_hits", None)
    _fftk = [None]   # cached fastcall kernel fn once ready
    _sumk = [None]   # cached step-1414 sum kernel fn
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
                fn = _build_kernel(np, state1404, state1381)
            except Exception as e:  # noqa: BLE001
                STATE.update(
                    status="failed",
                    error=f"{type(e).__name__}: {e}")
            else:
                if fn is None:
                    STATE.update(status="disabled", dll=None)
                else:
                    STATE.update(status="ready", dll=fn)

        if os.environ.get("TARAZ_SPEED1421_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1421-build").start()
        return None

    def exec_top1421(self, st):
        # غلام: fft کرنل fastcall، sum/mean عین ۱۴۱۴ تا
        # مالیات صندلی اضافه نده.
        if not ENABLED[0] or not _enabled1414[0] \
                or _enabled1404 is None \
                or not _enabled1404[0] \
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
                flags = 4
            elif cols == 1:
                n = rows
                flags = 6
            else:
                return prev_exec(self, st)
            if n < 2 or n > 64 or n & (n - 1) \
                    or state1396 is None \
                    or state1381 is None \
                    or not _enabled1396[0] \
                    or not _enabled1381[0] \
                    or self._frames or self._profile_on \
                    or (self._echo_results
                        and st[-1] is not True) \
                    or self._path:
                # غلام: _path خالی نیست یعنی واگذار به
                # ۱۴۱۴ تا هر ورودی مسیر پروب شه.
                return prev_exec(self, st)
            if arr.dtype is _c128:
                flags |= 1
            elif arr.dtype is not _f64:
                return prev_exec(self, st)
            if "fft" in env or "fft" in self.functions \
                    or "fft" in self.classes \
                    or self._imports \
                    or self._import_wildcards:
                return prev_exec(self, st)
            fn = _fftk[0]
            if fn is False:
                # غلام: کرنل مرده؛ بی‌چک قفل واگذار.
                return prev_exec(self, st)
            if fn is None:
                fn = _ensure_kernel()
                if fn is None:
                    if STATE["status"] in ("failed",
                                           "disabled"):
                        _fftk[0] = False
                    return prev_exec(self, st)
                _fftk[0] = fn
            # غلام: پروب سایهٔ cwd تو کرنله؛ None یعنی
            # سایه هست یا غیرمتناهی/گام‌دار، همه واگذار.
            z = fn(arr, n, flags)
            if z is None:
                return prev_exec(self, st)
            target = st[1]
            old = env.get(target)
            if old is None or type(old) is _nd:
                env[target] = z
            else:
                self._set_var(target, z)
            _hits1381[0] += 1
            _hits1396[0] += 1
            _hits1404[0] += 1
            _hits1414[0] += 1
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
                    or state1396 is None \
                    or state1388 is None or state1359 is None \
                    or not _enabled1396[0] \
                    or not _enabled1388[0] \
                    or not _enabled1359[0] \
                    or self._frames or self._profile_on \
                    or (self._echo_results
                        and st[-1] is not True) \
                    or self._path:
                return prev_exec(self, st)
            if name in env \
                    or name in self.functions \
                    or name in self.classes \
                    or self._imports \
                    or self._import_wildcards:
                return prev_exec(self, st)
            fn = _sumk[0]
            if fn is None:
                if state1414["status"] != "ready" \
                        or state1359["status"] != "ready":
                    # غلام: کرنل ۱۴۱۴ آماده نیست؛ واگذار
                    # تا خود ۱۴۱۴ بیلدش رو شروع کنه.
                    return prev_exec(self, st)
                fn = state1414["dll"].sum1414
                _sumk[0] = fn
            try:
                ptr = _addressof(_from_buffer(arr))
            except TypeError:
                return prev_exec(self, st)
            val = fn(ptr, n, n if name == "mean" else 1,
                     1 if name == "mean" else 0)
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
            _hits1404[0] += 1
            _hits1414[0] += 1
            HITS[0] += 1
            return None
        return prev_exec(self, st)

    exec_top1421._speed1421 = True
    PATCHED.update({"_exec": exec_top1421})
    interp._exec = exec_top1421
    _mr._speed1421_originals = ORIGINALS
    _mr._speed1421_patched = PATCHED
    _mr._speed1421_enabled = ENABLED
    _mr._speed1421_hits = HITS
    _mr._speed1421_state = STATE
    return {}
