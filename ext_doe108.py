"""Plan-2 step 108: fractional factorial designs and stepwise
regression (fracfact/fracfactgen/stepwisefit/stepwiselm).

All four were undefined (wave-2 external campaign backlog), so the
documented MathWorks DOE/regression workflows died at the first
call although ff2n/fullfact and the older stepwise existed.
Witnesses are the documented examples: fracfact("a b c abc") 8x4
design and its 11x3 confounding pattern, fracfactgen resolution-IV
generators a b c abc (4 factors, 8 runs) and a b c d bcd acd
(6 factors, 16 runs), stepwisefit on the Hald cement data adding
column 4 then column 1 with b = [1.4400; 0.4161; -0.4100; -0.6140].
"""
import itertools
import math

LETTERS = ("abcdefghijklmnopqrstuvwxyz"
           "ABCDEFGHIJKLMNOPQRSTUVWXYZ")


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    TableArray = H["TableArray"]

    def err(msg):
        raise EvalError(msg)

    # ------------------------------------------------------ words
    def parse_words(name, v):
        """Generator/term words from char, string array or cellstr.
        Returns list of (sign, frozenset of letter indices)."""
        texts = None
        t = H["text_of"](v)
        if t is not None:
            texts = t.split()
        elif isinstance(v, CellArray):
            texts = []
            for row in v.data:
                for cell in row:
                    ct = H["text_of"](cell)
                    if ct is None:
                        err(f"{name}: هر خانهٔ سلول یک کلمهٔ مولد است")
                    texts.extend(ct.split())
        elif hasattr(v, "data") and hasattr(v, "flat_column_major"):
            texts = []
            for cell in v.flat_column_major():
                if cell is None:
                    err(f"{name}: کلمهٔ مولد گمشده پذیرفته نیست")
                texts.extend(str(cell).split())
        if not texts:
            err(f"{name}: دست‌کم یک کلمهٔ مولد لازم است، "
                "مثل 'a b c abc'")
        words = []
        for w in texts:
            sign = 1
            body = w
            if body[:1] in ("-", "+"):
                sign = -1 if body[0] == "-" else 1
                body = body[1:]
            if not body or any(ch not in LETTERS for ch in body):
                err(f"{name}: کلمهٔ مولد '{w}' فقط حرف‌های a تا Z "
                    "و علامت اختیاری آغازین دارد")
            idx = frozenset(LETTERS.index(ch) for ch in body)
            if len(idx) != len(body):
                # repeated letter cancels (x*x = 1)
                idx = frozenset(i for i in idx
                                if body.count(LETTERS[i]) % 2)
            words.append((sign, idx))
        return words

    def word_text(idx):
        return "".join(LETTERS[i] for i in sorted(idx))

    # --------------------------------------------------- fracfact
    def fracfact(it, a):
        if not a:
            err("fracfact یک ورودی می‌خواهد: "
                "[X, conf] = fracfact('a b c abc')")
        words = parse_words("fracfact", a[0])
        opts = H["name_value"]("fracfact", list(a[1:]),
                               ["MaxInt", "FactorNames"])
        max_int = 2
        if "MaxInt" in opts:
            max_int = int(H["scalar"](opts["MaxInt"]))
            if max_int < 1:
                err("fracfact: MaxInt عدد صحیح مثبت است")
        p = len(words)
        names = [f"X{i + 1}" for i in range(p)]
        if "FactorNames" in opts:
            fv = opts["FactorNames"]
            if isinstance(fv, CellArray):
                names = [H["text_of"](c) for row in fv.data
                         for c in row]
            elif hasattr(fv, "flat_column_major"):
                names = [str(c) for c in fv.flat_column_major()]
            else:
                t = H["text_of"](fv)
                names = t.split() if t else []
            if len(names) != p or any(n is None for n in names):
                err(f"fracfact: FactorNames باید {p} نام داشته باشد")
        letters = sorted(set().union(*[idx for _, idx in words]))
        k = len(letters)
        if k > 20:
            err("fracfact: بیش از 20 حرف پایه (بیش از یک میلیون "
                "اجرا) پذیرفته نیست")
        pos = {letter: j for j, letter in enumerate(letters)}
        # full factorial in the basic letters, first letter fastest
        n = 2 ** k
        basic = np.empty((n, k))
        for j in range(k):
            basic[:, j] = np.tile(
                np.repeat([-1.0, 1.0], 2 ** (k - j - 1)),
                2 ** j)
        X = np.empty((n, p))
        for c, (sign, idx) in enumerate(words):
            col = np.ones(n)
            for i in idx:
                col = col * basic[:, pos[i]]
            X[:, c] = sign * col
        # confounding: every term up to MaxInt factors, grouped by
        # its generator word (product of the factor words)
        terms = []
        for r in range(1, min(max_int, p) + 1):
            for combo in itertools.combinations(range(p), r):
                gen = frozenset()
                for c in combo:
                    gen = gen ^ words[c][1]
                terms.append((combo, gen))
        groups = {}
        for combo, gen in terms:
            groups.setdefault(gen, []).append(combo)

        def term_name(combo):
            return "*".join(names[c] for c in combo)

        rows = [["Term", "Generator", "Confounding"]]
        for combo, gen in terms:
            rows.append([
                term_name(combo), word_text(gen),
                " + ".join(term_name(c) for c in groups[gen])])
        return multi_out(it, [X, CellArray(rows)])

    # ------------------------------------------------ fracfactgen
    def fracfactgen(it, a):
        if not a:
            err("fracfactgen یک ورودی می‌خواهد: "
                "g = fracfactgen('a b c d', 3, 4)")
        # terms: words, or a 0/1 matrix (rows = terms)
        if H["text_of"](a[0]) is not None or \
                isinstance(a[0], CellArray) or \
                hasattr(a[0], "flat_column_major"):
            term_words = [idx for _, idx in
                          parse_words("fracfactgen", a[0])]
            nfactors = 1 + max(max(idx) for idx in term_words)
        else:
            m = H["as_array"](a[0])
            if isinstance(m, str) or m.ndim != 2 or m.size == 0 \
                    or not np.all(np.isin(m, [0, 1])):
                err("fracfactgen: terms یا کلمه‌های حرفی است یا "
                    "ماتریس صفر و یک")
            nfactors = m.shape[1]
            term_words = [frozenset(np.flatnonzero(row).tolist())
                          for row in m]
        if nfactors > 20:
            err("fracfactgen: بیش از 20 عامل پذیرفته نیست")
        k = None
        if len(a) >= 2:
            m = H["as_array"](a[1])
            if not isinstance(m, str) and m.size:
                k = int(H["scalar"](a[1]))
        resolution = 3
        if len(a) >= 3:
            resolution = int(H["scalar"](a[2]))
        basic = None
        if len(a) >= 4:
            m = H["as_array"](a[3])
            basic = [int(v) - 1 for v in np.asarray(m).ravel()]
            if any(b < 0 or b >= nfactors for b in basic):
                err("fracfactgen: fullFactors اندیس عامل‌هاست")
        if len(a) > 4:
            err("fracfactgen حداکثر چهار ورودی می‌خواهد: "
                "fracfactgen(terms, k, resolution, fullFactors)")

        def search(kk, res, basic_idx):
            """Assign each non-basic factor a word over the basic
            letters; candidates longest-first, reverse-lexicographic
            (the order that reproduces the documented generators).
            Constraints: model terms get distinct non-identity
            generator words, and every defining word (products of
            the per-factor defining words) has length >= res."""
            basics = list(basic_idx)
            others = [i for i in range(nfactors) if i not in basics]
            cand = []
            for r in range(kk, 0, -1):
                words_r = ["".join(LETTERS[basics[j]] for j in combo)
                           for combo in
                           itertools.combinations(range(kk), r)]
                cand.extend(sorted(words_r, reverse=True))
            cand_idx = [frozenset(LETTERS.index(ch) for ch in w)
                        for w in cand]
            assign = {b: frozenset([b]) for b in basics}
            nodes = [0]

            def defining_ok():
                # defining words of assigned non-basic factors
                defs = [assign[i] ^ {i} for i in others
                        if i in assign]
                for r in range(1, len(defs) + 1):
                    for combo in itertools.combinations(defs, r):
                        w = frozenset()
                        for d in combo:
                            w = w ^ d
                        if 0 < len(w) < res:
                            return False
                return True

            def terms_ok():
                seen = set()
                for tw in term_words:
                    if not all(i in assign for i in tw):
                        continue
                    g = frozenset()
                    for i in tw:
                        g = g ^ assign[i]
                    if not g or g in seen:
                        return False
                    seen.add(g)
                return True

            def dfs(pos):
                if pos == len(others):
                    return terms_ok()
                nodes[0] += 1
                if nodes[0] > 200000:
                    err("fracfactgen: جست‌وجوی مولدها از سقف گذشت؛ "
                        "k یا resolution را مشخص‌تر کن")
                i = others[pos]
                for w in cand_idx:
                    assign[i] = w
                    if defining_ok() and terms_ok() and dfs(pos + 1):
                        return True
                    del assign[i]
                return False

            if dfs(0):
                return [word_text(assign[i]) for i in range(nfactors)]
            return None

        def try_k(kk, res):
            if basic is not None:
                basics = basic
                if len(basics) != kk:
                    err("fracfactgen: شمار fullFactors باید k باشد")
            else:
                basics = list(range(kk))
            return search(kk, res, basics)

        if k is not None:
            if not 1 <= k <= nfactors:
                err("fracfactgen: k میان 1 و شمار عامل‌هاست")
            # documented: if the resolution is unreachable at this
            # k, a lower resolution design that still fits the
            # model is tried
            got = None
            for res in range(resolution, 2, -1):
                got = try_k(k, res)
                if got is not None:
                    break
            if got is None:
                err(f"fracfactgen: طرحی با 2^{k} اجرا برای این "
                    "جمله‌ها یافت نشد")
        else:
            got = None
            start = len(basic) if basic else 1
            # requested resolution first, at the smallest k that
            # reaches it; only then lower resolutions
            for res in range(resolution, 2, -1):
                for kk in range(start, nfactors + 1):
                    if basic is None or kk == len(basic):
                        got = try_k(kk, res)
                    if got is not None:
                        break
                if got is not None:
                    break
            if got is None:
                err("fracfactgen: طرحی برای این جمله‌ها یافت نشد")
        return CellArray([[g] for g in got])

    # ---------------------------------------------- stepwise core
    def mat(name, v):
        a = H["as_array"](v)
        if isinstance(a, str) or not isinstance(a, np.ndarray) \
                or a.ndim != 2 or a.size == 0 or np.iscomplexobj(a):
            err(f"{name}: ورودی باید ماتریس عددی حقیقی ناتهی باشد")
        return a.astype(float)

    def ols(D, y):
        n, kk = D.shape
        if n <= kk or np.linalg.matrix_rank(D) < kk:
            return None
        beta, *_ = np.linalg.lstsq(D, y, rcond=None)
        resid = y - D @ beta
        dfe = n - kk
        mse = float(resid @ resid) / dfe
        covb = mse * np.linalg.inv(D.T @ D)
        se = np.sqrt(np.maximum(np.diag(covb), 0))
        from scipy import stats as _st
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(se > 0, beta / np.where(se > 0, se, 1),
                         np.inf)
        p = 2 * _st.t.sf(np.abs(t), dfe)
        return beta, resid, se, p, dfe, mse

    def stepwise_run(name, X, y, inmodel, keep, penter, premove,
                     max_iter, display):
        """Documented algorithm: add the smallest-p term while any
        p < PEnter, then remove the largest-p term while any
        p > PRemove, repeat.  Returns (inmodel, steps, nextstep)
        where steps is [(inmodel copy, added/removed index, p)]."""
        n, p = X.shape

        def design(mask):
            return np.column_stack([np.ones(n), X[:, mask]])

        def p_of(mask, j):
            """p-value of term j in the model mask (j included)."""
            fit = ols(design(mask), y)
            if fit is None:
                return None
            pos = 1 + int(np.sum(mask[:j]))
            return float(fit[3][pos])

        steps = []
        if display:
            inc = [str(j + 1) for j in range(p) if inmodel[j]]
            print("Initial columns included: "
                  + (" ".join(inc) if inc else "none"))
        while len(steps) < max_iter:
            # forward phase
            best_j, best_p = None, math.inf
            for j in range(p):
                if inmodel[j] or keep[j]:
                    continue
                mask = inmodel.copy()
                mask[j] = True
                pj = p_of(mask, j)
                if pj is not None and pj < best_p:
                    best_j, best_p = j, pj
            if best_j is not None and best_p < penter:
                inmodel[best_j] = True
                steps.append((inmodel.copy(), best_j, best_p, True))
                if display:
                    print(f"Step {len(steps)}, added column "
                          f"{best_j + 1}, p={best_p:g}")
                continue
            # backward phase
            worst_j, worst_p = None, -1.0
            for j in range(p):
                if not inmodel[j] or keep[j]:
                    continue
                pj = p_of(inmodel, j)
                if pj is not None and pj > worst_p:
                    worst_j, worst_p = j, pj
            if worst_j is not None and worst_p > premove:
                inmodel[worst_j] = False
                steps.append((inmodel.copy(), worst_j, worst_p,
                              False))
                if display:
                    print(f"Step {len(steps)}, removed column "
                          f"{worst_j + 1}, p={worst_p:g}")
                continue
            break
        # recommended next step (0 = none)
        nxt = 0
        best_j, best_p = None, math.inf
        for j in range(p):
            if inmodel[j] or keep[j]:
                continue
            mask = inmodel.copy()
            mask[j] = True
            pj = p_of(mask, j)
            if pj is not None and pj < best_p:
                best_j, best_p = j, pj
        if best_j is not None and best_p < penter:
            nxt = best_j + 1
        else:
            worst_j, worst_p = None, -1.0
            for j in range(p):
                if not inmodel[j] or keep[j]:
                    continue
                pj = p_of(inmodel, j)
                if pj is not None and pj > worst_p:
                    worst_j, worst_p = j, pj
            if worst_j is not None and worst_p > premove:
                nxt = worst_j + 1
        if display:
            inc = [str(j + 1) for j in range(p) if inmodel[j]]
            print("Final columns included: "
                  + (" ".join(inc) if inc else "none"))
        return inmodel, steps, nxt

    def full_b(X, y, inmodel):
        """b/se/pval for every term: final-model estimate for terms
        in, final-plus-term estimate for terms out (documented)."""
        n, p = X.shape
        b = np.zeros(p)
        se = np.zeros(p)
        pval = np.ones(p)
        intercept = float(y.mean())
        fit = ols(np.column_stack([np.ones(n), X[:, inmodel]]), y)
        if fit is None:
            err("stepwisefit: مدل نهایی برازش‌پذیر نیست")
        beta, resid, se_all, p_all, dfe, mse = fit
        intercept = float(beta[0])
        for pos, j in enumerate(np.flatnonzero(inmodel)):
            b[j] = beta[pos + 1]
            se[j] = se_all[pos + 1]
            pval[j] = p_all[pos + 1]
        for j in range(p):
            if inmodel[j]:
                continue
            mask = inmodel.copy()
            mask[j] = True
            fit_j = ols(np.column_stack([np.ones(n), X[:, mask]]), y)
            if fit_j is None:
                b[j], se[j], pval[j] = 0.0, math.inf, 1.0
                continue
            pos = 1 + int(np.sum(mask[:j]))
            b[j] = fit_j[0][pos]
            se[j] = fit_j[2][pos]
            pval[j] = fit_j[3][pos]
        return b, se, pval, intercept, fit

    def parse_xy(name, a):
        X = mat(name, a[0])
        yv = mat(name, a[1])
        if min(yv.shape) != 1:
            err(f"{name}: y بردار پاسخ است")
        y = yv.ravel()
        if X.shape[0] != len(y):
            err(f"{name}: شمار سطرهای X و y برابر نیست")
        return X, y

    def stepwisefit(it, a):
        if len(a) < 2:
            err("stepwisefit دو ورودی می‌خواهد: "
                "[b, se, pval, finalmodel, stats] = "
                "stepwisefit(X, y)")
        X, y = parse_xy("stepwisefit", a)
        n0, p = X.shape
        opts = H["name_value"](
            "stepwisefit", list(a[2:]),
            ["InModel", "PEnter", "PRemove", "Display", "MaxIter",
             "Keep", "Scale"])
        penter = float(H["scalar"](opts["PEnter"])) \
            if "PEnter" in opts else 0.05
        premove = float(H["scalar"](opts["PRemove"])) \
            if "PRemove" in opts else max(penter, 0.10)
        if not (0 < penter < 1 and 0 < premove < 1):
            err("stepwisefit: PEnter و PRemove میان 0 و 1 اند")
        if premove < penter:
            err("stepwisefit: PRemove نباید از PEnter کوچک‌تر "
                "باشد؛ وگرنه متغیر بی‌پایان وارد و خارج می‌شود")
        max_iter = math.inf
        if "MaxIter" in opts:
            max_iter = float(H["scalar"](opts["MaxIter"]))
            if max_iter < 0:
                err("stepwisefit: MaxIter نامنفی است")
        display = True
        if "Display" in opts:
            t = H["text_of"](opts["Display"])
            if t is None or t.strip().lower() not in ("on", "off"):
                err("stepwisefit: Display یا 'on' است یا 'off'")
            display = t.strip().lower() == "on"
        scale = False
        if "Scale" in opts:
            t = H["text_of"](opts["Scale"])
            if t is None or t.strip().lower() not in ("on", "off"):
                err("stepwisefit: Scale یا 'on' است یا 'off'")
            scale = t.strip().lower() == "on"

        def logical_vec(key):
            v = mat("stepwisefit", opts[key]).ravel()
            if len(v) != p:
                err(f"stepwisefit: {key} باید {p} درایه داشته باشد")
            return v != 0

        inmodel = logical_vec("InModel") if "InModel" in opts \
            else np.zeros(p, dtype=bool)
        keep = logical_vec("Keep") if "Keep" in opts \
            else np.zeros(p, dtype=bool)
        # NaN rows are missing and dropped (documented)
        wasnan = np.isnan(X).any(axis=1) | np.isnan(y)
        Xc, yc = X[~wasnan], y[~wasnan]
        if len(yc) < 3:
            err("stepwisefit: مشاهدهٔ کامل برای برازش کم است")
        if scale:
            mu = Xc.mean(axis=0)
            sd = Xc.std(axis=0, ddof=1)
            sd = np.where(sd > 0, sd, 1.0)
            Xc = (Xc - mu) / sd
        inmodel, steps, nxt = stepwise_run(
            "stepwisefit", Xc, yc, inmodel.copy(), keep,
            penter, premove, max_iter, display)
        b, se, pval, intercept, fit = full_b(Xc, yc, inmodel)
        beta, resid, se_all, p_all, dfe, mse = fit
        n = len(yc)
        ss_total = float(np.sum((yc - yc.mean()) ** 2))
        ss_resid = float(resid @ resid)
        df0 = int(np.sum(inmodel))
        from scipy import stats as _st
        if df0 > 0 and ss_resid > 0:
            fstat = ((ss_total - ss_resid) / df0) / (ss_resid / dfe)
            fp = float(_st.f.sf(fstat, df0, dfe))
        else:
            fstat, fp = 0.0, 1.0
        xr = Xc.copy()
        if df0:
            # residuals of out terms against the final model:
            # each out column minus its fit on [1, X_in]
            D = np.column_stack([np.ones(n), Xc[:, inmodel]])
            for j in range(p):
                coef, *_ = np.linalg.lstsq(D, Xc[:, j], rcond=None)
                xr[:, j] = Xc[:, j] - D @ coef
        stats = StructArray(
            ["source", "dfe", "df0", "SStotal", "SSresid", "fstat",
             "pval", "rmse", "xr", "yr", "B", "SE", "TSTAT", "PVAL",
             "intercept", "wasnan"],
            [[{"source": "stepwisefit",
               "dfe": np.array([[float(dfe)]]),
               "df0": np.array([[float(df0)]]),
               "SStotal": np.array([[ss_total]]),
               "SSresid": np.array([[ss_resid]]),
               "fstat": np.array([[fstat]]),
               "pval": np.array([[fp]]),
               "rmse": np.array([[math.sqrt(mse)]]),
               "xr": xr,
               "yr": resid.reshape(-1, 1),
               "B": b.reshape(-1, 1),
               "SE": se.reshape(-1, 1),
               "TSTAT": (b / np.where(se > 0, se, np.inf)
                         ).reshape(-1, 1),
               "PVAL": pval.reshape(-1, 1),
               "intercept": np.array([[intercept]]),
               "wasnan": wasnan.reshape(1, -1).astype(bool)}]])
        # history: one row/column per step taken
        if steps:
            hist_in = np.array([s[0] for s in steps], dtype=bool)
            hist_b = []
            hist_rmse = []
            hist_df0 = []
            for mask, _, _, _ in steps:
                bj, _, _, _, fit_j = full_b(Xc, yc, mask)
                hist_b.append(bj)
                hist_rmse.append(math.sqrt(fit_j[5]))
                hist_df0.append(float(np.sum(mask)))
            history = StructArray(
                ["B", "rmse", "df0", "in"],
                [[{"B": np.array(hist_b).T,
                   "rmse": np.array([hist_rmse]),
                   "df0": np.array([hist_df0]),
                   "in": hist_in}]])
        else:
            history = StructArray(
                ["B", "rmse", "df0", "in"],
                [[{"B": np.empty((p, 0)),
                   "rmse": np.empty((1, 0)),
                   "df0": np.empty((1, 0)),
                   "in": np.empty((0, p), dtype=bool)}]])
        return multi_out(it, [
            b.reshape(-1, 1), se.reshape(-1, 1),
            pval.reshape(-1, 1), inmodel.reshape(1, -1),
            stats, np.array([[float(nxt)]]), history])

    # ------------------------------------------------ stepwiselm
    def stepwiselm(it, a):
        if len(a) < 2:
            err("stepwiselm دو ورودی می‌خواهد: "
                "mdl = stepwiselm(X, y)")
        X, y = parse_xy("stepwiselm", a)
        n, p = X.shape
        opts = H["name_value"](
            "stepwiselm", list(a[2:]),
            ["Criterion", "PEnter", "PRemove", "Upper", "Verbose"])
        criterion = "bic"
        if "Criterion" in opts:
            t = H["text_of"](opts["Criterion"])
            if t is None or t.strip().lower() not in (
                    "bic", "aic", "rsquared", "adjrsquared"):
                err("stepwiselm: Criterion یکی از 'bic' و 'aic' و "
                    "'rsquared' و 'adjrsquared' است")
            criterion = t.strip().lower()
        wasnan = np.isnan(X).any(axis=1) | np.isnan(y)
        Xc, yc = X[~wasnan], y[~wasnan]
        n = len(yc)
        if n < 3:
            err("stepwiselm: مشاهدهٔ کامل برای برازش کم است")

        def crit(mask):
            fit = ols(np.column_stack([np.ones(n), Xc[:, mask]]), yc)
            if fit is None:
                return None
            ss_resid = float(fit[1] @ fit[1])
            kk = int(np.sum(mask)) + 1
            if criterion == "bic":
                return n * math.log(ss_resid / n) + kk * math.log(n)
            if criterion == "aic":
                return n * math.log(ss_resid / n) + 2 * kk
            ss_total = float(np.sum((yc - yc.mean()) ** 2))
            r2 = 1 - ss_resid / ss_total if ss_total > 0 else 0.0
            if criterion == "rsquared":
                return -r2
            return -(1 - (1 - r2) * (n - 1) / max(n - kk, 1))

        inmodel = np.zeros(p, dtype=bool)
        cur = crit(inmodel)
        while True:
            best = None
            for j in range(p):
                mask = inmodel.copy()
                mask[j] = not mask[j]
                c = crit(mask)
                if c is not None and c < cur - 1e-10 and \
                        (best is None or c < best[0]):
                    best = (c, mask)
            if best is None:
                break
            cur, inmodel = best
        b, se, pval, intercept, fit = full_b(Xc, yc, inmodel)
        beta, resid, se_all, p_all, dfe, mse = fit
        ss_total = float(np.sum((yc - yc.mean()) ** 2))
        ss_resid = float(resid @ resid)
        r2 = 1 - ss_resid / ss_total if ss_total > 0 else 0.0
        kk = int(np.sum(inmodel)) + 1
        adj = 1 - (1 - r2) * (n - 1) / max(n - kk, 1)
        in_idx = np.flatnonzero(inmodel)
        names = ["(Intercept)"] + [f"x{j + 1}" for j in in_idx]
        est = np.concatenate([[intercept], b[in_idx]])
        se_c = np.concatenate([[se_all[0]], se[in_idx]])
        with np.errstate(divide="ignore", invalid="ignore"):
            t_c = np.where(se_c > 0,
                           est / np.where(se_c > 0, se_c, 1), np.inf)
        p_c = np.concatenate([[p_all[0]], pval[in_idx]])
        coef = TableArray(
            ["Estimate", "SE", "tStat", "pValue"],
            [v.reshape(-1, 1) for v in (est, se_c, t_c, p_c)],
            rownames=names)
        rsq = StructArray(["Ordinary", "Adjusted"], [[{
            "Ordinary": np.array([[r2]]),
            "Adjusted": np.array([[adj]])}]])
        formula = "y ~ 1" + "".join(f" + x{j + 1}" for j in in_idx)
        beta_full = np.concatenate(
            [[intercept],
             np.where(inmodel, b, 0.0)])
        mdl = StructArray(
            ["Coefficients", "Rsquared", "RMSE", "DFE",
             "NumObservations", "Beta", "Intercept", "InModel",
             "Formula"],
            [[{"Coefficients": coef, "Rsquared": rsq,
               "RMSE": np.array([[math.sqrt(mse)]]),
               "DFE": np.array([[float(dfe)]]),
               "NumObservations": np.array([[float(n)]]),
               "Beta": beta_full.reshape(-1, 1),
               "Intercept": np.array([[True]]),
               "InModel": inmodel.reshape(1, -1),
               "Formula": formula}]])
        return mdl

    cat = "آمار و احتمال"
    return {
        "fracfact": (fracfact,
                     "[X, conf] = fracfact('a b c abc')\n"
                     "طرح عاملی کسری دولایه از کلمه‌های مولد: هر "
                     "کلمه ستون عامل را حاصل‌ضرب ستون‌های حرف‌هایش "
                     "در طرح کامل می‌کند و علامت آغازین ستون را "
                     "برمی‌گرداند؛ conf الگوی اختلاط جمله‌ها تا "
                     "MaxInt عامل (پیش‌فرض 2) با نام‌های FactorNames "
                     "است. fracfact('a b c abc') طرح مستند 8x4 است.\n"
                     "مثال: [X, conf] = fracfact('a b c abc')",
                     (-1, 2), cat),
        "fracfactgen": (fracfactgen,
                        "g = fracfactgen('a b c d', 3, 4)\n"
                        "مولدهای کوچک‌ترین طرح عاملی کسری برای "
                        "برآورد جمله‌های terms (کلمه‌های حرفی یا "
                        "ماتریس صفر و یک) با حداکثر 2^k اجرا و "
                        "وضوح resolution (پیش‌فرض 3)؛ fullFactors "
                        "عامل‌های پایه را ثابت می‌کند. خروجی سلول "
                        "مولدهاست و به fracfact داده می‌شود.\n"
                        "مثال: g = fracfactgen('a b c d', 3, 4)",
                        (-1, 1), cat),
        "stepwisefit": (stepwisefit,
                        "[b, se, pval, finalmodel, stats, nextstep, "
                        "history] = stepwisefit(X, y, 'Display', "
                        "'off')\n"
                        "رگرسیون گام‌به‌گام: از مدل ثابت آغاز می‌شود، "
                        "جملهٔ با کوچک‌ترین p زیر PEnter (پیش‌فرض "
                        "0.05) افزوده و جملهٔ با بزرگ‌ترین p بالای "
                        "PRemove (پیش‌فرض 0.10) برداشته می‌شود؛ "
                        "InModel و Keep و MaxIter و Scale گزینه‌اند "
                        "و سطرهای NaN حذف می‌شوند. b برای جملهٔ "
                        "بیرون، برآورد مدل نهایی به‌علاوهٔ همان جمله "
                        "است و عرض از مبدأ در stats.intercept است.\n"
                        "مثال: [b, se, pval, fm, stats] = "
                        "stepwisefit([1 2; 2 1; 3 3; 4 2; 5 5; 6 4], "
                        "[3; 3; 6; 6; 10; 10], 'Display', 'off')",
                        (-1, 7), cat),
        "stepwiselm": (stepwiselm,
                       "mdl = stepwiselm(X, y)\n"
                       "مدل خطی گام‌به‌گام از مدل ثابت با معیار "
                       "Criterion (پیش‌فرض 'bic'، یا 'aic' و "
                       "'rsquared' و 'adjrsquared')؛ مدل چون fitlm "
                       "است: Coefficients و Rsquared و RMSE و "
                       "InModel و Formula، و predict(mdl, Xnew) "
                       "پیش‌بینی می‌کند.\n"
                       "مثال: mdl = stepwiselm([1 2; 2 1; 3 3; "
                       "4 2; 5 5; 6 4], [3; 3; 6; 6; 10; 10])",
                       (-1, 1), cat),
    }
