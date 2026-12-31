# -*- coding: utf-8 -*-
"""Step 1312 (Lane 2, vertical toolbox depth): Statistics Toolbox
differential pass, 256 cases vs scipy/closed-form oracles and
documented MATLAB semantics (tests/statistics/test_vertical1312.py).
Before this module: 239/256 green, 17 failures in 5 classes.
(A first draft also flagged gevinv/vartestn; MathWorks docs
show gevinv(p,k,mu,sigma) and vartestn [p,stats], so the owner
was right and those were oracle errors, not defects.)
mr.py is lane 1's file, so every fix here is a call_named wrapper
(the ext_compat1304 pattern) plus one genuinely new builtin
returned as a registry entry:

- D01 corr matrix forms: corr(X), corr(X,Y) and name-values with a
  matrix first argument errored; only the two-vector form worked.
  Documented: pairwise correlations between columns, [R,P].
- D02 kruskalwallis(X,[],'off'): empty group with a display flag
  errored ("group same size as x"); columns are the groups.
- D03 fitdist parameter fields: the fitted object exposed only
  Params.mu etc.; documented distribution objects carry the
  parameters as fields (pd.mu, pd.sigma, pd.a, pd.b, ...), as
  makedist already does here.  Fields are copied from Params.
- D04 mnrval missing (documented): predicted category
  probabilities for nominal (last category baseline) and ordinal
  (cumulative logit) models, 'interactions' off/on.
- D05 cluster 'maxclust': for n=7 points it returned at most 4
  clusters whatever k was (k=2 and k=3 both gave one cluster);
  the cut after the first n-k merges is computed directly.

Semantics from the MathWorks documentation; no MATLAB code copied.
No new dependency beyond numpy/scipy (scipy only inside corr
p-values, imported on use).
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]

    import mr as _mr

    _ORIG = {}

    def delegate(it, name, args, requested):
        return _ORIG["call_named"](it, name, args, requested)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def numeric(v):
        return v if type(v) is np.ndarray else None

    def name_values(args):
        """Parse trailing name-value pairs; None if not pairs."""
        if len(args) % 2:
            return None
        out = {}
        for i in range(0, len(args), 2):
            key = text_of(args[i])
            if key is None:
                return None
            out[key.strip().lower()] = args[i + 1]
        return out

    # ---- D01 corr matrix forms --------------------------------
    def corr_pair(x, y, typ):
        from scipy import stats as _st
        if len(x) < 2 or np.std(x) == 0 or np.std(y) == 0:
            return np.nan, np.nan
        if typ == "pearson":
            r, p = _st.pearsonr(x, y)
        elif typ == "spearman":
            r, p = _st.spearmanr(x, y)
        else:
            r, p = _st.kendalltau(x, y)
        return float(r), float(p)

    def h_corr(it, args, requested):
        if not args or numeric(args[0]) is None:
            return None
        rest = list(args[1:])
        other = None
        if rest and numeric(rest[0]) is not None:
            other = np.asarray(rest[0], dtype=float)
            rest = rest[1:]
        opts = name_values(rest) if rest else {}
        if opts is None:
            return None
        X = np.asarray(args[0], dtype=float)
        # two plain vectors: the existing implementation is correct
        if other is not None and min(X.shape) == 1 \
                and min(other.shape) == 1:
            return None
        if X.ndim != 2:
            return None
        typ = "pearson"
        if "type" in opts:
            typ = (text_of(opts["type"]) or "").strip().lower()
            if typ not in ("pearson", "spearman", "kendall"):
                err("corr", "'type' باید Pearson یا Spearman یا "
                            "Kendall باشد")
        rows = "all"
        if "rows" in opts:
            rows = (text_of(opts["rows"]) or "").strip().lower()
            if rows not in ("all", "complete", "pairwise"):
                err("corr", "'rows' باید all یا complete یا "
                            "pairwise باشد")
        Y = X if other is None else other
        if Y.ndim != 2 or Y.shape[0] != X.shape[0]:
            err("corr", "x و y باید شمار سطر برابر داشته باشند")
        if min(X.shape) == 1 and other is None and not opts:
            return None  # single vector: leave to the owner
        R = np.empty((X.shape[1], Y.shape[1]))
        P = np.empty_like(R)
        for i in range(X.shape[1]):
            for j in range(Y.shape[1]):
                x, y = X[:, i], Y[:, j]
                if rows == "complete":
                    keep = np.isfinite(X).all(1) & np.isfinite(Y).all(1)
                    x, y = x[keep], y[keep]
                elif rows == "pairwise":
                    keep = np.isfinite(x) & np.isfinite(y)
                    x, y = x[keep], y[keep]
                elif not (np.isfinite(x).all()
                          and np.isfinite(y).all()):
                    R[i, j] = P[i, j] = np.nan
                    continue
                if other is None and i == j:
                    R[i, j], P[i, j] = 1.0, 0.0
                else:
                    R[i, j], P[i, j] = corr_pair(x, y, typ)
        return multi_out(it, [R, P])

    # ---- D02 kruskalwallis(X, [], display) --------------------
    def h_kruskalwallis(it, args, requested):
        if len(args) < 2 or numeric(args[0]) is None \
                or numeric(args[1]) is None \
                or np.asarray(args[1]).size != 0:
            return None
        X = np.asarray(args[0], dtype=float)
        if X.ndim != 2 or min(X.shape) < 2:
            return None
        # columns are groups: stack column-major with group ids
        x = X.ravel(order="F").reshape(-1, 1)
        grp = np.repeat(np.arange(1, X.shape[1] + 1),
                        X.shape[0]).reshape(-1, 1).astype(float)
        return delegate(it, "kruskalwallis",
                        [x, grp] + list(args[2:]), requested)

    # ---- D03 fitdist parameter fields -------------------------
    def h_fitdist(it, args, requested):
        out = delegate(it, "fitdist", args, requested)
        if not isinstance(out, StructArray) or not out.data \
                or not out.data[0]:
            return out
        cell = out.data[0][0]
        params = cell.get("Params")
        if not isinstance(params, StructArray) or not params.data:
            return out
        extra = [f for f in params.fields if f not in out.fields]
        if not extra:
            return out
        merged = dict(cell)
        merged.update(params.data[0][0])
        return StructArray(list(out.fields) + extra, [[merged]])

    # ---- D05 cluster 'maxclust' (distance criterion) ----------
    def h_cluster(it, args, requested):
        if len(args) < 3 or numeric(args[0]) is None:
            return None
        opts = name_values(list(args[1:]))
        if opts is None or "maxclust" not in opts:
            return None
        criterion = (text_of(opts.get("criterion")) or "distance") \
            .strip().lower()
        if criterion != "distance" or "cutoff" in opts:
            return None
        Z = np.asarray(args[0], dtype=float)
        if Z.ndim != 2 or Z.shape[1] < 3:
            return None
        n = Z.shape[0] + 1
        vals = np.asarray(opts["maxclust"], dtype=float).ravel()
        cols = []
        for value in vals:
            k = int(value)
            if value != k or not 1 <= k <= n:
                err("cluster", "maxclust عدد صحیح میان 1 و شمار "
                               "مشاهده‌هاست")
            members = {i: [i] for i in range(n)}
            parent = list(range(n))

            def find(i):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i

            for i in range(n - k):
                a, b = int(Z[i, 0]) - 1, int(Z[i, 1]) - 1
                members[n + i] = members[a] + members[b]
                root = find(members[n + i][0])
                for m in members[n + i][1:]:
                    parent[find(m)] = root
            labels = {}
            col = np.empty(n)
            for i in range(n):
                r = find(i)
                if r not in labels:
                    labels[r] = len(labels) + 1
                col[i] = labels[r]
            cols.append(col)
        return np.column_stack(cols)

    # ---- D04 mnrval (new builtin) -----------------------------
    def mnrval(it, a):
        if len(a) < 2 or numeric(a[0]) is None \
                or numeric(a[1]) is None:
            err("mnrval", "دو ورودی عددی می‌خواهد: mnrval(B, X)")
        B = np.asarray(a[0], dtype=float)
        X = np.asarray(a[1], dtype=float)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        opts = name_values(list(a[2:])) if len(a) > 2 else {}
        if opts is None:
            err("mnrval", "گزینه‌ها جفت نام-مقدارند")
        model = (text_of(opts.get("model")) or "nominal") \
            .strip().lower()
        interactions = (text_of(opts.get("interactions")) or "off") \
            .strip().lower()
        if interactions == "on" and X.shape[1] > 1:
            cols = [X]
            for i in range(X.shape[1]):
                for j in range(i + 1, X.shape[1]):
                    cols.append((X[:, i] * X[:, j]).reshape(-1, 1))
            X = np.hstack(cols)
        if model == "nominal":
            if B.ndim == 1:
                B = B.reshape(-1, 1)
            if B.shape[0] != X.shape[1] + 1:
                err("mnrval", "سطرهای B باید یکی بیش از ستون‌های "
                              "X باشد")
            eta = np.column_stack([np.ones(len(X)), X]) @ B
            eta = eta - np.maximum(eta.max(1, keepdims=True), 0.0)
            e = np.exp(eta)
            base = np.exp(-np.maximum(
                (np.column_stack([np.ones(len(X)), X]) @ B)
                .max(1, keepdims=True), 0.0))
            pi = np.hstack([e, base])
            return pi / pi.sum(1, keepdims=True)
        if model == "ordinal":
            Bv = B.ravel()
            p = X.shape[1]
            if len(Bv) <= p:
                err("mnrval", "B باید آستانه‌ها و سپس ضرایب باشد")
            alpha, beta = Bv[:-p] if p else Bv, Bv[-p:] if p else \
                np.zeros(0)
            cum = 1.0 / (1.0 + np.exp(
                -(alpha[None, :] - (X @ beta)[:, None])))
            pi = np.hstack([cum[:, :1], np.diff(cum, axis=1),
                            1.0 - cum[:, -1:]])
            return pi
        err("mnrval", "'model' باید nominal یا ordinal باشد")

    HANDLERS = {
        "corr": h_corr,
        "kruskalwallis": h_kruskalwallis,
        "fitdist": h_fitdist,
        "cluster": h_cluster,
    }

    if not getattr(_mr, "_statistics1312_installed", False):
        _mr._statistics1312_installed = True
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

    return {
        "mnrval": (mnrval,
                   "mnrval(B, X) predicted category probabilities "
                   "for a multinomial logistic regression model "
                   "(nominal or ordinal)"
                   "\nمثال: y = mnrval([0.5 -0.5; 1 0.5], [0; 1; 2])",
                   (2, 1), "Statistics"),
    }
