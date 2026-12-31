"""Step 1348 (speed lane): direct sum/length/numel over
[c{:}] without the intermediate copy and builtin dispatch,
plus assembly for materialised lazy cells -- the form step
1308 measured at 84.5x Julia and steps 1313/1325/1331 cut
for plain and still-lazy cells, but which resurrects whole
(~3.8 ms at n=2000, measured this step) once a lazy cell
materialises (cellfun, any .data touch): the exact-type
gates in 1313/1325 delegate on the _LazyCell1331 subclass
and core eval assembles 2000 (1,1)s the slow way. The
still-lazy sum also still pays a buffer copy plus the full
BUILTINS dispatch (~60 us statement at n=2000 this step,
of which the long-double sum itself is ~19 us).

This module seats above ext_speed1331 (load order by
basename; compat wrappers above delegate this form, as
1331 already relies on) and wraps Interpreter.eval and
Interpreter.eval_call. It takes only a single-segment
whole-cell expansion [c{:}] (one matrix row, one cell):

1. eval_call sum/length/numel([c{:}]), shadowing gate
   verbatim from step 1331:
   - still-lazy cell: sum runs core's own _accurate_sum
     call -- np.sum over a (1,n) view of the buffer (no
     copy; the view is only read), axis (1,), keepdims,
     dtype longdouble, astype(float) -- so the result is
     bit-identical to BUILTINS sum over the copy 1331
     made, minus copy and dispatch. length/numel answer
     n directly.
   - materialised lazy cell: contents assemble to (1,n)
     first (below), then the same direct sum.
   - exact plain CellArray (size >= 64): the literal is
     evaluated by the captured predecessor (1325 kernel /
     1313 / core, unchanged) and only the builtin wrapper
     is skipped for a real (1,n) result; anything else
     (complex, char) goes to BUILTINS[name] exactly as
     1325's dispatch arm does.
2. eval [c{:}] on a materialised lazy cell: assemble and
   return the (1,n) array. Still-lazy and plain cells
   delegate (1331/1325 already own them).

Assembly of a materialised lazy cell (1xn or nx1, n >= 64,
first content an exact (1,1) ndarray of kind f/i/u/b/c):
step 1325's Rust kernel is reused through
mr._speed1325_state["dll"] when it is ready; if 1325 has
not built it yet (a materialised-only workload never
triggers it), this module builds the same kernel itself
in a daemon thread through the sibling module's
_build_kernel (same cache file, layout verified there),
unless TARAZ_NO_SPEED1325=1 or 1325 already failed. The
kernel checks
type/descr/ndim/dims per content in raw layout and any
mismatch returns nonzero, delegating whole on pristine
state; byte copy preserves NaN payloads and -0.0. When
the kernel is not ready (never triggered, no rustc, layout
refused), a validated np.fromiter pass (type, dtype
identity and shape checked per content in the generator,
step 1313's pattern) assembles instead; any mismatch
delegates whole. Mixed dtypes, string/[]/(1,2) contents,
multi-segment or multi-row literals, extra sum arguments,
small cells and every other node delegate to the captured
predecessor before anything is mutated; the gate only
peeks at env, so core raises its own errors verbatim.

Complex contents assemble here but their sum delegates to
BUILTINS over the assembled array (core sums real/imag
separately in long double; not replicated). TARAZ_NO_
SPEED1348=1 disables the patch entirely.
mr._speed1348_enabled is a one-element flag list (clearing
delegates whole; fuzz/speed1348.py interleaves A/B/A arms
in one process); mr._speed1348_hits counts fast-path
takes for benches/tests. Guard: tests/speed/
test_speed1348.py. Maintenance constraint, same class as
1313/1325/1331: if core eval's matrix/cellindex branch or
the sum/length/numel dispatch grows a new effect on this
form, or 1325's kernel signature changes, this layer must
be re-audited. When mr.py grows a lazy cell or core
assembly learns the subclass, delete this module.
"""

import os
import threading

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]
HITS = [0]
STATE = {"status": "idle", "error": None, "dll": None}

_MIN_TOTAL = 64
_KINDS = "fiubc"


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1348") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp.eval, "_speed1348", False):
        return {}
    prev_eval = interp.eval
    prev_eval_call = interp.eval_call
    ORIGINALS.update({"eval": prev_eval,
                      "eval_call": prev_eval_call})

    _CellArray = _mr.CellArray
    _nd = np.ndarray
    _scalar_array = _mr._scalar_value_array
    _lazy = getattr(_mr, "_speed1331_lazy", None)
    _lock = threading.Lock()

    def _ensure_dll():
        state = getattr(_mr, "_speed1325_state", None)
        if type(state) is dict and state.get("dll") is not None:
            return state["dll"]
        if STATE["status"] == "ready":
            return STATE["dll"]
        if os.environ.get("TARAZ_NO_SPEED1325") == "1" \
                or (type(state) is dict
                    and state.get("status") == "failed"):
            return None
        with _lock:
            if STATE["status"] == "ready":
                return STATE["dll"]
            if STATE["status"] in ("building", "failed"):
                return None
            STATE["status"] = "building"

        def build():
            try:
                import importlib.util
                path = os.path.join(
                    os.path.dirname(os.path.abspath(__file__)),
                    "ext_speed1325.py")
                spec = importlib.util.spec_from_file_location(
                    "_taraz_speed1325_kernel", path)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                dll = mod._build_kernel(np)
            except Exception as e:  # noqa: BLE001
                STATE.update(status="failed",
                             error=f"{type(e).__name__}: {e}")
            else:
                STATE.update(status="ready", dll=dll)

        if os.environ.get("TARAZ_SPEED1348_SYNC") == "1":
            build()
            return STATE["dll"]
        threading.Thread(target=build, daemon=True,
                         name="speed1348-build").start()
        return None

    def _segment_var(node):
        """Variable name for a single-segment [name{:}]
        matrix literal, else None."""
        if node[0] != "matrix":
            return None
        rows = node[1]
        if len(rows) != 1 or len(rows[0]) != 1:
            return None
        cell = rows[0][0]
        if cell[0] != "cellindex" or cell[1][0] != "var" \
                or len(cell[2]) != 1 \
                or cell[2][0] != ("colon",):
            return None
        return cell[1][1]

    def _assemble(base):
        """(1,n) array from a materialised lazy cell's
        contents, or None to delegate whole."""
        data = base.data
        nrows = len(data)
        ncols = len(data[0]) if nrows else 0
        total = nrows * ncols
        if total < _MIN_TOTAL or (nrows != 1 and ncols != 1):
            return None
        first = data[0][0]
        if type(first) is not _nd or first.shape != (1, 1) \
                or first.dtype.kind not in _KINDS:
            return None
        dtype = first.dtype
        dll = _ensure_dll()
        if dll is not None:
            if type(data) is not list:
                return None
            if nrows == 1:
                if type(data[0]) is not list:
                    return None
            elif set(map(type, data)) != {list} \
                    or set(map(len, data)) != {1}:
                return None
            out = np.empty(total, dtype=dtype)
            if nrows == 1:
                rc = dll.assemble_row(
                    id(data[0]), out.ctypes.data, ncols,
                    id(_nd), id(dtype), dtype.itemsize)
            else:
                rc = dll.assemble_grid(
                    id(data), out.ctypes.data, nrows, ncols,
                    id(_nd), id(dtype), dtype.itemsize)
            if rc != 0:
                return None
            return out.reshape(1, -1)
        # Kernel not ready: validated fromiter (1313's
        # generator pattern), column-major order.
        def gen():
            if nrows == 1:
                contents = data[0]
            else:
                contents = [row[0] for row in data]
            for v in contents:
                if type(v) is not _nd \
                        or v.dtype is not dtype \
                        or v.shape != (1, 1):
                    raise ValueError
                yield v.item()

        try:
            return np.fromiter(gen(), dtype,
                               total).reshape(1, -1)
        except ValueError:
            return None

    def _direct(self, name, arr):
        """sum/length/numel over an assembled (1,n) array,
        core _accurate_sum's exact call for real kinds."""
        if name != "sum":
            return _scalar_array(float(arr.shape[1]))
        if arr.dtype.kind == "c":
            return _mr.BUILTINS[name](self, [arr])
        with np.errstate(all="ignore"):
            return (np.sum(arr, axis=(1,), keepdims=True,
                           dtype=np.longdouble)
                    ).astype(float)

    def eval_node(self, node):
        if not ENABLED[0] or _lazy is None:
            return prev_eval(self, node)
        name = _segment_var(node)
        if name is None:
            return prev_eval(self, node)
        base = self.env.get(name)
        if type(base) is not _lazy or base._buf1331 is not None:
            return prev_eval(self, node)
        arr = _assemble(base)
        if arr is None:
            return prev_eval(self, node)
        HITS[0] += 1
        return arr

    def eval_call(self, name, argnodes):
        # Shadowing gate verbatim from step 1331.
        if not ENABLED[0] or name not in ("sum", "length",
                                           "numel") \
                or len(argnodes) != 1 \
                or self._nout_stack[-1] != 1 \
                or name in self.env \
                or name in self.functions \
                or name in self.classes \
                or self._imports or self._import_wildcards:
            return prev_eval_call(self, name, argnodes)
        var = _segment_var(argnodes[0])
        if var is None:
            return prev_eval_call(self, name, argnodes)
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
        base = self.env.get(var)
        if _lazy is not None and type(base) is _lazy:
            if base._buf1331 is not None:
                if base._buf1331.size < _MIN_TOTAL:
                    return prev_eval_call(self, name,
                                          argnodes)
                HITS[0] += 1
                return _direct(
                    self, name,
                    base._buf1331.reshape(1, -1))
            arr = _assemble(base)
            if arr is None:
                return prev_eval_call(self, name, argnodes)
            HITS[0] += 1
            return _direct(self, name, arr)
        if type(base) is _CellArray \
                and base._nd_flat is None \
                and base.size >= _MIN_TOTAL:
            arr = prev_eval(self, argnodes[0])
            if type(arr) is _nd and arr.ndim == 2 \
                    and arr.shape[0] == 1 \
                    and arr.dtype.kind in _KINDS:
                HITS[0] += 1
                return _direct(self, name, arr)
            return _mr.BUILTINS[name](self, [arr])
        return prev_eval_call(self, name, argnodes)

    eval_node._speed1348 = True
    eval_call._speed1348 = True
    PATCHED.update({"eval": eval_node,
                    "eval_call": eval_call})
    interp.eval = eval_node
    interp.eval_call = eval_call
    _mr._speed1348_originals = ORIGINALS
    _mr._speed1348_patched = PATCHED
    _mr._speed1348_enabled = ENABLED
    _mr._speed1348_hits = HITS
    _mr._speed1348_state = STATE
    return {}
