# -*- coding: utf-8 -*-
"""Step 1403 (Lane 2, vertical toolbox depth): paramci exact layer.
Before this module paramci was an undefined function, although
fitdist has fitted all 22 distributions since step 1380; the
1380 note named paramci/proflik as the next layer of this family.
Witness: tests/statistics/test_vertical1403.py, 45 cases against
raw-sample scipy.stats oracles plus the documented Binomial
anchor, 19/45 before (16 validation errors already raised by the
undefined-function path, 3 regression cases).

What is added, as one new builtin returned as a registry entry
(the ext_statistics1312 mnrval pattern); mr.py untouched:

- paramci(pd) and paramci(pd,'Alpha',a,'Parameter',names,
  'Type','exact') returning the documented 2-by-p array (lower
  bound row 1, upper bound row 2, one column per parameter).
- The exact method, which the MathWorks paramci page lists for
  exactly six distributions and makes the default there:
  Binomial by Clopper-Pearson (beta quantiles; the fixed N
  column is NaN, since N is not estimated), Exponential, Poisson
  and Rayleigh by chi-square pivots, Normal and Lognormal by t
  (mu) and chi-square (sigma).  Every pivot needs only the
  fitted parameter values and NumObservations, both already on
  the object, so no data storage is required.
- 'Parameter' takes a parameter name or a cell array of names,
  in the order given; 'Alpha' must lie in (0,1).

Honest remainder, raised as named errors rather than invented
numbers: 'Type','Wald' and 'Type','lr' (and 'LogFlag', which
only modifies Wald) need the fitted data and the per-distribution
LogFlag defaults; Taraz objects do not store InputData yet and
those defaults are not independently verifiable here.  The other
sixteen distributions have no exact method, so paramci on them
errors until Wald lands.  A makedist object was never fitted and
errors too.  proflik is still missing.

One coupling to know: core fitdist stores the MLE sigma for
Normal/Lognormal, while documented MATLAB fitdist stores the
unbiased s for uncensored data; the exact interval below recovers
s from the stored MLE sigma (s = sigma*sqrt(n/(n-1))), so the
interval matches the raw sample either way, but if the core
sigma semantics are fixed later this recovery must go with it.

Semantics from the MathWorks documentation; no MATLAB code
copied.  No new dependency beyond numpy/scipy.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]

    def err(msg):
        raise EvalError(f"paramci: {msg}")

    EXACT = ("Binomial", "Exponential", "Normal", "Lognormal",
             "Poisson", "Rayleigh")

    def pdobj_of(v):
        if not isinstance(v, StructArray) or v.size != 1 \
                or "DistributionName" not in v.fields \
                or "ParameterValues" not in v.fields:
            return None
        row = v.data[0][0]
        dist = row["DistributionName"]
        dist = dist if isinstance(dist, str) else text_of(dist)
        if dist is None or not str(dist).strip():
            return None
        try:
            vals = np.asarray(row["ParameterValues"],
                              dtype=float).ravel()
        except (TypeError, ValueError):
            return None
        names = None
        cell = row.get("ParameterNames")
        if isinstance(cell, CellArray) and cell.data \
                and cell.data[0]:
            names = [str(t) for t in cell.data[0]]
        nobs = None
        if "NumObservations" in row:
            a = np.asarray(row["NumObservations"], dtype=float)
            if a.size == 1 and math.isfinite(float(a.ravel()[0])):
                nobs = float(a.ravel()[0])
        return {"dist": str(dist).strip(),
                "params": [float(t) for t in vals],
                "names": names, "nobs": nobs, "row": row}

    def exact_ci(st, dist, vals, n, alpha):
        """One (lower, upper) pair per parameter, documented order."""
        a2 = alpha / 2.0
        if dist in ("Normal", "Lognormal"):
            # غلام: سیگمای ذخیره‌شده MLE است؛ s بی‌طرف از آن
            # بازیابی می‌شود تا بازه با نمونهٔ خام یکی شود.
            if n < 2:
                err(f"برای {dist} دست‌کم دو مشاهده لازم است")
            mu, sigma_mle = vals
            s = sigma_mle * math.sqrt(n / (n - 1))
            hw = float(st.t.ppf(1 - a2, n - 1)) * s / math.sqrt(n)
            ss = n * sigma_mle ** 2
            return [(mu - hw, mu + hw),
                    (math.sqrt(ss / float(st.chi2.ppf(1 - a2, n - 1))),
                     math.sqrt(ss / float(st.chi2.ppf(a2, n - 1))))]
        if dist == "Exponential":
            mu = vals[0]
            return [(2 * n * mu / float(st.chi2.ppf(1 - a2, 2 * n)),
                     2 * n * mu / float(st.chi2.ppf(a2, 2 * n)))]
        if dist == "Poisson":
            total = n * vals[0]
            lo = 0.0 if total == 0 else \
                float(st.chi2.ppf(a2, 2 * total)) / (2 * n)
            hi = float(st.chi2.ppf(1 - a2, 2 * (total + 1))) / (2 * n)
            return [(lo, hi)]
        if dist == "Rayleigh":
            ss = 2 * n * vals[0] ** 2
            return [(math.sqrt(ss / float(st.chi2.ppf(1 - a2, 2 * n))),
                     math.sqrt(ss / float(st.chi2.ppf(a2, 2 * n))))]
        # Binomial: N ثابت است و برآورد نمی‌شود، ستونش NaN می‌ماند؛
        # p با Clopper-Pearson روی مجموع موفقیت‌ها سنجیده می‌شود.
        ntrials, p = vals
        trials = ntrials * n
        succ = p * trials
        lo = 0.0 if succ == 0 else float(
            st.beta.ppf(a2, succ, trials - succ + 1))
        hi = 1.0 if succ == trials else float(
            st.beta.ppf(1 - a2, succ + 1, trials - succ))
        return [(math.nan, math.nan), (lo, hi)]

    def paramci(it, a):  # غلام: قرارداد رجیستری (it, args) است
        if not a:
            err("شیء توزیع برازش‌شده می‌خواهد: ci = paramci(pd)")
        pd = pdobj_of(a[0])
        if pd is None:
            err("آرگومان نخست شیء توزیع باشد")
        rest = list(a[1:])
        if len(rest) % 2:
            err("گزینه‌های نام-مقدار جفت باشند")
        alpha = 0.05
        wanted = None
        for i in range(0, len(rest), 2):
            name = rest[i] if isinstance(rest[i], str) \
                else text_of(rest[i])
            key = str(name).strip().lower() if name else ""
            value = rest[i + 1]
            if key == "alpha":
                v = np.asarray(getattr(value, "data", value),
                               dtype=float)
                if isinstance(value, (StructArray, CellArray)) \
                        or text_of(value) is not None or v.size != 1:
                    err("'Alpha' اسکالر عددی باشد")
                alpha = float(v.ravel()[0])
                if not 0.0 < alpha < 1.0:
                    err("'Alpha' در بازهٔ (0,1) باشد")
            elif key == "parameter":
                one = value if isinstance(value, str) \
                    else text_of(value)
                if one is not None:
                    wanted = [str(one).strip()]
                elif isinstance(value, CellArray):
                    wanted = [str(t).strip()
                              for row in value.data for t in row]
                else:
                    err("'Parameter' نام پارامتر یا سل‌آرایهٔ نام‌ها باشد")
                if not wanted:
                    err("'Parameter' خالی نباشد")
            elif key == "type":
                typ = value if isinstance(value, str) \
                    else text_of(value)
                typ = str(typ).strip().lower() if typ else ""
                if typ in ("wald", "lr"):
                    # غلام: Wald و lr دادهٔ برازش و پیش‌فرض LogFlag
                    # می‌خواهند که هنوز ذخیره/وریفای نشده‌اند؛
                    # عدد ساختگی نمی‌دهیم.
                    err(f"روش '{typ}' هنوز ساخته نشده است؛ "
                        "فقط 'exact' هست")
                if typ != "exact":
                    err("'Type' باید 'exact' یا 'Wald' یا 'lr' باشد")
            elif key == "logflag":
                err("'LogFlag' فقط برای روش Wald است که هنوز "
                    "ساخته نشده است")
            else:
                err(f"گزینهٔ «{name}» برای paramci نیست")
        dist = pd["dist"]
        if dist not in EXACT:
            err(f"برای {dist} روش دقیق نیست و Wald هنوز ساخته "
                "نشده است؛ دقیق فقط برای "
                + " و ".join(EXACT) + " هست")
        if pd["nobs"] is None:
            err("شیء برازش‌شده نیست (NumObservations ندارد)؛ "
                "paramci روی خروجی fitdist کار می‌کند")
        if "Truncation" in pd["row"]:
            err("روی توزیع بریده‌شده (truncate) کار نمی‌کند")
        from scipy import stats as st
        pairs = exact_ci(st, dist, pd["params"], pd["nobs"], alpha)
        names = pd["names"] or [str(i) for i in range(len(pairs))]
        if wanted is not None:
            cols = []
            for w in wanted:
                if w not in names:
                    err(f"پارامتر «{w}» در {dist} نیست؛ "
                        f"پارامترها: {names}")
                cols.append(names.index(w))
            pairs = [pairs[c] for c in cols]
        return np.array([[lo for lo, _ in pairs],
                         [hi for _, hi in pairs]], dtype=float)

    return {
        "paramci": (paramci,
                    "paramci(pd) exact confidence intervals for "
                    "fitted distribution parameters (Binomial, "
                    "Exponential, Normal, Lognormal, Poisson, "
                    "Rayleigh); 'Alpha' and 'Parameter' options"
                    "\nمثال: ci = paramci(fitdist([1 2 3 4 5]','Normal'))",
                    (1, 1), "Statistics"),
    }
