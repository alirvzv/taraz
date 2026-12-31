"""Step 1448 (speed lane): CPython METH_FASTCALL
sum/mean dispatch kernel -- the whole taken
``out = sum(var);`` / ``mean(var)`` statement
(statement-shape, predecessor-flag, debug/frame/
profile/echo/path, env/functions/classes/import
shadow guards, cwd sum.m/mean.m probe, step 1428's
fxch-rotation x87 pairwise leaf verbatim, 1x1 output
allocation, env store and hit counters) in one
builtin call, entered from a lean ``_exec_body``
wrapper for the single-statement body plus one
``_exec`` seat above step 1442 for every other body
shape. The wrapper also carries step 1442's fft
dispatch (its kernel, taken only while step 1442 is
present, enabled and ready) and step 1435's
struct-field read verbatim in effect, and dispatches
every other single-statement assign-call straight to
step 1442's seat exactly as its wrapper does, so the
control forms pay no extra layer; the seat carries
the same fft and struct forms for multi-statement
bodies.

Why, measured before any change at HEAD step1442
(batch medians, process_time, loadavg 2.5-3.0 on 4
cores this session; absolute numbers load-tainted,
the decomposition is the witness): run
``out=sum(vv);`` n=2000 costs 5.32-5.43 us against
NumPy float64 sum 3.90-3.92 us in-session (step 1444
measured Taraz 5.14-5.21 us vs NumPy 3.53-3.56 us,
1.45-1.48x, different accuracy contract: Taraz keeps
long-double accumulation; mean already ~1.0x).
Decomposition: step 1428's kernel with probe
2.56-2.63 us (1.45 us without the access(2) shadow
probe, so the probe is ~1.1 us and stays per-call,
step 1442 measured no cheaper synchronous probe),
step 1442's Python seat above it 4.41 us, i.e. the
seat's guards, store and eight hit increments cost
~1.78 us (the eight increments alone 0.39 us), its
wrapper another ~0.21 us, run() ~0.69 us. Step 1442
proved the same fusion for fft: moving the guards
themselves into one fastcall kernel is the remaining
closable block; the probe syscall and the pairwise
leaf stay.

Accuracy contract: bit-identical to step 1428, hence
to np.sum(dtype=longdouble) rounded once to float64
(mean dividing in extended precision first). The C
kernel's leaf asm, accumulator order, combine pairs
((r0+r1)+(r2+r3))+((r4+r5)+(r6+r7)), remainder
order and the +0 identity in the final conversion
are step 1428's verbatim; only the call frame around
them changes. Calibration re-checks bit-identity
against NumPy longdouble on probes (probe/flags/hits
bypassed in calibration mode) before enabling, and
the guard test re-checks bit-for-bit through the
wrapper and the seat. Shadow present, non-finite
result (inf/NaN/overflow), strided or byte-swapped
input, read-only input (as steps 1388/1414/1428),
wrong shape/dtype/n, missing variable, sum/mean
shadowed in env/functions/classes, any import,
non-empty _path, function frame, profile, debug/
echo state and every predecessor flag cleared all
make the kernel return None and the whole statement
goes to the predecessor stack untouched, so those
results and errors stay bit-exact (the delegate path
re-probes in step 1428's kernel, as step 1442's fft
delegate re-probes below). A target holding a
non-ndarray value goes through _set_var exactly as
the predecessor seats do, so onCleanup/handle
destruction is unchanged.

Scope: assign target = sum(var) / mean(var), plain
string target, one plain variable, exact 2-D
float64 vector n>=16, cwd shadow re-tested every
call inside the kernel. Fft branch reuses step
1442's kernel verbatim in effect, taken only while
step 1442 is present, enabled and ready, so its
killswitch and flag keep their meaning and its hit
counter still counts taken fft forms; struct branch
is step 1435's verbatim in effect, taken only while
steps 1442 and 1435 are present and enabled, and
bumps both their hit counters as step 1442's layer
did. Predecessor flags keep their meaning:
1442/1428/1421/1414/1404/1396/1388/1359 off
delegates sum/mean (checked in the kernel), 1442
off delegates fft and struct, 1435 off or absent
delegates struct; hit counters of every predecessor
are incremented on taken forms. If step 1442 is
absent (killswitch) or any sum-chain flag/hit is
absent, no patch is registered. The sum kernel
build starts only once steps 1428, 1414 and 1359
are ready (the condition step 1442's seat needs to
take sum), delegating until then so their builds
still trigger below and calibration can time against
the real predecessor seat path; if any of them
failed or was disabled this kernel never builds and
sum/mean keep delegating. mr.py is untouched.

Kernel lifecycle mirrors step 1442: nothing compiles
at register; first eligible sum/mean call starts a
daemon build (cc/gcc/clang from PATH, Python.h from
sysconfig and NumPy headers from np.get_include(),
cache under $XDG_CACHE_HOME/taraz or ~/.cache/taraz,
keyed by source + Python + NumPy + machine + cpu
flags) and delegates until ready; failure (no
compiler, no headers, non-x86_64 -- the leaf is x87
asm) marks the kernel failed for the process and
sum/mean pass through to step 1442's stack.
Calibration before enabling, on its own Interpreter
in the build thread: bit-identity against NumPy
longdouble, delegate codes for the guard forms
above, then interleaved timing of the full kernel
take (probe, flags and hits included; calibration
mode only if a sum.m shadow sits in the cwd) against
the predecessor _exec seat path (hit counters saved
and restored around it); enable only on a clear win.
TARAZ_NO_SPEED1448=1 disables the patch,
TARAZ_SPEED1448_SYNC=1 builds synchronously on first
eligible use, TARAZ_SPEED1448_FORCE=1 skips
calibration. mr._speed1448_enabled / _hits / _state.

Maintenance constraint, same class as steps
1428/1435/1442: if core _exec_body's debug/echo
checks, _exec's assign branch, the long-double sum
contract, the Interpreter attribute layout the C
guards read (_breakpoints/_debug_step/
_debug_step_out/_echo_on/_frames/_profile_on/_path/
_echo_results/env/functions/classes/_imports/
_import_wildcards), or a seat between 1442 and this
one grows a new effect on these forms, this layer
must be re-audited. When mr.py grows its own lean
sum/mean dispatch, delete this module together with
1359/1388/1396/1404/1414/1421/1428/1435/1442.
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

_C_SRC = r"""
// غلام: کرنل دیسپچ fastcall گام ۱۴۴۸ — کل جملهٔ
// out=sum(var); و mean گرفته‌شده در یک فراخوان builtin:
// گاردهای شکل جمله و پرچم پیشینی‌ها و دیباگ/فریم/
// پروفایل/اکو/مسیر و سایهٔ env/functions/classes/import،
// پروب sum.m/mean.m در cwd، برگ pairwise گام ۱۴۲۸
// عیناً با همون asm، تخصیص خروجی ۱×۱، ذخیره در env و
// شمارنده‌ها. برگشت True یعنی گرفته شد، None یعنی
// واگذاری کامل به پشتهٔ پیشینی (سایه، غیرمتناهی،
// گام‌دار، فقط‌خواندنی، شکل/نوع غلط، متغیر گمشده، هر
// گارد) تا مقدار و خطای دقیق بایسته. mode=1 عادی
// (پروب+پرچم+شمارنده)، mode=0 کالیبراسیون (بدون هر
// سه). هدف غیرآرایه‌ای از _set_var می‌گذره عین
// صندلی‌های پیشینی تا تخریب onCleanup/هندل عوض نشه.
// asm اینتل‌سینتکسه؛ با -masm=intel کامپایل می‌شه.
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#define NPY_NO_DEPRECATED_API NPY_1_7_API_VERSION
#include <numpy/arrayobject.h>
#include <math.h>
#include <unistd.h>

#if !defined(__x86_64__)
#error "speed1448 leaf is x87 asm, x86_64 only"
#endif

// غلام: پرچم‌ها و شمارنده‌ها و نام‌های کش‌شده از init
// میان؛ ترتیب پرچم: ۱۴۴۲،۱۴۲۸،۱۴۲۱،۱۴۱۴،۱۴۰۴،۱۳۹۶،
// ۱۳۸۸،۱۳۵۹ و ترتیب شمارنده: ۱۳۵۹،۱۳۸۸،۱۳۹۶،۱۴۰۴،
// ۱۴۱۴،۱۴۲۱،۱۴۲۸،۱۴۴۲،۱۴۴۸.
static PyObject *g_flags = NULL;
static PyObject *g_hits = NULL;
static PyObject *s_assign, *s_call, *s_sum, *s_mean,
    *s_var, *s_end, *s_breakpoints, *s_debug_step,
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

// غلام: attrها مستقیم از __dict__ نمونه خوانده می‌شن
// (همه‌شون تو __init__ هسته ست می‌شن)؛ دوازده GetAttr
// تو این VM گرون‌تر از lookup دیکشنری با کلید اینترنه.
// نبودن هر attr یعنی واگذاری تا پیشینی دقیق هندل کنه.
static PyObject *dict_get(PyObject *d, PyObject *name) {
    PyObject *v = PyDict_GetItemWithError(d, name);
    if (!v && PyErr_Occurred())
        PyErr_Clear();
    return v;
}

// غلام: truthy بودن مقدار گارد؛ خروجی ۱/۰، ‎-۱ خطا.
// شکل‌های عادی (False/None/دیکشنری و لیست خالی) بی
// فراخوان IsTrue رد می‌شن.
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

typedef struct { unsigned long long w[2]; }
    __attribute__((aligned(16))) Ld;

// غلام: کمک‌تابع‌های long double عین ۱۴۲۸، دستوربه‌دستور.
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
    // غلام: عین ۱۳۵۹/۱۴۲۸؛ هویت +0 تا بردار تمام ‎-0‎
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
// in-asm. Verbatim step 1428.
static Ld leaf1448(const double *a, long n) {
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

static Ld pairwise1448(const double *a, long n) {
    if (n < 8) {
        Ld s = ld_from_f64(0.0);
        for (long i = 0; i < n; i++)
            s = ld_add_f64(s, a[i]);
        return s;
    }
    if (n <= 128) {
        Ld s = leaf1448(a, n);
        long i = n - (n % 8);
        while (i < n) {
            s = ld_add_f64(s, a[i]);
            i++;
        }
        return s;
    }
    long h = n / 2;
    h -= h % 8;
    Ld l = pairwise1448(a, h);
    Ld r = pairwise1448(a + h, n - h);
    return ld_add(l, r);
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

// sum1448(self, st, mode) -> True (taken) / None
static PyObject *sum1448(PyObject *mod,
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
            || !str_eq(PyTuple_GET_ITEM(rhs, 0), s_call))
        Py_RETURN_NONE;
    PyObject *name = PyTuple_GET_ITEM(rhs, 1);
    int mean;
    if (str_eq(name, s_sum))
        mean = 0;
    else if (str_eq(name, s_mean))
        mean = 1;
    else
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
    // غلام: گاردهای وضعیت مفسر عین wrapper ‏۱۴۴۲ و
    // صندلیش، از __dict__ نمونه؛ هر کدوم فعال یا
    // غایب یعنی واگذاری کامل.
    PyObject **dict_ptr = _PyObject_GetDictPtr(self);
    if (!dict_ptr || !*dict_ptr
            || !PyDict_CheckExact(*dict_ptr))
        Py_RETURN_NONE;
    PyObject *idict = *dict_ptr;
    PyObject *g;
    if (!(g = dict_get(idict, s_breakpoints))
            || val_truthy(g) != 0
            || !(g = dict_get(idict, s_debug_step))
            || val_truthy(g) != 0
            || !(g = dict_get(idict, s_debug_step_out))
            || g != Py_None
            || !(g = dict_get(idict, s_echo_on))
            || val_truthy(g) != 0
            || !(g = dict_get(idict, s_frames))
            || val_truthy(g) != 0
            || !(g = dict_get(idict, s_profile_on))
            || val_truthy(g) != 0
            || !(g = dict_get(idict, s_path))
            || val_truthy(g) != 0)
        Py_RETURN_NONE;
    {
        g = dict_get(idict, s_echo_results);
        if (!g)
            Py_RETURN_NONE;
        int er = val_truthy(g);
        if (er < 0)
            Py_RETURN_NONE;
        if (er > 0) {
            PyObject *last = PyTuple_GET_ITEM(
                st, PyTuple_GET_SIZE(st) - 1);
            if (last != Py_True)
                Py_RETURN_NONE;
        }
    }
    // غلام: ارجاع قوی تا _set_var و تخریب onCleanup
    // وسط کار اینا رو زیر پامون خالی نکنه.
    PyObject *env = dict_get(idict, s_env);
    PyObject *functions = dict_get(idict, s_functions);
    PyObject *classes = dict_get(idict, s_classes);
    PyObject *imports = dict_get(idict, s_imports);
    PyObject *wildcards = dict_get(idict,
                                   s_import_wildcards);
    Py_XINCREF(env);
    Py_XINCREF(functions);
    Py_XINCREF(classes);
    Py_XINCREF(imports);
    Py_XINCREF(wildcards);
    PyObject *out = NULL;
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
    {
        PyObject *sname = mean ? s_mean : s_sum;
        if (PyDict_GetItemWithError(env, sname)
                || PyDict_GetItemWithError(functions,
                                           sname)
                || PyDict_GetItemWithError(classes,
                                           sname))
            goto delegate;
    }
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
        npy_intp stride;
        if (rows == 1) {
            n = (long)cols;
            stride = PyArray_STRIDE((PyArrayObject *)arr, 1);
        } else if (cols == 1) {
            n = (long)rows;
            stride = PyArray_STRIDE((PyArrayObject *)arr, 0);
        } else
            goto delegate;
        if (n < 16)
            goto delegate;
        if (PyArray_TYPE((PyArrayObject *)arr)
                != NPY_DOUBLE)
            goto delegate;
        // غلام: گام‌دار و بایت‌سواپ و فقط‌خواندنی
        // واگذار عین ۱۴۲۸ (بافرش فقط‌خواندنی رو رد
        // می‌کرد)؛ گام بردار باید دقیق ۸ باشه.
        if (!PyArray_ISNOTSWAPPED((PyArrayObject *)arr)
                || stride != 8
                || !(PyArray_FLAGS((PyArrayObject *)arr)
                     & NPY_ARRAY_WRITEABLE))
            goto delegate;
        // غلام: پروب سایهٔ cwd هر فراخوان، تو کرنل و
        // پیش از محاسبه عین ۱۴۲۸.
        if (mode && access(mean ? "mean.m" : "sum.m",
                           F_OK) == 0)
            goto delegate;
        double val = ld_to_f64(
            pairwise1448(
                (const double *)PyArray_DATA(
                    (PyArrayObject *)arr), n),
            mean ? n : 1);
        // غلام: نتیجهٔ غیرمتناهی یعنی واگذاری تا
        // نتیجهٔ دقیق پیشینی بایسته؛ تخصیص بعد از
        // این چکه عین ۱۴۲۸.
        if (!isfinite(val))
            goto delegate;
        npy_intp dims[2] = {1, 1};
        out = PyArray_SimpleNew(2, dims, NPY_DOUBLE);
        if (!out)
            goto fail;
        *(double *)PyArray_DATA((PyArrayObject *)out) = val;
    }
    {
        // غلام: ذخیره عین صندلی‌های پیشینی؛ هدف
        // غیرآرایه‌ای از _set_var تا تخریب دقیق بمونه.
        PyObject *old = PyDict_GetItemWithError(env,
                                                target);
        if (!old && PyErr_Occurred())
            goto fail;
        if (!old || PyArray_CheckExact(old)) {
            if (PyDict_SetItem(env, target, out) != 0)
                goto fail;
        } else {
            PyObject *r = PyObject_CallMethodObjArgs(
                self, s_set_var, target, out, NULL);
            if (!r)
                goto fail;
            Py_DECREF(r);
        }
    }
    Py_DECREF(out);
    out = NULL;
    if (mode)
        bump_hits();
    Py_XDECREF(env);
    Py_XDECREF(functions);
    Py_XDECREF(classes);
    Py_XDECREF(imports);
    Py_XDECREF(wildcards);
    Py_RETURN_TRUE;
delegate:
    Py_XDECREF(out);
    Py_XDECREF(env);
    Py_XDECREF(functions);
    Py_XDECREF(classes);
    Py_XDECREF(imports);
    Py_XDECREF(wildcards);
    Py_RETURN_NONE;
fail:
    Py_XDECREF(out);
    Py_XDECREF(env);
    Py_XDECREF(functions);
    Py_XDECREF(classes);
    Py_XDECREF(imports);
    Py_XDECREF(wildcards);
    return NULL;
}

// sum1448_init(flags_tuple, hits_tuple) -> None
static PyObject *sum1448_init(PyObject *mod,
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

static PyMethodDef methods1448[] = {
    {"sum1448", (PyCFunction)(void *)sum1448,
     METH_FASTCALL, ""},
    {"sum1448_init", (PyCFunction)(void *)sum1448_init,
     METH_FASTCALL, ""},
    {NULL, NULL, 0, NULL}
};
static struct PyModuleDef module1448 = {
    PyModuleDef_HEAD_INIT, "taraz_speed1448", NULL, -1,
    methods1448, NULL, NULL, NULL, NULL
};
PyMODINIT_FUNC PyInit_taraz_speed1448(void) {
    import_array();
#define INTERN(var, text) do { \
        var = PyUnicode_InternFromString(text); \
        if (!var) return NULL; } while (0)
    INTERN(s_assign, "assign");
    INTERN(s_call, "call");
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
    INTERN(s_env, "env");
    INTERN(s_functions, "functions");
    INTERN(s_classes, "classes");
    INTERN(s_imports, "_imports");
    INTERN(s_import_wildcards, "_import_wildcards");
    INTERN(s_set_var, "_set_var");
#undef INTERN
    return PyModule_Create(&module1448);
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


def _build_kernel(np, _mr, prev_exec, flags, hits,
                  all_hits):
    """Compile (or reuse cached) CPython extension,
    calibrate bit-identity, delegate codes and speed;
    raise on failure. Returns the fastcall fn, or
    None when calibration says the predecessor seat
    path already wins."""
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
    cache = os.environ.get("TARAZ_SPEED1448_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1448-{key}.so")
    if not os.path.exists(lib):
        cc = shutil.which("cc") or shutil.which("gcc") \
            or shutil.which("clang")
        if cc is None:
            raise RuntimeError("no C compiler")
        fd, src = tempfile.mkstemp(prefix="speed1448-",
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
        "taraz_speed1448", lib)
    spec = importlib.util.spec_from_loader(
        "taraz_speed1448", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    mod.sum1448_init(flags, hits)
    fn = mod.sum1448
    if os.environ.get("TARAZ_SPEED1448_FORCE") == "1":
        STATE["calib"] = "forced"
        return fn
    # غلام: کالیبراسیون روی مفسر خود کرنل؛ mode=0 پروب
    # و پرچم و شمارنده رو رد می‌کنه، بقیهٔ گاردها سر
    # جاشونن. جملهٔ دستی عین خروجی پارسره.
    st_sum = ("assign", "out",
              ("call", "sum", [("var", "vv")]), 1, True)
    st_mean = ("assign", "out",
               ("call", "mean", [("var", "vv")]), 1, True)
    it = _mr.Interpreter()
    rng = np.random.default_rng(1448)
    for n in (16, 17, 100, 128, 129, 2000):
        for t in range(30):
            scale = 10.0 ** int(rng.integers(-150, 150))
            x = rng.standard_normal(n) * scale
            if t % 7 == 0:
                x[::max(1, n // 3)] *= 1e16
            if t % 5 == 4:
                x = np.ascontiguousarray(
                    x.reshape(-1, 1))
            else:
                x = x.reshape(1, -1)
            ref = np.sum(x, dtype=np.longdouble)
            it.env["vv"] = x
            for st, want in (
                    (st_sum, float(ref)),
                    (st_mean,
                     float(ref / np.longdouble(n)))):
                it.env.pop("out", None)
                if fn(it, st, 0) is not True:
                    raise RuntimeError(
                        f"kernel delegated probe n={n}")
                got = it.env["out"]
                if got.shape != (1, 1) \
                        or got.dtype != np.dtype(
                            np.float64):
                    raise RuntimeError(
                        "kernel shape/dtype wrong")
                if struct.pack("<d", float(got[0, 0])) \
                        != struct.pack("<d", want):
                    raise RuntimeError(
                        f"kernel not bit-identical n={n}")
    # All -0 sums to +0 through the identity, as 1428.
    it.env["vv"] = np.full((1, 16), -0.0)
    if fn(it, st_sum, 0) is not True \
            or struct.pack(
                "<d", float(it.env["out"][0, 0])) \
            != struct.pack("<d", 0.0):
        raise RuntimeError("kernel -0 identity wrong")
    # Delegate codes: non-finite in, overflow out,
    # strided, read-only, matrix, n<16, wrong dtype
    # must not be taken.
    for x in (np.array([[np.inf] + [1.0] * 15]),
              np.array([[np.nan] + [1.0] * 15]),
              np.ones((1, 16)) * 1e308,
              np.sin(np.arange(1, 33, dtype=float))[::2]
              .reshape(1, -1),
              np.frombuffer(np.arange(16, dtype=float)
                            .tobytes(),
                            dtype=float).reshape(1, -1),
              np.ones((4, 4)),
              np.arange(8, dtype=float).reshape(1, -1),
              np.arange(16).reshape(1, -1),
              np.ones((1, 16), dtype=np.complex128)):
        it.env["vv"] = x
        if fn(it, st_sum, 0) is not None:
            raise RuntimeError("kernel delegate code wrong")
    it.env["vv"] = np.arange(
        1, 2001, dtype=float).reshape(1, -1)
    it.env["sum"] = it.env["vv"]
    if fn(it, st_sum, 0) is not None:
        raise RuntimeError("kernel env-shadow code wrong")
    del it.env["sum"], it.env["vv"]
    if fn(it, st_sum, 0) is not None:
        raise RuntimeError("kernel missing-var code wrong")
    it.env["vv"] = np.arange(
        1, 2001, dtype=float).reshape(1, -1)
    it._frames = [{"name": "f", "line": 1}]
    if fn(it, st_sum, 0) is not None:
        raise RuntimeError("kernel frame code wrong")
    it._frames = []
    it._path = ["."]
    if fn(it, st_sum, 0) is not None:
        raise RuntimeError("kernel path code wrong")
    it._path = []
    it._profile_on = True
    if fn(it, st_sum, 0) is not None:
        raise RuntimeError("kernel profile code wrong")
    it._profile_on = False
    # Timing gate at n=2000: full kernel take against
    # the predecessor _exec seat path (step 1442's
    # seat, kernel 1428 inside it). Mode 1 so the
    # probe, flag checks and hit bumps are inside the
    # kernel arm; if a sum.m shadow sits in the cwd
    # the kernel delegates at once, so fall back to
    # calibration mode and record it. Hit counters
    # are saved and restored around both arms.
    gate_mode = 1 if fn(it, st_sum, 1) is True else 0
    saved = [h[0] for h in all_hits]

    def kernel_arm():
        return fn(it, st_sum, gate_mode)

    def pred_arm():
        return prev_exec(it, st_sum)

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
    STATE["calib"] = {"pred_us": t_pred * 1e6,
                      "kernel_us": t_ke * 1e6,
                      "gate_mode": gate_mode}
    if t_ke >= 0.92 * t_pred:
        return None
    return fn


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1448") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    state1442 = getattr(_mr, "_speed1442_state", None)
    if state1442 is None:
        # غلام: پیشینی ۱۴۴۲ غایبه؛ وصله ثبت نمی‌شه تا
        # killswitch اون معنا نگه داره.
        return {}
    state1435 = getattr(_mr, "_speed1435_state", None)
    state1428 = getattr(_mr, "_speed1428_state", None)
    state1414 = getattr(_mr, "_speed1414_state", None)
    state1359 = getattr(_mr, "_speed1359_state", None)
    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1448", False):
        return {}
    prev_exec = interp._exec
    prev_body = interp._exec_body
    ORIGINALS.update({"_exec": prev_exec,
                      "_exec_body": prev_body})

    # غلام: ارجاع‌های داغ در closure کشن؛ sum/mean
    # کرنل دیسپچ C، fft کرنل ۱۴۴۲ و struct عین ۱۴۳۵
    # تا کنترل‌ها مالیات لایهٔ اضافه ندن.
    _nd = np.ndarray
    _StructArray = _mr.StructArray
    _MultiOut = _mr.MultiOut
    _EvalError = _mr.EvalError
    _LinAlgError = np.linalg.LinAlgError
    _empty = np.empty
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
    _enabled1359 = getattr(_mr, "_speed1359_enabled", None)
    _hits1359 = getattr(_mr, "_speed1359_hits", None)
    if None in (_enabled1428, _enabled1421, _enabled1414,
                _enabled1404, _enabled1396, _enabled1388,
                _enabled1359, _hits1359, _hits1388,
                _hits1396, _hits1404, _hits1414,
                _hits1421, _hits1428):
        # غلام: حلقه‌ای از زنجیرهٔ sum غایبه؛ بی‌وصله
        # می‌مونیم تا معنای killswitchها دست نخوره.
        return {}
    _flags = (_enabled1442, _enabled1428, _enabled1421,
              _enabled1414, _enabled1404, _enabled1396,
              _enabled1388, _enabled1359)
    _hits = (_hits1359, _hits1388, _hits1396, _hits1404,
             _hits1414, _hits1421, _hits1428, _hits1442,
             HITS)
    _all_hits = [h for h in (_hits1435,) if h is not None] \
        + list(_hits)
    _sumk = [None]   # cached dispatch kernel fn once ready
    _fftk = [None]   # cached step-1442 fft kernel fn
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
            if state1428 is None or state1414 is None \
                    or state1359 is None:
                STATE["status"] = "disabled"
                return None
            if "failed" in (state1428["status"],
                            state1414["status"],
                            state1359["status"]) \
                    or "disabled" in (state1428["status"],
                                      state1414["status"],
                                      state1359["status"]):
                # غلام: کرنل پیشینی مرده؛ این کرنل هیچ‌وقت
                # ساخته نمی‌شه و sum واگذار می‌مونه عین
                # رفتار ۱۴۴۲ با ۱۴۲۱ مرده.
                STATE["status"] = "disabled"
                return None
            if state1428["status"] != "ready" \
                    or state1414["status"] != "ready" \
                    or state1359["status"] != "ready":
                # غلام: پیشینی‌ها آماده نیستن؛ واگذار تا
                # خودشون بیلد رو شروع کنن و کالیبراسیون
                # ما پیشینی واقعی داشته باشه.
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

        if os.environ.get("TARAZ_SPEED1448_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1448-build").start()
        return None

    def _sum_fn():
        # غلام: کرنل کش‌شده یا ensure؛ False یعنی مرده و
        # همیشه واگذار، None یعنی هنوز آماده نیست.
        fn = _sumk[0]
        if fn is None:
            fn = _ensure_kernel()
            if fn is None:
                if STATE["status"] in ("failed",
                                       "disabled"):
                    _sumk[0] = False
                return None
            _sumk[0] = fn
        return fn or None

    def _fft_fn():
        # غلام: کرنل fft گام ۱۴۴۲ فقط وقتی خودش حاضر و
        # روشن و آماده‌ست حمل می‌شه؛ وگرنه واگذار تا
        # بیلد و killswitchش سر جاش بمونه.
        if not _enabled1442[0] \
                or state1442["status"] != "ready":
            return None
        fn = _fftk[0]
        if fn is None:
            fn = state1442["dll"]
            _fftk[0] = fn
        return fn

    def _struct_take(self, st, rhs):
        # غلام: take struct عین صندلی ۱۴۴۲؛ فقط وقتی
        # ۱۴۴۲ و ۱۴۳۵ حاضر و روشنن تا killswitch و
        # پرچمشون معنا نگه دارن، شمارندهٔ هر دو و ما
        # بالا می‌ره عین لایهٔ ۱۴۴۲.
        if _enabled1435 is None or not _enabled1435[0] \
                or not _enabled1442[0] or rhs[3] \
                or type(st[1]) is not str \
                or (self._echo_results
                    and st[-1] is not True):
            return False
        base_node = rhs[1]
        if base_node[0] != "var":
            return False
        env = self.env
        base = env.get(base_node[1])
        if type(base) is not _StructArray:
            return False
        data = base.data
        if len(data) != 1 or len(data[0]) != 1:
            return False
        field = rhs[2]
        if field not in base.fields:
            return False
        try:
            val = data[0][0][field]
        except (KeyError, TypeError, IndexError):
            return False
        if type(val) is _MultiOut:
            return False
        if type(val) is _nd and val.shape == (1, 1):
            dt = val.dtype
            if dt.kind == "b":
                out = _empty((1, 1), dtype=bool)
                out[0, 0] = val.item()
            elif dt.kind == "f" and dt.itemsize == 8:
                out = _empty((1, 1))
                out[0, 0] = val.item()
            else:
                out = val
        else:
            out = val
        target = st[1]
        old = env.get(target)
        if old is None or type(old) is _nd:
            env[target] = out
        else:
            self._set_var(target, out)
        _hits1435[0] += 1
        _hits1442[0] += 1
        HITS[0] += 1
        return True

    def exec1448(self, st):
        # غلام: صندلی _exec بالای ۱۴۴۲ برای بدنه‌های
        # چندجمله‌ای و ورود مستقیم؛ sum/mean کرنل
        # دیسپچ، fft کرنل ۱۴۴۲، struct عین صندلی ۱۴۴۲.
        if ENABLED[0] and st[0] == "assign":
            rhs = st[2]
            rk = rhs[0]
            if rk == "call":
                # غلام: دیسپچ فقط با نام تا فرم‌های
                # واگذاری (abs و مانندش) زود برگردن؛
                # ساختار رو کرنل‌ها وریفای می‌کنن.
                name = rhs[1]
                if name == "sum" or name == "mean":
                    fn = _sumk[0]
                    if fn is None:
                        fn = _sum_fn()
                    if fn and fn(self, st, 1):
                        return None
                    return prev_exec(self, st)
                if name == "fft":
                    fn = _fftk[0] if _enabled1442[0] \
                        else None
                    if fn is None:
                        fn = _fft_fn()
                    if fn is not None and fn(self, st, 1):
                        HITS[0] += 1
                        return None
                    return prev_exec(self, st)
            elif rk == "field":
                if _struct_take(self, st, rhs):
                    return None
        return prev_exec(self, st)

    def exec_body1448(self, stmts):
        # غلام: wrapper بدنهٔ تک‌جمله‌ای؛ sum/mean کرنل
        # دیسپچ، fft کرنل ۱۴۴۲، struct عین wrapper
        # ‏۱۴۴۲، بقیهٔ assign-call دیسپچ به صندلی ۱۴۴۲
        # عین wrapper خودش، بقیه دست‌نخورده به پیشینی.
        if ENABLED[0] and len(stmts) == 1:
            st = stmts[0]
            if st[0] == "assign":
                rhs = st[2]
                rk = rhs[0]
                if rk == "call":
                    # غلام: دیسپچ فقط با نام عین صندلی؛
                    # ساختار رو کرنل وریفای می‌کنه و هر
                    # گارد دیباگ/فریم/اکو تو کرنل واگذار
                    # می‌کنه تا wrapper پیشینی دقیق
                    # هندلش کنه.
                    name = rhs[1]
                    if name == "sum" or name == "mean":
                        fn = _sumk[0]
                        if fn is None:
                            fn = _sum_fn()
                        if fn:
                            try:
                                taken = fn(self, st, 1)
                            except (_EvalError, ValueError,
                                    IndexError,
                                    _LinAlgError) as e:
                                # غلام: پوشش خطای
                                # _exec_body هسته عیناً.
                                self._wrap_error(e, st)
                            if taken:
                                return None
                        return prev_body(self, stmts)
                    if name == "fft":
                        fn = _fftk[0] if _enabled1442[0] \
                            else None
                        if fn is None:
                            fn = _fft_fn()
                        if fn is not None:
                            try:
                                taken = fn(self, st, 1)
                            except (_EvalError, ValueError,
                                    IndexError,
                                    _LinAlgError) as e:
                                self._wrap_error(e, st)
                            if taken:
                                HITS[0] += 1
                                return None
                        return prev_body(self, stmts)
                    # غلام: هر assign-call تک‌جمله‌ای دیگه
                    # به صندلی ۱۴۴۲ دیسپچ می‌شه عین
                    # wrapper خودش، فقط وقتی ۱۴۴۲ روشنه؛
                    # چک دیباگ و خط فریم و پوشش خطا عین
                    # wrapper ‏۱۴۴۲ه و درون فریم واگذار
                    # می‌شه تا مکث dbstop-error هسته دست
                    # نخوره.
                    if not _enabled1442[0] \
                            or self._breakpoints \
                            or self._debug_step \
                            or self._debug_step_out \
                            is not None \
                            or self._echo_on \
                            or self._frames:
                        return prev_body(self, stmts)
                    try:
                        return prev_exec(self, st)
                    except (_EvalError, ValueError,
                            IndexError,
                            _LinAlgError) as e:
                        self._wrap_error(e, st)
                elif rk == "field" \
                        and _enabled1435 is not None \
                        and _enabled1435[0] \
                        and _enabled1442[0]:
                    # غلام: take struct عین wrapper
                    # ‏۱۴۴۲، با همون گاردها و پوشش خطا.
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
                        # غلام: take اینلاین عین wrapper
                        # ‏۱۴۴۲ تا فراخوان helper مالیات
                        # نده؛ شمارندهٔ ۱۴۳۵ و ۱۴۴۲ و ما.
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
                                                self._set_var(
                                                    target, out)
                                            _hits1435[0] += 1
                                            _hits1442[0] += 1
                                            HITS[0] += 1
                                            return None
                    except (_EvalError, ValueError,
                            IndexError, _LinAlgError) as e:
                        self._wrap_error(e, st)
                    return prev_body(self, stmts)
        return prev_body(self, stmts)

    exec1448._speed1448 = True
    exec_body1448._speed1448 = True
    PATCHED.update({"_exec": exec1448,
                    "_exec_body": exec_body1448})
    interp._exec = exec1448
    interp._exec_body = exec_body1448
    _mr._speed1448_originals = ORIGINALS
    _mr._speed1448_patched = PATCHED
    _mr._speed1448_enabled = ENABLED
    _mr._speed1448_hits = HITS
    _mr._speed1448_state = STATE
    return {}
