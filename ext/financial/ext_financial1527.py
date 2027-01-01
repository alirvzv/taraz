# -*- coding: utf-8 -*-
# Gholam: cov2corr مستند Financial Toolbox تعریف‌نشده بود؛ این فایل
# تبدیل ماتریس کوواریانس به انحراف معیار (خروجی اول، بردار سطری)
# و ماتریس همبستگی (خروجی دوم) را با همان دو فرمول مستند می‌بندد.
# معناشناسی از صفحهٔ مرجع MathWorks است؛ هیچ کد MATLAB کپی نشده.
"""Step 1527 (Lane 2, vertical toolbox depth): documented MATLAB
Financial Toolbox ``cov2corr`` (covariance to standard deviations
and correlation coefficients).

Probe witness before this module (mr.run_source, tree at step
1526, builtins 7529): ``cov2corr([4 1;1 9])`` errored
"undefined function: cov2corr".  Scout note the same run:
``corr2cov`` is also undefined (the inverse conversion, left for
a later step); ``days365``/``cdprice`` were rejected as not
documented MATLAB names on the evidence at hand.

Documented semantics (MathWorks cov2corr reference page; no
MATLAB code copied):
- ``[ExpSigma,ExpCorrC] = cov2corr(ExpCovariance)`` converts an
  n-by-n covariance matrix to standard deviations and
  correlation coefficients.
- ``ExpSigma`` is a 1-by-n row vector with
  ``ExpSigma(i) = sqrt(ExpCovariance(i,i))``.
- ``ExpCorrC`` is n-by-n with
  ``ExpCorrC(i,j) = ExpCovariance(i,j)/(ExpSigma(i)*ExpSigma(j))``;
  entries range from 1 (completely correlated) through 0
  (uncorrelated) to -1 (completely anti-correlated).
- Documented example: ExpCovariance = [0.25 -0.5; -0.5 4.0]
  gives ExpSigma = [0.5 2.0] and
  ExpCorrC = [1 -0.5; -0.5 1].
- Input data type is double.

Labelled assumptions (page does not state them; MATLAB is not on
this machine):
- A single requested output returns ExpSigma (the first
  documented output), the usual MATLAB convention.
- Symmetry / positive-semidefiniteness are not checked: the two
  documented formulas are applied as written, so an input that
  is not a valid covariance matrix can yield entries outside
  [-1,1], a zero-variance row/column yields NaN (0/0 in the
  documented formula), and NaN entries propagate.
- A negative diagonal entry (impossible for a covariance
  matrix) and non-square / non-numeric / complex input raise
  named Taraz errors instead of guessed MATLAB behaviour;
  exact MATLAB error texts are not reproduced.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    CharArray = H["CharArray"]
    StringArray = H["StringArray"]
    cat = "اقتصاد مهندسی و مالی"

    def err(msg):
        raise EvalError(f"cov2corr: {msg}")

    def cov2corr(it, a):
        args = list(a)
        if len(args) != 1:
            err("[ExpSigma,ExpCorrC] = cov2corr(ExpCovariance)")
        v = args[0]
        if text_of(v) is not None or isinstance(
                v, (CellArray, CharArray, StringArray)):
            err("ExpCovariance ماتریس عددی مربعی است")
        try:
            c = np.asarray(H["as_array"](v))
        except Exception:
            err("ExpCovariance ماتریس عددی مربعی است")
        if c.ndim != 2 or c.shape[0] != c.shape[1]:
            err("ExpCovariance ماتریس مربعی n-by-n است")
        if np.iscomplexobj(c):
            err("ExpCovariance حقیقی است (double)")
        c = np.asarray(c, dtype=float)
        diag = np.diag(c).copy()
        if np.any(diag < 0):
            # Gholam: قطر منفی یعنی ورودی کوواریانس نیست؛ حدس
            # رفتار MATLAB نمی‌زنیم، خطای نام‌دار می‌دهیم
            err("قطر ExpCovariance منفی است؛ ماتریس کوواریانس نیست")
        # Gholam: همان دو فرمول مستند، بی‌بریدن و بی‌چک تقارن؛
        # واریانس صفر طبق فرمول NaN می‌سازد (0/0)
        sigma = np.sqrt(diag)
        with np.errstate(divide="ignore", invalid="ignore"):
            corr = c / np.outer(sigma, sigma)
        return multi_out(it, [sigma.reshape(1, -1), corr])

    return {"cov2corr": (
        cov2corr,
        "[ExpSigma,ExpCorrC] = cov2corr(ExpCovariance)\n"
        "ماتریس کوواریانس n-by-n را به انحراف معیارها و ضرایب "
        "همبستگی تبدیل می‌کند: ExpSigma بردار سطری 1-by-n با "
        "ExpSigma(i)=sqrt(ExpCovariance(i,i)) و ExpCorrC ماتریس "
        "n-by-n با ExpCorrC(i,j)=ExpCovariance(i,j)/"
        "(ExpSigma(i)*ExpSigma(j)) است؛ یک یعنی همبستگی کامل، "
        "صفر یعنی ناهمبسته و منفی یک یعنی پادهمبستگی کامل. با یک "
        "خروجی فقط ExpSigma برمی‌گردد. تقارن و نیمه‌معین‌مثبت "
        "بودن چک نمی‌شود و فرمول همان‌طور که مستند است اعمال "
        "می‌شود؛ واریانس صفر طبق فرمول NaN می‌سازد و قطر منفی "
        "خطای نام‌دار می‌دهد.\n"
        "مثال: [s,r] = cov2corr([0.25 -0.5; -0.5 4])  % "
        "s = [0.5 2], r = [1 -0.5; -0.5 1]",
        (1, 2), cat)}
