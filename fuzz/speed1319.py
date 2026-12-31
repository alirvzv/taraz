#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__))))
"""Lane-3 speed prototype, step 1319: compiled-kernel
assembly for [C{:}] against the largest measured gap
(cell concat_sum ~10x Julia after step 1313).

Step 1313 left concat_sum at 537-558 us vs Julia ~53 us;
of that, the validating Python generator segment is
~356 us against a 145 us unvalidated fromiter floor.
Every pure-Python validation variant measured this step
(C-map type/dtype/ndim passes, result_type, set passes,
lean loop) was >= the current generator, because each
element still costs Python-level work. This script
prototypes the measured-kernel route the plan allows:
a small Rust cdylib (rustc, no crates, raw CPython /
NumPy object layout verified at runtime below) that
walks the row list, validates type/descr/ndim/dims per
content, and memcpy's each scalar into a fresh output
array. Any mismatch returns nonzero and the caller
delegates whole to the previous eval stack, pristine
(the kernel only writes the fresh output buffer).

The prototype wrapper is seated only inside this bench
process, above the current stack, replicating step
1313's form gate; arms interleave pre/post/A-A in one
process (median of 41, process_time, rotated order,
checksums equal). Same-script Julia forms and NumPy
floors run after. Octave is absent this boot.
No product code is touched.
"""
import ctypes
import os
import shutil
import statistics
import subprocess
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
os.chdir(ROOT)
import mr  # noqa: E402
import numpy as np  # noqa: E402

mr.run_source("x=1;")  # ext load outside timing

RUST_SRC = r"""
use std::os::raw::{c_int, c_uchar};
use std::ptr;

// CPython 3.12 / NumPy layouts, verified from Python
// before this kernel is trusted (see verify_layout).
// PyListObject: HEAD(16) ob_size(8) ob_item(24)
// PyArrayObject: HEAD(16) data(16) nd(24) dims(32)
//                strides(40) base(48) descr(56)
#[inline(always)]
unsafe fn rd_usize(p: *const c_uchar, off: usize) -> usize {
    ptr::read_unaligned(p.add(off) as *const usize)
}

#[inline(always)]
unsafe fn copy_scalar(
    item: *const c_uchar,
    out: *mut c_uchar,
    nd_type: usize,
    descr: usize,
    itemsize: usize,
) -> bool {
    if rd_usize(item, 8) != nd_type { return false; }
    if rd_usize(item, 56) != descr { return false; }
    if ptr::read_unaligned(item.add(24) as *const c_int) != 2 {
        return false;
    }
    let dims = rd_usize(item, 32) as *const i64;
    if *dims != 1 || *dims.add(1) != 1 { return false; }
    let data = rd_usize(item, 16) as *const c_uchar;
    ptr::copy_nonoverlapping(data, out, itemsize);
    true
}

/// Row segment: list of (1,1) contents -> contiguous out.
#[no_mangle]
pub extern "C" fn assemble_row(
    list: *const c_uchar,
    out: *mut c_uchar,
    n: usize,
    nd_type: usize,
    descr: usize,
    itemsize: usize,
) -> c_int {
    unsafe {
        let items = rd_usize(list, 24) as *const usize;
        for k in 0..n {
            let item = *items.add(k) as *const c_uchar;
            if !copy_scalar(item, out.add(k * itemsize),
                            nd_type, descr, itemsize) {
                return 1;
            }
        }
    }
    0
}

/// Grid segment: list of row lists, column-major order
/// (the order eval_cell_contents yields for C{:}).
#[no_mangle]
pub extern "C" fn assemble_grid(
    rows: *const c_uchar,
    out: *mut c_uchar,
    nrows: usize,
    ncols: usize,
    nd_type: usize,
    descr: usize,
    itemsize: usize,
) -> c_int {
    unsafe {
        let row_ptrs = rd_usize(rows, 24) as *const usize;
        let mut k = 0usize;
        for j in 0..ncols {
            for i in 0..nrows {
                let row = *row_ptrs.add(i) as *const c_uchar;
                let items = rd_usize(row, 24) as *const usize;
                let item = *items.add(j) as *const c_uchar;
                if !copy_scalar(item, out.add(k * itemsize),
                                nd_type, descr, itemsize) {
                    return 1;
                }
                k += 1;
            }
        }
    }
    0
}
"""


def verify_layout():
    a = np.array([[42.5]])
    base = id(a)
    rd = lambda off: ctypes.c_void_p.from_address(
        base + off).value
    assert rd(8) == id(np.ndarray)
    assert rd(16) == a.__array_interface__["data"][0]
    assert ctypes.c_int.from_address(base + 24).value == 2
    dims = rd(32)
    assert ctypes.c_int64.from_address(dims).value == 1
    assert ctypes.c_int64.from_address(dims + 8).value == 1
    assert rd(56) == id(a.dtype)
    lst = [a, a]
    ob_item = ctypes.c_void_p.from_address(
        id(lst) + 24).value
    assert ctypes.c_void_p.from_address(ob_item).value \
        == id(a)


def build_kernel():
    rustc = shutil.which("rustc") or os.path.expanduser(
        "~/.cargo/bin/rustc")
    tmp = tempfile.mkdtemp(prefix="speed1319-",
                           dir=os.path.join(ROOT, ".tmp")
                           if os.path.isdir(
                               os.path.join(ROOT, ".tmp"))
                           else None)
    src = os.path.join(tmp, "kernel.rs")
    lib = os.path.join(tmp, "libkernel.so")
    with open(src, "w") as f:
        f.write(RUST_SRC)
    subprocess.run([rustc, "-O", "--crate-type", "cdylib",
                    src, "-o", lib], check=True,
                   capture_output=True, text=True)
    dll = ctypes.CDLL(lib)
    for name in ("assemble_row", "assemble_grid"):
        fn = getattr(dll, name)
        fn.restype = ctypes.c_int
        fn.argtypes = [ctypes.c_void_p, ctypes.c_void_p,
                       ctypes.c_size_t, ctypes.c_size_t,
                       ctypes.c_size_t, ctypes.c_size_t,
                       ctypes.c_size_t] \
            if name == "assemble_grid" else \
            [ctypes.c_void_p, ctypes.c_void_p,
             ctypes.c_size_t, ctypes.c_size_t,
             ctypes.c_size_t, ctypes.c_size_t]
    return dll


verify_layout()
DLL = build_kernel()
ND_TYPE = id(np.ndarray)
_KINDS = "fiubc"
_MIN_TOTAL = 64
ENABLED = [True]
# 0 = pre stack, 1 = kernel only, 2 = kernel + direct
# dispatch for sum/length/numel of the cell-expansion
# matrix literal (step 1258's gate, widened to this form;
# without it sum([c{:}]) pays ~100 us of wrapper chain,
# measured this step: sum([1 2]) 129 us vs sum(w) 25 us)
MODE = [2]


def segment_kernel(base, dtype):
    """(1,n) row array or None to delegate whole."""
    data = base.data
    nrows = len(data)
    ncols = len(data[0]) if nrows else 0
    out = np.empty(nrows * ncols, dtype=dtype)
    if nrows == 1:
        rc = DLL.assemble_row(
            id(data[0]), out.ctypes.data, ncols,
            ND_TYPE, id(dtype), dtype.itemsize)
    else:
        rc = DLL.assemble_grid(
            id(data), out.ctypes.data, nrows, ncols,
            ND_TYPE, id(dtype), dtype.itemsize)
    if rc != 0:
        return None
    return out.reshape(1, -1)


def seat_prototype():
    """Step-1313 form gate, kernel segment; delegates
    whole to the captured stack on anything else."""
    prev_eval = mr.Interpreter.eval
    _CellArray = mr.CellArray

    def eval_node(self, node):
        if not ENABLED[0] or node[0] != "matrix":
            return prev_eval(self, node)
        plan, total, width = [], 0, None
        env = self.env
        for row in node[1]:
            if not row:
                return prev_eval(self, node)
            segs, row_width = [], 0
            for cell in row:
                if cell[0] != "cellindex" \
                        or cell[1][0] != "var" \
                        or len(cell[2]) != 1 \
                        or cell[2][0] != ("colon",):
                    return prev_eval(self, node)
                base = env.get(cell[1][1])
                if type(base) is not _CellArray \
                        or base._nd_flat is not None:
                    return prev_eval(self, node)
                if base.size == 0:
                    return prev_eval(self, node)
                segs.append(base)
                row_width += base.size
                total += base.size
            if width is None:
                width = row_width
            elif row_width != width:
                return prev_eval(self, node)
            plan.append(segs)
        if total < _MIN_TOTAL:
            return prev_eval(self, node)
        first = plan[0][0].data[0][0]
        if type(first) is not np.ndarray \
                or first.shape != (1, 1) \
                or first.dtype.kind not in _KINDS:
            return prev_eval(self, node)
        dtype = first.dtype
        out_rows = []
        for segs in plan:
            parts = []
            for base in segs:
                part = segment_kernel(base, dtype)
                if part is None:
                    return prev_eval(self, node)
                parts.append(part)
            out_rows.append(parts[0] if len(parts) == 1
                            else np.hstack(parts))
        if len(out_rows) == 1:
            return out_rows[0]
        return np.vstack(out_rows)

    mr.Interpreter.eval = eval_node

    prev_eval_call = mr.Interpreter.eval_call

    def eval_call(self, name, argnodes):
        if MODE[0] < 2 or name not in ("sum", "length",
                                       "numel") \
                or len(argnodes) != 1 \
                or argnodes[0][0] != "matrix" \
                or self._nout_stack[-1] != 1 \
                or name in self.env \
                or name in self.functions \
                or name in self.classes \
                or self._imports or self._import_wildcards:
            return prev_eval_call(self, name, argnodes)
        # form gate: every cell a whole-cell expansion
        # (same shape eval_node takes; anything else
        # delegates before any evaluation)
        for row in argnodes[0][1]:
            if not row:
                return prev_eval_call(self, name, argnodes)
            for cell in row:
                if cell[0] != "cellindex" \
                        or cell[1][0] != "var" \
                        or len(cell[2]) != 1 \
                        or cell[2][0] != ("colon",):
                    return prev_eval_call(
                        self, name, argnodes)
        if self._frames:
            if self._find_nested(name) is not None \
                    or self._frames[-1].get(
                        "locals", {}).get(name) is not None:
                return prev_eval_call(self, name, argnodes)
            cur = self._current_class()
            if cur is not None and name in cur.methods \
                    and cur.methods[name].static:
                return prev_eval_call(self, name, argnodes)
        if self._find_plain_cached(name) is not None:
            return prev_eval_call(self, name, argnodes)
        arg = eval_node(self, argnodes[0])
        return mr.BUILTINS[name](self, [arg])

    mr.Interpreter.eval_call = eval_call
    return prev_eval


SETUP = ("c=cell(1,2000); for i=1:2000; c{i}=i; end; "
         "d=num2cell(2001:4000); g=num2cell(reshape(1:2000,40,50)); "
         "vv=1:2000;")
FORMS = {
    "concat": "v=[c{:}]; out=[length(v) sum(v)];",
    "concat_sum": "s2=sum([c{:}]); out=[s2 s2];",
    "two_seg": "v=[c{:} d{:}]; out=[length(v) sum(v)];",
    "two_row": "v=[c{:}; d{:}]; out=[numel(v) sum(sum(v))];",
    "grid40x50": "v=[g{:}]; out=[length(v) sum(v)];",
    "read_ctrl": "s=0; for i=1:2000; s=s+c{i}; end; "
                 "out=[s s];",
    "scalar_ctrl": "s=0; for i=1:20000; s=s+i; end; "
                   "out=[s s];",
}
EXPECTED = {
    "concat": (2000.0, 2001000.0),
    "concat_sum": (2001000.0, 2001000.0),
    "two_seg": (4000.0, 8002000.0),
    "two_row": (4000.0, 8002000.0),
    "grid40x50": (2000.0, 2001000.0),
    "read_ctrl": (2001000.0, 2001000.0),
    "scalar_ctrl": (200010000.0, 200010000.0),
}

JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
JULIA_CELL = (
    "function med(f) f(); ts=Float64[]; out=nothing; "
    "for _ in 1:7 GC.gc(); t0=time_ns(); out=f(); "
    "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
    "(ts[4],out) end; "
    "build()=(c=Vector{Any}(undef,2000); "
    "for i in 1:2000 c[i]=i end; c); "
    "c=build(); readf()=(s=0; for i in 1:2000 s+=c[i] end; s); "
    "concatf()=sum(c); "
    "N=20000; scalarf()=(s=0; for i in 1:N s+=i end; s); "
    "vec=collect(1.0:2000.0); vecsumf()=sum(vec); "
    "for f in (build,readf,concatf,scalarf,vecsumf) "
    "t,out=med(f); println(t); "
    "println(f===build ? sum(out) : out) end")


def correctness_probes(it):
    """Delegate paths must match the pre-prototype stack
    bit-for-bit; run with prototype on vs off."""
    probes = [
        "c=cell(1,100); for i=1:100; c{i}=i; end; "
        "c{50}=int64(7); out=sum([c{:}]);",
        "c=cell(1,100); for i=1:100; c{i}=i; end; "
        "c{50}=[1 2]; out=[c{:}];",
        "c=num2cell(1:100); c{3}=[]; out=sum([c{:}]);",
        "c=num2cell(1:100); c{3}='x'; out=[c{:}];",
        "c=num2cell(complex(1:100,1)); out=sum([c{:}]);",
        "c=num2cell(single(1:100)); out=sum([c{:}]);",
        "c=num2cell(reshape(1:100,10,10)); "
        "out=[c{:}]; out=out(1:5);",
    ]
    for src in probes:
        results = []
        for mode in (0, 1, 2):
            MODE[0] = mode
            ENABLED[0] = mode > 0
            try:
                it.run(mr.parse_source(src))
                v = it.env["out"]
                results.append(("ok", np.asarray(v).dtype.str,
                                np.asarray(v).tobytes()))
            except Exception as e:  # noqa: BLE001
                results.append(("err", type(e).__name__))
        assert results[0] == results[1] == results[2], (src, results)
    ENABLED[0] = True
    print("correctness probes: 7/7 identical modes 0/1/2")


def main():
    print("load start", [round(x, 2)
                         for x in os.getloadavg()])
    it = mr.Interpreter()
    it.run(mr.parse_source(SETUP))
    seat_prototype()
    correctness_probes(it)
    it.run(mr.parse_source(SETUP))
    asts = {k: mr.parse_source(v) for k, v in FORMS.items()}
    for mode in (0, 1, 2):
        MODE[0] = mode
        ENABLED[0] = mode > 0
        for name, ast in asts.items():
            it.run(ast)
            out = tuple(float(x) for x in
                        np.asarray(it.env["out"]).ravel())
            assert out == EXPECTED[name], (mode, name, out)
    raw = {name: {"pre": [], "kernel": [], "full": [], "aa": []}
           for name in FORMS}
    arms = (("pre", 0), ("kernel", 1), ("full", 2), ("aa", 2))
    for r in range(41):
        order = arms[r % 4:] + arms[:r % 4]
        for name, ast in asts.items():
            for arm, mode in order:
                MODE[0] = mode
                ENABLED[0] = mode > 0
                t0 = time.process_time()
                it.run(ast)
                raw[name][arm].append(
                    time.process_time() - t0)
    MODE[0] = 2
    ENABLED[0] = True
    for name in FORMS:
        med = {a: statistics.median(v) * 1e6
               for a, v in raw[name].items()}
        print(f"{name}: pre {med['pre']:.1f} us -> "
              f"kernel {med['kernel']:.1f} -> "
              f"full {med['full']:.1f} us "
              f"(A/A {med['aa']:.1f}), "
              f"{med['pre'] / med['full']:.2f}x")
    # Taraz build + vector-sum same-script forms
    for label, src in (
            ("taraz cell build",
             "c2=cell(1,2000); for i=1:2000; c2{i}=i; end; "
             "out=[c2{2000} c2{2000}];"),
            ("taraz vec sum",
             "s2=sum(vv); out=[s2 s2];")):
        ast = mr.parse_source(src)
        ts = []
        for _ in range(41):
            t0 = time.process_time()
            it.run(ast)
            ts.append(time.process_time() - t0)
        print(f"{label}: "
              f"{statistics.median(ts) * 1e6:.1f} us")
    cells = it.env["c"].data[0]
    for label, f in (
            ("fromiter map item",
             lambda: np.fromiter(
                 map(np.ndarray.item, cells),
                 np.float64, 2000)),
            ("kernel segment alone",
             lambda: segment_kernel(it.env["c"],
                                    np.dtype("float64"))),
            ("sum row", lambda: np.sum(
                np.arange(1.0, 2001.0)))):
        ts = []
        for _ in range(41):
            t0 = time.process_time()
            f()
            ts.append(time.process_time() - t0)
        print(f"floor {label}: "
              f"{statistics.median(ts) * 1e6:.1f} us")
    if JULIA and os.path.exists(JULIA):
        per = {p: [] for p in
               ("build", "read", "concat", "scalar",
                "vecsum")}
        checks = {}
        for _ in range(3):
            r = subprocess.run([JULIA, "-e", JULIA_CELL],
                               capture_output=True, text=True,
                               timeout=180)
            if r.returncode != 0:
                raise RuntimeError(
                    f"julia cell: {r.stderr[-500:]}")
            lines = r.stdout.splitlines()
            for i, p in enumerate(per):
                per[p].append(float(lines[2 * i]) * 1e6)
                checks[p] = lines[2 * i + 1]
        for p in per:
            print(f"julia {p}: "
                  f"{statistics.median(per[p]):.1f} us "
                  f"check {checks[p]}")
    else:
        print("julia: not measured, absent")
    octave = shutil.which("octave") or shutil.which(
        "octave-cli")
    print("octave:", octave or "not measured, absent")
    print("load end", [round(x, 2)
                       for x in os.getloadavg()])


if __name__ == "__main__":
    main()
