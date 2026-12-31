"""Step 1325 (speed lane): land the step-1319 compiled-kernel
prototype for [C{:}] cell assembly + direct sum/length/numel
dispatch, as one new ext file. No mr.py edit: the loader globs
ext/<family>/ext_*.py sorted by basename, so this module seats
above ext_speed1313 (1325 > 1313) and below ext_compat*, and
register() wraps Interpreter.eval / eval_call exactly like the
1313/1258 layers. The wheel ships taraz_ext/speed/ext_*.py
(verified step 1325 by building the wheel and listing it), so
the Rust source is embedded below as a string -- a sibling .rs
file would not ship.

What it takes, and only this: a matrix literal whose every
cell is a whole-cell expansion name{:} on an exact 2-D
CellArray, row widths equal, total >= 64, first content an
exact (1,1) ndarray of kind f/i/u/b/c -- step 1313's form gate
verbatim. Assembly then runs in a small Rust cdylib (rustc, no
crates) that walks the row lists and, per content, checks type
pointer, descr pointer, ndim and dims in raw CPython/NumPy
layout before memcpy'ing the scalar into a fresh output array.
Any mismatch returns nonzero and the whole node delegates to
the captured predecessor (the 1313 stack) on pristine state;
the kernel only ever writes the fresh output buffer, so
delegate semantics -- mixed dtypes, [] contents core drops,
string contents, (1,2) contents, NaN payloads, -0.0, complex
-- are core's own, bit for bit. Byte copy means payloads are
preserved exactly, as in 1313's .item() round-trip.

Plus step 1319's second arm: sum/length/numel of that same
literal dispatch directly to mr.BUILTINS[name] under step
1258's shadowing gate verbatim (env/functions/classes/imports/
frame locals/nested/current-class static/_find_plain_cached,
single output), skipping ~100 us of wrapper chain measured at
1319. The builtin itself -- including core's exact long-double
sum -- is untouched.

Kernel lifecycle, the landing-safety part:
- Nothing compiles at import or register time. The first
  eligible form starts a daemon thread that verifies the
  object layout from Python (type/data/nd/dims/descr and list
  ob_item, all six), finds rustc (PATH, then ~/.cargo/bin),
  and compiles into a per-user cache dir
  ($XDG_CACHE_HOME/taraz or ~/.cache/taraz, mode 0700; file
  name keyed by source+Python+NumPy+machine hash, written via
  temp file + os.replace). Eligible calls delegate to 1313
  until the kernel is ready, so no script ever pays compile
  latency on its critical path; the cost is background CPU
  once per machine/version.
- Every failure -- no rustc, layout mismatch, compile error,
  load error -- marks the kernel failed for this process and
  the module becomes the direct-dispatch arm only, over the
  unchanged 1313 assembly. An sdist/wheel user without rustc
  gets exactly today's behaviour plus direct dispatch.
- TARAZ_NO_SPEED1325=1 disables the whole patch.
  TARAZ_SPEED1325_SYNC=1 compiles synchronously on first
  eligible use (bench/tests determinism).
  TARAZ_SPEED1325_CACHE=<dir> overrides the cache dir.
- mr._speed1325_enabled / _speed1325_dispatch are one-element
  flag lists (clearing delegates whole; fuzz/speed1325.py
  interleaves pre/kernel/full/A-A arms with them);
  mr._speed1325_state exposes {status, error} for benches.

Maintenance constraint, same class as 1193/1313: if core
eval's matrix/cellindex branch or the sum/length/numel
dispatch grows a new effect on this form, this layer must be
re-audited. Guard tests proposed in notes/speed/speed1325-fa.md
(coordinator lands them; this lane writes no tests).
"""

import hashlib
import os
import threading

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]
DISPATCH = [True]
STATE = {"status": "idle", "error": None, "dll": None}

_MIN_TOTAL = 64
_KINDS = "fiubc"

_RUST_SRC = r"""
use std::os::raw::{c_int, c_uchar};
use std::ptr;

// CPython / NumPy layouts, verified from Python before this
// kernel is trusted (see _verify_layout in the .py).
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


def _verify_layout(np):
    import ctypes
    a = np.array([[42.5]])
    base = id(a)
    rd = lambda off: ctypes.c_void_p.from_address(  # noqa: E731
        base + off).value
    if rd(8) != id(np.ndarray):
        raise RuntimeError("ndarray type offset")
    if rd(16) != a.__array_interface__["data"][0]:
        raise RuntimeError("ndarray data offset")
    if ctypes.c_int.from_address(base + 24).value != 2:
        raise RuntimeError("ndarray nd offset")
    dims = rd(32)
    if ctypes.c_int64.from_address(dims).value != 1 \
            or ctypes.c_int64.from_address(dims + 8).value != 1:
        raise RuntimeError("ndarray dims offset/stride")
    if rd(56) != id(a.dtype):
        raise RuntimeError("ndarray descr offset")
    lst = [a, a]
    ob_item = ctypes.c_void_p.from_address(id(lst) + 24).value
    if ctypes.c_void_p.from_address(ob_item).value != id(a):
        raise RuntimeError("list ob_item offset")


def _build_kernel(np):
    """Compile (or reuse cached) cdylib; raise on any failure.
    Runs on a daemon thread unless TARAZ_SPEED1325_SYNC=1."""
    import ctypes
    import platform
    import shutil
    import subprocess
    import sys
    import tempfile

    _verify_layout(np)
    key = hashlib.sha256(
        (_RUST_SRC + sys.version + np.__version__
         + platform.machine()).encode()).hexdigest()[:16]
    cache = os.environ.get("TARAZ_SPEED1325_CACHE")
    if not cache:
        base = os.environ.get("XDG_CACHE_HOME") or os.path.join(
            os.path.expanduser("~"), ".cache")
        cache = os.path.join(base, "taraz")
    os.makedirs(cache, mode=0o700, exist_ok=True)
    lib = os.path.join(cache, f"speed1325-{key}.so")
    if not os.path.exists(lib):
        rustc = shutil.which("rustc") or os.path.expanduser(
            "~/.cargo/bin/rustc")
        if not os.path.exists(rustc):
            raise RuntimeError("rustc absent")
        fd, src = tempfile.mkstemp(prefix="speed1325-",
                                   suffix=".rs", dir=cache)
        tmp_lib = f"{lib}.{os.getpid()}.tmp"
        try:
            with os.fdopen(fd, "w") as f:
                f.write(_RUST_SRC)
            subprocess.run(
                [rustc, "-O", "--crate-type", "cdylib",
                 src, "-o", tmp_lib],
                check=True, capture_output=True, text=True,
                timeout=300)
            os.replace(tmp_lib, lib)
        finally:
            for p in (src, tmp_lib):
                try:
                    os.unlink(p)
                except OSError:
                    pass
    dll = ctypes.CDLL(lib)
    dll.assemble_row.restype = ctypes.c_int
    dll.assemble_row.argtypes = [ctypes.c_void_p] * 2 \
        + [ctypes.c_size_t] * 4
    dll.assemble_grid.restype = ctypes.c_int
    dll.assemble_grid.argtypes = [ctypes.c_void_p] * 2 \
        + [ctypes.c_size_t] * 5
    return dll


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1325") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.eval, "_speed1325", False):
        return {}
    prev_eval = interp.eval
    prev_eval_call = interp.eval_call
    ORIGINALS.update({"eval": prev_eval,
                      "eval_call": prev_eval_call})

    _CellArray = _mr.CellArray
    _nd = np.ndarray
    _nd_type = id(np.ndarray)
    _lock = threading.Lock()

    def _ensure_kernel():
        """DLL if ready; else kick off the build once and
        return None (caller delegates). Never blocks unless
        TARAZ_SPEED1325_SYNC=1."""
        if STATE["status"] == "ready":
            return STATE["dll"]
        with _lock:
            if STATE["status"] == "ready":
                return STATE["dll"]
            if STATE["status"] in ("building", "failed"):
                return None
            STATE["status"] = "building"

        def build():
            try:
                dll = _build_kernel(np)
            except Exception as e:  # noqa: BLE001
                STATE.update(status="failed",
                             error=f"{type(e).__name__}: {e}")
            else:
                STATE.update(status="ready", dll=dll)

        if os.environ.get("TARAZ_SPEED1325_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1325-build").start()
        return None

    def _segment(dll, base, dtype):
        """(1,n) row array, or None to delegate whole. The
        rectangular-grid invariant is re-checked cheaply
        before any raw-pointer walk: a ragged row would be
        an out-of-bounds read, unlike 1313's Python pass."""
        data = base.data
        nrows = len(data)
        ncols = len(data[0]) if nrows else 0
        if nrows > 1:
            for row in data:
                if type(row) is not list or len(row) != ncols:
                    return None
        out = np.empty(nrows * ncols, dtype=dtype)
        if nrows == 1:
            rc = dll.assemble_row(
                id(data[0]), out.ctypes.data, ncols,
                _nd_type, id(dtype), dtype.itemsize)
        else:
            rc = dll.assemble_grid(
                id(data), out.ctypes.data, nrows, ncols,
                _nd_type, id(dtype), dtype.itemsize)
        if rc != 0:
            return None
        return out.reshape(1, -1)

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
        if type(first) is not _nd \
                or first.shape != (1, 1) \
                or first.dtype.kind not in _KINDS:
            return prev_eval(self, node)
        dll = _ensure_kernel()
        if dll is None:
            return prev_eval(self, node)
        dtype = first.dtype
        out_rows = []
        for segs in plan:
            parts = []
            for base in segs:
                part = _segment(dll, base, dtype)
                if part is None:
                    return prev_eval(self, node)
                parts.append(part)
            out_rows.append(parts[0] if len(parts) == 1
                            else np.hstack(parts))
        if len(out_rows) == 1:
            return out_rows[0]
        return np.vstack(out_rows)

    def eval_call(self, name, argnodes):
        if not DISPATCH[0] or name not in ("sum", "length",
                                           "numel") \
                or len(argnodes) != 1 \
                or argnodes[0][0] != "matrix" \
                or self._nout_stack[-1] != 1 \
                or name in self.env \
                or name in self.functions \
                or name in self.classes \
                or self._imports or self._import_wildcards:
            return prev_eval_call(self, name, argnodes)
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
        return _mr.BUILTINS[name](self, [arg])

    eval_node._speed1325 = True
    eval_call._speed1325 = True
    PATCHED.update({"eval": eval_node, "eval_call": eval_call})
    interp.eval = eval_node
    interp.eval_call = eval_call
    _mr._speed1325_originals = ORIGINALS
    _mr._speed1325_patched = PATCHED
    _mr._speed1325_enabled = ENABLED
    _mr._speed1325_dispatch = DISPATCH
    _mr._speed1325_state = STATE
    return {}
