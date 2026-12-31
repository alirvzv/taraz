"""گام ۳۷۴ — نام‌های نبودهٔ خانوادهٔ ورودی/خروجی فایل متنی (Lane 2).

شاهد (fuzz374_scratch.py، سه بذر 374374 و 2718 و 42): فازینگ
دیفرانسیلی خانوادهٔ فایل متنی در برابر معنای Python و قرارداد
مستند MathWorks؛ هجده نام مستند غایب همین‌جا ساخته شدند:
fileread و fscanf و textscan و readlines و writelines و
readvars و copyfile و movefile و fileattrib و type و importdata
و dlmread و dlmwrite و csvread و csvwrite و setenv و
detectImportOptions و delimitedTextImportOptions. نقص‌های هستهٔ
مانده در fuzz374-fa.md فهرست‌اند و این ماژول نام موجود را
override نمی‌کند (ثبت ext_fuzz اجازهٔ override ندارد).

ماندهٔ صادقانه: گزینه‌های وارداتی detectImportOptions و
delimitedTextImportOptions شیء واقعی متلب نیستند؛ struct با
همان نام فیلدهای اصلی‌اند (VariableNames و VariableTypes و
Delimiter و NumVariables و DataLines) و readmatrix/readtable
آن‌ها را نمی‌خورند. fscanf برای قالب آمیختهٔ عددی و %s/%c
خروجی کاراکتریِ چسبیده می‌دهد. dlmwrite و csvwrite دقت
پیش‌فرض مستند پنج رقم معنادار را دارند.
"""
import os
import re
import shutil
import stat as _stat


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    StructArray = H["StructArray"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    empty_array = H["empty_array"]
    logical_scalar = H["logical_scalar"]

    def err(name, msg):
        raise EvalError("%s: %s" % (name, msg))

    def scalar_of(name, v):
        a = np.asarray(v, dtype=float).ravel()
        if a.size != 1:
            err(name, "اسکالر عددی می‌خواهد")
        return float(a[0])

    def path_of(name, v):
        t = text_of(v)
        if t is None or t == "":
            err(name, "نام فایل متنی می‌خواهد")
        return t

    def read_text(name, path):
        if os.path.isdir(path):
            err(name, "پوشه خوانده نمی‌شود: %s" % path)
        try:
            with open(path, "rb") as f:
                raw = f.read()
        except OSError as e:
            err(name, "فایل پیدا نشد: %s (%s)"
                % (path, e.strerror or e))
        return raw.decode("utf-8", errors="replace")

    def options(name, args, allowed):
        opts = {}
        if len(args) % 2:
            err(name, "گزینه‌ها جفت نام و مقدارند")
        for i in range(0, len(args), 2):
            key = text_of(args[i])
            if key is None or key.lower() not in allowed:
                err(name, "گزینهٔ ناشناخته %r" % (key,))
            opts[key.lower()] = args[i + 1]
        return opts

    def truthy(v):
        if isinstance(v, np.ndarray):
            return bool(np.asarray(v).ravel()[0])
        return bool(v)

    # ---------- delimited-table parsing (shared) ----------
    def detect_delim(lines):
        for cand in (",", ";", "\t", "|"):
            if any(cand in ln for ln in lines if ln.strip()):
                return cand
        return None

    def split_rows(text, delim):
        rows = []
        for ln in text.splitlines():
            if ln.strip() == "":
                continue
            if delim is None:
                rows.append(ln.split())
            else:
                rows.append([c.strip() for c in ln.split(delim)])
        return rows

    def is_num(tok):
        try:
            float(tok)
            return True
        except (TypeError, ValueError):
            return False

    def parse_table(name, path, delim=None, header_lines=None):
        """Return (names or None, columns) where each column is a
        float ndarray column or a list of str."""
        text = read_text(name, path)
        lines = text.splitlines()
        if delim is None:
            delim = detect_delim(lines)
        rows = split_rows(text, delim)
        if not rows:
            return None, [], delim
        width = max(len(r) for r in rows)
        rows = [r + [""] * (width - len(r)) for r in rows]
        if header_lines is None:
            header = any(not is_num(t) for t in rows[0]) and \
                (len(rows) == 1 or
                 any(is_num(t) for t in rows[1]))
            header_lines = 1 if header else 0
        names = rows[0] if header_lines else None
        data = rows[header_lines:]
        cols = []
        for j in range(width):
            toks = [r[j] for r in data]
            if all(is_num(t) or t == "" for t in toks):
                cols.append(np.array(
                    [[float(t) if t != "" else float("nan")]
                     for t in toks], dtype=float)
                    if toks else np.zeros((0, 1)))
            else:
                cols.append(toks)
        return names, cols, delim

    def numeric_matrix(name, path, delim):
        text = read_text(name, path)
        if delim is None:
            delim = detect_delim(text.splitlines())
        rows = split_rows(text, delim)
        if not rows:
            return np.zeros((0, 0))
        width = max(len(r) for r in rows)
        out = np.zeros((len(rows), width))
        for i, r in enumerate(rows):
            for j, tok in enumerate(r):
                if tok == "":
                    out[i, j] = 0.0
                elif is_num(tok):
                    out[i, j] = float(tok)
                else:
                    err(name, "دادهٔ غیرعددی %r در سطر %d"
                        % (tok, i + 1))
        return out

    # ---------- fileread / type ----------
    def fileread(it, args):
        if not 1 <= len(args) <= 2:
            err("fileread", "fileread(filename)")
        return read_text("fileread", path_of("fileread", args[0]))

    def type_builtin(it, args):
        if len(args) != 1:
            err("type", "type(filename)")
        text = read_text("type", path_of("type", args[0]))
        for ln in text.splitlines():
            it.output.append(ln)
        return empty_array()

    # ---------- readlines / writelines ----------
    def readlines(it, args):
        if not args:
            err("readlines", "readlines(filename)")
        path = path_of("readlines", args[0])
        opts = options("readlines", args[1:],
                       {"emptylinerule", "whitespacerule",
                        "encoding"})
        empty_rule = text_of(opts.get("emptylinerule", "skip"))
        ws_rule = text_of(opts.get("whitespacerule", "trim"))
        if empty_rule not in ("skip", "read"):
            err("readlines", "EmptyLineRule 'skip' یا 'read' است")
        if ws_rule not in ("trim", "preserve"):
            err("readlines",
                "WhitespaceRule 'trim' یا 'preserve' است")
        lines = read_text("readlines", path).splitlines()
        if ws_rule == "trim":
            lines = [ln.strip() for ln in lines]
        if empty_rule == "skip":
            lines = [ln for ln in lines if ln != ""]
        return StringArray([[ln] for ln in lines])

    def writelines(it, args):
        if len(args) < 2:
            err("writelines", "writelines(lines, filename)")
        lines = []
        v = args[0]
        if isinstance(v, StringArray):
            lines = [x for row in v.data for x in row
                     if x is not None]
        elif isinstance(v, CellArray):
            for row in v.data:
                for x in row:
                    t = text_of(x)
                    if t is None:
                        err("writelines", "سلول‌ها متن‌اند")
                    lines.append(t)
        elif text_of(v) is not None:
            lines = [text_of(v)]
        else:
            err("writelines", "خط‌ها رشته یا سلول رشته‌اند")
        path = path_of("writelines", args[1])
        opts = options("writelines", args[2:],
                       {"writemode", "lineending", "encoding"})
        mode = text_of(opts.get("writemode", "overwrite"))
        if mode not in ("overwrite", "append"):
            err("writelines",
                "WriteMode 'overwrite' یا 'append' است")
        try:
            with open(path, "a" if mode == "append" else "w",
                      newline="") as f:
                for ln in lines:
                    f.write(ln + "\n")
        except OSError as e:
            err("writelines", "نوشتن نشد: %s (%s)"
                % (path, e.strerror or e))
        return empty_array()

    # ---------- fscanf ----------
    _CONV = re.compile(r"%(\*)?(\d*)([diuxXofeEgGsc%])")

    def parse_format(name, fmt):
        """Tokens: ('ws',) ('lit',ch) ('conv',suppress,width,kind)"""
        toks, i = [], 0
        while i < len(fmt):
            ch = fmt[i]
            if ch.isspace():
                toks.append(("ws",))
                while i < len(fmt) and fmt[i].isspace():
                    i += 1
            elif ch == "%":
                m = _CONV.match(fmt, i)
                if not m:
                    err(name, "مشخصهٔ قالب نامعتبر در %r"
                        % fmt[i:i + 4])
                suppress, width, kind = m.groups()
                if kind == "%":
                    toks.append(("lit", "%"))
                else:
                    toks.append(("conv", bool(suppress),
                                 int(width) if width else None,
                                 kind))
                i = m.end()
            else:
                toks.append(("lit", ch))
                i += 1
        return toks

    _NUM_PAT = {
        "d": r"[+-]?\d+", "i": r"[+-]?(?:0[xX][0-9a-fA-F]+|\d+)",
        "u": r"\+?\d+", "x": r"(?:0[xX])?[0-9a-fA-F]+",
        "X": r"(?:0[xX])?[0-9a-fA-F]+", "o": r"[0-7]+",
        "f": r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?",
        "e": r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?",
        "E": r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?",
        "g": r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?",
        "G": r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?",
    }

    def scan_once(toks, text, pos):
        """One format cycle.  Returns (values, newpos, ok) where
        values are (kind, value); ok False if a conversion failed
        before assigning anything in this cycle."""
        vals = []
        for tok in toks:
            if tok[0] == "ws":
                while pos < len(text) and text[pos].isspace():
                    pos += 1
            elif tok[0] == "lit":
                if pos < len(text) and text[pos] == tok[1]:
                    pos += 1
                else:
                    return vals, pos, bool(vals)
            else:
                _, suppress, width, kind = tok
                if kind == "c":
                    w = width or 1
                    chunk = text[pos:pos + w]
                    if not chunk:
                        return vals, pos, bool(vals)
                    pos += len(chunk)
                    if not suppress:
                        vals.append(("c", chunk))
                    continue
                start = pos
                while pos < len(text) and text[pos].isspace():
                    pos += 1
                if kind == "s":
                    m = re.match(r"\S+", text[pos:pos + width]
                                 if width else text[pos:])
                    if not m:
                        return vals, start, bool(vals)
                    pos += m.end()
                    if not suppress:
                        vals.append(("s", m.group(0)))
                    continue
                seg = text[pos:pos + width] if width else text[pos:]
                m = re.match(_NUM_PAT[kind], seg)
                if not m:
                    return vals, start, bool(vals)
                raw = m.group(0)
                pos += m.end()
                if suppress:
                    continue
                if kind in "di":
                    vals.append(("n", float(int(raw, 0))))
                elif kind == "u":
                    vals.append(("n", float(int(raw))))
                elif kind in "xX":
                    vals.append(("n", float(int(raw, 16))))
                elif kind == "o":
                    vals.append(("n", float(int(raw, 8))))
                else:
                    vals.append(("n", float(raw)))
        return vals, pos, True

    def handle_of(name, it, v):
        fid = int(scalar_of(name, v))
        handle = getattr(it, "_files", {}).get(fid)
        if handle is None:
            err(name, "شناسهٔ فایل %d باز نیست" % fid)
        return handle

    def fscanf(it, args):
        if len(args) < 2:
            err("fscanf", "fscanf(fileID, formatSpec)")
        handle = handle_of("fscanf", it, args[0])
        fmt = text_of(args[1])
        if fmt is None:
            err("fscanf", "قالب متن است")
        toks = parse_format("fscanf", fmt)
        size = None
        if len(args) > 2:
            size = [float(x) for x in
                    np.asarray(args[2], dtype=float).ravel()]
        start = handle.tell()
        text = handle.read().decode("utf-8", errors="replace")
        if size is None:
            limit, shape = None, None
        elif len(size) == 1:
            limit = None if math_isinf(size[0]) else int(size[0])
            shape = None
        elif len(size) == 2:
            m, n = size
            if math_isinf(m) and math_isinf(n):
                err("fscanf", "sizeA [m n] با هر دو Inf نمی‌شود")
            limit = None if (math_isinf(m) or math_isinf(n)) \
                else int(m * n)
            shape = (m, n)
        else:
            err("fscanf", "sizeA اسکالر یا [m n] است")
        vals, pos = [], 0
        while limit is None or len(vals) < limit:
            got, pos, ok = scan_once(toks, text, pos)
            if not got:
                break
            vals.extend(got)
            if not ok:
                break
        if limit is not None:
            vals = vals[:limit]
        handle.seek(start + len(text[:pos].encode("utf-8")))
        char_mode = vals and all(k in "sc" for k, _ in vals)
        if char_mode:
            out = "".join(v for _, v in vals)
            return multi_out(it, [out, scalar_arr(len(out))])
        nums = [v for k, v in vals if k == "n"]
        if shape and not (math_isinf(shape[0])
                          or math_isinf(shape[1])):
            m, n = int(shape[0]), int(shape[1])
            nums = nums + [0.0] * (m * n - len(nums))
            arr = np.array(nums[:m * n]).reshape(m, n, order="F")
        elif shape and math_isinf(shape[0]):
            n = int(shape[1])
            rows = int(np.ceil(len(nums) / n)) if n else 0
            nums = nums + [0.0] * (rows * n - len(nums))
            arr = np.array(nums).reshape(rows, n, order="F") \
                if rows else np.zeros((0, n))
        elif nums:
            arr = np.array(nums).reshape(-1, 1)
        else:
            arr = empty_array()
        return multi_out(it, [arr, scalar_arr(len(nums))])

    def math_isinf(x):
        return x == float("inf") or x == float("-inf")

    def scalar_arr(x):
        return np.array([[float(x)]])

    # ---------- textscan ----------
    # Step 1326 (fuzz1320 D15): %q is a textscan-only
    # conversion (double-quoted string, quotes removed,
    # delimiter/whitespace inside quotes kept), so it gets
    # its own conversion regex; fscanf's _CONV is unchanged.
    _CONV_Q = re.compile(r"%(\*)?(\d*)([diuxXofeEgGscq%])")

    def textscan(it, args):
        if len(args) < 2:
            err("textscan", "textscan(fileID, formatSpec)")
        fmt = text_of(args[1])
        if fmt is None:
            err("textscan", "قالب متن است")
        # غلام: گام ۱۴۱۲ (X12) قالب به آیتم‌های مشخصه/لفظی شکسته
        # می‌شود تا متن لفظی قالب با ورودی خوانده شود و پهنای %Nq
        # نگه داشته شود؛ پیش‌تر هر لفظی خطا بود و پهنا دور ریخته
        # می‌شد.
        items, specs, i = [], [], 0
        while i < len(fmt):
            if fmt[i] == "%":
                m = _CONV_Q.match(fmt, i)
                if m is None:
                    err("textscan", "مشخصهٔ قالب نامعتبر است")
                suppress, width, kind = m.groups()
                if kind == "%":
                    items.append(("lit", "%"))
                else:
                    if kind not in "fdeEgGdiuxXsqc":
                        err("textscan",
                            "مشخصهٔ %%s پشتیبانی نمی‌شود" % kind)
                    items.append(("spec", len(specs)))
                    specs.append((bool(suppress),
                                  int(width) if width else 0, kind))
                i = m.end()
            else:
                j = fmt.find("%", i)
                j = len(fmt) if j < 0 else j
                items.append(("lit", fmt[i:j]))
                i = j
        if not specs:
            err("textscan", "قالب فقط مشخصه‌های %%f و %%d و %%s "
                            "و مانند آن است")
        args = list(args)
        n_rep = None
        if len(args) > 2 and text_of(args[2]) is None:
            n_rep = int(scalar_of("textscan", args.pop(2)))
        opts = options("textscan", args[2:],
                       {"delimiter", "headerlines",
                        "collectoutput", "emptyvalue",
                        "treatasempty", "whitespace",
                        "returnonerror", "endofline",
                        "texttype", "multipledelimsasone"})
        delim = text_of(opts.get("delimiter")) \
            if "delimiter" in opts else None
        header = int(scalar_of("textscan", opts["headerlines"])) \
            if "headerlines" in opts else 0
        empty_val = scalar_of("textscan", opts["emptyvalue"]) \
            if "emptyvalue" in opts else float("nan")
        # غلام: گام ۱۴۱۲ گزینه‌های مستند TextType و
        # MultipleDelimsAsOne؛ پیش‌تر «گزینهٔ ناشناخته» بودند.
        text_type = text_of(opts.get("texttype")) \
            if "texttype" in opts else "char"
        if text_type is None or \
                text_type.lower() not in ("char", "string"):
            err("textscan", "TextType یا 'char' است یا 'string'")
        text_type = text_type.lower()
        multi_delim = truthy(opts["multipledelimsasone"]) \
            if "multipledelimsasone" in opts else False

        handle = None
        if text_of(args[0]) is not None:
            text = text_of(args[0])
        elif isinstance(args[0], StringArray):
            text = args[0].data[0][0]
        else:
            handle = handle_of("textscan", it, args[0])
            start = handle.tell()
            text = handle.read().decode("utf-8", errors="replace")

        # غلام: گام ۱۴۱۲ اسکنر ترتیبی روی متن خام، به جای توکنایزر
        # قبلی: "" جفتی داخل %q یکی می‌شود، جداکنندهٔ تکراری میدان
        # تهی می‌دهد (مگر MultipleDelimsAsOne)، لفظی قالب باید
        # بخواند، %Nq روی متن بی‌نقل‌قول سقف نویسه است و موقعیت
        # خواندن برای خروجی دوم نگه داشته می‌شود. پهنای %Nq روی
        # متن نقل‌قولی نامطمئن اوراکل است (O10) و نادیده می‌ماند.
        n = len(text)
        pos = 0
        for _ in range(header):
            nl = text.find("\n", pos)
            pos = n if nl < 0 else nl + 1
        delim_set = set(delim) if delim else set()
        cols = [[] for _ in specs]
        started = False

        def skip_ws(p):
            while p < n and text[p].isspace():
                p += 1
            return p

        records_done = 0
        while n_rep is None or records_done < n_rep:
            peek = skip_ws(pos)
            if peek >= n:
                pos = peek
                break
            rec, stop = [], False
            for idx, (tag, val) in enumerate(items):
                if tag == "lit":
                    pos = skip_ws(pos)
                    if val.isspace():
                        continue
                    if text.startswith(val, pos):
                        pos += len(val)
                    else:
                        stop = True
                        break
                    continue
                _sup, width, kind = specs[val]
                if delim_set:
                    pos = skip_ws(pos)
                    if multi_delim:
                        while pos < n and (text[pos] in delim_set
                                           or text[pos].isspace()):
                            pos += 1
                    elif started and pos < n \
                            and text[pos] in delim_set:
                        pos += 1
                        pos = skip_ws(pos)
                else:
                    pos = skip_ws(pos)
                if pos >= n:
                    rec.append(None)
                    continue
                if delim_set and not multi_delim \
                        and text[pos] in delim_set:
                    rec.append("")
                    started = True
                    continue
                if kind == "q" and text[pos] == '"':
                    pos += 1
                    buf = []
                    while pos < n:
                        ch = text[pos]
                        if ch == '"':
                            if pos + 1 < n and text[pos + 1] == '"':
                                buf.append('"')
                                pos += 2
                                continue
                            pos += 1
                            break
                        buf.append(ch)
                        pos += 1
                    rec.append("".join(buf))
                else:
                    # غلام: نویسهٔ آغاز لفظی بعدی هم پایان میدان
                    # است تا '%d,%d' روی '1,2' درست خوانده شود.
                    stop_chars = set(delim_set)
                    if idx + 1 < len(items) \
                            and items[idx + 1][0] == "lit" \
                            and not items[idx + 1][1].isspace():
                        stop_chars.add(items[idx + 1][1][0])
                    fstart = pos
                    while pos < n and not text[pos].isspace() \
                            and text[pos] not in stop_chars:
                        pos += 1
                        if width and kind in "qs" \
                                and pos - fstart >= width:
                            break
                    rec.append(text[fstart:pos])
                started = True
            if stop or all(v is None for v in rec):
                break
            for j, v in enumerate(rec):
                kind = specs[j][2]
                tok = "" if v is None else v
                if kind in "sqc":
                    cols[j].append(tok)
                elif tok == "" or not is_num(tok):
                    cols[j].append(empty_val)
                else:
                    cols[j].append(float(tok))
            records_done += 1
        if handle is not None:
            handle.seek(start + len(text[:pos].encode("utf-8")))
        out, j = [], 0
        collect = truthy(opts.get("collectoutput", False))
        while j < len(specs):
            suppress, _w, kind = specs[j]
            if suppress:
                j += 1
                continue
            if collect and kind not in "sqc":
                k = j
                group = []
                while k < len(specs) and not specs[k][0] \
                        and specs[k][2] not in "sqc":
                    group.append(cols[k])
                    k += 1
                out.append(np.array(group, dtype=float).T
                           if group and group[0]
                           else np.zeros((0, len(group))))
                j = k
            elif kind in "sqc":
                # غلام: گام ۱۴۱۲ با TextType رشته‌ای ستون متنی
                # آرایهٔ رشته‌ای است، وگرنه سلول‌رشته‌ای.
                if text_type == "string":
                    out.append(StringArray([[t] for t in cols[j]]))
                else:
                    out.append(CellArray([[t] for t in cols[j]]))
                j += 1
            else:
                out.append(np.array(cols[j], dtype=float)
                           .reshape(-1, 1) if cols[j]
                           else np.zeros((0, 1)))
                j += 1
        # غلام: گام ۱۴۱۲ خروجی دوم موقعیت (نویسهٔ خوانده‌شده) است.
        return multi_out(it, [CellArray([out]), scalar_arr(pos)])

    # ---------- readvars / importdata / options ----------
    def readvars(it, args):
        if not args:
            err("readvars", "readvars(filename)")
        path = path_of("readvars", args[0])
        opts = options("readvars", args[1:],
                       {"delimiter", "numheaderlines", "range",
                        "sheet", "readvariablenames"})
        delim = text_of(opts.get("delimiter")) \
            if "delimiter" in opts else None
        header = int(scalar_of("readvars",
                               opts["numheaderlines"])) \
            if "numheaderlines" in opts else None
        _names, cols, _d = parse_table("readvars", path, delim,
                                       header)
        outs = [c if isinstance(c, np.ndarray)
                else StringArray([[t] for t in c]) for c in cols]
        if not outs:
            err("readvars", "ستونی در فایل نیست")
        return multi_out(it, outs)

    def importdata(it, args):
        if not args:
            err("importdata", "importdata(filename)")
        path = path_of("importdata", args[0])
        delim = text_of(args[1]) if len(args) > 1 else None
        header = int(scalar_of("importdata", args[2])) \
            if len(args) > 2 else None
        names, cols, _d = parse_table("importdata", path, delim,
                                      header)
        if names is None and all(isinstance(c, np.ndarray)
                                 for c in cols):
            if not cols:
                return empty_array()
            return np.hstack(cols)
        data_cols = [c for c in cols if isinstance(c, np.ndarray)]
        data = np.hstack(data_cols) if data_cols else empty_array()
        fields = ["data", "textdata", "colheaders"]
        row = {"data": data,
               "textdata": CellArray([names]) if names
               else CellArray([[]]),
               "colheaders": CellArray([names]) if names
               else CellArray([[]])}
        return StructArray(fields, [[row]])

    def options_struct(names, types, delim, nvars, data_lines):
        fields = ["VariableNames", "VariableTypes", "Delimiter",
                  "NumVariables", "DataLines", "Encoding"]
        row = {"VariableNames": CellArray([names]),
               "VariableTypes": CellArray([types]),
               "Delimiter": CellArray([[delim]]),
               "NumVariables": scalar_arr(nvars),
               "DataLines": np.array([data_lines], dtype=float),
               "Encoding": "UTF-8"}
        return StructArray(fields, [[row]])

    def detect_import_options(it, args):
        if not args:
            err("detectImportOptions",
                "detectImportOptions(filename)")
        path = path_of("detectImportOptions", args[0])
        names, cols, delim = parse_table("detectImportOptions",
                                         path)
        if names is None:
            names = ["Var%d" % (j + 1) for j in range(len(cols))]
            start = 1.0
        else:
            start = 2.0
        types = ["double" if isinstance(c, np.ndarray) else "char"
                 for c in cols]
        return options_struct(names, types, delim or ",",
                              len(cols), [start, float("inf")])

    def delimited_options(it, args):
        opts = options("delimitedTextImportOptions", args,
                       {"numvariables", "delimiter",
                        "variablenames", "variabletypes",
                        "datalines", "encoding", "whitespace",
                        "emptylineRule".lower()})
        nvars = int(scalar_of("delimitedTextImportOptions",
                              opts["numvariables"])) \
            if "numvariables" in opts else 0
        delim = text_of(opts.get("delimiter", ","))
        names = ["Var%d" % (j + 1) for j in range(nvars)]
        if "variablenames" in opts and \
                isinstance(opts["variablenames"], CellArray):
            names = [text_of(x) for row
                     in opts["variablenames"].data for x in row]
            nvars = len(names)
        types = ["double"] * nvars
        return options_struct(names, types, delim, nvars,
                              [1.0, float("inf")])

    # ---------- dlmread/dlmwrite/csvread/csvwrite ----------
    def delim_of(v, default=","):
        t = text_of(v)
        if t is None:
            return default
        return {"\\t": "\t", "tab": "\t"}.get(t, t)

    def dlmread(it, args):
        if not args:
            err("dlmread", "dlmread(filename, delimiter)")
        path = path_of("dlmread", args[0])
        delim = delim_of(args[1]) if len(args) > 1 else None
        A = numeric_matrix("dlmread", path, delim)
        rest = args[2:]
        if len(rest) == 1:
            r = [int(x) for x in
                 np.asarray(rest[0], dtype=float).ravel()]
            if len(r) != 4 or min(r) < 0:
                err("dlmread", "محدوده [R1 C1 R2 C2] صفرمبنا است")
            return A[r[0]:r[2] + 1, r[1]:r[3] + 1]
        if len(rest) == 2:
            r1 = int(scalar_of("dlmread", rest[0]))
            c1 = int(scalar_of("dlmread", rest[1]))
            if r1 < 0 or c1 < 0:
                err("dlmread", "آفست R1 و C1 صفرمبنا و نامنفی است")
            return A[r1:, c1:]
        if rest:
            err("dlmread", "dlmread(filename, delimiter, R1, C1)")
        return A

    def csvread(it, args):
        if not args:
            err("csvread", "csvread(filename)")
        path = path_of("csvread", args[0])
        A = numeric_matrix("csvread", path, ",")
        if len(args) >= 3:
            r1 = int(scalar_of("csvread", args[1]))
            c1 = int(scalar_of("csvread", args[2]))
            if r1 < 0 or c1 < 0:
                err("csvread", "آفست R و C صفرمبنا و نامنفی است")
            if len(args) > 3:
                r = [int(x) for x in
                     np.asarray(args[3], dtype=float).ravel()]
                return A[r[0]:r[2] + 1, r[1]:r[3] + 1]
            return A[r1:, c1:]
        return A

    def write_matrix(name, path, A, delim, precision, append,
                     roffset=0, coffset=0):
        if precision is None:
            fmt = "%.5g"
        elif isinstance(precision, str):
            fmt = precision
        else:
            fmt = "%%.%dg" % int(precision)
        lines = []
        for _ in range(roffset):
            lines.append(delim.join([""] * (coffset + A.shape[1])))
        for row in A:
            cells = [""] * coffset + [fmt % x for x in row]
            lines.append(delim.join(cells))
        try:
            with open(path, "a" if append else "w",
                      newline="") as f:
                for ln in lines:
                    f.write(ln + "\n")
        except OSError as e:
            err(name, "نوشتن نشد: %s (%s)"
                % (path, e.strerror or e))
        return empty_array()

    def dlmwrite(it, args):
        if len(args) < 2:
            err("dlmwrite", "dlmwrite(filename, M)")
        path = path_of("dlmwrite", args[0])
        A = np.asarray(args[1], dtype=float)
        if A.ndim < 2:
            A = A.reshape(1, -1)
        delim, precision, append = ",", None, False
        roffset = coffset = 0
        rest = list(args[2:])
        if rest and text_of(rest[0]) is not None and \
                text_of(rest[0]) != "-append" and \
                text_of(rest[0]).lower() not in (
                    "delimiter", "precision", "roffset",
                    "coffset", "newline"):
            delim = delim_of(rest.pop(0))
            if len(rest) >= 2 and text_of(rest[0]) is None:
                roffset = int(scalar_of("dlmwrite", rest.pop(0)))
                coffset = int(scalar_of("dlmwrite", rest.pop(0)))
        i = 0
        while i < len(rest):
            key = text_of(rest[i])
            if key == "-append":
                append = True
                i += 1
            elif key is not None and key.lower() in (
                    "delimiter", "precision", "roffset",
                    "coffset", "newline") and i + 1 < len(rest):
                val = rest[i + 1]
                k = key.lower()
                if k == "delimiter":
                    delim = delim_of(val)
                elif k == "precision":
                    precision = text_of(val) if \
                        text_of(val) is not None else \
                        scalar_of("dlmwrite", val)
                elif k == "roffset":
                    roffset = int(scalar_of("dlmwrite", val))
                elif k == "coffset":
                    coffset = int(scalar_of("dlmwrite", val))
                i += 2
            else:
                err("dlmwrite", "گزینهٔ ناشناخته %r" % (key,))
        return write_matrix("dlmwrite", path, A, delim, precision,
                            append, roffset, coffset)

    def csvwrite(it, args):
        if len(args) < 2:
            err("csvwrite", "csvwrite(filename, M)")
        path = path_of("csvwrite", args[0])
        A = np.asarray(args[1], dtype=float)
        if A.ndim < 2:
            A = A.reshape(1, -1)
        roffset = int(scalar_of("csvwrite", args[2])) \
            if len(args) > 2 else 0
        coffset = int(scalar_of("csvwrite", args[3])) \
            if len(args) > 3 else 0
        return write_matrix("csvwrite", path, A, ",", None, False,
                            roffset, coffset)

    # ---------- copyfile/movefile/fileattrib/setenv ----------
    def copy_move(name, it, args, move):
        if len(args) < 2:
            err(name, "%s(source, destination)" % name)
        src = path_of(name, args[0])
        dst = path_of(name, args[1])
        if os.path.isdir(dst):
            dst = os.path.join(dst, os.path.basename(
                src.rstrip("/")))
        try:
            if move:
                shutil.move(src, dst)
            elif os.path.isdir(src):
                shutil.copytree(src, dst)
            else:
                shutil.copy2(src, dst)
        except (OSError, shutil.Error) as e:
            return multi_out(it, [logical_scalar(False),
                                  str(e), ""])
        return multi_out(it, [logical_scalar(True), "", ""])

    def copyfile(it, args):
        return copy_move("copyfile", it, args, move=False)

    def movefile(it, args):
        return copy_move("movefile", it, args, move=True)

    def fileattrib(it, args):
        if len(args) != 1:
            err("fileattrib", "fileattrib(filename)")
        path = path_of("fileattrib", args[0])
        try:
            st = os.stat(path)
        except OSError:
            return multi_out(it, [logical_scalar(False),
                                  empty_array(), ""])
        mode = st.st_mode
        fields = ["Name", "archive", "system", "hidden",
                  "directory", "UserRead", "UserWrite",
                  "UserExecute", "GroupRead", "GroupWrite",
                  "GroupExecute", "OtherRead", "OtherWrite",
                  "OtherExecute"]
        bits = [_stat.S_IRUSR, _stat.S_IWUSR, _stat.S_IXUSR,
                _stat.S_IRGRP, _stat.S_IWGRP, _stat.S_IXGRP,
                _stat.S_IROTH, _stat.S_IWOTH, _stat.S_IXOTH]
        row = {"Name": os.path.abspath(path),
               "archive": logical_scalar(False),
               "system": logical_scalar(False),
               "hidden": logical_scalar(
                   os.path.basename(path).startswith(".")),
               "directory": logical_scalar(os.path.isdir(path))}
        for f, b in zip(fields[5:], bits):
            row[f] = logical_scalar(bool(mode & b))
        return multi_out(it, [logical_scalar(True),
                              StructArray(fields, [[row]]), ""])

    def setenv_builtin(it, args):
        if len(args) != 2:
            err("setenv", "setenv(name, value)")
        name = path_of("setenv", args[0])
        value = text_of(args[1])
        if value is None:
            err("setenv", "مقدار متن است")
        old = os.environ.get(name, "")
        os.environ[name] = value
        return old

    S = {}

    def add(name, fn, help_text, arity):
        S[name] = (fn, help_text, arity, "فایل و زمان")

    add("fileread", fileread,
        "text = fileread(filename)\nهمهٔ فایل را یک بردار کاراکتر "
        "", (1, 1))
    add("fscanf", fscanf,
        "A = fscanf(fileID, formatSpec)  یا  [A, count] = "
        "fscanf(fileID, formatSpec, sizeA)\nخواندن قالب‌دار از "
        "فایل؛ قالب تکرار و sizeA ستون‌محور پر می‌شود.\n"
        "", (-1, 2))
    add("textscan", textscan,
        "C = textscan(fileID, formatSpec)  یا  [C, position] = "
        "textscan(...)\nخواندن ستونی قالب‌دار؛ هر مشخصه یک سلول "
        "می‌شود و گزینه‌های Delimiter و HeaderLines و "
        "CollectOutput و TextType و MultipleDelimsAsOne "
        "پذیرفته‌اند.\n"
        "", (-1, 2))
    add("readlines", readlines,
        "lines = readlines(filename)\nخط‌های فایل به‌صورت آرایهٔ "
        "رشتهٔ ستونی؛ خط تهی پیش‌فرض رد می‌شود.\n"
        "", (-1, 1))
    add("writelines", writelines,
        "writelines(lines, filename)\nنوشتن خط‌های رشته در فایل؛ "
        "گزینهٔ WriteMode با 'append' افزوده می‌شود.\n"
        "", (-1, 0))
    add("readvars", readvars,
        "[A, B, ...] = readvars(filename)\nهر ستون فایل جدولی یک "
        "",
        (-1, -1))
    add("copyfile", copyfile,
        "[status, msg] = copyfile(source, destination)\nکپی فایل "
        "یا پوشه؛ شکست status صفر می‌دهد نه خطا.\n"
        "", (-1, 3))
    add("movefile", movefile,
        "[status, msg] = movefile(source, destination)\nجابه‌جایی "
        "فایل یا پوشه؛ شکست status صفر می‌دهد نه خطا.\n"
        "", (-1, 3))
    add("fileattrib", fileattrib,
        "[status, values] = fileattrib(filename)\nویژگی‌های فایل "
        "در struct با فیلدهای Name و directory و UserRead و "
        "", (1, 3))
    add("type", type_builtin,
        "type(filename)\nمحتوای فایل را نمایش می‌دهد.\n"
        "", (1, 0))
    add("importdata", importdata,
        "A = importdata(filename)\nفایل عددی ماتریس می‌شود؛ فایل "
        "سربرگ‌دار struct با data و colheaders.\n"
        "", (-1, 1))
    add("dlmread", dlmread,
        "M = dlmread(filename, delimiter, R1, C1)\nخواندن ماتریس "
        "جداکننده‌دار؛ آفست‌ها صفرمبنایند.\n"
        "", (-1, 1))
    add("dlmwrite", dlmwrite,
        "dlmwrite(filename, M, delimiter)\nنوشتن ماتریس "
        "جداکننده‌دار با دقت پیش‌فرض پنج رقم معنادار؛ '-append' "
        "", (-1, 0))
    add("csvread", csvread,
        "M = csvread(filename, R, C)\nخواندن ماتریس CSV؛ آفست‌ها "
        "", (-1, 1))
    add("csvwrite", csvwrite,
        "csvwrite(filename, M, R, C)\nنوشتن ماتریس در CSV با "
        "", (-1, 0))
    add("setenv", setenv_builtin,
        "oldval = setenv(name, value)\nمتغیر محیطی را می‌نشاند و "
        "مقدار پیشین را می‌دهد.\nمثال: setenv('MODE', 'fast')",
        (2, 1))
    add("detectImportOptions", detect_import_options,
        "opts = detectImportOptions(filename)\nگزینه‌های واردات "
        "شناسایی‌شده: VariableNames و Delimiter و مانند آن "
        "(در تراز struct است).\n"
        "", (-1, 1))
    add("delimitedTextImportOptions", delimited_options,
        "opts = delimitedTextImportOptions('NumVariables', n)\n"
        "گزینه‌های واردات متن جداکننده‌دار (در تراز struct "
        "است).\nمثال: delimitedTextImportOptions("
        "'NumVariables', 3, 'Delimiter', ';')", (-1, 1))
    return S
