"""Step 1454 (speed lane): CPython run-seat dispatch
kernel -- the whole taken single-statement
``y = fft(var);`` run() call (statement-shape,
predecessor-flag, debug/frame/profile/echo/path,
env/functions/classes/import shadow guards, cwd
fft.m probe, output allocation, radix-2 transform,
step 1206 snap, env store and hit counters) in one
builtin call entered from a C descriptor installed as
Interpreter.run, plus the carried control forms
``out = sum(var);`` / ``mean(var)`` (step 1448's
kernel, called from C) and the struct-field read
(step 1435's take, in C) so the controls pay no extra
layer either. Every other run() call delegates to the
predecessor run() untouched.

Why, measured before any change at HEAD step1451
(batch medians, process_time, loadavg ~1.0 on 4
cores): run y=fft(x); n=16 costs 3.66-3.73 us
against NumPy fft 2.13-2.15 us (1.68-1.71x, verified
step 1450/1451, the largest same-meaning gap left;
sum n=2000 is 4.26-4.33 us against NumPy 3.58-3.60
us, 1.17-1.20x after step 1448). Decomposition:
step 1442's dispatch kernel with probe is
2.35-2.38 us, of which the access(2) fft.m shadow
probe plus flag checks and seven hit bumps are
~1.46 us (os.access alone 1.18 us; step 1442
measured no cheaper synchronous probe, so the probe
stays and stays per-call) and the kernel without
probe/flags/hits is 0.89-0.93 us (thirteen GetAttr
guards, allocation, transform, snap, store). The
remaining ~1.3 us is dispatch above the kernel:
run() on an empty body is 0.97 us (_flush_figure
0.39 us of it, the wrapped _exec_body layers
0.49 us) and step 1448's wrapper dispatch the rest.
Steps 1442/1448 both recorded that a Python run()
layer was not taken because its frame would tax
every control form; a C descriptor seat is the
measured answer to that objection -- the delegate
check is a handful of C comparisons before the
predecessor call, and the taken forms skip run(),
_flush_figure (only when no figure is pending, see
below), both _exec_body wrappers and the _exec seat
entirely. The fft kernel here also reads its guards
from the instance __dict__ (step 1448's lesson)
instead of step 1442's thirteen GetAttr calls.

Accuracy contract, stated not hidden: same class as
steps 1404/1421/1442, NOT bit-identical to
pocketfft. Twiddle constants, transform order and
snap are step 1442's verbatim, so the difference
against the predecessor stack stays at rounding
order; guard tolerance |z - predecessor| <= 1e-11 *
max|component| on taken fft forms, bit-identical on
sum/mean/struct taken forms and on everything
delegated. Calibration re-measures worst
componentwise difference against NumPy fft + snap
over n=2..64 real/complex probes and rejects over
1e-12 relative.

Run-seat semantics replicated exactly for taken
forms: _run_depth is incremented before the take
(so onCleanup destruction through _set_var sees the
same depth as the predecessor path) and decremented
after; at depth 0 the take is allowed only with no
figure pending (figures empty, figure_number None)
and _flush_figure is still called afterwards if
destruction left a figure pending, exactly as core
run()'s finally does, flush errors replacing the
statement error as a finally clause does. Kernel
errors are wrapped through _wrap_error exactly as
the predecessor wrappers do (EvalError/ValueError/
IndexError/LinAlgError), LoopSignal converts
through .error() as core run() does, everything
else propagates. Debug/echo/frame/profile/path
state, echo-results without ';', a pending figure
at depth 0, shadow present, non-finite
input/output, strided, byte-swapped, wrong
shape/dtype/n, missing variable, fft shadowed in
env/functions/classes, any import and every
predecessor flag cleared all delegate the whole
run() call to the predecessor untouched, so those
results and errors stay bit-exact (the delegate
path re-probes below, as step 1442's fft delegate
re-probes). Read-only fft input is taken, as step
1421/1442; read-only sum input delegates inside
step 1448's kernel, as before. A target holding a
non-ndarray value goes through _set_var exactly as
the predecessor seats do.

Scope: single-statement run() bodies only --
assign target = fft(var) (plain string target, one
plain variable, exact 2-D float64/complex128
vector, n in {2..64} power of two, cwd shadow
re-tested every call inside the kernel), carried
sum/mean (step 1448's kernel verbatim in effect,
taken only while step 1448 is enabled so its flag
keeps its meaning; the kernel checks the rest of
the sum chain) and carried struct-field read (step
1435's take verbatim in effect, taken only while
steps 1448, 1442 and 1435 are enabled). Multi-
statement bodies, function frames and every other
entry point keep the predecessor stack exactly.
Predecessor flags keep their meaning:
1448/1442/1428/1421/1414/1404/1396/1381 off
delegates fft (checked in the kernel), 1448 off
delegates sum/mean/struct here, 1442/1435 off
delegates struct; hit counters of every predecessor
are incremented on taken forms exactly as the
predecessor path increments them, plus this step's.
If step 1448 or 1442 is absent (killswitch) or any
chain flag/hit is absent, no patch is registered.
The kernel build starts only once steps 1442 and
1448 are ready, delegating until then so their
builds still trigger below and calibration can time
against the real predecessor run() path; if either
failed or was disabled this kernel never builds, the
Python bootstrap wrapper removes itself and run()
is the predecessor's again. mr.py is untouched.

Kernel lifecycle mirrors step 1448: nothing compiles
at register; a lean Python bootstrap wrapper sits on
Interpreter.run until the first eligible call starts
a daemon build (cc/gcc/clang from PATH, Python.h
from sysconfig and NumPy headers from
np.get_include(), cache under $XDG_CACHE_HOME/taraz
or ~/.cache/taraz, keyed by source + Python + NumPy
+ machine + cpu flags), then the C descriptor seat
replaces it; failure (no compiler, no headers) or a
calibration loss restores the predecessor run() for
the process. Calibration before enabling, on its
own Interpreter in the build thread: fft accuracy
against NumPy fft + snap (probe/flags/hits bypassed
in calibration mode), delegate codes for the guard
forms above, carried sum/struct take smoke, then
interleaved timing of the full C run-seat take
against the predecessor run() path at fft n=16 (hit
counters saved and restored around it; calibration
mode only if an fft.m shadow sits in the cwd);
enable only on a clear win. TARAZ_NO_SPEED1454=1
disables the patch, TARAZ_SPEED1454_SYNC=1 builds
synchronously on first eligible use,
TARAZ_SPEED1454_FORCE=1 skips calibration.
mr._speed1454_enabled / _hits / _state.

Maintenance constraint, same class as steps
1421/1428/1435/1442/1448: if core run()'s depth/
figure-flush contract, _exec_body's debug/echo
checks or error wrapping, step 1206's snap contract,
the Interpreter attribute layout the C guards read
(_breakpoints/_debug_step/_debug_step_out/_echo_on/
_frames/_profile_on/_path/_echo_results/_run_depth/
figures/figure_number/env/functions/classes/
_imports/_import_wildcards), StructArray's data/
fields layout, or a seat between 1448 and this one
grows a new effect on these forms, this layer must
be re-audited. When mr.py grows its own lean run()
dispatch, delete this module together with
1381/1396/1404/1414/1421/1428/1435/1442/1448.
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

_FFT_NS = (2, 4, 8, 16, 32, 64)

_C_SRC = r"""
// غلام: کرنل صندلی run گام ۱۴۵۴ — کل فراخوان
// تک‌جمله‌ای y=fft(var); در یک builtin: گاردها از
// __dict__ نمونه، پروب fft.m در cwd هر فراخوان،
// تبدیل و اسنپ عین ۱۴۴۲، ذخیره و شمارنده‌ها؛ sum و
// mean حمل‌شده با کرنل ۱۴۴۸ و خواندن struct عین
// ۱۴۳۵ تا کنترل‌ها مالیات لایه ندن. هر شکل دیگه‌ای
// دست‌نخورده به run پیشینی واگذار می‌شه. عمق run و
// فلاش فیگور و پوشش خطا عین هسته و wrapperهای
// پیشینی تکرار می‌شن؛ فیگور معلق در عمق صفر یعنی
// واگذاری، و فلاش پس از take فقط وقتی تخریب
// onCleanup فیگوری جا گذاشته باشه.
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <numpy/arrayobject.h>
#include <math.h>
#include <unistd.h>
#include <stddef.h>

// غلام: پرچم و شمارنده و ارجاع‌های کش‌شده از init؛
// ترتیب پرچم fft: ۱۴۴۸،۱۴۴۲،۱۴۲۸،۱۴۲۱،۱۴۱۴،۱۴۰۴،
// ۱۳۹۶،۱۳۸۱؛ شمارنده fft: ۱۳۸۱،۱۳۹۶،۱۴۰۴،۱۴۱۴،
// ۱۴۲۱،۱۴۲۸،۱۴۴۲،۱۴۴۸،۱۴۵۴؛ شمارنده struct:
// ۱۴۳۵،۱۴۴۲،۱۴۴۸،۱۴۵۴.
static PyObject *g_enabled, *g_flags_fft, *g_hits_fft,
    *g_hits_struct, *g_flag1435, *g_sum_kernel,
    *g_prev_run, *g_flush, *g_struct_type,
    *g_multiout_type, *g_eval_error, *g_linalg_error,
    *g_loop_signal, *g_one;
static PyObject *s_assign, *s_call, *s_field, *s_fft,
    *s_sum, *s_mean, *s_var, *s_end, *s_breakpoints,
    *s_debug_step, *s_debug_step_out, *s_echo_on,
    *s_frames, *s_profile_on, *s_path, *s_echo_results,
    *s_run_depth, *s_figures, *s_figure_number, *s_env,
    *s_functions, *s_classes, *s_imports,
    *s_import_wildcards, *s_set_var, *s_wrap_error,
    *s_error, *s_data, *s_fields, *s_run,
    *s_qualname;

static int str_eq(PyObject *o, PyObject *cached) {
    if (o == cached) return 1;
    if (!PyUnicode_CheckExact(o)) return 0;
    int r = PyObject_RichCompareBool(o, cached, Py_EQ);
    if (r < 0) { PyErr_Clear(); return 0; }
    return r;
}

// غلام: خواندن از __dict__ نمونه عین ۱۴۴۸؛ نبودن یا
// خطا یعنی NULL و caller واگذار می‌کنه.
static PyObject *dict_get(PyObject *d, PyObject *name) {
    PyObject *v = PyDict_GetItemWithError(d, name);
    if (!v && PyErr_Occurred())
        PyErr_Clear();
    return v;
}

static int val_truthy(PyObject *v) {
    if (v == Py_False || v == Py_None)
        return 0;
    if (v == Py_True)
        return 1;
    if (PyDict_CheckExact(v))
        return PyDict_GET_SIZE(v) > 0;
    if (PyList_CheckExact(v))
        return PyList_GET_SIZE(v) > 0;
    int t = PyObject_IsTrue(v);
    if (t < 0)
        PyErr_Clear();
    return t;
}

static void bump_hits(PyObject *hits) {
    Py_ssize_t i, n = PyTuple_GET_SIZE(hits);
    for (i = 0; i < n; i++) {
        PyObject *lst = PyTuple_GET_ITEM(hits, i);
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

static int flags_on(PyObject *flags, Py_ssize_t upto) {
    Py_ssize_t i;
    for (i = 0; i < upto; i++) {
        PyObject *lst = PyTuple_GET_ITEM(flags, i);
        if (val_truthy(PyList_GET_ITEM(lst, 0)) != 1)
            return 0;
    }
    return 1;
}

// wlen constants verbatim from steps 1404/1421/1442.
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

// غلام: تبدیل و اسنپ عین کرنل ۱۴۴۲، دستوربه‌دستور.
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

// غلام: ذخیره عین صندلی‌های پیشینی؛ هدف غیرآرایه‌ای
// از _set_var تا تخریب onCleanup/هندل دقیق بمونه.
// خروجی ۰ یعنی انجام شد، ‎-۱ یعنی خطا ست شده.
static int store_value(PyObject *self, PyObject *env,
                       PyObject *target, PyObject *out) {
    PyObject *old = PyDict_GetItemWithError(env, target);
    if (!old && PyErr_Occurred())
        return -1;
    if (!old || PyArray_CheckExact(old)) {
        if (PyDict_SetItem(env, target, out) != 0)
            return -1;
        return 0;
    }
    PyObject *r = PyObject_CallMethodObjArgs(
        self, s_set_var, target, out, NULL);
    if (!r)
        return -1;
    Py_DECREF(r);
    return 0;
}

// غلام: گاردهای مشترک وضعیت مفسر از __dict__؛ خروجی
// دیکشنری نمونه یا NULL یعنی واگذاری. عمق run هم
// برگرده تا caller فلاش و افزایش رو هندل کنه.
static PyObject *common_guards(PyObject *self,
                               PyObject *st,
                               long *depth_out) {
    PyObject **dict_ptr = _PyObject_GetDictPtr(self);
    if (!dict_ptr || !*dict_ptr)
        return NULL;
    PyObject *d = *dict_ptr;
    if (!PyDict_CheckExact(d))
        return NULL;
    PyObject *v;
    v = dict_get(d, s_breakpoints);
    if (!v || val_truthy(v) != 0) return NULL;
    v = dict_get(d, s_debug_step);
    if (!v || val_truthy(v) != 0) return NULL;
    v = dict_get(d, s_debug_step_out);
    if (!v || v != Py_None) return NULL;
    v = dict_get(d, s_echo_on);
    if (!v || val_truthy(v) != 0) return NULL;
    v = dict_get(d, s_frames);
    if (!v || val_truthy(v) != 0) return NULL;
    v = dict_get(d, s_profile_on);
    if (!v || val_truthy(v) != 0) return NULL;
    v = dict_get(d, s_path);
    if (!v || val_truthy(v) != 0) return NULL;
    v = dict_get(d, s_echo_results);
    if (!v) return NULL;
    if (val_truthy(v) == 1) {
        PyObject *last = PyTuple_GET_ITEM(
            st, PyTuple_GET_SIZE(st) - 1);
        if (last != Py_True)
            return NULL;
    } else if (val_truthy(v) != 0) {
        return NULL;
    }
    v = dict_get(d, s_run_depth);
    if (!v || !PyLong_CheckExact(v))
        return NULL;
    long depth = PyLong_AsLong(v);
    if (depth < 0) {
        if (PyErr_Occurred()) PyErr_Clear();
        return NULL;
    }
    if (depth == 0) {
        // غلام: فیگور معلق در عمق صفر یعنی واگذاری تا
        // فلاش هسته دقیق بمونه؛ حالت عادی خالیه و
        // فلاش صدا زده نمی‌شه.
        PyObject *figs = dict_get(d, s_figures);
        PyObject *fnum = dict_get(d, s_figure_number);
        if (!figs || !fnum || !PyDict_CheckExact(figs)
                || PyDict_GET_SIZE(figs) > 0
                || fnum != Py_None)
            return NULL;
    }
    *depth_out = depth;
    return d;
}

// غلام: take fft؛ خروجی ۱ گرفته، ۰ واگذار، ‎-۱ خطا.
// mode=0 کالیبراسیون: پروب و پرچم و شمارنده رد
// می‌شن، بقیهٔ گاردها سر جاشونن عین ۱۴۴۲.
static int fft_take(PyObject *self, PyObject *d,
                    PyObject *st, long mode) {
    PyObject *target = PyTuple_GET_ITEM(st, 1);
    PyObject *rhs = PyTuple_GET_ITEM(st, 2);
    if (!PyTuple_CheckExact(rhs)
            || PyTuple_GET_SIZE(rhs) != 3)
        return 0;
    PyObject *argnodes = PyTuple_GET_ITEM(rhs, 2);
    if (!PyList_CheckExact(argnodes)
            || PyList_GET_SIZE(argnodes) != 1)
        return 0;
    PyObject *a0 = PyList_GET_ITEM(argnodes, 0);
    if (!PyTuple_CheckExact(a0)
            || PyTuple_GET_SIZE(a0) < 2
            || !str_eq(PyTuple_GET_ITEM(a0, 0), s_var))
        return 0;
    PyObject *varname = PyTuple_GET_ITEM(a0, 1);
    if (!PyUnicode_CheckExact(varname)
            || str_eq(varname, s_end))
        return 0;
    if (mode && !flags_on(g_flags_fft,
                          PyTuple_GET_SIZE(g_flags_fft)))
        return 0;
    PyObject *env = dict_get(d, s_env);
    PyObject *functions = dict_get(d, s_functions);
    PyObject *classes = dict_get(d, s_classes);
    PyObject *imports = dict_get(d, s_imports);
    PyObject *wildcards = dict_get(d, s_import_wildcards);
    if (!env || !functions || !classes || !imports
            || !wildcards)
        return 0;
    if (!PyDict_CheckExact(env)
            || !PyDict_CheckExact(functions)
            || !PyDict_CheckExact(classes)
            || !PyDict_CheckExact(imports)
            || !PyList_CheckExact(wildcards))
        return 0;
    if (PyDict_GET_SIZE(imports) > 0
            || PyList_GET_SIZE(wildcards) > 0)
        return 0;
    if (PyDict_GetItemWithError(env, s_fft)
            || PyDict_GetItemWithError(functions, s_fft)
            || PyDict_GetItemWithError(classes, s_fft))
        return 0;
    if (PyErr_Occurred()) {
        PyErr_Clear();
        return 0;
    }
    PyObject *arr = PyDict_GetItemWithError(env, varname);
    if (!arr) {
        if (PyErr_Occurred()) PyErr_Clear();
        return 0;
    }
    if (!PyArray_CheckExact(arr)
            || PyArray_NDIM((PyArrayObject *)arr) != 2)
        return 0;
    npy_intp rows = PyArray_DIM((PyArrayObject *)arr, 0);
    npy_intp cols = PyArray_DIM((PyArrayObject *)arr, 1);
    long n;
    if (rows == 1)
        n = (long)cols;
    else if (cols == 1)
        n = (long)rows;
    else
        return 0;
    if (n < 2 || n > 64 || (n & (n - 1)) != 0)
        return 0;
    int type = PyArray_TYPE((PyArrayObject *)arr);
    int cx;
    if (type == NPY_COMPLEX128)
        cx = 1;
    else if (type == NPY_DOUBLE)
        cx = 0;
    else
        return 0;
    // غلام: گام‌دار و بایت‌سواپ واگذار عین ۱۴۴۲؛
    // فقط‌خواندنی گرفته می‌شه.
    if (!PyArray_ISNOTSWAPPED((PyArrayObject *)arr)
            || !(PyArray_FLAGS((PyArrayObject *)arr)
                 & (NPY_ARRAY_C_CONTIGUOUS
                    | NPY_ARRAY_F_CONTIGUOUS)))
        return 0;
    // غلام: پروب سایهٔ cwd هر فراخوان، تو کرنل.
    if (mode && access("fft.m", F_OK) == 0)
        return 0;
    npy_intp dims[2];
    if (cols == 1 && rows != 1) {
        dims[0] = n; dims[1] = 1;
    } else {
        dims[0] = 1; dims[1] = n;
    }
    PyObject *z = PyArray_SimpleNew(2, dims,
                                    NPY_COMPLEX128);
    if (!z)
        return -1;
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
        return 0;
    }
    int src = store_value(self, env, target, z);
    Py_DECREF(z);
    if (src != 0)
        return -1;
    if (mode)
        bump_hits(g_hits_fft);
    return 1;
}

// غلام: take حمل‌شدهٔ sum/mean با کرنل ۱۴۴۸؛ فقط
// وقتی پرچم ۱۴۴۸ روشنه تا معناش بمونه، بقیهٔ زنجیره
// رو خود کرنل چک می‌کنه. شمارنده‌های پیشینی رو کرنل
// بالا می‌بره، ما فقط شمارندهٔ خودمون رو.
static int sum_take(PyObject *self, PyObject *st) {
    if (!flags_on(g_flags_fft, 1))
        return 0;
    PyObject *args[3] = {self, st, g_one};
    PyObject *r = PyObject_Vectorcall(g_sum_kernel, args,
                                      3, NULL);
    if (!r)
        return -1;
    int taken = r == Py_True;
    Py_DECREF(r);
    if (!taken)
        return 0;
    PyObject *own = PyTuple_GET_ITEM(
        g_hits_fft, PyTuple_GET_SIZE(g_hits_fft) - 1);
    PyObject *old = PyList_GET_ITEM(own, 0);
    long v = PyLong_AsLong(old);
    if (v != -1 || !PyErr_Occurred()) {
        PyObject *nv = PyLong_FromLong(v + 1);
        if (nv) {
            PyList_SET_ITEM(own, 0, nv);
            Py_DECREF(old);
        } else {
            PyErr_Clear();
        }
    } else {
        PyErr_Clear();
    }
    return 1;
}

// غلام: take حمل‌شدهٔ struct عین ۱۴۳۵/۱۴۴۲/۱۴۴۸؛
// فقط وقتی ۱۴۴۸ و ۱۴۴۲ و ۱۴۳۵ روشنن.
static int struct_take(PyObject *self, PyObject *d,
                       PyObject *st) {
    if (!g_hits_struct || !g_flag1435
            || val_truthy(PyList_GET_ITEM(g_flag1435, 0))
               != 1
            || !flags_on(g_flags_fft, 2))
        return 0;
    PyObject *target = PyTuple_GET_ITEM(st, 1);
    PyObject *rhs = PyTuple_GET_ITEM(st, 2);
    if (!PyTuple_CheckExact(rhs)
            || PyTuple_GET_SIZE(rhs) < 4
            || val_truthy(PyTuple_GET_ITEM(rhs, 3)) != 0)
        return 0;
    PyObject *base_node = PyTuple_GET_ITEM(rhs, 1);
    if (!PyTuple_CheckExact(base_node)
            || PyTuple_GET_SIZE(base_node) < 2
            || !str_eq(PyTuple_GET_ITEM(base_node, 0),
                       s_var))
        return 0;
    PyObject *env = dict_get(d, s_env);
    if (!env || !PyDict_CheckExact(env))
        return 0;
    PyObject *base = dict_get(env,
                              PyTuple_GET_ITEM(base_node, 1));
    if (!base || Py_TYPE(base) != (PyTypeObject *)
            g_struct_type)
        return 0;
    PyObject **bd_ptr = _PyObject_GetDictPtr(base);
    if (!bd_ptr || !*bd_ptr)
        return 0;
    PyObject *bd = *bd_ptr;
    if (!PyDict_CheckExact(bd))
        return 0;
    PyObject *data = dict_get(bd, s_data);
    PyObject *fields = dict_get(bd, s_fields);
    if (!data || !fields || !PyList_CheckExact(data)
            || PyList_GET_SIZE(data) != 1)
        return 0;
    PyObject *row = PyList_GET_ITEM(data, 0);
    if (!PyList_CheckExact(row)
            || PyList_GET_SIZE(row) != 1)
        return 0;
    PyObject *elem = PyList_GET_ITEM(row, 0);
    if (!PyDict_CheckExact(elem))
        return 0;
    PyObject *field = PyTuple_GET_ITEM(rhs, 2);
    int has = PySequence_Contains(fields, field);
    if (has != 1) {
        if (has < 0) PyErr_Clear();
        return 0;
    }
    PyObject *val = dict_get(elem, field);
    if (!val)
        return 0;
    if (Py_TYPE(val) == (PyTypeObject *)g_multiout_type)
        return 0;
    PyObject *out;
    if (PyArray_CheckExact(val)
            && PyArray_NDIM((PyArrayObject *)val) == 2
            && PyArray_DIM((PyArrayObject *)val, 0) == 1
            && PyArray_DIM((PyArrayObject *)val, 1) == 1) {
        PyArray_Descr *descr = PyArray_DESCR(
            (PyArrayObject *)val);
        if (descr->kind == 'b'
                || (descr->kind == 'f'
                    && descr->elsize == 8)) {
            // غلام: کپی اسکالر ۱×۱ عین take پایتونی
            // ۱۴۳۵ (empty و item و انتساب) ولی مستقیم
            // در سی؛ نتیجه بیت‌به‌بیت همونه.
            npy_intp dims[2] = {1, 1};
            int type = descr->kind == 'b' ? NPY_BOOL
                                          : NPY_DOUBLE;
            out = PyArray_SimpleNew(2, dims, type);
            if (!out)
                return -1;
            if (type == NPY_BOOL) {
                ((char *)PyArray_DATA(
                    (PyArrayObject *)out))[0] =
                    ((const char *)PyArray_DATA(
                        (PyArrayObject *)val))[0] ? 1 : 0;
            } else {
                ((double *)PyArray_DATA(
                    (PyArrayObject *)out))[0] =
                    ((const double *)PyArray_DATA(
                        (PyArrayObject *)val))[0];
            }
        } else {
            Py_INCREF(val);
            out = val;
        }
    } else {
        Py_INCREF(val);
        out = val;
    }
    int src = store_value(self, env, target, out);
    Py_DECREF(out);
    if (src != 0)
        return -1;
    bump_hits(g_hits_struct);
    return 1;
}

static PyObject *delegate_run(PyObject *self,
                              PyObject *stmts) {
    PyObject *args[2] = {self, stmts};
    return PyObject_Vectorcall(g_prev_run, args, 2, NULL);
}

// غلام: فلاش پس از take در عمق صفر، فقط وقتی تخریب
// فیگوری جا گذاشته یا حالت فیگور خراب شده؛ وگرنه
// فلاش هسته هم کاری نمی‌کرد جز عوض‌کردن دیکشنری
// خالی و None کردن شماره‌ای که None بود.
static int flush_if_needed(PyObject *self, PyObject *d) {
    PyObject *figs = dict_get(d, s_figures);
    PyObject *fnum = dict_get(d, s_figure_number);
    if (figs && fnum && PyDict_CheckExact(figs)
            && PyDict_GET_SIZE(figs) == 0
            && fnum == Py_None)
        return 0;
    PyObject *args[1] = {self};
    PyObject *r = PyObject_Vectorcall(g_flush, args, 1,
                                      NULL);
    if (!r)
        return -1;
    Py_DECREF(r);
    return 0;
}

static void depth_dec(PyObject *d) {
    PyObject *v = dict_get(d, s_run_depth);
    if (!v || !PyLong_CheckExact(v))
        return;
    long cur = PyLong_AsLong(v);
    if (cur == -1 && PyErr_Occurred()) {
        PyErr_Clear();
        return;
    }
    PyObject *nv = PyLong_FromLong(cur - 1);
    if (!nv) {
        PyErr_Clear();
        return;
    }
    if (PyDict_SetItem(d, s_run_depth, nv) != 0)
        PyErr_Clear();
    Py_DECREF(nv);
}

// غلام: پوشش خطا عین wrapperهای پیشینی و تبدیل
// LoopSignal عین run هسته؛ خطای جاری ست شده و خروجی
// هم خطای ست‌شده‌ست (پوشیده یا اصلی).
static void wrap_error(PyObject *self, PyObject *st) {
    PyObject *etype, *evalue, *etb;
    PyErr_Fetch(&etype, &evalue, &etb);
    if (!etype)
        return;
    PyErr_NormalizeException(&etype, &evalue, &etb);
    if (PyErr_GivenExceptionMatches(etype,
                                    g_loop_signal)) {
        PyObject *r = PyObject_CallMethodObjArgs(
            evalue, s_error, NULL);
        Py_XDECREF(etype);
        Py_XDECREF(evalue);
        Py_XDECREF(etb);
        if (r) {
            PyErr_SetObject(Py_TYPE(r), r);
            Py_DECREF(r);
        }
        return;
    }
    if (PyErr_GivenExceptionMatches(etype, g_eval_error)
            || PyErr_GivenExceptionMatches(
                   etype, PyExc_ValueError)
            || PyErr_GivenExceptionMatches(
                   etype, PyExc_IndexError)
            || PyErr_GivenExceptionMatches(
                   etype, g_linalg_error)) {
        PyObject *r = PyObject_CallMethodObjArgs(
            self, s_wrap_error, evalue, st, NULL);
        if (r) {
            // غلام: _wrap_error همیشه raise می‌کنه؛
            // برگشتنش یعنی خطای اصلی برگرده.
            Py_DECREF(r);
            PyErr_Restore(etype, evalue, etb);
        } else {
            Py_XDECREF(etype);
            Py_XDECREF(evalue);
            Py_XDECREF(etb);
        }
        return;
    }
    PyErr_Restore(etype, evalue, etb);
}

static PyObject *run_impl(PyObject *self, PyObject *stmts) {
    if (!g_prev_run)
        Py_RETURN_NONE;
    if (val_truthy(PyList_GET_ITEM(g_enabled, 0)) != 1
            || !PyList_CheckExact(stmts)
            || PyList_GET_SIZE(stmts) != 1)
        return delegate_run(self, stmts);
    PyObject *st = PyList_GET_ITEM(stmts, 0);
    if (!PyTuple_CheckExact(st)
            || PyTuple_GET_SIZE(st) < 3
            || !str_eq(PyTuple_GET_ITEM(st, 0), s_assign)
            || !PyUnicode_CheckExact(
                   PyTuple_GET_ITEM(st, 1)))
        return delegate_run(self, stmts);
    PyObject *rhs = PyTuple_GET_ITEM(st, 2);
    if (!PyTuple_CheckExact(rhs)
            || PyTuple_GET_SIZE(rhs) < 2)
        return delegate_run(self, stmts);
    PyObject *rk = PyTuple_GET_ITEM(rhs, 0);
    int form;  // 0 fft, 1 sum/mean, 2 struct
    if (str_eq(rk, s_call)) {
        PyObject *name = PyTuple_GET_ITEM(rhs, 1);
        if (str_eq(name, s_fft))
            form = 0;
        else if (str_eq(name, s_sum)
                 || str_eq(name, s_mean))
            form = 1;
        else
            return delegate_run(self, stmts);
    } else if (str_eq(rk, s_field)) {
        form = 2;
    } else {
        return delegate_run(self, stmts);
    }
    long depth = 0;
    PyObject *d = common_guards(self, st, &depth);
    if (!d)
        return delegate_run(self, stmts);
    // غلام: عمق پیش از take بالا می‌ره عین run هسته
    // تا تخریب onCleanup همون عمق رو ببینه.
    PyObject *nv = PyLong_FromLong(depth + 1);
    if (!nv) {
        PyErr_Clear();
        return delegate_run(self, stmts);
    }
    if (PyDict_SetItem(d, s_run_depth, nv) != 0) {
        Py_DECREF(nv);
        PyErr_Clear();
        return delegate_run(self, stmts);
    }
    Py_DECREF(nv);
    int rc;
    if (form == 0)
        rc = fft_take(self, d, st, 1);
    else if (form == 1)
        rc = sum_take(self, st);
    else
        rc = struct_take(self, d, st);
    if (rc == 0) {
        depth_dec(d);
        return delegate_run(self, stmts);
    }
    depth_dec(d);
    if (rc < 0) {
        // غلام: اول پوشش خطا، بعد فلاش؛ خطای فلاش
        // عین finally هسته جای خطای جمله رو می‌گیره.
        wrap_error(self, st);
        if (depth == 0) {
            PyObject *etype, *evalue, *etb;
            PyErr_Fetch(&etype, &evalue, &etb);
            if (flush_if_needed(self, d) != 0) {
                Py_XDECREF(etype);
                Py_XDECREF(evalue);
                Py_XDECREF(etb);
                return NULL;
            }
            PyErr_Restore(etype, evalue, etb);
        }
        return NULL;
    }
    if (depth == 0 && flush_if_needed(self, d) != 0)
        return NULL;
    Py_RETURN_NONE;
}

// غلام: descriptor صندلی run؛ نمونهٔ بی‌self روی
// کلاس می‌شینه و __get__ نسخهٔ بسته می‌سازه، هر دو
// vectorcall دارن تا فراخوان it.run(stmts) و
// Interpreter.run(it, stmts) هر دو لاغر بمونن.
typedef struct {
    PyObject_HEAD
    vectorcallfunc vc;
    PyObject *self;
} SeatObj;

static PyObject *seat_vectorcall(PyObject *callable,
                                 PyObject *const *args,
                                 size_t nargsf,
                                 PyObject *kwnames) {
    SeatObj *seat = (SeatObj *)callable;
    Py_ssize_t nargs = PyVectorcall_NARGS(nargsf);
    PyObject *self, *stmts;
    if (seat->self) {
        self = seat->self;
        if (nargs == 1 && !kwnames) {
            stmts = args[0];
            return run_impl(self, stmts);
        }
        // غلام: شکل غلط یا kwargs یعنی واگذاری کامل
        // تا خطای دقیق پیشینی ساخته شه.
        PyObject *tuple = PyTuple_New(nargs + 1);
        if (!tuple)
            return NULL;
        Py_INCREF(self);
        PyTuple_SET_ITEM(tuple, 0, self);
        for (Py_ssize_t i = 0; i < nargs; i++) {
            Py_INCREF(args[i]);
            PyTuple_SET_ITEM(tuple, i + 1, args[i]);
        }
        PyObject *kwargs = NULL;
        if (kwnames) {
            kwargs = PyDict_New();
            if (!kwargs) {
                Py_DECREF(tuple);
                return NULL;
            }
            Py_ssize_t nk = PyTuple_GET_SIZE(kwnames);
            for (Py_ssize_t i = 0; i < nk; i++) {
                if (PyDict_SetItem(
                        kwargs,
                        PyTuple_GET_ITEM(kwnames, i),
                        args[nargs + i]) != 0) {
                    Py_DECREF(tuple);
                    Py_DECREF(kwargs);
                    return NULL;
                }
            }
        }
        PyObject *r = PyObject_Call(g_prev_run, tuple,
                                    kwargs);
        Py_DECREF(tuple);
        Py_XDECREF(kwargs);
        return r;
    }
    if (nargs == 2 && !kwnames)
        return run_impl(args[0], args[1]);
    PyObject *tuple = PyTuple_New(nargs);
    if (!tuple)
        return NULL;
    for (Py_ssize_t i = 0; i < nargs; i++) {
        Py_INCREF(args[i]);
        PyTuple_SET_ITEM(tuple, i, args[i]);
    }
    PyObject *kwargs = NULL;
    if (kwnames) {
        kwargs = PyDict_New();
        if (!kwargs) {
            Py_DECREF(tuple);
            return NULL;
        }
        Py_ssize_t nk = PyTuple_GET_SIZE(kwnames);
        for (Py_ssize_t i = 0; i < nk; i++) {
            if (PyDict_SetItem(kwargs,
                               PyTuple_GET_ITEM(kwnames, i),
                               args[nargs + i]) != 0) {
                Py_DECREF(tuple);
                Py_DECREF(kwargs);
                return NULL;
            }
        }
    }
    PyObject *r = PyObject_Call(g_prev_run, tuple, kwargs);
    Py_DECREF(tuple);
    Py_XDECREF(kwargs);
    return r;
}

static PyObject *seat_call(PyObject *callable,
                           PyObject *args,
                           PyObject *kwargs) {
    SeatObj *seat = (SeatObj *)callable;
    Py_ssize_t nargs = PyTuple_GET_SIZE(args);
    if (!kwargs || PyDict_GET_SIZE(kwargs) == 0) {
        if (seat->self && nargs == 1)
            return run_impl(seat->self,
                            PyTuple_GET_ITEM(args, 0));
        if (!seat->self && nargs == 2)
            return run_impl(PyTuple_GET_ITEM(args, 0),
                            PyTuple_GET_ITEM(args, 1));
    }
    if (seat->self) {
        PyObject *tuple = PyTuple_New(nargs + 1);
        if (!tuple)
            return NULL;
        Py_INCREF(seat->self);
        PyTuple_SET_ITEM(tuple, 0, seat->self);
        for (Py_ssize_t i = 0; i < nargs; i++) {
            Py_INCREF(PyTuple_GET_ITEM(args, i));
            PyTuple_SET_ITEM(tuple, i + 1,
                             PyTuple_GET_ITEM(args, i));
        }
        PyObject *r = PyObject_Call(g_prev_run, tuple,
                                    kwargs);
        Py_DECREF(tuple);
        return r;
    }
    return PyObject_Call(g_prev_run, args, kwargs);
}

static PyTypeObject SeatType;

static PyObject *seat_descr_get(PyObject *descr,
                                PyObject *obj,
                                PyObject *type) {
    (void)type;
    if (!obj || obj == Py_None) {
        Py_INCREF(descr);
        return descr;
    }
    SeatObj *bound = PyObject_GC_New(SeatObj, &SeatType);
    if (!bound)
        return NULL;
    bound->vc = seat_vectorcall;
    Py_INCREF(obj);
    bound->self = obj;
    PyObject_GC_Track(bound);
    return (PyObject *)bound;
}

static int seat_traverse(PyObject *o, visitproc visit,
                         void *arg) {
    Py_VISIT(((SeatObj *)o)->self);
    return 0;
}

static int seat_clear(PyObject *o) {
    Py_CLEAR(((SeatObj *)o)->self);
    return 0;
}

static void seat_dealloc(PyObject *o) {
    PyObject_GC_UnTrack(o);
    seat_clear(o);
    PyObject_GC_Del(o);
}

static PyObject *seat_name(PyObject *o, void *closure) {
    (void)o; (void)closure;
    Py_INCREF(s_run);
    return s_run;
}

static PyObject *seat_qualname(PyObject *o,
                               void *closure) {
    (void)o; (void)closure;
    Py_INCREF(s_qualname);
    return s_qualname;
}

static PyGetSetDef seat_getset[] = {
    {"__name__", seat_name, NULL, NULL, NULL},
    {"__qualname__", seat_qualname, NULL, NULL, NULL},
    {NULL, NULL, NULL, NULL, NULL}
};

static PyTypeObject SeatType = {
    PyVarObject_HEAD_INIT(NULL, 0)
    .tp_name = "taraz_speed1454.run_seat",
    .tp_basicsize = sizeof(SeatObj),
    .tp_dealloc = seat_dealloc,
    .tp_call = seat_call,
    .tp_flags = Py_TPFLAGS_DEFAULT | Py_TPFLAGS_HAVE_GC
        | Py_TPFLAGS_HAVE_VECTORCALL,
    .tp_traverse = seat_traverse,
    .tp_clear = seat_clear,
    .tp_descr_get = seat_descr_get,
    .tp_vectorcall_offset = offsetof(SeatObj, vc),
    .tp_getset = seat_getset,
};

// run1454(self, stmts) -> None (calibration entry)
static PyObject *run1454(PyObject *mod,
                         PyObject *const *args,
                         Py_ssize_t nargs) {
    (void)mod;
    if (nargs != 2) {
        PyErr_SetString(PyExc_TypeError, "2 args");
        return NULL;
    }
    return run_impl(args[0], args[1]);
}

// fft1454(self, st, mode) -> True/None (calibration)
static PyObject *fft1454(PyObject *mod,
                         PyObject *const *args,
                         Py_ssize_t nargs) {
    (void)mod;
    if (nargs != 3) {
        PyErr_SetString(PyExc_TypeError, "3 args");
        return NULL;
    }
    long mode = PyLong_AsLong(args[2]);
    if (mode == -1 && PyErr_Occurred())
        Py_RETURN_NONE;
    PyObject *self = args[0];
    PyObject *st = args[1];
    if (!PyTuple_CheckExact(st)
            || PyTuple_GET_SIZE(st) < 3
            || !str_eq(PyTuple_GET_ITEM(st, 0), s_assign)
            || !PyUnicode_CheckExact(
                   PyTuple_GET_ITEM(st, 1)))
        Py_RETURN_NONE;
    long depth = 0;
    PyObject *d = common_guards(self, st, &depth);
    if (!d)
        Py_RETURN_NONE;
    int rc = fft_take(self, d, st, mode);
    if (rc > 0)
        Py_RETURN_TRUE;
    if (rc < 0)
        return NULL;
    Py_RETURN_NONE;
}

// init1454(tuple) -> seat descriptor object
static PyObject *init1454(PyObject *mod,
                          PyObject *const *args,
                          Py_ssize_t nargs) {
    (void)mod;
    if (nargs != 1 || !PyTuple_CheckExact(args[0])
            || PyTuple_GET_SIZE(args[0]) != 13) {
        PyErr_SetString(PyExc_TypeError, "13-tuple");
        return NULL;
    }
    PyObject *t = args[0];
#define SET_GLOBAL(var, idx) do { \
        PyObject *v = PyTuple_GET_ITEM(t, idx); \
        Py_INCREF(v); \
        Py_XDECREF(var); \
        var = v; } while (0)
    SET_GLOBAL(g_enabled, 0);
    SET_GLOBAL(g_flags_fft, 1);
    SET_GLOBAL(g_hits_fft, 2);
    PyObject *hs = PyTuple_GET_ITEM(t, 3);
    Py_XDECREF(g_hits_struct);
    g_hits_struct = hs == Py_None ? NULL : hs;
    if (g_hits_struct) Py_INCREF(g_hits_struct);
    PyObject *f35 = PyTuple_GET_ITEM(t, 4);
    Py_XDECREF(g_flag1435);
    g_flag1435 = f35 == Py_None ? NULL : f35;
    if (g_flag1435) Py_INCREF(g_flag1435);
    SET_GLOBAL(g_sum_kernel, 5);
    SET_GLOBAL(g_prev_run, 6);
    SET_GLOBAL(g_flush, 7);
    SET_GLOBAL(g_struct_type, 8);
    SET_GLOBAL(g_multiout_type, 9);
    SET_GLOBAL(g_eval_error, 10);
    SET_GLOBAL(g_linalg_error, 11);
    SET_GLOBAL(g_loop_signal, 12);
#undef SET_GLOBAL
    Py_XDECREF(g_one);
    g_one = PyLong_FromLong(1);
    if (!g_one)
        return NULL;
    SeatObj *seat = PyObject_GC_New(SeatObj, &SeatType);
    if (!seat)
        return NULL;
    seat->vc = seat_vectorcall;
    seat->self = NULL;
    PyObject_GC_Track(seat);
    return (PyObject *)seat;
}

static PyMethodDef methods1454[] = {
    {"run1454", (PyCFunction)(void *)run1454,
     METH_FASTCALL, ""},
    {"fft1454", (PyCFunction)(void *)fft1454,
     METH_FASTCALL, ""},
    {"init1454", (PyCFunction)(void *)init1454,
     METH_FASTCALL, ""},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef module1454 = {
    PyModuleDef_HEAD_INIT, "taraz_speed1454", NULL, -1,
    methods1454, NULL, NULL, NULL, NULL
};
PyMODINIT_FUNC PyInit_taraz_speed1454(void) {
    import_array();
    if (PyType_Ready(&SeatType) < 0)
        return NULL;
#define INTERN(var, text) do { \
        var = PyUnicode_InternFromString(text); \
        if (!var) return NULL; } while (0)
    INTERN(s_assign, "assign");
    INTERN(s_call, "call");
    INTERN(s_field, "field");
    INTERN(s_fft, "fft");
    INTERN(s_sum, "sum");
    INTERN(s_mean, "mean");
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
    INTERN(s_run_depth, "_run_depth");
    INTERN(s_figures, "figures");
    INTERN(s_figure_number, "figure_number");
    INTERN(s_env, "env");
    INTERN(s_functions, "functions");
    INTERN(s_classes, "classes");
    INTERN(s_imports, "_imports");
    INTERN(s_import_wildcards, "_import_wildcards");
    INTERN(s_set_var, "_set_var");
    INTERN(s_wrap_error, "_wrap_error");
    INTERN(s_error, "error");
    INTERN(s_data, "data");
    INTERN(s_fields, "fields");
    INTERN(s_run, "run");
    INTERN(s_qualname, "Interpreter.run");
#undef INTERN
    return PyModule_Create(&module1454);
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


def _build_kernel(np, _mr, prev_run, init_tuple, all_hits):
    """Compile (or reuse cached) CPython extension,
    calibrate accuracy, delegate codes, carried takes
    and speed; raise on failure. Returns (seat,
    run_fn), or None when calibration says the
    predecessor run() path already wins."""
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
    cache = os.environ.get("TARAZ_SPEED1454_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1454-{key}.so")
    if not os.path.exists(lib):
        cc = shutil.which("cc") or shutil.which("gcc") \
            or shutil.which("clang")
        if cc is None:
            raise RuntimeError("no C compiler")
        fd, src = tempfile.mkstemp(prefix="speed1454-",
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
        "taraz_speed1454", lib)
    spec = importlib.util.spec_from_loader(
        "taraz_speed1454", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    seat = mod.init1454(init_tuple)
    run_fn = mod.run1454
    fft_fn = mod.fft1454
    if os.environ.get("TARAZ_SPEED1454_FORCE") == "1":
        STATE["calib"] = "forced"
        return seat, run_fn
    # غلام: کالیبراسیون روی مفسر خود کرنل؛ mode=0 پروب
    # و پرچم و شمارنده رو رد می‌کنه، بقیهٔ گاردها سر
    # جاشونن. جملهٔ دستی عین خروجی پارسره.
    st = ("assign", "y", ("call", "fft", [("var", "x")]),
          1, True)
    it = _mr.Interpreter()
    rng = np.random.default_rng(1454)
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
            if fft_fn(it, st, 0) is not True:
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
    # fft shadowed in env, frame open, path set,
    # pending figure must not be taken.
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
        if fft_fn(it, st, 0) is not None:
            raise RuntimeError("kernel delegate code wrong")
    it.env["x"] = np.sin(
        np.arange(1, 17, dtype=float)).reshape(1, -1)
    it.env["fft"] = it.env["x"]
    if fft_fn(it, st, 0) is not None:
        raise RuntimeError("kernel env-shadow code wrong")
    del it.env["fft"], it.env["x"]
    if fft_fn(it, st, 0) is not None:
        raise RuntimeError("kernel missing-var code wrong")
    it.env["x"] = np.sin(
        np.arange(1, 17, dtype=float)).reshape(1, -1)
    it._frames = [{"name": "f", "line": 1}]
    if fft_fn(it, st, 0) is not None:
        raise RuntimeError("kernel frame code wrong")
    it._frames = []
    it._path = ["."]
    if fft_fn(it, st, 0) is not None:
        raise RuntimeError("kernel path code wrong")
    it._path = []
    it.figures = {1: {}}
    if fft_fn(it, st, 0) is not None:
        raise RuntimeError("kernel figure code wrong")
    it.figures = {}
    # غلام: دود takeهای حمل‌شده از صندلی run؛ struct
    # همیشه، sum فقط وقتی سایهٔ sum.m تو cwd نیست.
    # شمارنده‌ها دورش ذخیره و برگردونده می‌شن.
    saved = [h[0] for h in all_hits]
    try:
        it.run(_mr.parse_source(
            "vv=1:2000; s.a=3.5; s.b=1:16;"))
        h0 = HITS[0]
        run_fn(it, _mr.parse_source("out=s.a;"))
        if HITS[0] != h0 + 1 \
                or float(it.env["out"][0, 0]) != 3.5:
            raise RuntimeError("struct carry take wrong")
        run_fn(it, _mr.parse_source("out=s.b;"))
        if HITS[0] != h0 + 2 \
                or float(np.sum(it.env["out"])) != 136.0:
            raise RuntimeError("struct vector take wrong")
        if not os.access("sum.m", os.F_OK):
            run_fn(it, _mr.parse_source("out=sum(vv);"))
            if HITS[0] != h0 + 3 \
                    or float(it.env["out"][0, 0]) != 2001000.0:
                raise RuntimeError("sum carry take wrong")
    finally:
        for h, v in zip(all_hits, saved):
            h[0] = v
    # Timing gate at fft n=16: full C run-seat take
    # (probe, flags and hits included; calibration
    # mode only if an fft.m shadow sits in the cwd)
    # against the predecessor run() path. Hit counters
    # are saved and restored around both arms.
    prog = [st]
    gate_mode = 1 if not os.access("fft.m", os.F_OK) else 0
    saved = [h[0] for h in all_hits]

    def kernel_arm():
        if gate_mode:
            return run_fn(it, prog)
        return fft_fn(it, st, 0)

    def pred_arm():
        return prev_run(it, prog)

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
                      "kernel_us": t_ke * 1e6,
                      "gate_mode": gate_mode}
    if t_ke >= 0.92 * t_pred:
        return None
    return seat, run_fn


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1454") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    state1448 = getattr(_mr, "_speed1448_state", None)
    state1442 = getattr(_mr, "_speed1442_state", None)
    if state1448 is None or state1442 is None:
        # غلام: پیشینی ۱۴۴۸ یا ۱۴۴۲ غایبه؛ وصله ثبت
        # نمی‌شه تا killswitch اون معنا نگه داره.
        return {}
    if getattr(_mr, "_speed1454_state", None) is not None:
        return {}
    state1435 = getattr(_mr, "_speed1435_state", None)
    interp = _mr.Interpreter
    prev_run = interp.run
    ORIGINALS.update({"run": prev_run})

    # غلام: ارجاع‌های داغ در closure کشن؛ fft کرنل
    # خودمون، sum/mean کرنل ۱۴۴۸ و struct take سی
    # ۱۴۳۵ تا کنترل‌ها مالیات لایهٔ اضافه ندن.
    _enabled1448 = _mr._speed1448_enabled
    _hits1448 = _mr._speed1448_hits
    _enabled1442 = _mr._speed1442_enabled
    _hits1442 = _mr._speed1442_hits
    _enabled1435 = getattr(_mr, "_speed1435_enabled", None)
    _hits1435 = getattr(_mr, "_speed1435_hits", None)
    _enabled1428 = getattr(_mr, "_speed1428_enabled", None)
    _hits1428 = getattr(_mr, "_speed1428_hits", None)
    _enabled1421 = getattr(_mr, "_speed1421_enabled", None)
    _hits1421 = getattr(_mr, "_speed1421_hits", None)
    _enabled1414 = getattr(_mr, "_speed1414_enabled", None)
    _hits1414 = getattr(_mr, "_speed1414_hits", None)
    _enabled1404 = getattr(_mr, "_speed1404_enabled", None)
    _hits1404 = getattr(_mr, "_speed1404_hits", None)
    _enabled1396 = getattr(_mr, "_speed1396_enabled", None)
    _hits1396 = getattr(_mr, "_speed1396_hits", None)
    _enabled1388 = getattr(_mr, "_speed1388_enabled", None)
    _hits1388 = getattr(_mr, "_speed1388_hits", None)
    _enabled1381 = getattr(_mr, "_speed1381_enabled", None)
    _hits1381 = getattr(_mr, "_speed1381_hits", None)
    _enabled1359 = getattr(_mr, "_speed1359_enabled", None)
    _hits1359 = getattr(_mr, "_speed1359_hits", None)
    if None in (_enabled1428, _enabled1421, _enabled1414,
                _enabled1404, _enabled1396, _enabled1381,
                _hits1381, _hits1396, _hits1404, _hits1414,
                _hits1421, _hits1428):
        # غلام: حلقه‌ای از زنجیرهٔ fft غایبه؛ بی‌وصله
        # می‌مونیم تا معنای killswitchها دست نخوره.
        return {}
    _flags_fft = (_enabled1448, _enabled1442, _enabled1428,
                  _enabled1421, _enabled1414, _enabled1404,
                  _enabled1396, _enabled1381)
    _hits_fft = (_hits1381, _hits1396, _hits1404,
                 _hits1414, _hits1421, _hits1428,
                 _hits1442, _hits1448, HITS)
    _hits_struct = (_hits1435, _hits1442, _hits1448, HITS) \
        if _hits1435 is not None else None
    _all_hits = [h for h in (_hits1359, _hits1388,
                             _hits1435) if h is not None] \
        + list(_hits_fft)
    _lock = threading.Lock()
    _run_fn = [None]   # cached C run entry once ready

    def _restore():
        # غلام: بوت‌استرپ خودش رو برمی‌داره تا run
        # پیشینی بی‌مالیات برگرده.
        if getattr(interp.run, "_speed1454", False):
            interp.run = prev_run

    def _ensure_kernel():
        if STATE["status"] == "ready":
            return _run_fn[0]
        with _lock:
            if STATE["status"] == "ready":
                return _run_fn[0]
            if STATE["status"] in ("building", "failed",
                                   "disabled"):
                return None
            if "failed" in (state1442["status"],
                            state1448["status"]) \
                    or "disabled" in (state1442["status"],
                                      state1448["status"]):
                # غلام: کرنل پیشینی مرده؛ این کرنل
                # هیچ‌وقت ساخته نمی‌شه و run واگذار
                # می‌مونه عین رفتار ۱۴۴۸ با پیشینی مرده.
                STATE["status"] = "disabled"
                _restore()
                return None
            if state1442["status"] != "ready" \
                    or state1448["status"] != "ready":
                # غلام: پیشینی‌ها آماده نیستن؛ واگذار تا
                # خودشون بیلد رو شروع کنن و کالیبراسیون
                # ما پیشینی واقعی داشته باشه.
                return None
            STATE["status"] = "building"
            init_tuple = (
                ENABLED, _flags_fft, _hits_fft, _hits_struct,
                _enabled1435, state1448["dll"], prev_run,
                _mr._flush_figure, _mr.StructArray,
                _mr.MultiOut, _mr.EvalError,
                np.linalg.LinAlgError, _mr.LoopSignal)

        def build():
            try:
                built = _build_kernel(np, _mr, prev_run,
                                      init_tuple, _all_hits)
            except Exception as e:  # noqa: BLE001
                STATE.update(
                    status="failed",
                    error=f"{type(e).__name__}: {e}")
                _restore()
            else:
                if built is None:
                    STATE.update(status="disabled", dll=None)
                    _restore()
                else:
                    seat, run_fn = built
                    _run_fn[0] = run_fn
                    STATE.update(status="ready", dll=seat)
                    # غلام: صندلی سی جای بوت‌استرپ رو
                    # می‌گیره؛ از این‌جا مالیات فقط چک
                    # سیه.
                    interp.run = seat

        if os.environ.get("TARAZ_SPEED1454_SYNC") == "1":
            build()
            return _run_fn[0]
        threading.Thread(target=build, daemon=True,
                         name="speed1454-build").start()
        return None

    _missing = object()

    def run1454(self, stmts=_missing, *args, **kwargs):
        # غلام: بوت‌استرپ پایتونی تا آماده‌شدن کرنل؛
        # فقط فرم‌های نامزد بیلد رو تحریک می‌کنن و
        # بقیه دست‌نخورده به پیشینی می‌رن. بعد از
        # آماده‌شدن صندلی سی جاش رو می‌گیره.
        if ENABLED[0] and not args and not kwargs \
                and type(stmts) is list and len(stmts) == 1:
            st = stmts[0]
            if type(st) is tuple and len(st) >= 3 \
                    and st[0] == "assign" \
                    and type(st[2]) is tuple \
                    and len(st[2]) >= 2 \
                    and (st[2][0] == "field"
                         or (st[2][0] == "call"
                             and st[2][1] in ("fft", "sum",
                                              "mean"))):
                fn = _run_fn[0]
                if fn is None:
                    fn = _ensure_kernel()
                if fn is not None:
                    return fn(self, stmts)
        if stmts is _missing:
            return prev_run(self, *args, **kwargs)
        if args or kwargs:
            return prev_run(self, stmts, *args, **kwargs)
        return prev_run(self, stmts)

    run1454._speed1454 = True
    PATCHED.update({"run": run1454})
    interp.run = run1454
    _mr._speed1454_originals = ORIGINALS
    _mr._speed1454_patched = PATCHED
    _mr._speed1454_enabled = ENABLED
    _mr._speed1454_hits = HITS
    _mr._speed1454_state = STATE
    return {}
