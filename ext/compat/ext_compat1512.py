"""Step 1512: matchpairs, the documented linear-assignment builtin.

Witness (fresh-corpus scout, 2027-01-01): the assignment idiom
``[M,uR,uC] = matchpairs([1 10; 10 1], 100)`` died with
undefined-function, although matchpairs is the standard MATLAB
entry point for assignment problems (since R2019a) and the
Hungarian core already lived in the tree (hungarian2, phase 257).

Documented semantics (MathWorks matchpairs reference):
- ``M = matchpairs(Cost, costUnmatched)`` returns k-by-2
  ``[row col]`` pairs minimising matched cost plus
  ``costUnmatched`` for every unmatched row and column, so a
  pair forms only when it beats leaving both ends unmatched.
- ``[M, uR, uC] = matchpairs(...)`` also returns the unmatched
  row/column indices as column vectors (0-by-1 when none);
  ``M`` is 0-by-2 when nothing matches.
- ``matchpairs(Cost, costUnmatched, goal)`` with goal ``'min'``
  (default) or ``'max'``; in ``'max'`` the matched total is
  maximised and ``costUnmatched`` is still charged per
  unmatched row/column (the documented taxi example uses 0, so
  only profitable pairs form).
- Sparse Cost is supported; Inf (min) / -Inf (max) cells are
  forbidden pairs and are never matched while an unmatched
  alternative exists.
"""

# غلام step1512: matchpairs روی هستهٔ تخصیص موجود سوار است؛
# ماتریس با سطر/ستون مجازیِ costUnmatched مربعی می‌شود تا
# «بی‌جفت ماندن» خودش یک انتخاب بهینه باشد، نه فیلتر بعدی.


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]

    def matchpairs(it, a):
        if len(a) not in (2, 3):
            raise EvalError(
                "matchpairs دو یا سه ورودی می‌خواهد: "
                "[M, uR, uC] = matchpairs(Cost, costUnmatched, 'min')")
        if H["text_of"](a[0]) is not None:
            raise EvalError("matchpairs: Cost باید ماتریس عددی باشد، نه رشته")
        C = H["as_array"](a[0])
        if np.iscomplexobj(C):
            if np.any(C.imag != 0):
                raise EvalError("matchpairs: Cost نباید مختلط باشد")
            C = C.real
        C = np.asarray(C, dtype=float)
        if C.ndim != 2:
            raise EvalError("matchpairs: Cost باید ماتریس دوبعدی باشد")
        if np.any(np.isnan(C)):
            raise EvalError(
                "matchpairs: Cost نباید NaN داشته باشد؛ خانهٔ ممنوع "
                "را با Inf نشان بده (در حالت 'max' با -Inf)")
        cu = H["as_array"](a[1])
        if np.iscomplexobj(cu) and np.any(cu.imag != 0):
            raise EvalError("matchpairs: costUnmatched نباید مختلط باشد")
        cu = np.asarray(np.real(cu), dtype=float)
        if cu.size != 1:
            raise EvalError("matchpairs: costUnmatched یک عدد است")
        cu = float(cu.ravel()[0])
        if np.isnan(cu):
            raise EvalError("matchpairs: costUnmatched نباید NaN باشد")
        goal = "min"
        if len(a) == 3:
            text = H["text_of"](a[2])
            if text is None or text.strip().lower() not in ("min", "max"):
                raise EvalError(
                    "matchpairs: ورودی سوم یکی از 'min' و 'max' است")
            goal = text.strip().lower()
        rows, cols = C.shape
        if rows == 0 or cols == 0:
            empty_m = np.zeros((0, 2))
            return H["multi_out"](it, [
                empty_m,
                np.arange(1, rows + 1, dtype=float).reshape(-1, 1),
                np.arange(1, cols + 1, dtype=float).reshape(-1, 1)])
        maximize = goal == "max"
        forbidden = (C == -np.inf) if maximize else (C == np.inf)
        if np.any(C == np.inf) and maximize:
            raise EvalError(
                "matchpairs: در حالت 'max' سود Inf معنا ندارد؛ "
                "خانهٔ ممنوع -Inf است")
        if np.any(C == -np.inf) and not maximize:
            raise EvalError(
                "matchpairs: هزینهٔ -Inf معنا ندارد؛ خانهٔ ممنوع Inf است")
        # Minimisation form: matched block plus dummy row/column
        # per real column/row, each dummy match costing cu, so
        # the solver itself decides match-vs-unmatched.  In 'max'
        # the block negates and cu stays the unmatched charge.
        work = -C if maximize else C.copy()
        finite = work[~forbidden]
        scale = float(np.max(np.abs(finite))) if finite.size else 0.0
        if np.isfinite(cu):
            scale = max(scale, abs(cu))
        big = (scale + 1.0) * (rows + cols + 2) * 4.0
        n = rows + cols
        P = np.full((n, n), big)
        P[:rows, :cols] = np.where(forbidden, big, work)
        dummy = cu if np.isfinite(cu) else big
        for i in range(rows):
            P[i, cols + i] = dummy
        for j in range(cols):
            P[rows + j, j] = dummy
        P[rows:, cols:] = 0.0
        from scipy.optimize import linear_sum_assignment
        r_idx, c_idx = linear_sum_assignment(P)
        pairs = []
        matched_r, matched_c = set(), set()
        for i, j in zip(r_idx, c_idx):
            if i < rows and j < cols and not forbidden[i, j]:
                # A pair at/above the two-unmatched price is not
                # a match; ties keep MATLAB's cheaper-or-equal
                # reading only when strictly below 2*cu, except
                # cu=Inf where matching is forced.
                if np.isfinite(cu) and work[i, j] >= 2.0 * cu \
                        and cu != np.inf:
                    continue
                pairs.append((i + 1, j + 1))
                matched_r.add(i + 1)
                matched_c.add(j + 1)
        pairs.sort()
        M = np.array(pairs, dtype=float).reshape(-1, 2)
        u_r = np.array([i for i in range(1, rows + 1)
                        if i not in matched_r],
                       dtype=float).reshape(-1, 1)
        u_c = np.array([j for j in range(1, cols + 1)
                        if j not in matched_c],
                       dtype=float).reshape(-1, 1)
        return H["multi_out"](it, [M, u_r, u_c])

    help_text = (
        "[M, uR, uC] = matchpairs(Cost, costUnmatched, 'min')\n"
        "مسئلهٔ تخصیص خطی: M جفت‌های [row col] یک‌مبناست که مجموع "
        "هزینهٔ جفت‌ها به‌علاوهٔ costUnmatched برای هر سطر و ستون "
        "بی‌جفت را کمینه می‌کند؛ پس جفتی ساخته می‌شود که از بی‌جفت "
        "ماندن هر دو سرش ارزان‌تر باشد. uR و uC شاخص سطرها و "
        "ستون‌های بی‌جفت‌اند (ستونی، و 0x1 وقتی هیچ‌کدام نیست) و M "
        "وقتی هیچ جفتی نیست 0x2 است. با 'max' مجموع جفت‌ها بیشینه "
        "می‌شود و costUnmatched همچنان هزینهٔ هر بی‌جفت است. Cost "
        "می‌تواند اسپارس باشد و خانهٔ Inf (در 'max' خانهٔ -Inf) "
        "جفت ممنوع است.\n"
        "مثال: [M, uR, uC] = matchpairs([1 10; 10 1], 100)")
    return {"matchpairs": (matchpairs, help_text, (-1, 3),
                            "جعبه‌ابزار مهندسی صنایع")}
