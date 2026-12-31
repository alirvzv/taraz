"""Step 1428 (speed lane): CPython METH_FASTCALL
sum/mean kernel (fused sum.m/mean.m shadow probe +
step 1414's fxch-rotation x87 pairwise leaf verbatim
in asm + 1x1 output allocation in one builtin call),
one lean top _exec seat above step 1421 taking the
ready sum/mean form with it plus step 1421's fft form
verbatim in effect (flat control, so fft pays no
extra seat traversal).

Why, measured before any change at HEAD step1425
(batch medians, process_time, loadavg ~0.9-1.1 on 4
cores, two runs): out=sum(vv); n=2000 costs
7.73-7.90 us against NumPy float64 3.70-3.86 us
(2.05-2.09x, different accuracy contract: Taraz
keeps long-double accumulation). Parts of the taken
path: from_buffer+addressof 0.38-0.39 us,
np.empty((1,1))+store 0.32-0.43 us, step 1414 ctypes
kernel direct with probe 3.47-3.55 us (2.17-2.22 us
without the probe, so the access(2) syscall is
~1.3 us of it and the ctypes call floor sits inside
both), math.isfinite and the seat guards the rest.
Step 1421 proved the same fusion for fft: one
METH_FASTCALL builtin doing probe + GetBuffer +
arithmetic + allocation removes the Python-side
from_buffer, the ctypes call and the np.empty/store
round trip. The closable block here is those three,
~0.7-0.8 us measured plus the ctypes floor; the
probe syscall (~1.2 us) and the pairwise leaf
(~1.9 us) stay.

Accuracy contract: bit-identical to step 1414, hence
to np.sum(dtype=longdouble) rounded once to float64
(mean dividing in extended precision first). The C
kernel's leaf asm, accumulator order, combine pairs
((r0+r1)+(r2+r3))+((r4+r5)+(r6+r7)), remainder
order and the +0 identity in the final conversion
are step 1414's verbatim, translated instruction for
instruction; only the call frame around them
changes. Calibration re-checks bit-identity against
NumPy longdouble on probes (probe bypassed there)
before enabling, and the guard test re-checks
bit-for-bit through the seat. Shadow present,
non-finite result (inf/NaN/overflow), strided input
and buffer failure all make the kernel return None
and the whole statement goes to the predecessor
stack untouched. Read-only input delegates too, as
steps 1388/1414 (their from_buffer path refuses it);
the kernel checks the buffer's readonly flag.

Scope: top-level assign out = sum(var) / mean(var),
plain string target, one plain variable, exact 2-D
float64 vector n>=16, step 1421's frame/profile/echo
and env/functions/classes/imports guards verbatim,
cwd shadow re-tested every call inside the kernel.
When self._path is non-empty the seat delegates
sum/mean whole to step 1421 (which probes each
entry); path users keep the old kernel, correctness
unchanged. The seat only takes sum/mean once steps
1414 and 1359 are ready, delegating until then so
their builds still trigger below; if this kernel
fails or calibration disables it, the seat delegates
everything and step 1421 stands alone. Fft branch is
step 1421's verbatim in effect, reusing its kernel;
if that kernel is not ready the seat delegates so
step 1421 triggers its own build. Predecessor flags
keep their meaning: 1421/1414/1404 flag off
delegates everything (so A/B toggling of any still
measures the whole stack below), 1396/1388/1359 off
delegates sum/mean, 1396/1381 off delegates fft; if
step 1421 is absent (killswitch) no seat is
registered. Hit counters of every predecessor are
incremented too. mr.py is untouched.

Kernel lifecycle mirrors step 1421: nothing compiles
at register; first eligible sum/mean call starts a
daemon build (cc/gcc/clang from PATH, Python.h from
sysconfig and NumPy headers from np.get_include(),
cache under $XDG_CACHE_HOME/taraz or ~/.cache/taraz,
keyed by source + Python + NumPy + machine + cpu
flags) and delegates until ready; failure (no
compiler, no headers, non-x86_64) marks the kernel
failed for the process. Calibration before enabling:
bit-identity against NumPy longdouble, delegate
codes for inf/NaN/overflow/strided, then interleaved
timing of the fastcall kernel with probe against
from_buffer + step 1414 kernel + np.empty/store, the
actual predecessor block; enable only on a clear
win. TARAZ_NO_SPEED1428=1 disables the patch,
TARAZ_SPEED1428_SYNC=1 builds synchronously on first
eligible use, TARAZ_SPEED1428_FORCE=1 skips
calibration. mr._speed1428_enabled / _hits / _state.

Maintenance constraint, same class as steps
1414/1421: if core _exec's assign branch, the
long-double sum contract or NumPy's pairwise order
changes, or a seat between 1421 and this one grows a
new effect on these forms, this layer must be
re-audited. When mr.py grows its own fast long-double
sum, delete this module together with 1359/1388/
1396/1404/1414/1421.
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

_MIN_N = 16  # sum/mean window, as step 1421
_FFT_NS = (2, 4, 8, 16, 32, 64)

_C_SRC = r"""
// غلام: کرنل fastcall گام ۱۴۲۸ — پروب سایهٔ sum.m/mean.m
// و برگ pairwise گام ۱۴۱۴ عیناً با همون asm و تخصیص خروجی
// ۱×۱ در یک فراخوان builtin؛ from_buffer و ctypes و
// np.empty سمت پایتون حذف می‌شن، خود syscall پروب
// (~۱٫۲µs) و برگ (~۱٫۹µs) می‌مونن. برگشت: آرایهٔ ۱×۱ یا
// None یعنی واگذاری کامل (سایه، غیرمتناهی، گام‌دار).
// flags: بیت۰ mean، بیت۱ پروب سایهٔ cwd (کالیبراسیون
// خاموشش می‌کنه). asm اینتل‌سینتکسه؛ با -masm=intel
// کامپایل می‌شه.
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <numpy/arrayobject.h>
#include <math.h>
#include <unistd.h>

#if !defined(__x86_64__)
#error "speed1428 leaf is x87 asm, x86_64 only"
#endif

typedef struct { unsigned long long w[2]; }
    __attribute__((aligned(16))) Ld;

// غلام: کمک‌تابع‌های long double عین ۱۴۱۴، دستوربه‌دستور.
static Ld ld_from_f64(double x) {
    Ld o = {{0, 0}};
    __asm__ volatile(
        "fld qword ptr [%[x]]\n\t"
        "fstp tbyte ptr [%[o]]"
        : : [x] "r" (&x), [o] "r" (&o) : "memory");
    return o;
}
static Ld ld_add_f64(Ld a, double x) {
    Ld o = {{0, 0}};
    __asm__ volatile(
        "fld tbyte ptr [%[a]]\n\t"
        "fadd qword ptr [%[x]]\n\t"
        "fstp tbyte ptr [%[o]]"
        : : [a] "r" (&a), [x] "r" (&x), [o] "r" (&o)
        : "memory");
    return o;
}
static Ld ld_add(Ld a, Ld b) {
    Ld o = {{0, 0}};
    __asm__ volatile(
        "fld tbyte ptr [%[a]]\n\t"
        "fld tbyte ptr [%[b]]\n\t"
        "faddp st(1)\n\t"
        "fstp tbyte ptr [%[o]]"
        : : [a] "r" (&a), [b] "r" (&b), [o] "r" (&o)
        : "memory");
    return o;
}
static double ld_to_f64(Ld a, long long divisor) {
    // غلام: عین ۱۳۵۹/۱۴۱۴؛ هویت +0 تا بردار تمام ‎-0‎
    // جمعش +0 شه، تقسیم mean در دقت توسعه‌یافته.
    double o = 0.0;
    if (divisor > 1) {
        __asm__ volatile(
            "fldz\n\t"
            "fld tbyte ptr [%[a]]\n\t"
            "faddp st(1)\n\t"
            "fild qword ptr [%[d]]\n\t"
            "fdivp st(1)\n\t"
            "fstp qword ptr [%[o]]"
            : : [a] "r" (&a), [d] "r" (&divisor),
                [o] "r" (&o) : "memory");
    } else {
        __asm__ volatile(
            "fldz\n\t"
            "fld tbyte ptr [%[a]]\n\t"
            "faddp st(1)\n\t"
            "fstp qword ptr [%[o]]"
            : : [a] "r" (&a), [o] "r" (&o) : "memory");
    }
    return o;
}

// Leaf 8<=n<=128: r0..r7 all in the x87 stack (top
// r0), groups added by fxch rotation, combine tree
// in-asm. Verbatim step 1414.
static Ld leaf1428(const double *a, long n) {
    long groups = (n / 8) - 1;
    Ld out = {{0, 0}};
    const double *q;
    __asm__ volatile(
        "fld qword ptr [%[p] + 56]\n\t"
        "fld qword ptr [%[p] + 48]\n\t"
        "fld qword ptr [%[p] + 40]\n\t"
        "fld qword ptr [%[p] + 32]\n\t"
        "fld qword ptr [%[p] + 24]\n\t"
        "fld qword ptr [%[p] + 16]\n\t"
        "fld qword ptr [%[p] + 8]\n\t"
        "fld qword ptr [%[p]]\n\t"
        "lea %[q], [%[p] + 64]\n\t"
        "test %[g], %[g]\n\t"
        "jz 3f\n\t"
        "2:\n\t"
        "fadd qword ptr [%[q]]\n\t"      "fxch st(7)\n\t"
        "fadd qword ptr [%[q] + 56]\n\t" "fxch st(6)\n\t"
        "fadd qword ptr [%[q] + 48]\n\t" "fxch st(5)\n\t"
        "fadd qword ptr [%[q] + 40]\n\t" "fxch st(4)\n\t"
        "fadd qword ptr [%[q] + 32]\n\t" "fxch st(3)\n\t"
        "fadd qword ptr [%[q] + 24]\n\t" "fxch st(2)\n\t"
        "fadd qword ptr [%[q] + 16]\n\t" "fxch st(1)\n\t"
        "fadd qword ptr [%[q] + 8]\n\t"  "fxch st(7)\n\t"
        "add %[q], 64\n\t"
        "dec %[g]\n\t"
        "jnz 2b\n\t"
        "3:\n\t"
        // ((r0+r1)+(r2+r3))+((r4+r5)+(r6+r7)), r0..r7
        "faddp st(1)\n\t"
        "fxch st(1)\n\t" "faddp st(2)\n\t"
        "faddp st(1)\n\t"
        "fxch st(1)\n\t" "faddp st(2)\n\t"
        "fxch st(2)\n\t" "faddp st(3)\n\t"
        "fxch st(2)\n\t" "faddp st(2)\n\t"
        "faddp st(1)\n\t"
        "fstp tbyte ptr [%[s]]"
        : [g] "+r" (groups), [q] "=r" (q)
        : [p] "r" (a), [s] "r" (&out)
        : "memory", "cc");
    return out;
}

static Ld pairwise1428(const double *a, long n) {
    if (n < 8) {
        Ld s = ld_from_f64(0.0);
        for (long i = 0; i < n; i++)
            s = ld_add_f64(s, a[i]);
        return s;
    }
    if (n <= 128) {
        Ld s = leaf1428(a, n);
        long i = n - (n % 8);
        while (i < n) {
            s = ld_add_f64(s, a[i]);
            i++;
        }
        return s;
    }
    long h = n / 2;
    h -= h % 8;
    Ld l = pairwise1428(a, h);
    Ld r = pairwise1428(a + h, n - h);
    return ld_add(l, r);
}

// sum1428(arr, n, flags) -> 1x1 array or None
static PyObject *sum1428(PyObject *self,
                         PyObject *const *args,
                         Py_ssize_t nargs) {
    (void)self;
    if (nargs != 3) {
        PyErr_SetString(PyExc_TypeError, "3 args");
        return NULL;
    }
    long n = PyLong_AsLong(args[1]);
    long flags = PyLong_AsLong(args[2]);
    if (n < 1)
        Py_RETURN_NONE;
    int mean = (flags & 1) != 0;
    if ((flags & 2)
            && access(mean ? "mean.m" : "sum.m",
                      F_OK) == 0)
        Py_RETURN_NONE;
    Py_buffer xv;
    if (PyObject_GetBuffer(args[0], &xv,
                           PyBUF_ANY_CONTIGUOUS) != 0) {
        PyErr_Clear();
        Py_RETURN_NONE;
    }
    // غلام: فقط‌خواندنی واگذار می‌شه عین ۱۳۸۸/۱۴۱۴.
    if (xv.readonly || xv.len < 8 * n) {
        PyBuffer_Release(&xv);
        Py_RETURN_NONE;
    }
    double val = ld_to_f64(
        pairwise1428((const double *)xv.buf, n),
        mean ? n : 1);
    PyBuffer_Release(&xv);
    // غلام: نتیجهٔ غیرمتناهی یعنی واگذاری تا نتیجهٔ
    // دقیق پیشینی بایسته؛ تخصیص بعد از این چکه.
    if (!isfinite(val))
        Py_RETURN_NONE;
    npy_intp dims[2] = {1, 1};
    PyObject *out = PyArray_SimpleNew(2, dims,
                                      NPY_DOUBLE);
    if (!out)
        return NULL;
    *(double *)PyArray_DATA((PyArrayObject *)out) = val;
    return out;
}

static PyMethodDef methods1428[] = {
    {"sum1428", (PyCFunction)(void *)sum1428,
     METH_FASTCALL, ""},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef module1428 = {
    PyModuleDef_HEAD_INIT, "taraz_speed1428", NULL, -1,
    methods1428, NULL, NULL, NULL, NULL
};
PyMODINIT_FUNC PyInit_taraz_speed1428(void) {
    import_array();
    return PyModule_Create(&module1428);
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


def _build_kernel(np, state1414):
    """Compile (or reuse cached) CPython extension,
    calibrate bit-identity and speed; raise on failure.
    Returns the fastcall fn, or None when calibration
    says the predecessor already wins."""
    import ctypes
    import importlib.machinery
    import importlib.util
    import platform
    import shutil
    import statistics
    import struct
    import subprocess
    import sys
    import sysconfig
    import tempfile
    import time

    key = hashlib.sha256(
        (_C_SRC + sys.version + np.__version__
         + platform.machine() + _cpu_flags()).encode()
    ).hexdigest()[:16]
    cache = os.environ.get("TARAZ_SPEED1428_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1428-{key}.so")
    if not os.path.exists(lib):
        cc = shutil.which("cc") or shutil.which("gcc") \
            or shutil.which("clang")
        if cc is None:
            raise RuntimeError("no C compiler")
        fd, src = tempfile.mkstemp(prefix="speed1428-",
                                   suffix=".c", dir=cache)
        tmp_lib = f"{lib}.{os.getpid()}.tmp"
        try:
            with os.fdopen(fd, "w") as f:
                f.write(_C_SRC)
            # غلام: -masm=intel چون asm برگ اینتل‌سینتکسه.
            cmd = [cc, "-O3", "-masm=intel", "-fPIC",
                   "-shared",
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
        "taraz_speed1428", lib)
    spec = importlib.util.spec_from_loader(
        "taraz_speed1428", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    fn = mod.sum1428
    if os.environ.get("TARAZ_SPEED1428_FORCE") == "1":
        STATE["calib"] = "forced"
        return fn
    rng = np.random.default_rng(1428)
    for n in (16, 17, 100, 128, 129, 2000):
        for t in range(30):
            scale = 10.0 ** int(rng.integers(-150, 150))
            x = rng.standard_normal(n) * scale
            if t % 7 == 0:
                x[::max(1, n // 3)] *= 1e16
            if t % 5 == 4:
                x = np.ascontiguousarray(x.reshape(-1, 1))
            else:
                x = x.reshape(1, -1)
            ref = np.sum(x, dtype=np.longdouble)
            for mean, want in (
                    (0, float(ref)),
                    (1, float(ref / np.longdouble(n)))):
                got = fn(x, n, mean)  # probe bypassed
                if got is None:
                    raise RuntimeError(
                        f"kernel delegated finite probe n={n}")
                if got.shape != (1, 1) \
                        or got.dtype != np.dtype(np.float64):
                    raise RuntimeError(
                        "kernel shape/dtype wrong")
                if struct.pack("<d", float(got[0, 0])) \
                        != struct.pack("<d", want):
                    raise RuntimeError(
                        f"kernel not bit-identical n={n}")
    # All -0 sums to +0 through the identity, as 1414.
    z = fn(np.full((1, 16), -0.0), 16, 0)
    if z is None or struct.pack("<d", float(z[0, 0])) \
            != struct.pack("<d", 0.0):
        raise RuntimeError("kernel -0 identity wrong")
    # Delegate codes: non-finite in, overflow out,
    # strided and read-only in must not be taken.
    for x in (np.array([[np.inf] + [1.0] * 15]),
              np.array([[np.nan] + [1.0] * 15]),
              np.ones((1, 16)) * 1e308,
              np.sin(np.arange(1, 33, dtype=float))[::2]
              .reshape(1, -1),
              np.frombuffer(np.arange(16, dtype=float)
                            .tobytes(),
                            dtype=float).reshape(1, -1)):
        if fn(x, 16, 0) is not None:
            raise RuntimeError("kernel delegate code wrong")
    # Timing gate at n=2000: fastcall with probe against
    # the predecessor block (from_buffer + step 1414
    # kernel with its fused probe + np.empty/store +
    # isfinite). If sum.m sits in the cwd the new arm
    # delegates at once; the seat delegates then anyway,
    # so the gate passing is harmless.
    import math
    x = np.arange(1, 2001, dtype=float).reshape(1, -1)
    old = None
    if state1414 is not None \
            and state1414.get("status") == "ready":
        old = state1414["dll"].sum1414
    from_buffer = ctypes.c_double.from_buffer
    addressof = ctypes.addressof
    _empty = np.empty
    _isfinite = math.isfinite

    def kernel_arm():
        return fn(x, 2000, 2)

    def pred_arm():
        if old is not None:
            val = old(addressof(from_buffer(x)), 2000, 1, 0)
            if not _isfinite(val):
                return None
            out = _empty((1, 1))
            out[0, 0] = val
            return out
        return float(np.sum(x, dtype=np.longdouble))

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
    STATE["calib"] = {"pred_us": t_pred * 1e6,
                      "kernel_us": t_ke * 1e6}
    if t_ke >= 0.92 * t_pred:
        return None
    return fn


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1428") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    state1421 = getattr(_mr, "_speed1421_state", None)
    if state1421 is None:
        # غلام: پیشینی ۱۴۲۱ غایبه؛ صندلی ثبت نمی‌شه تا
        # killswitch اون معنا نگه داره.
        return {}
    state1414 = getattr(_mr, "_speed1414_state", None)
    state1404 = getattr(_mr, "_speed1404_state", None)
    state1396 = getattr(_mr, "_speed1396_state", None)
    state1381 = getattr(_mr, "_speed1381_state", None)
    state1388 = getattr(_mr, "_speed1388_state", None)
    state1359 = getattr(_mr, "_speed1359_state", None)
    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1428", False):
        return {}
    prev_exec = interp._exec
    ORIGINALS.update({"_exec": prev_exec})

    # غلام: ارجاع‌های داغ در closure کشن؛ گاردها عین
    # ۱۴۲۱ن، فقط sum/mean کرنل fastcall و پروب فیوز داره.
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _c128 = np.dtype(np.complex128)
    _enabled1421 = _mr._speed1421_enabled
    _hits1421 = _mr._speed1421_hits
    _enabled1414 = getattr(_mr, "_speed1414_enabled", None)
    _hits1414 = getattr(_mr, "_speed1414_hits", None)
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
    _sumk = [None]   # cached fastcall kernel fn once ready
    _fftk = [None]   # cached step-1421 fft kernel fn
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
                fn = _build_kernel(np, state1414)
            except Exception as e:  # noqa: BLE001
                STATE.update(
                    status="failed",
                    error=f"{type(e).__name__}: {e}")
            else:
                if fn is None:
                    STATE.update(status="disabled", dll=None)
                else:
                    STATE.update(status="ready", dll=fn)

        if os.environ.get("TARAZ_SPEED1428_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1428-build").start()
        return None

    def exec_top1428(self, st):
        # غلام: sum/mean کرنل fastcall، fft عین ۱۴۲۱ تا
        # مالیات صندلی اضافه نده. کرنل خودمون مرده باشه
        # همه‌چیز واگذار می‌شه و ۱۴۲۱ تنها می‌مونه.
        if not ENABLED[0] or not _enabled1421[0] \
                or _enabled1414 is None \
                or not _enabled1414[0] \
                or _enabled1404 is None \
                or not _enabled1404[0] \
                or _sumk[0] is False \
                or st[0] != "assign" \
                or type(st[1]) is not str:
            return prev_exec(self, st)
        rhs = st[2]
        if type(rhs) is not tuple or len(rhs) != 3 \
                or rhs[0] != "call":
            return prev_exec(self, st)
        name = rhs[1]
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
                # غلام: _path خالی نیست یعنی واگذار به
                # ۱۴۲۱ تا هر ورودی مسیر پروب شه.
                return prev_exec(self, st)
            if name in env \
                    or name in self.functions \
                    or name in self.classes \
                    or self._imports \
                    or self._import_wildcards:
                return prev_exec(self, st)
            fn = _sumk[0]
            if fn is None:
                if state1414 is None \
                        or state1414["status"] != "ready" \
                        or state1359["status"] != "ready":
                    # غلام: کرنل‌های پیشینی آماده نیستن؛
                    # واگذار تا خودشون بیلد رو شروع کنن.
                    return prev_exec(self, st)
                fn = _ensure_kernel()
                if fn is None:
                    if STATE["status"] in ("failed",
                                           "disabled"):
                        _sumk[0] = False
                    return prev_exec(self, st)
                _sumk[0] = fn
            # غلام: پروب سایهٔ cwd تو کرنله؛ None یعنی
            # سایه هست یا غیرمتناهی/گام‌دار، همه واگذار.
            out = fn(arr, n,
                     3 if name == "mean" else 2)
            if out is None:
                return prev_exec(self, st)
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
            _hits1421[0] += 1
            HITS[0] += 1
            return None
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
                # ۱۴۲۱ تا هر ورودی مسیر پروب شه.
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
            if fn is None:
                if state1421["status"] != "ready":
                    # غلام: کرنل ۱۴۲۱ آماده نیست؛ واگذار
                    # تا خود ۱۴۲۱ بیلدش رو شروع کنه.
                    return prev_exec(self, st)
                fn = state1421["dll"]
                _fftk[0] = fn
            # غلام: پروب سایهٔ cwd تو کرنل ۱۴۲۱ه؛ None
            # یعنی سایه یا غیرمتناهی/گام‌دار، همه واگذار.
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
            _hits1421[0] += 1
            HITS[0] += 1
            return None
        return prev_exec(self, st)

    exec_top1428._speed1428 = True
    PATCHED.update({"_exec": exec_top1428})
    interp._exec = exec_top1428
    _mr._speed1428_originals = ORIGINALS
    _mr._speed1428_patched = PATCHED
    _mr._speed1428_enabled = ENABLED
    _mr._speed1428_hits = HITS
    _mr._speed1428_state = STATE
    return {}
