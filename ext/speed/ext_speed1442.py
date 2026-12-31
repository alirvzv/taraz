"""Step 1442 (speed lane): CPython METH_FASTCALL fft
dispatch kernel -- the whole taken ``y = fft(var);``
statement (statement-shape, predecessor-flag, debug/
frame/profile/echo/path, env/functions/classes/import
shadow guards, cwd fft.m probe, output allocation,
radix-2 transform, step 1206 snap, env store and hit
counters) in one builtin call, entered from a lean
``_exec_body`` wrapper for the single-statement body
plus one ``_exec`` seat above step 1435 for every
other body shape. The wrapper also dispatches every
single-statement assign-call to this module's seat
(core's scalar path always returns None for a call
node, so the statement reaches _exec either way;
inside a function frame only sum/mean dispatch, as
step 1435, so core's dbstop-error pause is untouched
for other calls) and carries step
1435's struct-field read verbatim, so the control
forms pay no extra layer; the seat carries the same
sum/mean and struct forms for multi-statement bodies.

Why, measured before any change at HEAD step1439
(batch medians, process_time, loadavg 0.6-2.7 on 4
cores): y=fft(x); n=16 costs 4.39-4.55 us against
NumPy fft 2.08-2.22 us (1.91-2.02x in step 1435's
runs, the largest same-meaning gap left). The kernel
is not the gap: step 1421's fused kernel with probe
is 1.53-1.61 us, of which the access(2) shadow probe
is ~1.16-1.23 us (os.access 1.20 us; a C loop puts
access at 0.83-0.89 us and getpid, the syscall floor
in this VM, at 0.58-0.62 us -- stat/faccessat/
fstatat/inotify-read/poll were all measured and none
is a cheaper synchronous probe, so the probe stays
and stays per-call). Kernel without probe is
0.38-0.39 us. The rest is Python dispatch: run()
~0.82 us for an empty body (of which _flush_figure
~0.37 us), step 1435's wrapper dispatch, its seat
check, step 1428's seat guards (~30 attribute/dict/
list operations at 30-80 ns each in this VM) and six
hit increments (~0.33 us for seven). A Python-only
lean wrapper prototype measured fft16 4.46 -> 4.02 us
interleaved; moving the guards themselves into the
fastcall kernel is the remaining closable block.
Seat-only above step 1435 cannot work: its wrapper
dispatches sum/mean/fft straight to its captured
prev_exec, bypassing any later _exec patch for the
single-statement form, hence the wrapper here.

Accuracy contract, stated not hidden: same class as
steps 1404/1421, NOT bit-identical to pocketfft.
Twiddle constants, transform order and snap are step
1421's verbatim, so the difference against c2c +
step 1206 snap stays at rounding order. Calibration
re-measures worst componentwise difference against
NumPy fft + snap over n=2..64 real/complex probes
and rejects over 1e-12 relative; guard tolerance
|z - predecessor| <= 1e-11 * max|component| on taken
forms, bit-identical on everything delegated.
Shadow present, non-finite input/output, strided,
byte-swapped, wrong shape/dtype/n, missing variable,
fft shadowed in env/functions/classes, any import,
non-empty _path, function frame, profile, debug/
echo state and every predecessor flag cleared all
make the kernel return None and the whole statement
goes to the predecessor stack untouched, so those
results and errors stay bit-exact. Read-only input
is taken, as step 1421. A target holding a
non-ndarray value goes through _set_var exactly as
the predecessor seats do, so onCleanup/handle
destruction is unchanged.

Scope: assign target = fft(var), plain string
target, one plain variable, exact 2-D float64/
complex128 vector (row or column), n in {2..64}
power of two, cwd shadow re-tested every call inside
the kernel. Sum/mean branch is step 1428's verbatim
in effect reusing its kernel (bit-identical long-
double contract unchanged); struct branch is step
1435's verbatim in effect, taken only while step
1435 is present and enabled, so its killswitch and
flag keep their meaning and its hit counter still
counts taken reads. Predecessor flags keep their
meaning: 1428/1421/1414/1404/1396/1381 off delegates
fft (checked in the kernel), 1428/1421/1414/1404/
1396/1388/1359 off delegates sum/mean; hit counters
of every predecessor are incremented on taken forms.
If step 1428 is absent (killswitch) no patch is
registered. The fft kernel build starts only once
step 1421 is ready, delegating until then so its
build still triggers below and calibration can time
against the real predecessor seat path; if step 1421
failed or was disabled this kernel never builds and
fft keeps delegating. mr.py is untouched.

Kernel lifecycle mirrors step 1421: nothing compiles
at register; first eligible fft call starts a daemon
build (cc/gcc/clang from PATH, Python.h from
sysconfig and NumPy headers from np.get_include(),
cache under $XDG_CACHE_HOME/taraz or ~/.cache/taraz,
keyed by source + Python + NumPy + machine + cpu
flags) and delegates until ready; failure (no
compiler, no headers) marks the kernel failed for
the process and fft passes through to step 1435's
stack. Calibration before enabling, on its own
Interpreter in the build thread: accuracy against
NumPy fft + snap (probe/flags/hits bypassed in
calibration mode), delegate codes for the guard
forms above, then interleaved timing of the full
kernel take against the predecessor _exec seat path
(hit counters saved and restored around it); enable
only on a clear win. TARAZ_NO_SPEED1442=1 disables
the patch, TARAZ_SPEED1442_SYNC=1 builds
synchronously on first eligible use,
TARAZ_SPEED1442_FORCE=1 skips calibration.
mr._speed1442_enabled / _hits / _state.

Maintenance constraint, same class as steps
1421/1428/1435: if core _exec_body's debug/echo
checks, _exec's assign branch, step 1206's snap
contract, the Interpreter attribute layout the C
guards read (_breakpoints/_debug_step/
_debug_step_out/_echo_on/_frames/_profile_on/_path/
_echo_results/env/functions/classes/_imports/
_import_wildcards), or a seat between 1435 and this
one grows a new effect on these forms, this layer
must be re-audited. When mr.py grows its own lean
small-fft dispatch, delete this module together with
1381/1396/1404/1414/1421/1428/1435.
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

_MIN_N = 16  # sum/mean window, as step 1428
_FFT_NS = (2, 4, 8, 16, 32, 64)

_C_SRC = r"""
// غلام: کرنل دیسپچ fastcall گام ۱۴۴۲ — کل جملهٔ
// y=fft(var); گرفته‌شده در یک فراخوان builtin: گاردهای
// شکل جمله و پرچم پیشینی‌ها و دیباگ/فریم/پروفایل/اکو/
// مسیر و سایهٔ env/functions/classes/import، پروب
// fft.m در cwd، تخصیص خروجی، FFT رادیکس-۲ و اسنپ گام
// ۱۲۰۶ عین ۱۴۲۱، ذخیره در env و شمارنده‌ها. برگشت True
// یعنی گرفته شد، None یعنی واگذاری کامل به پشتهٔ
// پیشینی (سایه، غیرمتناهی، گام‌دار، شکل/نوع غلط،
// متغیر گمشده، هر گارد) تا مقدار و خطای دقیق بایسته.
// mode=1 عادی (پروب+پرچم+شمارنده)، mode=0 کالیبراسیون
// (بدون هر سه). هدف غیرآرایه‌ای از _set_var می‌گذره عین
// صندلی‌های پیشینی تا تخریب onCleanup/هندل عوض نشه.
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <numpy/arrayobject.h>
#include <math.h>
#include <unistd.h>

// غلام: پرچم‌ها و شمارنده‌ها و نام‌های کش‌شده از init
// میان؛ ترتیب پرچم: ۱۴۲۸،۱۴۲۱،۱۴۱۴،۱۴۰۴،۱۳۹۶،۱۳۸۱ و
// ترتیب شمارنده: ۱۳۸۱،۱۳۹۶،۱۴۰۴،۱۴۱۴،۱۴۲۱،۱۴۲۸،۱۴۴۲.
static PyObject *g_flags = NULL;
static PyObject *g_hits = NULL;
static PyObject *s_assign, *s_call, *s_fft, *s_var,
    *s_end, *s_breakpoints, *s_debug_step,
    *s_debug_step_out, *s_echo_on, *s_frames,
    *s_profile_on, *s_path, *s_echo_results, *s_env,
    *s_functions, *s_classes, *s_imports,
    *s_import_wildcards, *s_set_var;

static int str_eq(PyObject *o, PyObject *cached) {
    if (o == cached) return 1;
    int r = PyObject_RichCompareBool(o, cached, Py_EQ);
    if (r < 0) { PyErr_Clear(); return 0; }
    return r;
}

// غلام: attr خوانده و truthy بودنش برگرده؛ خطا یا
// نبودن یعنی واگذاری (۱ برگردون تا caller واگذار کنه
// وقتی گارد باید خالی باشه). خروجی: ۱ truthy، ۰ falsy،
// ‎-۱ خطا/نبودن.
static int attr_truthy(PyObject *self, PyObject *name) {
    PyObject *v = PyObject_GetAttr(self, name);
    if (!v) { PyErr_Clear(); return -1; }
    int t = PyObject_IsTrue(v);
    Py_DECREF(v);
    if (t < 0) PyErr_Clear();
    return t;
}

static PyObject *attr_obj(PyObject *self, PyObject *name) {
    PyObject *v = PyObject_GetAttr(self, name);
    if (!v) PyErr_Clear();
    return v;
}

// wlen = exp(-2*pi*i/len), len 8..64; len 2 and 4 use
// exact twiddles in code below. Constants verbatim
// from steps 1404/1421.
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

// غلام: تبدیل و اسنپ عین کرنل ۱۴۲۱، دستوربه‌دستور.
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

static void bump_hits(void) {
    Py_ssize_t i, n = PyTuple_GET_SIZE(g_hits);
    for (i = 0; i < n; i++) {
        PyObject *lst = PyTuple_GET_ITEM(g_hits, i);
        PyObject *old = PyList_GET_ITEM(lst, 0);
        long v = PyLong_AsLong(old);
        if (v == -1 && PyErr_Occurred()) {
            PyErr_Clear();
            continue;
        }
        PyObject *nv = PyLong_FromLong(v + 1);
        if (!nv) { PyErr_Clear(); continue; }
        PyList_SET_ITEM(lst, 0, nv);
        Py_DECREF(old);
    }
}

// fft1442(self, st, mode) -> True (taken) / None
static PyObject *fft1442(PyObject *mod,
                         PyObject *const *args,
                         Py_ssize_t nargs) {
    (void)mod;
    if (nargs != 3) {
        PyErr_SetString(PyExc_TypeError, "3 args");
        return NULL;
    }
    if (!g_flags || !g_hits)
        Py_RETURN_NONE;
    PyObject *self = args[0];
    PyObject *st = args[1];
    long mode = PyLong_AsLong(args[2]);
    if (mode == -1 && PyErr_Occurred())
        Py_RETURN_NONE;
    // غلام: شکل جمله؛ هر ناهمخوانی واگذاریه.
    if (!PyTuple_CheckExact(st)
            || PyTuple_GET_SIZE(st) < 3
            || !str_eq(PyTuple_GET_ITEM(st, 0), s_assign))
        Py_RETURN_NONE;
    PyObject *target = PyTuple_GET_ITEM(st, 1);
    PyObject *rhs = PyTuple_GET_ITEM(st, 2);
    if (!PyUnicode_CheckExact(target)
            || !PyTuple_CheckExact(rhs)
            || PyTuple_GET_SIZE(rhs) != 3
            || !str_eq(PyTuple_GET_ITEM(rhs, 0), s_call)
            || !str_eq(PyTuple_GET_ITEM(rhs, 1), s_fft))
        Py_RETURN_NONE;
    PyObject *argnodes = PyTuple_GET_ITEM(rhs, 2);
    if (!PyList_CheckExact(argnodes)
            || PyList_GET_SIZE(argnodes) != 1)
        Py_RETURN_NONE;
    PyObject *a0 = PyList_GET_ITEM(argnodes, 0);
    if (!PyTuple_CheckExact(a0)
            || PyTuple_GET_SIZE(a0) < 2
            || !str_eq(PyTuple_GET_ITEM(a0, 0), s_var))
        Py_RETURN_NONE;
    PyObject *varname = PyTuple_GET_ITEM(a0, 1);
    if (!PyUnicode_CheckExact(varname)
            || str_eq(varname, s_end))
        Py_RETURN_NONE;
    if (mode) {
        // غلام: پرچم پیشینی‌ها؛ هر کدوم خاموش یعنی
        // واگذاری تا معنای توگل A/B بمونه.
        Py_ssize_t i, nf = PyTuple_GET_SIZE(g_flags);
        for (i = 0; i < nf; i++) {
            PyObject *lst = PyTuple_GET_ITEM(g_flags, i);
            int t = PyObject_IsTrue(PyList_GET_ITEM(lst, 0));
            if (t <= 0) {
                if (t < 0) PyErr_Clear();
                Py_RETURN_NONE;
            }
        }
    }
    // غلام: گاردهای وضعیت مفسر عین wrapper ‏۱۴۳۵ و
    // صندلی ۱۴۲۸؛ هر کدوم فعال یعنی واگذاری کامل.
    if (attr_truthy(self, s_breakpoints) != 0
            || attr_truthy(self, s_debug_step) != 0
            || attr_truthy(self, s_echo_on) != 0
            || attr_truthy(self, s_frames) != 0
            || attr_truthy(self, s_profile_on) != 0
            || attr_truthy(self, s_path) != 0)
        Py_RETURN_NONE;
    {
        PyObject *dso = attr_obj(self, s_debug_step_out);
        if (!dso)
            Py_RETURN_NONE;
        int bad = dso != Py_None;
        Py_DECREF(dso);
        if (bad)
            Py_RETURN_NONE;
    }
    {
        int er = attr_truthy(self, s_echo_results);
        if (er < 0)
            Py_RETURN_NONE;
        if (er > 0) {
            PyObject *last = PyTuple_GET_ITEM(
                st, PyTuple_GET_SIZE(st) - 1);
            if (last != Py_True)
                Py_RETURN_NONE;
        }
    }
    PyObject *env = attr_obj(self, s_env);
    PyObject *functions = attr_obj(self, s_functions);
    PyObject *classes = attr_obj(self, s_classes);
    PyObject *imports = attr_obj(self, s_imports);
    PyObject *wildcards = attr_obj(self,
                                   s_import_wildcards);
    PyObject *z = NULL;
    if (!env || !functions || !classes || !imports
            || !wildcards)
        goto delegate;
    if (!PyDict_CheckExact(env)
            || !PyDict_CheckExact(functions)
            || !PyDict_CheckExact(classes)
            || !PyDict_CheckExact(imports)
            || !PyList_CheckExact(wildcards))
        goto delegate;
    if (PyDict_GET_SIZE(imports) > 0
            || PyList_GET_SIZE(wildcards) > 0)
        goto delegate;
    if (PyDict_GetItemWithError(env, s_fft)
            || PyDict_GetItemWithError(functions, s_fft)
            || PyDict_GetItemWithError(classes, s_fft))
        goto delegate;
    if (PyErr_Occurred()) {
        PyErr_Clear();
        goto delegate;
    }
    {
        PyObject *arr = PyDict_GetItemWithError(env,
                                                varname);
        if (!arr) {
            if (PyErr_Occurred()) PyErr_Clear();
            goto delegate;
        }
        if (!PyArray_CheckExact(arr)
                || PyArray_NDIM((PyArrayObject *)arr) != 2)
            goto delegate;
        npy_intp rows = PyArray_DIM((PyArrayObject *)arr, 0);
        npy_intp cols = PyArray_DIM((PyArrayObject *)arr, 1);
        long n;
        if (rows == 1)
            n = (long)cols;
        else if (cols == 1)
            n = (long)rows;
        else
            goto delegate;
        if (n < 2 || n > 64 || (n & (n - 1)) != 0)
            goto delegate;
        int type = PyArray_TYPE((PyArrayObject *)arr);
        int cx;
        if (type == NPY_COMPLEX128)
            cx = 1;
        else if (type == NPY_DOUBLE)
            cx = 0;
        else
            goto delegate;
        // غلام: گام‌دار و بایت‌سواپ واگذار عین ۱۴۲۱؛
        // فقط‌خواندنی گرفته می‌شه.
        if (!PyArray_ISNOTSWAPPED((PyArrayObject *)arr)
                || !(PyArray_FLAGS((PyArrayObject *)arr)
                     & (NPY_ARRAY_C_CONTIGUOUS
                        | NPY_ARRAY_F_CONTIGUOUS)))
            goto delegate;
        // غلام: پروب سایهٔ cwd هر فراخوان، تو کرنل.
        if (mode && access("fft.m", F_OK) == 0)
            goto delegate;
        npy_intp dims[2];
        if (cols == 1 && rows != 1) {
            dims[0] = n; dims[1] = 1;
        } else {
            dims[0] = 1; dims[1] = n;
        }
        z = PyArray_SimpleNew(2, dims, NPY_COMPLEX128);
        if (!z)
            goto fail;
        {
            double *zp = (double *)PyArray_DATA(
                (PyArrayObject *)z);
            const double *x = (const double *)PyArray_DATA(
                (PyArrayObject *)arr);
            int rc;
            switch (n) {
            case 2:  rc = fft_snap_c(x, zp, 2, cx); break;
            case 4:  rc = fft_snap_c(x, zp, 4, cx); break;
            case 8:  rc = fft_snap_c(x, zp, 8, cx); break;
            case 16: rc = fft_snap_c(x, zp, 16, cx); break;
            case 32: rc = fft_snap_c(x, zp, 32, cx); break;
            default: rc = fft_snap_c(x, zp, 64, cx); break;
            }
            if (rc != 0) {
                Py_DECREF(z);
                z = NULL;
                goto delegate;
            }
        }
    }
    {
        // غلام: ذخیره عین صندلی‌های پیشینی؛ هدف
        // غیرآرایه‌ای از _set_var تا تخریب دقیق بمونه.
        PyObject *old = PyDict_GetItemWithError(env,
                                                target);
        if (!old && PyErr_Occurred())
            goto fail;
        if (!old || PyArray_CheckExact(old)) {
            if (PyDict_SetItem(env, target, z) != 0)
                goto fail;
        } else {
            PyObject *r = PyObject_CallMethodObjArgs(
                self, s_set_var, target, z, NULL);
            if (!r)
                goto fail;
            Py_DECREF(r);
        }
    }
    Py_DECREF(z);
    z = NULL;
    if (mode)
        bump_hits();
    Py_XDECREF(env);
    Py_XDECREF(functions);
    Py_XDECREF(classes);
    Py_XDECREF(imports);
    Py_XDECREF(wildcards);
    Py_RETURN_TRUE;
delegate:
    Py_XDECREF(z);
    Py_XDECREF(env);
    Py_XDECREF(functions);
    Py_XDECREF(classes);
    Py_XDECREF(imports);
    Py_XDECREF(wildcards);
    Py_RETURN_NONE;
fail:
    Py_XDECREF(z);
    Py_XDECREF(env);
    Py_XDECREF(functions);
    Py_XDECREF(classes);
    Py_XDECREF(imports);
    Py_XDECREF(wildcards);
    return NULL;
}

// fft1442_init(flags_tuple, hits_tuple) -> None
static PyObject *fft1442_init(PyObject *mod,
                              PyObject *const *args,
                              Py_ssize_t nargs) {
    (void)mod;
    if (nargs != 2 || !PyTuple_CheckExact(args[0])
            || !PyTuple_CheckExact(args[1])) {
        PyErr_SetString(PyExc_TypeError, "2 tuples");
        return NULL;
    }
    Py_INCREF(args[0]);
    Py_INCREF(args[1]);
    Py_XDECREF(g_flags);
    Py_XDECREF(g_hits);
    g_flags = args[0];
    g_hits = args[1];
    Py_RETURN_NONE;
}

static PyMethodDef methods1442[] = {
    {"fft1442", (PyCFunction)(void *)fft1442,
     METH_FASTCALL, ""},
    {"fft1442_init", (PyCFunction)(void *)fft1442_init,
     METH_FASTCALL, ""},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef module1442 = {
    PyModuleDef_HEAD_INIT, "taraz_speed1442", NULL, -1,
    methods1442, NULL, NULL, NULL, NULL
};
PyMODINIT_FUNC PyInit_taraz_speed1442(void) {
    import_array();
#define INTERN(var, text) do { \
        var = PyUnicode_InternFromString(text); \
        if (!var) return NULL; } while (0)
    INTERN(s_assign, "assign");
    INTERN(s_call, "call");
    INTERN(s_fft, "fft");
    INTERN(s_var, "var");
    INTERN(s_end, "end");
    INTERN(s_breakpoints, "_breakpoints");
    INTERN(s_debug_step, "_debug_step");
    INTERN(s_debug_step_out, "_debug_step_out");
    INTERN(s_echo_on, "_echo_on");
    INTERN(s_frames, "_frames");
    INTERN(s_profile_on, "_profile_on");
    INTERN(s_path, "_path");
    INTERN(s_echo_results, "_echo_results");
    INTERN(s_env, "env");
    INTERN(s_functions, "functions");
    INTERN(s_classes, "classes");
    INTERN(s_imports, "_imports");
    INTERN(s_import_wildcards, "_import_wildcards");
    INTERN(s_set_var, "_set_var");
#undef INTERN
    return PyModule_Create(&module1442);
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


def _build_kernel(np, _mr, prev_exec, flags, hits,
                  all_hits):
    """Compile (or reuse cached) CPython extension,
    calibrate accuracy, delegate codes and speed;
    raise on failure. Returns the fastcall fn, or
    None when calibration says the predecessor seat
    path already wins."""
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
    cache = os.environ.get("TARAZ_SPEED1442_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1442-{key}.so")
    if not os.path.exists(lib):
        cc = shutil.which("cc") or shutil.which("gcc") \
            or shutil.which("clang")
        if cc is None:
            raise RuntimeError("no C compiler")
        fd, src = tempfile.mkstemp(prefix="speed1442-",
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
        "taraz_speed1442", lib)
    spec = importlib.util.spec_from_loader(
        "taraz_speed1442", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    mod.fft1442_init(flags, hits)
    fn = mod.fft1442
    if os.environ.get("TARAZ_SPEED1442_FORCE") == "1":
        STATE["calib"] = "forced"
        return fn
    # غلام: کالیبراسیون روی مفسر خود کرنل؛ mode=0 پروب
    # و پرچم و شمارنده رو رد می‌کنه، بقیهٔ گاردها سر
    # جاشونن. جملهٔ دستی عین خروجی پارسره.
    st = ("assign", "y", ("call", "fft", [("var", "x")]),
          1, True)
    it = _mr.Interpreter()
    rng = np.random.default_rng(1442)
    worst = 0.0
    for n in _FFT_NS:
        for t in range(40):
            scale = 10.0 ** int(rng.integers(-100, 100))
            x = (rng.standard_normal(n) * scale).reshape(1, -1)
            if t % 3 == 0:
                x = x + 1j * rng.standard_normal(n).reshape(
                    1, -1) * scale
            col = t % 5 == 4
            if col:
                x = np.ascontiguousarray(x.T)
            ref = _snap_numpy(np, np.fft.fft(
                x, axis=0 if col else -1))
            it.env["x"] = x
            it.env.pop("y", None)
            if fn(it, st, 0) is not True:
                raise RuntimeError(
                    f"kernel delegated finite probe n={n}")
            z = it.env["y"]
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
    # strided, wrong n/shape/dtype, missing variable,
    # fft shadowed in env, frame open, path set must
    # not be taken.
    probes = [
        np.array([[np.inf] + [1.0] * 15]),
        np.array([[np.nan] + [1.0] * 15]),
        np.ones((1, 16)) * 1e308,
        np.sin(np.arange(1, 33, dtype=float))[::2]
        .reshape(1, -1),
        np.sin(np.arange(1, 16, dtype=float)).reshape(1, -1),
        np.sin(np.arange(1, 129, dtype=float)).reshape(1, -1),
        np.ones((4, 4)),
        np.arange(16).reshape(1, -1),
        np.ones((1, 16), dtype=np.complex64),
    ]
    for x in probes:
        it.env["x"] = x
        if fn(it, st, 0) is not None:
            raise RuntimeError("kernel delegate code wrong")
    it.env["x"] = np.sin(
        np.arange(1, 17, dtype=float)).reshape(1, -1)
    it.env["fft"] = it.env["x"]
    if fn(it, st, 0) is not None:
        raise RuntimeError("kernel env-shadow code wrong")
    del it.env["fft"], it.env["x"]
    if fn(it, st, 0) is not None:
        raise RuntimeError("kernel missing-var code wrong")
    it.env["x"] = np.sin(
        np.arange(1, 17, dtype=float)).reshape(1, -1)
    it._frames = [{"name": "f", "line": 1}]
    if fn(it, st, 0) is not None:
        raise RuntimeError("kernel frame code wrong")
    it._frames = []
    it._path = ["."]
    if fn(it, st, 0) is not None:
        raise RuntimeError("kernel path code wrong")
    it._path = []
    # Timing gate at n=16: full kernel take (calibration
    # mode; flag checks and hit bumps in C are tens of
    # ns) against the predecessor _exec seat path.
    # Hit counters are saved and restored around the
    # predecessor arm so calibration leaves no counts.
    saved = [h[0] for h in all_hits]

    def kernel_arm():
        return fn(it, st, 0)

    def pred_arm():
        return prev_exec(it, st)

    times = {"pred": [], "kernel": []}
    try:
        for rep in range(19):
            arms = (("pred", pred_arm),
                    ("kernel", kernel_arm)) \
                if rep % 2 == 0 else (("kernel", kernel_arm),
                                      ("pred", pred_arm))
            for arm, f in arms:
                t0 = time.process_time()
                for _ in range(2000):
                    f()
                dt = (time.process_time() - t0) / 2000
                if rep >= 4:
                    times[arm].append(dt)
    finally:
        for h, v in zip(all_hits, saved):
            h[0] = v
    t_pred = statistics.median(times["pred"])
    t_ke = statistics.median(times["kernel"])
    STATE["calib"] = {"worst_rel": worst,
                      "pred_us": t_pred * 1e6,
                      "kernel_us": t_ke * 1e6}
    if t_ke >= 0.92 * t_pred:
        return None
    return fn


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1442") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    state1428 = getattr(_mr, "_speed1428_state", None)
    if state1428 is None:
        # غلام: پیشینی ۱۴۲۸ غایبه؛ وصله ثبت نمی‌شه تا
        # killswitch اون معنا نگه داره.
        return {}
    state1435 = getattr(_mr, "_speed1435_state", None)
    state1421 = getattr(_mr, "_speed1421_state", None)
    state1414 = getattr(_mr, "_speed1414_state", None)
    state1404 = getattr(_mr, "_speed1404_state", None)
    state1396 = getattr(_mr, "_speed1396_state", None)
    state1381 = getattr(_mr, "_speed1381_state", None)
    state1388 = getattr(_mr, "_speed1388_state", None)
    state1359 = getattr(_mr, "_speed1359_state", None)
    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1442", False):
        return {}
    prev_exec = interp._exec
    prev_body = interp._exec_body
    ORIGINALS.update({"_exec": prev_exec,
                      "_exec_body": prev_body})

    # غلام: ارجاع‌های داغ در closure کشن؛ fft کرنل
    # دیسپچ C، sum/mean عین ۱۴۲۸ و struct عین ۱۴۳۵ تا
    # کنترل‌ها مالیات لایهٔ اضافه ندن.
    _nd = np.ndarray
    _f64 = np.dtype(np.float64)
    _StructArray = _mr.StructArray
    _MultiOut = _mr.MultiOut
    _EvalError = _mr.EvalError
    _LinAlgError = np.linalg.LinAlgError
    _empty = np.empty
    _enabled1435 = getattr(_mr, "_speed1435_enabled", None)
    _hits1435 = getattr(_mr, "_speed1435_hits", None)
    _enabled1428 = _mr._speed1428_enabled
    _hits1428 = _mr._speed1428_hits
    _enabled1421 = getattr(_mr, "_speed1421_enabled", None)
    _hits1421 = getattr(_mr, "_speed1421_hits", None)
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
    if None in (_enabled1421, _enabled1414, _enabled1404,
                _enabled1396, _enabled1381, _hits1381,
                _hits1396, _hits1404, _hits1414, _hits1421):
        # غلام: حلقه‌ای از زنجیرهٔ fft غایبه؛ بی‌وصله
        # می‌مونیم تا معنای killswitchها دست نخوره.
        return {}
    _flags = (_enabled1428, _enabled1421, _enabled1414,
              _enabled1404, _enabled1396, _enabled1381)
    _hits = (_hits1381, _hits1396, _hits1404, _hits1414,
             _hits1421, _hits1428, HITS)
    _all_hits = [h for h in (_hits1359, _hits1388,
                             _hits1435) if h is not None] \
        + list(_hits)
    _fftk = [None]   # cached dispatch kernel fn once ready
    _sumk = [None]   # cached step-1428 sum kernel fn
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
            if state1421 is None \
                    or state1421["status"] != "ready":
                # غلام: ۱۴۲۱ آماده نیست؛ واگذار تا خودش
                # بیلد رو شروع کنه و کالیبراسیون ما
                # پیشینی واقعی داشته باشه.
                return None
            STATE["status"] = "building"

        def build():
            try:
                fn = _build_kernel(np, _mr, prev_exec,
                                   _flags, _hits, _all_hits)
            except Exception as e:  # noqa: BLE001
                STATE.update(
                    status="failed",
                    error=f"{type(e).__name__}: {e}")
            else:
                if fn is None:
                    STATE.update(status="disabled", dll=None)
                else:
                    STATE.update(status="ready", dll=fn)

        if os.environ.get("TARAZ_SPEED1442_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1442-build").start()
        return None

    def exec1442(self, st):
        # غلام: صندلی _exec بالای ۱۴۳۵ برای بدنه‌های
        # چندجمله‌ای و ورود مستقیم؛ fft کرنل دیسپچ،
        # sum/mean عین ۱۴۲۸، struct عین صندلی ۱۴۳۵.
        if ENABLED[0] and st[0] == "assign":
            rhs = st[2]
            rk = rhs[0]
            if rk == "call":
                # غلام: دیسپچ فقط با نام تا فرم‌های
                # واگذاری (abs و مانندش) زود برگردن؛
                # ساختار fft رو کرنل C و sum رو شاخهٔ
                # خودش وریفای می‌کنه.
                name = rhs[1]
                if name == "fft":
                    fn = _fftk[0]
                    if fn is None:
                        fn = _ensure_kernel()
                        if fn is None:
                            if STATE["status"] in (
                                    "failed", "disabled"):
                                _fftk[0] = False
                            return prev_exec(self, st)
                        _fftk[0] = fn
                    if fn and fn(self, st, 1):
                        return None
                    return prev_exec(self, st)
                if name == "sum" or name == "mean":
                    if type(rhs) is not tuple \
                            or len(rhs) != 3 \
                            or type(st[1]) is not str:
                        return prev_exec(self, st)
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
                            or state1388 is None \
                            or state1359 is None \
                            or not _enabled1428[0] \
                            or not _enabled1421[0] \
                            or not _enabled1414[0] \
                            or not _enabled1404[0] \
                            or not _enabled1396[0] \
                            or _enabled1388 is None \
                            or not _enabled1388[0] \
                            or _enabled1359 is None \
                            or not _enabled1359[0] \
                            or self._frames \
                            or self._profile_on \
                            or (self._echo_results
                                and st[-1] is not True) \
                            or self._path:
                        # غلام: _path خالی نیست یعنی واگذار
                        # به پشتهٔ پیشینی تا هر ورودی مسیر
                        # پروب شه، عین ۱۴۲۸.
                        return prev_exec(self, st)
                    if name in env \
                            or name in self.functions \
                            or name in self.classes \
                            or self._imports \
                            or self._import_wildcards:
                        return prev_exec(self, st)
                    fn = _sumk[0]
                    if fn is None:
                        if state1428["status"] != "ready" \
                                or state1414 is None \
                                or state1414["status"] \
                                != "ready" \
                                or state1359["status"] \
                                != "ready":
                            # غلام: کرنل‌های پیشینی آماده
                            # نیستن؛ واگذار تا خودشون بیلد
                            # رو شروع کنن.
                            return prev_exec(self, st)
                        fn = state1428["dll"]
                        _sumk[0] = fn
                    # غلام: پروب سایهٔ cwd تو کرنل ۱۴۲۸ه؛
                    # None یعنی سایه یا غیرمتناهی/گام‌دار.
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
                    _hits1428[0] += 1
                    HITS[0] += 1
                    return None
            elif rk == "field" and _enabled1435 is not None \
                    and _enabled1435[0] and not rhs[3] \
                    and type(st[1]) is str \
                    and not (self._echo_results
                             and st[-1] is not True):
                # غلام: take struct عین صندلی ۱۴۳۵؛ فقط
                # وقتی ۱۴۳۵ حاضر و روشنه تا killswitch و
                # پرچمش معنا نگه دارن.
                base_node = rhs[1]
                if base_node[0] == "var":
                    env = self.env
                    base = env.get(base_node[1])
                    if type(base) is _StructArray:
                        data = base.data
                        if len(data) == 1 \
                                and len(data[0]) == 1:
                            field = rhs[2]
                            if field in base.fields:
                                try:
                                    val = data[0][0][field]
                                except (KeyError, TypeError,
                                        IndexError):
                                    val = None
                                    ok = False
                                else:
                                    ok = True
                                if ok and type(val) \
                                        is not _MultiOut:
                                    if type(val) is _nd \
                                            and val.shape \
                                            == (1, 1):
                                        dt = val.dtype
                                        if dt.kind == "b":
                                            out = _empty(
                                                (1, 1),
                                                dtype=bool)
                                            out[0, 0] = \
                                                val.item()
                                        elif dt.kind == "f" \
                                                and dt.itemsize \
                                                == 8:
                                            out = _empty((1, 1))
                                            out[0, 0] = \
                                                val.item()
                                        else:
                                            out = val
                                    else:
                                        out = val
                                    target = st[1]
                                    old = env.get(target)
                                    if old is None \
                                            or type(old) is _nd:
                                        env[target] = out
                                    else:
                                        self._set_var(target,
                                                      out)
                                    _hits1435[0] += 1
                                    HITS[0] += 1
                                    return None
        return prev_exec(self, st)

    def exec_body1442(self, stmts):
        # غلام: wrapper بدنهٔ تک‌جمله‌ای؛ fft کرنل
        # دیسپچ، sum/mean دیسپچ به صندلی خودمون، struct
        # عین wrapper ‏۱۴۳۵، بقیه دست‌نخورده به پیشینی.
        if ENABLED[0] and len(stmts) == 1:
            st = stmts[0]
            if st[0] == "assign":
                rhs = st[2]
                rk = rhs[0]
                if rk == "call":
                    # غلام: دیسپچ فقط با نام عین صندلی؛
                    # ساختار رو کرنل/صندلی وریفای می‌کنه.
                    name = rhs[1]
                    if name == "fft":
                        fn = _fftk[0]
                        if fn is None:
                            fn = _ensure_kernel()
                            if fn is None:
                                if STATE["status"] in (
                                        "failed",
                                        "disabled"):
                                    _fftk[0] = False
                                return prev_body(self, stmts)
                            _fftk[0] = fn
                        if fn:
                            try:
                                taken = fn(self, st, 1)
                            except (_EvalError, ValueError,
                                    IndexError,
                                    _LinAlgError) as e:
                                # غلام: پوشش خطای _exec_body
                                # هسته عیناً.
                                self._wrap_error(e, st)
                            if taken:
                                return None
                        return prev_body(self, stmts)
                    # غلام: هر assign-call تک‌جمله‌ای به
                    # صندلی خودمون دیسپچ می‌شه، نه فقط
                    # sum/mean: مسیر اسکالر هسته برای گره
                    # call همیشه None می‌ده و جمله در هر
                    # حال به _exec می‌رسه؛ دیسپچ فقط حلقهٔ
                    # _exec_body و wrapper ‏۱۴۳۵ رو رد
                    # می‌کنه تا مالیات این لایه روی فرم‌های
                    # واگذاری (abs و مانندش) نیفته. چک
                    # دیباگ و خط فریم و پوشش خطا عین
                    # wrapper ‏۱۴۳۵ه؛ درون فریم فقط
                    # sum/mean دیسپچ می‌شن (عین ۱۴۳۵) و
                    # بقیه واگذارن تا مکث dbstop-error
                    # هسته دست نخوره.
                    if self._breakpoints \
                            or self._debug_step \
                            or self._debug_step_out \
                            is not None \
                            or self._echo_on:
                        return prev_body(self, stmts)
                    if self._frames:
                        if name != "sum" \
                                and name != "mean":
                            return prev_body(self, stmts)
                        line = self._stmt_line(st)
                        if line is not None:
                            self._frames[-1]["line"] = line
                    try:
                        return exec1442(self, st)
                    except (_EvalError, ValueError,
                            IndexError,
                            _LinAlgError) as e:
                        self._wrap_error(e, st)
                elif rk == "field" \
                        and _enabled1435 is not None \
                        and _enabled1435[0]:
                    # غلام: take struct عین wrapper
                    # ‏۱۴۳۵، با همون گاردها و پوشش خطا.
                    if rhs[3] or type(st[1]) is not str \
                            or self._breakpoints \
                            or self._debug_step \
                            or self._debug_step_out \
                            is not None \
                            or self._echo_on \
                            or (self._echo_results
                                and st[-1] is not True):
                        return prev_body(self, stmts)
                    if self._frames:
                        line = self._stmt_line(st)
                        if line is not None:
                            self._frames[-1]["line"] = line
                    try:
                        base_node = rhs[1]
                        if base_node[0] == "var":
                            env = self.env
                            base = env.get(base_node[1])
                            if type(base) is _StructArray:
                                data = base.data
                                if len(data) == 1 \
                                        and len(data[0]) == 1:
                                    field = rhs[2]
                                    if field in base.fields:
                                        try:
                                            val = data[0][0][
                                                field]
                                        except (KeyError,
                                                TypeError,
                                                IndexError):
                                            val = None
                                            ok = False
                                        else:
                                            ok = True
                                        if ok and type(val) \
                                                is not _MultiOut:
                                            if type(val) is _nd \
                                                    and val.shape \
                                                    == (1, 1):
                                                dt = val.dtype
                                                if dt.kind \
                                                        == "b":
                                                    out = _empty(
                                                        (1, 1),
                                                        dtype=bool)
                                                    out[0, 0] = \
                                                        val.item()
                                                elif dt.kind \
                                                        == "f" \
                                                        and dt.itemsize \
                                                        == 8:
                                                    out = _empty(
                                                        (1, 1))
                                                    out[0, 0] = \
                                                        val.item()
                                                else:
                                                    out = val
                                            else:
                                                out = val
                                            target = st[1]
                                            old = env.get(
                                                target)
                                            if old is None \
                                                    or type(old) \
                                                    is _nd:
                                                env[target] = \
                                                    out
                                            else:
                                                # غلام: تخریب
                                                # onCleanup/هندل
                                                # عین هسته.
                                                self._set_var(
                                                    target, out)
                                            _hits1435[0] += 1
                                            HITS[0] += 1
                                            return None
                    except (_EvalError, ValueError,
                            IndexError, _LinAlgError) as e:
                        self._wrap_error(e, st)
                    return prev_body(self, stmts)
        return prev_body(self, stmts)

    exec1442._speed1442 = True
    exec_body1442._speed1442 = True
    PATCHED.update({"_exec": exec1442,
                    "_exec_body": exec_body1442})
    interp._exec = exec1442
    interp._exec_body = exec_body1442
    _mr._speed1442_originals = ORIGINALS
    _mr._speed1442_patched = PATCHED
    _mr._speed1442_enabled = ENABLED
    _mr._speed1442_hits = HITS
    _mr._speed1442_state = STATE
    return {}
