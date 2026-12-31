# -*- coding: utf-8 -*-
"""Step 1304 (Lane 1, corpus/compatibility): categorical defect
classes D04/D05/D07/D08/D09/D10 of fuzz1300 (seed 13001300,
7,604 cases, 1,264 pinned mismatches in 12 classes).  The other
classes are fixed in the core (mr.py: D01 union sorted order,
D02 ordinal set-operation category order, D03 categories
OutputType, D06 repelem, D11 'rows' set operations, D12 char).
This module carries the surfaces owned by later-loading modules,
which a returned override from here could never replace
(ext_compat1304 sorts before ext_compat185/189/361):

- D04 summary: Counts of a row categorical with dim=2 or a
  'Statistics' pair was one-hot per element; a row vector
  summarised along dim 2 counts into a row (ext_compat1134
  already fixed the plain summary(C) form).
- D05 categorical(char matrix): each row is one value; the
  char matrix is handed to the owner as a cellstr column.
- D07 single/integer casts of categorical convert the category
  codes, as double(C) does (undefined is NaN, so integer casts
  give 0 there, as MATLAB casts NaN).
- D08 discretize of datetime/duration with same-kind edges (or
  a bin count): binning runs on the underlying day numbers and
  the edges output is converted back to the input kind.
- D09 groupsummary/groupcounts array form with row-vector data
  and grouping variables: transposed to the column form the
  owner implements; B/BG/BC are columns either way.
- D10 splitapply with categorical data: groups are sliced out
  of the categorical array and the per-group outputs are
  concatenated vertically, categories kept.

Semantics from the MathWorks pages read by the fuzz1300 lane;
no MATLAB code copied.  No new dependency beyond numpy.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    StructArray = H["StructArray"]
    CategoricalArray = H["CategoricalArray"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]

    import mr as _mr

    _ORIG = {}

    def delegate(it, name, args, requested):
        return _ORIG["call_named"](it, name, args, requested)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # ---- D04: summary Counts of a row categorical ------------
    def h_summary(it, args, requested):
        if len(args) < 2 or not isinstance(args[0],
                                          CategoricalArray):
            return None
        c = args[0]
        if len(c.shape) != 2 or c.shape[0] != 1:
            return None
        rest = list(args[1:])
        dim = None
        if rest and type(rest[0]) is np.ndarray \
                and rest[0].size == 1:
            dim = float(rest[0].ravel()[0])
        elif rest and (text_of(rest[0]) or "").strip().lower() \
                == "all":
            dim = "all"
        # dim=1 counts each column separately (one-hot is the
        # documented shape there); no dim means the first
        # non-singleton dimension, which is 2 for a row vector.
        if dim == 1.0:
            return None
        out = delegate(it, "summary", args, requested)
        if isinstance(out, StructArray) and out.data \
                and out.data[0]:
            elem = out.data[0][0]
            if isinstance(elem, dict) and "Counts" in elem:
                flat = c.flat_column_major()
                counts = [float(flat.count(x)) for x in c.cats]
                elem["Counts"] = np.array(
                    [[x] for x in counts], dtype=float) \
                    if c.shape == (1, 1) and getattr(
                        c, "_scalar_col", False) else np.array(
                        [counts], dtype=float)
                if "NumMissing" in elem:
                    elem["NumMissing"] = _mr._scalar_array(
                        float(flat.count(None)))
        return out

    # ---- D05: categorical(char matrix) -----------------------
    def h_categorical(it, args, requested):
        if not any(isinstance(x, _mr.CharArray) for x in args):
            return None
        fixed = [
            CellArray([[row.strip()] for row in x.rows])
            if isinstance(x, _mr.CharArray) else x
            for x in args]
        return delegate(it, "categorical", fixed, requested)

    # ---- D07: numeric casts of categorical -------------------
    def h_cast(name):
        def run(it, args, requested):
            if len(args) != 1 or not isinstance(
                    args[0], CategoricalArray):
                return None
            c = args[0]
            codes = np.array(
                [[float(c.cats.index(x) + 1)
                  if x in c.cats else np.nan
                  for x in row] for row in c.data],
                dtype=float).reshape(c.shape) \
                if c.size else np.empty(c.shape)
            return delegate(it, name, [codes], requested)
        return run

    # ---- D08: discretize datetime/duration -------------------
    def h_discretize(it, args, requested):
        if len(args) < 2 or not isinstance(
                args[0], (DateTimeArray, DurationArray)):
            return None
        x = args[0]
        edges = args[1]
        if isinstance(edges, (DateTimeArray, DurationArray)):
            if type(edges) is not type(x) and not (
                    isinstance(edges, DateTimeArray)
                    == isinstance(x, DateTimeArray)):
                err("discretize",
                    "لبه‌ها هم‌نوع داده باشند (datetime با "
                    "datetime و duration با duration)")
            edges_num = np.array(edges.data, dtype=float) \
                .reshape(edges.shape)
        elif type(edges) is np.ndarray and edges.size == 1:
            edges_num = edges          # number of bins
        else:
            return None
        x_num = np.array(x.data, dtype=float).reshape(x.shape) \
            if x.size else np.empty(x.shape)
        out = delegate(it, "discretize",
                       [x_num, edges_num] + list(args[2:]),
                       requested)
        if requested <= 1:
            return out
        outs = list(out)
        if len(outs) >= 2 and type(outs[1]) is np.ndarray:
            e = outs[1]
            rows = [[float(v) for v in row]
                    for row in np.atleast_2d(e)]
            try:
                outs[1] = x._spawn(rows, ncols=len(rows[0]))
            except TypeError:
                outs[1] = x._spawn(rows)
        return multi_out(it, outs)

    # ---- D09: groupsummary/groupcounts row array form --------
    def h_group(name):
        def run(it, args, requested):
            if len(args) < 2 or type(args[0]) is not np.ndarray:
                return None
            a = args[0]
            if a.ndim != 2 or a.shape[0] != 1 or a.shape[1] <= 1:
                return None
            gv = args[1]
            n = a.shape[1]
            if isinstance(gv, (CategoricalArray, StringArray,
                               DateTimeArray, DurationArray,
                               CellArray)):
                if gv.size != n or min(gv.shape) != 1:
                    return None
                if gv.shape[0] == 1:
                    gv = type(gv)([[v] for v in
                                   gv.flat_column_major()]) \
                        if not isinstance(gv, CategoricalArray) \
                        else CategoricalArray(
                            [[v] for v in
                             gv.flat_column_major()],
                            gv.cats, gv.ordinal)
            elif type(gv) is np.ndarray:
                if gv.size != n or min(gv.shape) != 1:
                    return None
                gv = gv.reshape(-1, 1)
            else:
                return None
            return delegate(it, name,
                            [a.reshape(-1, 1), gv]
                            + list(args[2:]), requested)
        return run

    # ---- D10: splitapply with categorical data ---------------
    def slice_part(x, idx):
        """The rows/elements idx of one splitapply input,
        orientation kept for vectors (ext_compat185's rule)."""
        if type(x) is np.ndarray:
            if min(x.shape) == 1 and x.size == slice_part.n:
                flat = np.asarray(x).ravel(order="F")
                part = flat[idx]
                return part.reshape(
                    (1, -1) if x.shape[0] == 1 else (-1, 1))
            return np.asarray(x)[idx, :]
        if isinstance(x, CategoricalArray):
            if min(x.shape) == 1 and x.size == slice_part.n:
                flat = x.flat_column_major()
                vals = [flat[i] for i in idx]
                rows = [vals] if x.shape[0] == 1 \
                    else [[v] for v in vals]
            else:
                rows = [list(x.data[i]) for i in idx]
            return CategoricalArray(rows, x.cats, x.ordinal,
                                    ncols=len(rows[0])
                                    if rows else x.shape[1])
        if isinstance(x, (StringArray, DateTimeArray,
                          DurationArray, CellArray)):
            if min(x.shape) == 1 and x.size == slice_part.n:
                flat = x.flat_column_major()
                vals = [flat[i] for i in idx]
                rows = [vals] if x.shape[0] == 1 \
                    else [[v] for v in vals]
            else:
                rows = [list(x.data[i]) for i in idx]
            return type(x)(rows)
        err("splitapply", "X عددی یا categorical باشد")

    def stack_parts(parts):
        """Vertical concatenation of per-group outputs."""
        first = parts[0]
        if isinstance(first, CategoricalArray):
            cats = list(first.cats)
            for p in parts[1:]:
                if not isinstance(p, CategoricalArray):
                    err("splitapply",
                        "خروجی func برای همهٔ گروه‌ها هم‌نوع باشد")
                for cat in p.cats:
                    if cat not in cats:
                        cats.append(cat)
            ordinal = all(p.ordinal for p in parts) and all(
                tuple(p.cats) == tuple(first.cats)
                for p in parts)
            rows = []
            for p in parts:
                rows.extend([list(r) for r in p.data])
            return CategoricalArray(
                rows, cats, ordinal,
                ncols=len(rows[0]) if rows else 1)
        if type(first) is np.ndarray:
            return np.vstack([np.atleast_2d(p) for p in parts])
        if isinstance(first, (StringArray, DateTimeArray,
                              DurationArray, CellArray)):
            rows = []
            for p in parts:
                rows.extend([list(r) for r in p.data])
            return type(first)(rows)
        err("splitapply", "خروجی func عددی یا categorical باشد")

    def h_splitapply(it, args, requested):
        if len(args) < 3 or not any(
                isinstance(x, CategoricalArray)
                for x in args[1:-1]):
            return None
        func = args[0]
        if type(func).__name__ != "FunctionHandle":
            err("splitapply", "func دستگیرهٔ تابع است (@mean)")
        g_arg = args[-1]
        if type(g_arg) is not np.ndarray:
            err("splitapply", "G بردار عددهای صحیح مثبت است")
        g = np.asarray(g_arg, dtype=float).ravel(order="F")
        xs = list(args[1:-1])
        for x in xs:
            ok = (x.size == g.size and min(x.shape) == 1) or \
                (len(x.shape) == 2 and x.shape[0] == g.size)
            if not ok:
                err("splitapply",
                    "X یا برداری به طول G است یا ماتریسی با "
                    "numel(G) سطر")
        keep = ~np.isnan(g)
        gv = g[keep]
        if gv.size == 0:
            err("splitapply", "G هیچ گروهی ندارد")
        if np.any(gv < 1) or np.any(gv != np.floor(gv)):
            err("splitapply", "G بردار عددهای صحیح مثبت است")
        n_groups = int(gv.max())
        if set(gv.astype(int)) != set(range(1, n_groups + 1)):
            err("splitapply",
                "برای N گروه، هر عدد صحیح 1 تا N دست‌کم یک "
                "بار در G می‌آید")
        n_out = max(requested, 1)
        slice_part.n = g.size
        collected = [[] for _ in range(n_out)]
        for grp in range(1, n_groups + 1):
            idx = [int(i) for i in
                   np.flatnonzero(keep & (g == grp))]
            inputs = [slice_part(x, idx) for x in xs]
            out = it.call_handle(func, inputs, n_out)
            outs = list(out) if type(out).__name__ == "MultiOut" \
                else [out]
            if len(outs) < n_out:
                err("splitapply", "func خروجی کافی برنگرداند")
            for k in range(n_out):
                collected[k].append(outs[k])
        return multi_out(it, [stack_parts(c)
                              for c in collected])

    HANDLERS = {
        "summary": h_summary,
        "categorical": h_categorical,
        "discretize": h_discretize,
        "groupsummary": h_group("groupsummary"),
        "groupcounts": h_group("groupcounts"),
        "splitapply": h_splitapply,
    }
    for _cast in ("single", "int8", "int16", "int32", "int64",
                  "uint8", "uint16", "uint32", "uint64"):
        HANDLERS[_cast] = h_cast(_cast)

    if not getattr(_mr, "_compat1304_installed", False):
        _mr._compat1304_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            handler = HANDLERS.get(name)
            if handler is not None and guarded(self, name):
                out = handler(self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    return {}
