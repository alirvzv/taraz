"""Step 1435 (speed lane): prepared struct-field read
``out = s.field;`` -- one lean ``_exec_body`` wrapper for
the single-statement body plus one ``_exec`` seat above
step 1428 (load order by basename) for every other body
shape, both taking the same form with the same guards.

Why, measured before any change at HEAD step1432
(batch medians, process_time, loadavg ~0.9-1.3 on 4
cores): the competitor step-1430 form ``out=s.a;``
(scalar field) costs 3.13-3.22 us per repeated
``run()``, 46x a Python dict read -- but profiling
shows it never reaches the ``_exec`` seat stack: core
``_exec_body``'s scalar-assign fast path takes it via
``_simple_scalar_value`` (1.21-1.26 us of the total:
isinstance + ``StructArray.size``/``shape`` properties
+ field-list scan + dtype checks + ``item()``), plus
``run()`` ~0.58 us, the ``_exec_body`` loop/debug
checks ~0.85 us and the fresh 1x1 allocation
0.34-0.37 us. A seat on ``_exec`` alone therefore
cannot touch the scalar form at all. The non-scalar
forms are far worse: ``out=s.b;`` (1x16 field) and
``out=s.name;`` (char field) cost 25.3-25.8 us,
because ``_simple_scalar_value`` returns None and the
statement traverses the whole ~20-seat ``_exec`` stack
before core ``eval``/``_field_value`` reads the dict.
In a ``for`` loop the scalar form already runs core
``_exec_for``'s one-statement fast path / JIT
(2.08 us/iter measured, unchanged by this module);
the vector form in a loop costs 32.4 us/iter.

How: the wrapper intercepts only a one-statement body
whose statement is ``assign`` with a static ``field``
rhs rooted at a plain variable, and only when no
breakpoint/debug/echo state is armed (the checks core
``_exec_body`` itself runs first); inside a function
frame it replicates core's frame-line update, then
takes the read or delegates the whole body untouched.
The ``_exec`` seat takes the same form in multi-
statement bodies (and any direct ``_exec`` entry),
delegating everything else to step 1428's stack. The
take logic is inlined in both places so no helper call
sits on the hot path; the guard test differentials
both entry points. The wrapper also dispatches a
one-statement ``out=sum/mean/fft(...);`` body straight
to the predecessor ``_exec`` stack: those call forms
always miss ``_simple_scalar_value`` (the names are
builtins), so core ``_exec_body`` would only run its
loop/debug checks and call ``_exec`` inside its error
wrap -- the wrapper replicates the debug/frame-line
checks and the error wrap exactly and skips the loop,
which pays the wrapper's tax on the regression-control
forms instead of adding to them (measured sum/mean/
fft16 ~0.66-0.69 us faster, not slower). Every other
body pays the wrapper call plus a length/kind check
(~0.14-0.18 us on a delegated single-statement assign
such as ``acc=acc+1;``, measured; multi-statement
bodies and loop iterations through core ``_exec_for``
are flat within noise).

Exact semantics, by construction against core:
- Taken only when the base variable is resident in
  ``env`` and is exactly a ``StructArray`` (type, not
  isinstance: subclasses delegate) holding exactly one
  element (``len(data)==1 and len(data[0])==1``) and
  the field is in ``base.fields`` and present in the
  element dict. No ``.m`` shadow can apply: core
  ``_qualified_chain`` returns None for an env-resident
  root, so no file/package/class resolution exists on
  this path; a non-resident base, a dynamic field
  ``s.(expr)``, a struct array (comma-separated list /
  MultiOut), a missing field and every non-struct base
  delegate whole, so core's exact value or error
  stands. Function/class/import shadowing of the base
  name is likewise impossible once the variable is
  resident, exactly as core resolves it.
- Value: a 1x1 float64 or logical field is copied
  into a fresh 1x1 array via ``item()``, bit-for-bit
  core ``_simple_scalar_value`` + ``_scalar_value_array``
  (bool stays logical, -0/inf/NaN payloads ride
  ``item()`` exactly as core). Every other value --
  vector/matrix/complex/single/integer/char/cell/
  struct/handle -- is stored as the identical object,
  exactly as core ``_field_value`` returns
  ``values[0]`` shared. A stored ``MultiOut`` delegates
  (core assign unwraps/errors on it).
- Target: ``env[target]`` direct when the old value
  is absent or an ndarray, else ``_set_var`` -- step
  1428's pattern, so overwriting an onCleanup/handle
  target still destroys it exactly as core ``_exec``
  and core ``_exec_body``'s fast path both do. Scope
  (nested-function/global/persistent links) is honoured
  because the same ``env.get``/``env[target]=`` calls
  core uses are the ones made here; taking inside
  function frames is therefore exact, unlike the
  call-form seats below, which delegate in frames
  because name resolution differs there.
- Echo: delegated when script echo is on and the
  statement is not ``;``-suppressed, so core prints
  exactly as before. Profile: core never profiles a
  field read, so no guard is needed; the sum/mean/fft
  dispatch still lands on the seats below, which keep
  their own profile guards. ``ans`` is untouched, as
  in core assign.
- Predecessor flags keep their meaning for the forms
  they own: this module takes no sum/mean/fft itself,
  it only shortens the road to step 1428's seat, and
  with ``TARAZ_NO_SPEED1435=1`` nothing is patched.
  ``mr._speed1435_enabled`` is the A/B flag (off =
  delegate everything; the wrapper call itself remains
  until the killswitch), ``mr._speed1435_hits`` counts
  taken field reads only.

Maintenance constraint, same class as steps 1421/1428:
if core ``_exec_body``'s scalar-assign fast path, its
debug/echo checks, ``_exec``'s assign branch,
``_simple_scalar_value``'s field branch,
``_field_value``'s struct branch or ``StructArray``'s
layout changes, or a seat between 1428 and this one
grows an effect on these forms, this layer must be
re-audited. When mr.py grows its own lean struct-field
read, delete this module. mr.py is untouched.
"""

import os

ORIGINALS = {}
PATCHED = {}
ENABLED = [True]
HITS = [0]
STATE = {"status": "ready", "error": None}


def register(H):
    if os.environ.get("TARAZ_NO_SPEED1435") == "1":
        return {}
    np = H["np"]
    import mr as _mr

    interp = _mr.Interpreter
    if getattr(interp._exec, "_speed1435", False):
        return {}
    prev_exec = interp._exec
    prev_body = interp._exec_body
    ORIGINALS.update({"_exec": prev_exec,
                      "_exec_body": prev_body})

    # غلام: ارجاع‌های داغ در closure کشن؛ منطق take در هر
    # دو ورودی (wrapper تک‌جمله‌ای و صندلی _exec) اینلاین
    # تکرار شده تا فراخوان کمکی روی مسیر داغ نشینه — هر
    # تغییر گارد باید هر دو جا اعمال شه و تست هر دو رو
    # دیفرانسیل می‌گیره.
    _StructArray = _mr.StructArray
    _MultiOut = _mr.MultiOut
    _EvalError = _mr.EvalError
    _LinAlgError = np.linalg.LinAlgError
    _nd = np.ndarray
    _empty = np.empty

    def exec_body1435(self, stmts):
        # غلام: فقط بدنهٔ تک‌جمله‌ای assign با rhs فیلد
        # ایستا یا فراخوان sum/mean/fft؛ بقیه دست‌نخورده
        # به هسته. چک‌های دیباگ/اکو عین خود _exec_body
        # هسته‌ان و خط فریم عین هسته به‌روز می‌شه.
        if ENABLED[0] and len(stmts) == 1:
            st = stmts[0]
            if st[0] == "assign":
                rhs = st[2]
                rk = rhs[0]
                if rk == "field":
                    if rhs[3] or type(st[1]) is not str \
                            or self._breakpoints \
                            or self._debug_step \
                            or self._debug_step_out is not None \
                            or self._echo_on \
                            or (self._echo_results
                                and st[-1] is not True):
                        return prev_body(self, stmts)
                    if self._frames:
                        line = self._stmt_line(st)
                        if line is not None:
                            self._frames[-1]["line"] = line
                    try:
                        # غلام: take اینلاین — پایه باید
                        # struct تک‌عضوی ساکن env باشه و
                        # فیلد تو fields و دیکشنری عضوش؛
                        # وگرنه واگذاری کامل، خطا و مقدار
                        # دقیق هسته می‌ایسته. سایهٔ .m روی
                        # این مسیر وجود نداره چون ریشه
                        # ساکن envه (qualified_chain هسته
                        # None می‌ده).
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
                                            val = data[0][0][field]
                                        except (KeyError,
                                                TypeError,
                                                IndexError):
                                            val = None
                                            ok = False
                                        else:
                                            ok = True
                                        if ok and type(val) \
                                                is not _MultiOut:
                                            # غلام: اسکالر
                                            # f64/منطقی تازه
                                            # کپی می‌شه عین
                                            # هسته؛ بقیه همون
                                            # شیء مشترک
                                            # _field_value.
                                            if type(val) is _nd \
                                                    and val.shape \
                                                    == (1, 1):
                                                dt = val.dtype
                                                if dt.kind == "b":
                                                    out = _empty(
                                                        (1, 1),
                                                        dtype=bool)
                                                    out[0, 0] = \
                                                        val.item()
                                                elif dt.kind == "f" \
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
                                            old = env.get(target)
                                            if old is None \
                                                    or type(old) \
                                                    is _nd:
                                                env[target] = out
                                            else:
                                                # غلام: تخریب
                                                # onCleanup/هندل
                                                # عین هسته.
                                                self._set_var(
                                                    target, out)
                                            HITS[0] += 1
                                            return None
                    except (_EvalError, ValueError,
                            IndexError, _LinAlgError) as e:
                        # غلام: پوشش خطای _exec_body هسته
                        # عیناً؛ _wrap_error خودش raise
                        # می‌کنه.
                        self._wrap_error(e, st)
                    return prev_body(self, stmts)
                if rk == "call" and rhs[1] in (
                        "sum", "mean", "fft"):
                    # غلام: این سه نام builtinن و همیشه از
                    # _simple_scalar_value هسته رد می‌شن و
                    # به _exec می‌رسن؛ wrapper فقط حلقهٔ
                    # _exec_body رو رد می‌کنه و مستقیم به
                    # پشتهٔ صندلی ۱۴۲۸ می‌ده، با همون چک
                    # دیباگ و خط فریم و پوشش خطا. خودش
                    # هیچ sum/mean/fftای نمی‌گیره.
                    if self._breakpoints \
                            or self._debug_step \
                            or self._debug_step_out is not None \
                            or self._echo_on:
                        return prev_body(self, stmts)
                    if self._frames:
                        line = self._stmt_line(st)
                        if line is not None:
                            self._frames[-1]["line"] = line
                    try:
                        return prev_exec(self, st)
                    except (_EvalError, ValueError,
                            IndexError, _LinAlgError) as e:
                        self._wrap_error(e, st)
        return prev_body(self, stmts)

    def exec1435(self, st):
        # غلام: صندلی _exec بالای ۱۴۲۸ برای بدنه‌های
        # چندجمله‌ای و ورود مستقیم؛ همون فرم و همون
        # گاردها، بقیه واگذار به پشتهٔ پیشینی.
        if ENABLED[0] and st[0] == "assign":
            rhs = st[2]
            if rhs[0] == "field" and not rhs[3] \
                    and type(st[1]) is str \
                    and not (self._echo_results
                             and st[-1] is not True):
                # غلام: take اینلاین، عین wrapper بالا.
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
                                    val = data[0][0][field]
                                except (KeyError, TypeError,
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
                                        if dt.kind == "b":
                                            out = _empty(
                                                (1, 1), dtype=bool)
                                            out[0, 0] = val.item()
                                        elif dt.kind == "f" \
                                                and dt.itemsize == 8:
                                            out = _empty((1, 1))
                                            out[0, 0] = val.item()
                                        else:
                                            out = val
                                    else:
                                        out = val
                                    target = st[1]
                                    old = env.get(target)
                                    if old is None \
                                            or type(old) is _nd:
                                        env[target] = out
                                    else:
                                        self._set_var(target, out)
                                    HITS[0] += 1
                                    return None
        return prev_exec(self, st)

    exec1435._speed1435 = True
    exec_body1435._speed1435 = True
    PATCHED.update({"_exec": exec1435,
                    "_exec_body": exec_body1435})
    interp._exec = exec1435
    interp._exec_body = exec_body1435
    _mr._speed1435_originals = ORIGINALS
    _mr._speed1435_patched = PATCHED
    _mr._speed1435_enabled = ENABLED
    _mr._speed1435_hits = HITS
    _mr._speed1435_state = STATE
    return {}
