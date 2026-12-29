# -*- coding: utf-8 -*-
"""گام ۵۳۳ — بستن کاتالوگ D1 تا D8 هستهٔ Predictive Maintenance گام ۵۳۰.

قرارداد هر نام پیش از ساخت از صفحه‌های رسمی MathWorks خوانده شد
(فهرست در compat533-fa.md). ثبت با glob خودکار ext_*.py است و
این ماژول چون ext_compat است پس از ext_fuzz530 بار می‌شود؛
mr.py دست نخورده است. نمایش زیرین شیءها struct نشانگردار با
فیلد PmKind است، به الگوی گام‌های پیشین.

D1/D4/D5: faultBandMetrics و gearConditionMetrics ورودی جدول و
timetable و ensemble و سلول جدول‌ها و ستون نام‌دار و DataVariable
و صورت موقعیتی gear و SortBy را می‌پذیرند. صورت پین D4 گام ۵۳۰
(نام ستون روی سلول ماتریسی) در سند نیست و خطای صریح می‌گیرد.
D2: هشت نام سمت سیگنال ساخته شد: envspectrum و tsa و
tsadifference و tsaregular و tsaresidual و ordertrack و
orderspectrum و tachorpm.
D3: signalTimeFeatureExtractor و signalFrequencyFeatureExtractor
با extract و diagnosticFeatureDesigner (برنامهٔ گرافیکی؛ در تراز
شیء نشست برمی‌گرداند و GUI باز نمی‌شود، نیمه‌بستهٔ صادقانه).
D6: ورودی timetable در چهار ویژگی غیرخطی.
D7: fileEnsembleDatastore و workspaceEnsemble با read و readall
و reset و hasdata و readMember و writeMember و findIndex و
refresh و writeToLastMemberRead.
D8: مرزهای نامشخص گام ۵۳۰ همان تفسیر برچسب‌خورده ماند و در
compat533-fa.md یک‌به‌یک حکم گرفت.
"""
import math
import os


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    TableArray = H["TableArray"]
    cat = "نگهداری پیش‌بینانه"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    ORIG_CAT = {}
    for _title, _names in _mr._HELP_CATEGORIES:
        for _n in _names:
            ORIG_CAT[_n] = _title

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def num(x):
        return np.array([[float(x)]])

    # ---------- generic helpers ----------
    def arr_of(name, v, what="ورودی"):
        if text_of(v) is not None:
            err(name, f"{what} عددی باشد، نه رشته")
        a = as_array(v)
        if not isinstance(a, np.ndarray) or a.ndim != 2:
            err(name, f"{what} ماتریس عددی باشد")
        return a

    def real_arr(name, v, what="ورودی"):
        a = arr_of(name, v, what)
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(name, f"{what} حقیقی باشد")
            a = a.real
        return a.astype(float)

    def scalar(name, v, what):
        a = real_arr(name, v, what)
        if a.size != 1 or not math.isfinite(a.ravel()[0]):
            err(name, f"{what} اسکالر متناهی باشد")
        return float(a.ravel()[0])

    def pos_scalar(name, v, what):
        x = scalar(name, v, what)
        if x <= 0:
            err(name, f"{what} مثبت باشد")
        return x

    def pos_int(name, v, what):
        x = scalar(name, v, what)
        if x != int(x) or x < 1:
            err(name, f"{what} صحیح مثبت باشد")
        return int(x)

    def nonneg_int(name, v, what):
        x = scalar(name, v, what)
        if x != int(x) or x < 0:
            err(name, f"{what} صحیح نامنفی باشد")
        return int(x)

    def nv_pairs(name, args, allowed):
        if len(args) % 2:
            err(name, "آرگومان‌ها جفت نام-مقدار باشند")
        out = {}
        for i in range(0, len(args), 2):
            key = text_of(args[i])
            if key is None:
                err(name, "نام گزینه رشته باشد")
            match = next((f for f in allowed
                          if f.lower() == key.strip().lower()),
                         None)
            if match is None:
                err(name, f"گزینهٔ '{key}' مستند نیست؛ "
                    f"گزینه‌ها: {', '.join(allowed)}")
            out[match] = args[i + 1]
        return out

    def text_opt(name, opts, key, allowed, default):
        if key not in opts:
            return default
        t = text_of(opts[key])
        if t is None or t.strip().lower() not in allowed:
            err(name, f"{key} یکی از {allowed} باشد")
        return t.strip().lower()

    def logical_of(name, v, what):
        t = text_of(v)
        if t is not None:
            if t.strip().lower() in ("true", "1"):
                return True
            if t.strip().lower() in ("false", "0"):
                return False
            err(name, f"{what} منطقی باشد")
        a = real_arr(name, v, what)
        if a.size != 1:
            err(name, f"{what} منطقی اسکالر باشد")
        return bool(a.ravel()[0] != 0)

    def text_list(name, v, what):
        """str | string array | cellstr -> list of str."""
        t = text_of(v)
        if t is not None:
            return [t]
        if isinstance(v, CellArray):
            out = []
            for row in v.data:
                for cell in row:
                    ct = text_of(cell)
                    if ct is None:
                        err(name, f"{what} رشته یا سلول رشته "
                            "باشد")
                    out.append(ct)
            return out
        data = getattr(v, "data", None)
        if data is not None and type(v).__name__ == \
                "StringArray":
            return [str(c) for row in data for c in row]
        a = as_array(v)
        if isinstance(a, np.ndarray) and a.size == 0:
            return []
        err(name, f"{what} رشته یا سلول رشته باشد")

    def cell_col(items):
        return CellArray([[x] for x in items])

    def struct_of(pairs):
        return StructArray([k for k, _ in pairs],
                           [[dict(pairs)]])

    # ---------- object marker ----------
    def kind_of(v):
        if isinstance(v, StructArray) and v.shape == (1, 1):
            return v.data[0][0].get("PmKind")
        return None

    def make_obj(kind, fields):
        fields = dict(fields)
        fields["PmKind"] = kind
        return StructArray(list(fields), [[fields]])

    def fields_of(v):
        return v.data[0][0]

    CLASS_OF = {
        "fileEnsembleDatastore": "fileEnsembleDatastore",
        "workspaceEnsemble": "workspaceEnsemble",
        "signalTimeFeatureExtractor":
            "signalTimeFeatureExtractor",
        "signalFrequencyFeatureExtractor":
            "signalFrequencyFeatureExtractor",
        "diagnosticFeatureDesigner":
            "diagnosticFeatureDesigner",
    }

    # ---------- table helpers ----------
    def is_table(v):
        return isinstance(v, TableArray)

    def col_height(col):
        if isinstance(col, CellArray):
            return len(col.data)
        if isinstance(col, np.ndarray):
            return col.shape[0]
        data = getattr(col, "data", None)
        if data is not None:
            return len(data)
        return 1

    def table_height(t):
        if getattr(t, "height_override", None) is not None:
            return t.height_override
        if t.cols:
            return col_height(t.cols[0])
        if t.rowtimes is not None:
            return len(t.rowtimes.data)
        return 0

    def cell_items(col):
        return [row[0] if row else None for row in col.data]

    def member_cell(t, row, idx):
        """Value of variable idx for member row."""
        col = t.cols[idx]
        if isinstance(col, CellArray):
            return col.data[row][0]
        if isinstance(col, np.ndarray):
            return col[row:row + 1, :]
        data = getattr(col, "data", None)
        if data is not None:
            return data[row][0] if data[row] else None
        return col

    def var_index(name, t, var, what):
        if var in t.names:
            return t.names.index(var)
        err(name, f"{what} '{var}' متغیر جدول نیست؛ "
            f"متغیرها: {', '.join(t.names)}")

    def duration_seconds(v):
        return np.array([row[0] for row in v.data],
                        dtype=float) * 86400.0

    def make_duration(seconds):
        return _mr.DurationArray(
            [[float(s) / 86400.0] for s in seconds],
            unit="s", ncols=1)

    def make_timetable(names, cols, seconds, like=None):
        if like is not None and type(like) is not TableArray:
            try:
                return type(like)(names, cols,
                                  rowtimes=make_duration(
                                      seconds))
            except Exception:
                pass
        return TableArray(names, cols,
                          rowtimes=make_duration(seconds))

    def timetable_matrix(name, t):
        """Numeric matrix + row times (seconds) of a
        timetable/table with numeric variables."""
        cols = []
        for col in t.cols:
            if not isinstance(col, np.ndarray):
                err(name, "متغیرهای جدول عددی باشند")
            cols.append(np.asarray(col, dtype=float))
        x = np.hstack(cols) if cols else np.zeros((0, 0))
        times = None
        if t.rowtimes is not None:
            times = duration_seconds(t.rowtimes)
        return x, times

    def signal_vector(name, v, what="سیگنال"):
        """Vector / timetable single variable -> (x, times,
        varname, table-or-None)."""
        if is_table(v):
            x, times = timetable_matrix(name, v)
            if x.shape[1] != 1:
                err(name, f"{what} timetable تک‌متغیره باشد")
            return x[:, 0], times, v.names[0], v
        a = real_arr(name, v, what)
        if min(a.shape) != 1:
            err(name, f"{what} بردار باشد")
        return a.ravel(), None, None, None

    def fs_from_times(name, times):
        if times is None or len(times) < 2:
            err(name, "زمان‌های timetable برای نرخ نمونه "
                "کافی نیست")
        d = np.diff(times)
        if np.any(d <= 0):
            err(name, "زمان‌ها صعودی باشند")
        return 1.0 / float(np.median(d))

    # ---------- ensemble core (D7) ----------
    ENSEMBLE_KINDS = ("fileEnsembleDatastore",
                      "workspaceEnsemble")

    def is_ensemble(v):
        return kind_of(v) in ENSEMBLE_KINDS

    def ensemble_files(f):
        files = f.get("Files")
        if isinstance(files, CellArray):
            return [text_of(c) or "" for c in
                    cell_items(files)]
        return []

    def ensemble_data_table(name, v):
        """Member table of a workspaceEnsemble (or None)."""
        f = fields_of(v)
        data = f.get("Data")
        if is_table(data):
            return data
        if isinstance(data, CellArray):
            rows = [c for c in cell_items(data)
                    if is_table(c)]
            if rows:
                names = rows[0].names
                cols = []
                for j, nm in enumerate(names):
                    cols.append(cell_col(
                        [member_cell(r, 0, j)
                         if nm in r.names else None
                         for r in rows]))
                return TableArray(names, cols)
        return None

    def ensemble_num_members(v):
        f = fields_of(v)
        if kind_of(v) == "fileEnsembleDatastore":
            return len(ensemble_files(f))
        t = ensemble_data_table("workspaceEnsemble", v)
        return table_height(t) if t is not None else 0

    def ensemble_variables(v, key):
        f = fields_of(v)
        val = f.get(key)
        if val is None:
            return []
        try:
            return text_list(kind_of(v), val, key)
        except Exception:
            return []

    def call_read_fcn(it, name, v, filename, variables):
        f = fields_of(v)
        handle = f.get("ReadFcn")
        if handle is None or \
                type(handle).__name__ != "FunctionHandle":
            err(name, "ReadFcn ensemble تنظیم نشده است؛ "
                "ens.ReadFcn = @readFcn لازم است")
        out = it.call_handle(
            handle, [filename, cell_col(variables)], 1)
        if not is_table(out):
            err(name, "ReadFcn باید جدول یک‌سطری برگرداند")
        return out

    def ensemble_member_rows(it, name, v, variables=None):
        """All members as list of {varname: value} dicts."""
        if kind_of(v) == "workspaceEnsemble":
            t = ensemble_data_table(name, v)
            if t is None:
                return []
            rows = []
            for r in range(table_height(t)):
                rows.append({nm: member_cell(t, r, j)
                             for j, nm in enumerate(t.names)})
            return rows
        files = ensemble_files(fields_of(v))
        if variables is None:
            variables = ensemble_variables(
                v, "SelectedVariables") or \
                ensemble_variables(v, "DataVariables")
        rows = []
        for fn in files:
            t = call_read_fcn(it, name, v, fn, variables)
            row = {}
            for j, nm in enumerate(t.names):
                row[nm] = member_cell(t, 0, j)
            rows.append(row)
        return rows

    def rows_to_table(rows, variables):
        cols = []
        for nm in variables:
            vals = [r.get(nm) for r in rows]
            if vals and all(isinstance(x, np.ndarray)
                            and x.size == 1 for x in vals):
                cols.append(np.array(
                    [[float(x.ravel()[0])] for x in vals]))
            elif vals and all(isinstance(x, (int, float))
                              for x in vals):
                cols.append(np.array(
                    [[float(x)] for x in vals], dtype=float))
            else:
                cols.append(cell_col(vals))
        return TableArray(list(variables), cols)

    def file_ensemble_fn(it, a):
        name = "fileEnsembleDatastore"
        if len(a) < 2:
            err(name, "ens = fileEnsembleDatastore(location,"
                "extension) می‌خواهد")
        location = text_of(a[0])
        extension = text_of(a[1])
        if location is None or extension is None:
            err(name, "location و extension رشته باشند")
        opts = nv_pairs(name, a[2:], [
            "ReadFcn", "WriteToMemberFcn", "DataVariables",
            "IndependentVariables", "ConditionVariables",
            "SelectedVariables", "ReadSize"])
        if os.path.isdir(location):
            files = sorted(
                os.path.join(location, fn)
                for fn in os.listdir(location)
                if fn.endswith(extension)
                and os.path.isfile(
                    os.path.join(location, fn)))
        elif os.path.isfile(location):
            files = [location]
        else:
            err(name, f"مسیر '{location}' یافت نشد")
        fields = {
            "ReadFcn": opts.get("ReadFcn", np.zeros((0, 0))),
            "WriteToMemberFcn": opts.get(
                "WriteToMemberFcn", np.zeros((0, 0))),
            "DataVariables": cell_col(text_list(
                name, opts["DataVariables"],
                "DataVariables"))
            if "DataVariables" in opts else cell_col([]),
            "IndependentVariables": cell_col(text_list(
                name, opts["IndependentVariables"],
                "IndependentVariables"))
            if "IndependentVariables" in opts
            else cell_col([]),
            "ConditionVariables": cell_col(text_list(
                name, opts["ConditionVariables"],
                "ConditionVariables"))
            if "ConditionVariables" in opts
            else cell_col([]),
            "SelectedVariables": cell_col(text_list(
                name, opts["SelectedVariables"],
                "SelectedVariables"))
            if "SelectedVariables" in opts else cell_col([]),
            "ReadSize": num(pos_int(
                name, opts["ReadSize"], "ReadSize"))
            if "ReadSize" in opts else num(1),
            "NumMembers": num(len(files)),
            "LastMemberRead": "",
            "Files": cell_col(files),
            "Cursor": num(0),
        }
        return make_obj(name, fields)

    def workspace_ensemble_fn(it, a):
        name = "workspaceEnsemble"
        data = None
        rest = list(a)
        if rest and text_of(rest[0]) is None:
            data = rest.pop(0)
            if not is_table(data) and \
                    not isinstance(data, CellArray):
                err(name, "data جدول یا سلول جدول‌ها باشد")
        opts = nv_pairs(name, rest, [
            "DataVariables", "IndependentVariables",
            "ConditionVariables", "SelectedVariables",
            "ReadSize"])
        fields = {
            "Data": data if data is not None
            else TableArray([], []),
            "DataVariables": cell_col(text_list(
                name, opts["DataVariables"],
                "DataVariables"))
            if "DataVariables" in opts else cell_col([]),
            "IndependentVariables": cell_col(text_list(
                name, opts["IndependentVariables"],
                "IndependentVariables"))
            if "IndependentVariables" in opts
            else cell_col([]),
            "ConditionVariables": cell_col(text_list(
                name, opts["ConditionVariables"],
                "ConditionVariables"))
            if "ConditionVariables" in opts
            else cell_col([]),
            "SelectedVariables": cell_col(text_list(
                name, opts["SelectedVariables"],
                "SelectedVariables"))
            if "SelectedVariables" in opts else cell_col([]),
            "ReadSize": num(pos_int(
                name, opts["ReadSize"], "ReadSize"))
            if "ReadSize" in opts else num(1),
            "NumMembers": num(0),
            "LastMemberRead": "",
            "Cursor": num(0),
        }
        obj = make_obj(name, fields)
        fields_of(obj)["NumMembers"] = num(
            ensemble_num_members(obj))
        if "SelectedVariables" not in opts:
            t = ensemble_data_table(name, obj)
            if t is not None:
                fields_of(obj)["SelectedVariables"] = \
                    cell_col(list(t.names))
        return obj

    def ensemble_read(it, v, count=None):
        name = "read"
        f = fields_of(v)
        total = ensemble_num_members(v)
        f["NumMembers"] = num(total)
        cursor = int(np.asarray(f.get("Cursor", 0),
                                dtype=float).ravel()[0])
        if count is None:
            count = int(np.asarray(f.get("ReadSize", 1),
                                   dtype=float).ravel()[0])
        variables = ensemble_variables(
            v, "SelectedVariables")
        if kind_of(v) == "fileEnsembleDatastore" and \
                not variables:
            err(name, "SelectedVariables پیش از read تنظیم "
                "شود")
        if cursor >= total:
            err(name, "عضوی برای خواندن نماند؛ reset کن")
        rows_all = ensemble_member_rows(
            it, name, v, variables or None)
        if not variables and rows_all:
            variables = list(rows_all[0].keys())
        rows = rows_all[cursor:cursor + count]
        f["Cursor"] = num(cursor + len(rows))
        if kind_of(v) == "fileEnsembleDatastore":
            files = ensemble_files(f)
            f["LastMemberRead"] = files[
                cursor + len(rows) - 1]
        else:
            f["LastMemberRead"] = num(cursor + len(rows))
        return rows_to_table(rows, variables)

    def read533(it, a):
        if a and is_ensemble(a[0]):
            return ensemble_read(it, a[0])
        return ORIG["read"](it, a)

    def readall533(it, a):
        if a and is_ensemble(a[0]):
            v = a[0]
            variables = ensemble_variables(
                v, "SelectedVariables")
            rows = ensemble_member_rows(
                it, "readall", v, variables or None)
            if not variables and rows:
                variables = list(rows[0].keys())
            fields_of(v)["Cursor"] = num(len(rows))
            return rows_to_table(rows, variables)
        return ORIG["readall"](it, a)

    def reset533(it, a):
        if a and is_ensemble(a[0]):
            fields_of(a[0])["Cursor"] = num(0)
            fields_of(a[0])["LastMemberRead"] = ""
            return a[0]
        return ORIG["reset"](it, a)

    def hasdata533(it, a):
        if a and is_ensemble(a[0]):
            f = fields_of(a[0])
            cursor = int(np.asarray(
                f.get("Cursor", 0), dtype=float).ravel()[0])
            return np.array(
                [[cursor < ensemble_num_members(a[0])]])
        return ORIG["hasdata"](it, a)

    def read_member_fn(it, a):
        name = "readMember"
        if len(a) != 2 or not is_ensemble(a[0]):
            err(name, "data = readMember(ensemble,index) "
                "می‌خواهد")
        idx = pos_int(name, a[1], "index")
        rows = ensemble_member_rows(it, name, a[0])
        if idx > len(rows):
            err(name, "index بیرون از اعضاست")
        variables = ensemble_variables(
            a[0], "SelectedVariables") or \
            list(rows[idx - 1].keys())
        return rows_to_table([rows[idx - 1]], variables)

    def write_member_fn(it, a):
        name = "writeMember"
        if len(a) != 3 or kind_of(a[0]) != \
                "workspaceEnsemble":
            err(name, "writeMember(wensemble,index,data) "
                "می‌خواهد")
        idx = pos_int(name, a[1], "index")
        t = ensemble_data_table(name, a[0])
        if t is None or idx > table_height(t):
            err(name, "index بیرون از اعضاست")
        data = a[2]
        if isinstance(data, StructArray) and \
                data.shape == (1, 1):
            items = [(k, v) for k, v in
                     data.data[0][0].items()]
        elif is_table(data):
            items = [(nm, member_cell(data, 0, j))
                     for j, nm in enumerate(data.names)]
        else:
            err(name, "data جدول یا struct باشد")
        for nm, val in items:
            j = var_index(name, t, nm, "متغیر")
            col = t.cols[j]
            if isinstance(col, CellArray):
                col.data[idx - 1][0] = val
            elif isinstance(col, np.ndarray):
                col[idx - 1, :] = np.asarray(
                    val, dtype=float).ravel()
            else:
                err(name, f"متغیر '{nm}' نوشتنی نیست")
        return a[0]

    def find_index_fn(it, a):
        name = "findIndex"
        if len(a) != 3 or not is_ensemble(a[0]):
            err(name, "index = findIndex(ensemble,varname,"
                "value) می‌خواهد")
        varname = text_of(a[1])
        if varname is None:
            err(name, "varname رشته باشد")
        rows = ensemble_member_rows(it, name, a[0])
        want_text = text_of(a[2])
        hits = []
        for i, row in enumerate(rows):
            val = row.get(varname)
            if want_text is not None:
                if text_of(val) == want_text:
                    hits.append(i + 1)
            elif isinstance(val, np.ndarray) and \
                    isinstance(a[2], np.ndarray) and \
                    val.shape == a[2].shape and \
                    np.allclose(val, a[2]):
                hits.append(i + 1)
        return np.array([hits], dtype=float) if hits \
            else np.zeros((0, 0))

    def refresh_fn(it, a):
        if a and is_ensemble(a[0]):
            fields_of(a[0])["NumMembers"] = num(
                ensemble_num_members(a[0]))
            return a[0]
        err("refresh", "refresh(ensemble) می‌خواهد")

    def write_last_fn(it, a):
        name = "writeToLastMemberRead"
        if len(a) != 2 or not is_ensemble(a[0]):
            err(name, "writeToLastMemberRead(ensemble,data) "
                "می‌خواهد")
        v = a[0]
        if kind_of(v) == "workspaceEnsemble":
            f = fields_of(v)
            cursor = int(np.asarray(
                f.get("Cursor", 0), dtype=float).ravel()[0])
            if cursor < 1:
                err(name, "هنوز عضوی خوانده نشده است")
            return write_member_fn(it, [v, num(cursor), a[1]])
        handle = fields_of(v).get("WriteToMemberFcn")
        if handle is None or \
                type(handle).__name__ != "FunctionHandle":
            err(name, "WriteToMemberFcn تنظیم نشده است")
        last = fields_of(v).get("LastMemberRead")
        if not isinstance(last, str) or not last:
            err(name, "هنوز عضوی خوانده نشده است")
        it.call_handle(handle, [last, a[1]], 0)
        return v

    # ---------- faultBandMetrics (D1/D4) ----------
    def metrics_row(name, psd, freq, fb):
        if psd.size != freq.size or psd.size == 0:
            err(name, "psd و freqGrid هم‌اندازه و ناتهی "
                "باشند")
        if np.any(np.diff(freq) <= 0):
            err(name, "freqGrid صعودی باشد")
        out = []
        total = 0.0
        for lo, hi in fb:
            if lo < freq[0] or hi > freq[-1] or lo > hi:
                err(name, "باندهای FB در بازهٔ freqGrid "
                    "باشند")
            sel = (freq >= lo) & (freq <= hi)
            if not np.any(sel):
                err(name, "باندی بی‌نقطهٔ شبکه است")
            seg_p, seg_f = psd[sel], freq[sel]
            j = int(np.argmax(seg_p))
            power = float((getattr(np, "trapezoid", None) or np.trapz)(seg_p, seg_f)) \
                if seg_p.size > 1 else 0.0
            out.extend([float(seg_p[j]), float(seg_f[j]),
                        power])
            total += power
        out.append(total)
        return out

    def column_pick(name, opts, key, names, default_idx):
        """Resolve Spectrum/Frequency column against names;
        returns (index, display name)."""
        if key not in opts:
            idx = default_idx
            return idx, names[idx]
        v = opts[key]
        t = text_of(v)
        if t is not None:
            s = t.strip()
            if s in names:
                return names.index(s), s
            if s.lower().startswith("var") and \
                    s[3:].isdigit():
                idx = int(s[3:]) - 1
                if 0 <= idx < len(names):
                    return idx, names[idx]
            err(name, f"{key} '{s}' ستونی از داده نیست؛ "
                f"ستون‌ها: {', '.join(names)}")
        idx = pos_int(name, v, key) - 1
        if not 0 <= idx < len(names):
            err(name, f"{key} بیرون از ستون‌هاست")
        return idx, names[idx]

    def dataset_from_member(name, member, opts):
        """One member (matrix | table | timetable) ->
        (psd, freq, spec_name, freq_name)."""
        if is_table(member):
            names = list(member.names)
            # cell variables holding vectors (psd/freq pair)
            cell_vars = [j for j, c in enumerate(member.cols)
                         if isinstance(c, CellArray)]
            if cell_vars and table_height(member) == 1 and \
                    all(isinstance(member.cols[j],
                                   CellArray)
                        for j in range(len(names))):
                si, sname = column_pick(
                    name, opts, "SpectrumColumn", names, 0)
                fi, fname = column_pick(
                    name, opts, "FrequencyColumn", names,
                    len(names) - 1)
                psd = real_arr(
                    name, member_cell(member, 0, si),
                    "psd").ravel()
                freq = real_arr(
                    name, member_cell(member, 0, fi),
                    "freqGrid").ravel()
                return psd, freq, sname, fname
            x, _ = timetable_matrix(name, member)
            si, sname = column_pick(
                name, opts, "SpectrumColumn", names, 0)
            fi, fname = column_pick(
                name, opts, "FrequencyColumn", names,
                len(names) - 1)
            return x[:, si], x[:, fi], sname, fname
        m = real_arr(name, member, "X")
        names = [f"Var{k + 1}" for k in range(m.shape[1])]
        for key in ("SpectrumColumn", "FrequencyColumn"):
            if key in opts:
                t = text_of(opts[key])
                if t is not None and t.strip() not in names:
                    err(name, f"{key} نام‌دار '{t.strip()}' "
                        "فقط برای عضو جدولی مستند است؛ "
                        "برای سلول ماتریسی 'VarK' یا شمارهٔ "
                        "ستون به کار رود")
        si, sname = column_pick(
            name, opts, "SpectrumColumn", names, 0)
        fi, fname = column_pick(
            name, opts, "FrequencyColumn", names,
            m.shape[1] - 1)
        return m[:, si], m[:, fi], sname, fname

    def fault_band_metrics533(it, a):
        name = "faultBandMetrics"
        if len(a) < 2:
            err(name, "spectralMetrics = faultBandMetrics"
                "(psd,freqGrid,FB) می‌خواهد")
        # numeric psd form: delegate to step 530
        if not is_table(a[0]) and not is_ensemble(a[0]) \
                and not isinstance(a[0], CellArray):
            return ORIG[name](it, a)
        # cell of matrices without named columns: delegate
        # (identical step-530 behaviour, fuzz anchor)
        if isinstance(a[0], CellArray):
            cells = [c for row in a[0].data for c in row]
            opts = nv_pairs(name, a[2:], [
                "SpectrumColumn", "FrequencyColumn",
                "DataVariable"])
            named = any(
                key in opts and text_of(opts[key]) is not None
                and not (text_of(opts[key]).strip().lower()
                         .startswith("var")
                         and text_of(opts[key]).strip()[3:]
                         .isdigit())
                for key in ("SpectrumColumn",
                            "FrequencyColumn"))
            if not any(is_table(c) for c in cells) \
                    and not named \
                    and "DataVariable" not in opts:
                return ORIG[name](it, a)
            fb = real_arr(name, a[1], "FB")
            datasets = []
            spec_name = freq_name = None
            data_var = "Var1"
            for c in cells:
                member = c
                if "DataVariable" in opts and is_table(c):
                    dv = text_of(opts["DataVariable"])
                    data_var = dv
                    member = member_cell(
                        c, 0, var_index(name, c, dv,
                                        "DataVariable"))
                psd, freq, spec_name, freq_name = \
                    dataset_from_member(name, member, opts)
                datasets.append((psd, freq))
            return finish_fault_metrics(
                name, datasets, fb, data_var, spec_name,
                freq_name, it)
        # table / timetable / ensemble form
        fb = real_arr(name, a[1], "FB")
        opts = nv_pairs(name, a[2:], [
            "SpectrumColumn", "FrequencyColumn",
            "DataVariable"])
        datasets = []
        spec_name = freq_name = None
        data_var = text_of(opts["DataVariable"]) \
            if "DataVariable" in opts else "Var1"
        if is_ensemble(a[0]):
            variables = ensemble_variables(
                a[0], "SelectedVariables") or \
                ensemble_variables(a[0], "DataVariables")
            if data_var not in variables:
                variables = variables + [data_var]
            rows = ensemble_member_rows(
                it, name, a[0], variables)
            for row in rows:
                if "DataVariable" not in opts and \
                        len(row) >= 2 and not is_table(
                            row.get(data_var)):
                    # member row of psd/freq variables
                    keys = list(row.keys())
                    si, spec_name = column_pick(
                        name, opts, "SpectrumColumn", keys, 0)
                    fi, freq_name = column_pick(
                        name, opts, "FrequencyColumn", keys,
                        len(keys) - 1)
                    psd = real_arr(
                        name, row[keys[si]], "psd").ravel()
                    freq = real_arr(
                        name, row[keys[fi]],
                        "freqGrid").ravel()
                    data_var = spec_name
                    datasets.append((psd, freq))
                    continue
                if data_var not in row:
                    err(name, f"DataVariable '{data_var}' "
                        "در ensemble نیست")
                psd, freq, spec_name, freq_name = \
                    dataset_from_member(
                        name, row[data_var], opts)
                datasets.append((psd, freq))
        else:
            t = a[0]
            if "DataVariable" in opts:
                j = var_index(name, t, data_var,
                              "DataVariable")
                for r in range(table_height(t)):
                    psd, freq, spec_name, freq_name = \
                        dataset_from_member(
                            name, member_cell(t, r, j), opts)
                    datasets.append((psd, freq))
            elif any(isinstance(c, CellArray)
                     for c in t.cols):
                # table of cell variables: psd/freq pair or
                # member matrices/tables in first variable
                names = list(t.names)
                cell_vars = [j for j, c in enumerate(t.cols)
                             if isinstance(c, CellArray)]
                pair_form = len(cell_vars) >= 2 or \
                    "SpectrumColumn" in opts or \
                    "FrequencyColumn" in opts
                if pair_form and len(cell_vars) >= 2:
                    si, spec_name = column_pick(
                        name, opts, "SpectrumColumn", names, 0)
                    fi, freq_name = column_pick(
                        name, opts, "FrequencyColumn", names,
                        len(names) - 1)
                    data_var = spec_name
                    for r in range(table_height(t)):
                        psd = real_arr(
                            name, member_cell(t, r, si),
                            "psd").ravel()
                        freq = real_arr(
                            name, member_cell(t, r, fi),
                            "freqGrid").ravel()
                        datasets.append((psd, freq))
                else:
                    j = cell_vars[0]
                    data_var = names[j]
                    for r in range(table_height(t)):
                        psd, freq, spec_name, freq_name = \
                            dataset_from_member(
                                name, member_cell(t, r, j),
                                opts)
                        datasets.append((psd, freq))
            else:
                # single timetable/table of numeric columns
                psd, freq, spec_name, freq_name = \
                    dataset_from_member(name, t, opts)
                datasets.append((psd, freq))
                data_var = spec_name
        return finish_fault_metrics(
            name, datasets, fb, data_var, spec_name,
            freq_name, it)

    def finish_fault_metrics(name, datasets, fb, data_var,
                             spec_name, freq_name, it):
        if fb.ndim != 2 or fb.shape[1] != 2 or \
                fb.shape[0] == 0:
            err(name, "FB آرایهٔ Nx2 باشد")
        if not datasets:
            err(name, "داده‌ای برای سنجه نیست")
        rows = [metrics_row(name, p, f, fb)
                for p, f in datasets]
        names = []
        for k in range(fb.shape[0]):
            names.extend([f"PeakAmplitude{k + 1}",
                          f"PeakFrequency{k + 1}",
                          f"BandPower{k + 1}"])
        names.append("TotalBandPower")
        cols = [np.array([[r[j]] for r in rows], dtype=float)
                for j in range(len(names))]
        table = TableArray(names, cols)
        info = struct_of([("DataVariable", data_var),
                          ("FrequencyColumn", freq_name),
                          ("SpectrumColumn", spec_name)])
        return multi_out(it, [table, info])

    # ---------- gearConditionMetrics (D1/D5) ----------
    def kurtosis_unbiased(x):
        n = x.size
        if n < 4:
            return float("nan")
        z = (x - x.mean()) / x.std(ddof=1) \
            if x.std(ddof=1) > 0 else np.zeros_like(x)
        return float(n * (n + 1) / ((n - 1) * (n - 2)
                                    * (n - 3))
                     * np.sum(z ** 4)
                     - 3 * (n - 1) ** 2
                     / ((n - 2) * (n - 3)) + 3)

    def moment_ratio(d, order):
        c = d - d.mean()
        denom = np.sum(c ** 2)
        if denom == 0:
            return float("nan")
        return float(d.size ** (order / 2 - 1)
                     * np.sum(c ** order)
                     / denom ** (order / 2))

    def gear_rows(signals):
        rows = []
        res_vars = []
        for tsa, dif, reg, res in signals:
            nan = float("nan")
            if tsa is not None and tsa.size:
                rms = float(np.sqrt(np.mean(tsa ** 2)))
                kurt = kurtosis_unbiased(tsa)
                crest = float(np.max(np.abs(tsa)) / rms) \
                    if rms > 0 else nan
            else:
                rms = kurt = crest = nan
            if dif is not None and dif.size:
                fm4 = moment_ratio(dif, 4)
                m6a = moment_ratio(dif, 6)
                m8a = moment_ratio(dif, 8)
            else:
                fm4 = m6a = m8a = nan
            if tsa is not None and reg is not None \
                    and reg.size:
                amp = np.sum(np.abs(np.fft.fft(reg))) \
                    / reg.size
                fm0 = float((np.max(tsa) - np.min(tsa))
                            / amp) if amp > 0 else nan
            else:
                fm0 = nan
            if dif is not None and reg is not None \
                    and dif.size > 1 and reg.size > 1 \
                    and reg.std(ddof=1) > 0:
                er = float(dif.std(ddof=1)
                           / reg.std(ddof=1))
            else:
                er = nan
            if res is not None and res.size > 1:
                res_vars.append(float(np.var(res, ddof=1)))
                run = float(np.mean(res_vars))
                na4 = float(np.mean((res - res.mean())
                                    ** 4)
                            / run ** 2) if run > 0 else nan
            else:
                na4 = nan
            rows.append([rms, kurt, crest, fm4, m6a, m8a,
                         fm0, er, na4])
        return rows

    def gear_signal_of(name, v):
        if v is None:
            return None
        if is_table(v):
            x, _ = timetable_matrix(name, v)
            if x.shape[1] != 1:
                err(name, "سیگنال جدولی تک‌ستونی باشد")
            return x[:, 0]
        a = real_arr(name, v, "سیگنال")
        if a.size == 0:
            return None
        return a.ravel()

    def gear_condition_metrics533(it, a):
        name = "gearConditionMetrics"
        if not a:
            err(name, "gearMetrics = gearConditionMetrics(X) "
                "می‌خواهد")
        if isinstance(a[0], CellArray):
            return ORIG[name](it, a)
        keys = ["SignalVariable", "DifferenceVariable",
                "RegularVariable", "ResidualVariable"]
        rest = list(a[1:])
        positional = []
        while rest and len(positional) < 4 and not (
                text_of(rest[0]) is not None
                and any(text_of(rest[0]).strip().lower()
                        == k.lower()
                        for k in keys + ["SortBy"])):
            positional.append(rest.pop(0))
        opts = nv_pairs(name, rest, keys + ["SortBy"])
        for i, val in enumerate(positional):
            opts.setdefault(keys[i], val)
        # member rows: list of dicts or single timetable
        if is_ensemble(a[0]):
            variables = ensemble_variables(
                a[0], "SelectedVariables") or \
                ensemble_variables(a[0], "DataVariables")
            rows = ensemble_member_rows(
                it, name, a[0], variables or None)
            member_dicts = rows
            all_names = list(rows[0].keys()) if rows else []
        elif is_table(a[0]):
            t = a[0]
            if t.rowtimes is not None and not any(
                    isinstance(c, CellArray) for c in t.cols):
                # single timetable: columns are the signals
                member_dicts = [{nm: t.cols[j][:, 0]
                                 if isinstance(t.cols[j],
                                               np.ndarray)
                                 else member_cell(t, 0, j)
                                 for j, nm in
                                 enumerate(t.names)}]
                # numeric columns as vectors
                member_dicts = [dict(
                    (nm, np.asarray(t.cols[j],
                                    dtype=float)[:, 0])
                    for j, nm in enumerate(t.names))]
                all_names = list(t.names)
            else:
                member_dicts = [
                    {nm: member_cell(t, r, j)
                     for j, nm in enumerate(t.names)}
                    for r in range(table_height(t))]
                all_names = list(t.names)
        else:
            err(name, "X سلول، جدول، timetable یا ensemble "
                "باشد")
        if not member_dicts:
            err(name, "داده‌ای برای سنجه نیست")
        var_names = []
        signals = []
        chosen = []
        for i, key in enumerate(keys):
            if key in opts:
                v = opts[key]
                t = text_of(v)
                if t is not None and t.strip() == "":
                    chosen.append(None)
                    var_names.append("")
                    continue
                aa = as_array(v) if t is None else None
                if aa is not None and isinstance(
                        aa, np.ndarray) and aa.size == 0:
                    chosen.append(None)
                    var_names.append("")
                    continue
                if t is None:
                    err(name, f"{key} نام متغیر باشد")
                var = t.strip()
                if var not in all_names:
                    err(name, f"{key} '{var}' متغیر داده "
                        f"نیست؛ متغیرها: "
                        f"{', '.join(all_names)}")
                chosen.append(var)
                var_names.append(var)
            else:
                var = all_names[i] if i < len(all_names) \
                    else None
                chosen.append(var)
                var_names.append(var or "")
        sort_by = ""
        order = list(range(len(member_dicts)))
        if "SortBy" in opts:
            sort_by = text_of(opts["SortBy"])
            if sort_by is None or \
                    sort_by not in all_names:
                err(name, "SortBy نام متغیر جدول باشد")
            keys_vals = []
            for row in member_dicts:
                v = row[sort_by]
                if isinstance(v, np.ndarray):
                    if v.size != 1:
                        err(name, "ستون SortBy اسکالر باشد")
                    keys_vals.append(float(v.ravel()[0]))
                elif isinstance(v, (int, float)):
                    keys_vals.append(float(v))
                elif text_of(v) is not None:
                    keys_vals.append(text_of(v))
                else:
                    err(name, "ستون SortBy اسکالر باشد")
            order = sorted(order,
                           key=lambda i: keys_vals[i])
        for r in order:
            row = member_dicts[r]
            sig = []
            for var in chosen:
                if var is None:
                    sig.append(None)
                else:
                    val = row.get(var)
                    if isinstance(val, np.ndarray) and \
                            val.ndim == 1:
                        sig.append(val.astype(float))
                    else:
                        sig.append(gear_signal_of(name, val))
            signals.append(sig)
        rows = gear_rows(signals)
        names = ["RMS", "Kurtosis", "CrestFactor", "FM4",
                 "M6A", "M8A", "FM0", "EnergyRatio", "NA4"]
        cols = [np.array([[r[j]] for r in rows], dtype=float)
                for j in range(len(names))]
        table = TableArray(names, cols)
        info = struct_of([
            ("SignalVariable", var_names[0]),
            ("DifferenceVariable", var_names[1]),
            ("RegularVariable", var_names[2]),
            ("ResidualVariable", var_names[3]),
            ("SortBy", sort_by)])
        return multi_out(it, [table, info])

    # ---------- nonlinear timetable (D6) ----------
    def nonlinear533(orig_name):
        def fn(it, a):
            if a and is_table(a[0]):
                x, times = timetable_matrix(orig_name, a[0])
                rest = list(a[1:])
                if orig_name == "lyapunovExponent":
                    has_fs = rest and \
                        text_of(rest[0]) is None and \
                        isinstance(as_array(rest[0]),
                                   np.ndarray) and \
                        as_array(rest[0]).size == 1
                    if not has_fs:
                        fs = fs_from_times(orig_name, times)
                        rest = [num(fs)] + rest
                return ORIG[orig_name](it, [x] + rest)
            return ORIG[orig_name](it, a)
        return fn

    # ---------- signal side (D2) ----------
    def fir_lowpass(order, cutoff, fs):
        """Windowed-sinc (Hamming) FIR lowpass, DC gain 1."""
        n = np.arange(order + 1)
        m = n - order / 2
        fc = cutoff / fs
        h = 2 * fc * np.sinc(2 * fc * m)
        h *= np.hamming(order + 1)
        return h / np.sum(h)

    def fir_bandpass(order, lo, hi, fs):
        return fir_lowpass(order, hi, fs) - \
            fir_lowpass(order, lo, fs) \
            if lo > 0 else fir_lowpass(order, hi, fs)

    def apply_fir_zero_phase(h, x):
        pad = len(h)
        xp = np.pad(x, pad, mode="reflect")
        y = np.convolve(xp, h, mode="same")
        return y[pad:-pad]

    def analytic_signal(x):
        n = len(x)
        spec = np.fft.fft(x)
        mult = np.zeros(n)
        mult[0] = 1
        if n % 2 == 0:
            mult[n // 2] = 1
            mult[1:n // 2] = 2
        else:
            mult[1:(n + 1) // 2] = 2
        return np.fft.ifft(spec * mult)

    def envspectrum_fn(it, a):
        name = "envspectrum"
        if not a:
            err(name, "es = envspectrum(x,fs) می‌خواهد")
        like = None
        var_names = None
        times_in = None
        if is_table(a[0]):
            x, times_in = timetable_matrix(name, a[0])
            var_names = list(a[0].names)
            like = a[0]
            fs = fs_from_times(name, times_in)
            rest = list(a[1:])
        else:
            x = real_arr(name, a[0], "x")
            if x.shape[0] == 1 and x.shape[1] > 1:
                x = x.T
            if len(a) < 2 or text_of(a[1]) is not None:
                err(name, "es = envspectrum(x,fs) می‌خواهد")
            fs = pos_scalar(name, a[1], "fs")
            rest = list(a[2:])
        opts = nv_pairs(name, rest,
                        ["Method", "Band", "FilterOrder"])
        method = text_opt(name, opts, "Method",
                          ("demod", "hilbert"), "demod")
        if "Band" in opts:
            band = real_arr(name, opts["Band"],
                            "Band").ravel()
            if band.size != 2 or not 0 <= band[0] < \
                    band[1] <= fs / 2:
                err(name, "Band دو عضوی صعودی در "
                    "[0, fs/2] باشد")
            lo, hi = float(band[0]), float(band[1])
        else:
            lo, hi = fs / 4, 3 * fs / 8
        order = pos_int(name, opts["FilterOrder"],
                        "FilterOrder") \
            if "FilterOrder" in opts else 50
        n = x.shape[0]
        t = np.arange(n) / fs
        env = np.zeros_like(x)
        for j in range(x.shape[1]):
            sig = x[:, j] - np.mean(x[:, j])
            if method == "hilbert":
                h = fir_bandpass(order, lo, hi, fs)
                env[:, j] = np.abs(analytic_signal(
                    apply_fir_zero_phase(h, sig)))
            else:
                f0 = (lo + hi) / 2
                demod = sig * np.exp(2j * np.pi * f0 * t)
                h = fir_lowpass(order, (hi - lo) / 2, fs)
                re = apply_fir_zero_phase(h, demod.real)
                im = apply_fir_zero_phase(h, demod.imag)
                env[:, j] = 2 * np.abs(re + 1j * im)
        env_dc = env - np.mean(env, axis=0)
        spec = np.fft.rfft(env_dc, axis=0)
        es = 2 * np.abs(spec) / n
        if n % 2 == 0:
            es[-1] /= 2
        es[0] /= 2
        freq = np.fft.rfftfreq(n, 1 / fs).reshape(-1, 1)
        if like is not None:
            cols = [env[:, j:j + 1]
                    for j in range(env.shape[1])]
            if len(var_names) == 1 and env.shape[1] > 1:
                cols = [env]
            env_out = make_timetable(
                var_names, cols, times_in, like=like)
            t_out = make_duration(times_in)
        else:
            env_out = env
            t_out = t.reshape(-1, 1)
        return multi_out(it, [es, freq, env_out, t_out])

    def interp_segment(method, ts, xs, grid):
        if method == "linear":
            return np.interp(grid, ts, xs)
        from scipy import interpolate
        if method == "pchip":
            return interpolate.PchipInterpolator(
                ts, xs, extrapolate=True)(grid)
        return interpolate.CubicSpline(
            ts, xs, extrapolate=True)(grid)

    def tsa_fn(it, a):
        name = "tsa"
        if len(a) < 2:
            err(name, "ta = tsa(x,fs,tp) می‌خواهد")
        like = None
        var_name = "Var1"
        if is_table(a[0]):
            x, times = timetable_matrix(name, a[0])
            if x.shape[1] != 1:
                err(name, "timetable تک‌متغیره باشد")
            x = x[:, 0]
            var_name = a[0].names[0]
            like = a[0]
            tp_arg = a[1]
            rest = list(a[2:])
            t_in = times
        else:
            x = real_arr(name, a[0], "x").ravel()
            second = a[1]
            if text_of(second) is not None:
                err(name, "ta = tsa(x,fs,tp) می‌خواهد")
            second_arr = real_arr(name, second, "fs/t")
            if second_arr.size == 1:
                fs = pos_scalar(name, second, "fs")
                t_in = np.arange(len(x)) / fs
            else:
                t_in = second_arr.ravel()
                if len(t_in) != len(x):
                    err(name, "t هم‌طول x باشد")
            if len(a) < 3:
                err(name, "ta = tsa(x,fs,tp) می‌خواهد")
            tp_arg = a[2]
            rest = list(a[3:])
        opts = nv_pairs(name, rest, [
            "Method", "NumRotations", "PulsesPerRotation",
            "ResampleFactor"])
        method = text_opt(name, opts, "Method",
                          ("linear", "spline", "pchip",
                           "fft"), "linear")
        num_rot = pos_int(name, opts["NumRotations"],
                          "NumRotations") \
            if "NumRotations" in opts else 1
        ppr = pos_scalar(name, opts["PulsesPerRotation"],
                         "PulsesPerRotation") \
            if "PulsesPerRotation" in opts else 1.0
        resample = pos_int(name, opts["ResampleFactor"],
                           "ResampleFactor") \
            if "ResampleFactor" in opts else 1
        tp = real_arr(name, tp_arg, "tp").ravel()
        if tp.size == 1:
            interval = float(tp[0])
            if interval <= 0:
                err(name, "tp اسکالر مثبت باشد")
            start = t_in[0]
            bounds = np.arange(start, t_in[-1] + 1e-12,
                               interval)
        else:
            if np.any(np.diff(tp) <= 0):
                err(name, "tp صعودی باشد")
            bounds = tp
        if ppr != int(ppr):
            err(name, "PulsesPerRotation صحیح باشد "
                "(نیمه‌بستهٔ D2)")
        bounds = bounds[::int(ppr)]
        bounds = bounds[(bounds >= t_in[0] - 1e-12)
                        & (bounds <= t_in[-1] + 1e-12)]
        if len(bounds) < 2:
            err(name, "دست‌کم دو پالس در بازهٔ سیگنال لازم "
                "است")
        durations = np.diff(bounds)
        mean_dur = float(np.mean(durations))
        rpm = 60.0 / mean_dur
        fs_eff = 1.0 / float(np.median(np.diff(t_in))) \
            if len(t_in) > 1 else 1.0
        if method == "fft":
            segments = []
            for s, e in zip(bounds[:-1], bounds[1:]):
                sel = (t_in >= s) & (t_in < e)
                if np.sum(sel) >= 2:
                    segments.append(x[sel])
            if len(segments) < num_rot:
                err(name, "چرخه برای NumRotations کافی نیست")
            length = min(len(s) for s in segments)
            blocks = []
            for i in range(0, len(segments) - num_rot + 1,
                           num_rot):
                block = np.concatenate(
                    [s[:length]
                     for s in segments[i:i + num_rot]])
                blocks.append(block)
            block_len = min(len(b) for b in blocks)
            spectra = [np.fft.fft(b[:block_len])
                       for b in blocks]
            ta = np.fft.ifft(
                np.mean(spectra, axis=0)).real
            n_per = block_len // num_rot
        else:
            n_per = max(2, int(round(
                float(np.min(durations)) * fs_eff
                * resample)))
            blocks = []
            cycles = len(bounds) - 1
            for i in range(0, cycles - num_rot + 1,
                           num_rot):
                parts = []
                for k in range(num_rot):
                    s, e = bounds[i + k], bounds[i + k + 1]
                    grid = s + (e - s) * \
                        np.arange(n_per) / n_per
                    parts.append(interp_segment(
                        method, t_in, x, grid))
                blocks.append(np.concatenate(parts))
            if not blocks:
                err(name, "چرخه برای NumRotations کافی نیست")
            ta = np.mean(blocks, axis=0)
        total = len(ta)
        phase = np.arange(total) / (total / num_rot)
        t_out = phase * mean_dur
        if like is not None:
            ta_out = make_timetable(
                [var_name], [ta.reshape(-1, 1)], t_out,
                like=like)
            p_out = make_timetable(
                ["Phase"], [phase.reshape(-1, 1)], t_out,
                like=like)
            return multi_out(it, [ta_out,
                                  make_duration(t_out),
                                  p_out, num(rpm)])
        return multi_out(it, [ta.reshape(-1, 1),
                              t_out.reshape(-1, 1),
                              phase.reshape(-1, 1),
                              num(rpm)])

    def tachorpm_fn(it, a):
        name = "tachorpm"
        if len(a) < 2:
            err(name, "rpm = tachorpm(x,fs) می‌خواهد")
        x = real_arr(name, a[0], "x").ravel()
        fs = pos_scalar(name, a[1], "fs")
        opts = nv_pairs(name, a[2:], [
            "PulsesPerRev", "StateLevels", "OutputFs",
            "FitType", "FitPoints"])
        ppr = pos_scalar(name, opts["PulsesPerRev"],
                         "PulsesPerRev") \
            if "PulsesPerRev" in opts else 1.0
        output_fs = pos_scalar(name, opts["OutputFs"],
                               "OutputFs") \
            if "OutputFs" in opts else fs
        fit_type = text_opt(name, opts, "FitType",
                            ("smooth", "linear"), "smooth")
        fit_points = pos_int(name, opts["FitPoints"],
                             "FitPoints") \
            if "FitPoints" in opts else 10
        if "StateLevels" in opts:
            levels = real_arr(name, opts["StateLevels"],
                              "StateLevels").ravel()
            if levels.size != 2 or levels[0] >= levels[1]:
                err(name, "StateLevels دو عضوی صعودی باشد")
            lo, hi = float(levels[0]), float(levels[1])
        else:
            lo = float(np.percentile(x, 5))
            hi = float(np.percentile(x, 95))
            if hi <= lo:
                lo, hi = float(np.min(x)), float(np.max(x))
            if hi <= lo:
                err(name, "سیگنال تاخو ثابت است")
        mid = (lo + hi) / 2
        t = np.arange(len(x)) / fs

        def crossings(rising):
            idx = np.where((x[:-1] < mid) & (x[1:] >= mid))[0] \
                if rising else np.where(
                    (x[:-1] >= mid) & (x[1:] < mid))[0]
            out = []
            for i in idx:
                frac = (mid - x[i]) / (x[i + 1] - x[i])
                out.append(t[i] + frac / fs)
            return np.array(out)

        rises = crossings(True)
        falls = crossings(False)
        tp = []
        for r in rises:
            later = falls[falls > r]
            if later.size:
                tp.append((r + later[0]) / 2)
        tp = np.array(tp)
        if tp.size < 2:
            err(name, "دست‌کم دو پالس لازم است")
        inst_rpm = 60.0 / (np.diff(tp) * ppr)
        inst_t = (tp[:-1] + tp[1:]) / 2
        n_out = max(1, int(round(len(x) / fs * output_fs)))
        t_out = np.arange(n_out) / output_fs
        rpm = np.interp(t_out, inst_t, inst_rpm)
        if fit_type == "smooth" and inst_rpm.size > 2:
            # labelled approximation of the documented
            # B-spline fit: moving average whose width
            # shrinks as FitPoints grows
            width = max(1, int(round(
                len(rpm) / max(fit_points, 1))))
            if width > 1:
                kernel = np.ones(width) / width
                rpm = np.convolve(
                    np.pad(rpm, width, mode="edge"),
                    kernel, mode="same")[width:-width]
        return multi_out(it, [rpm.reshape(-1, 1),
                              t_out.reshape(-1, 1),
                              tp.reshape(-1, 1)])

    def tsa_filter(kind):
        def fn(it, a):
            name = kind
            if len(a) < 3:
                err(name, f"Y = {name}(X,fs,rpm,orderList) "
                    "می‌خواهد")
            like = None
            var_name = "Var1"
            if is_table(a[0]):
                x, times = timetable_matrix(name, a[0])
                if x.shape[1] != 1:
                    err(name, "timetable تک‌متغیره باشد")
                x = x[:, 0]
                var_name = a[0].names[0]
                like = a[0]
                fs = fs_from_times(name, times)
                rpm = pos_scalar(name, a[1], "rpm")
                order_list = real_arr(
                    name, a[2], "orderList").ravel()
                rest = list(a[3:])
            else:
                x = real_arr(name, a[0], "X").ravel()
                second = real_arr(name, a[1], "fs/t")
                if second.size == 1:
                    fs = pos_scalar(name, a[1], "fs")
                else:
                    tt = second.ravel()
                    if len(tt) != len(x) or \
                            np.any(np.diff(tt) <= 0):
                        err(name, "t هم‌طول X و صعودی باشد")
                    fs = 1.0 / float(np.median(np.diff(tt)))
                rpm = pos_scalar(name, a[2], "rpm")
                if len(a) < 4:
                    err(name, f"Y = {name}(X,fs,rpm,"
                        "orderList) می‌خواهد")
                order_list = real_arr(
                    name, a[3], "orderList").ravel()
                rest = list(a[4:])
            if order_list.size == 0 or \
                    np.any(order_list <= 0):
                err(name, "orderList مثبت باشد")
            opts = nv_pairs(name, rest, [
                "NumHarmonics", "NumSidebands",
                "NumRotations", "Domain"])
            num_harm = pos_int(name, opts["NumHarmonics"],
                               "NumHarmonics") \
                if "NumHarmonics" in opts else 2
            num_side = nonneg_int(name, opts["NumSidebands"],
                                  "NumSidebands") \
                if "NumSidebands" in opts else 1
            if "NumRotations" in opts:
                pos_int(name, opts["NumRotations"],
                        "NumRotations")
            domain = text_opt(name, opts, "Domain",
                              ("order", "frequency"), "order")
            shaft = rpm / 60.0
            centers = [shaft]
            for o in order_list:
                centers.append(o * shaft
                               if domain == "order" else o)
            n = len(x)
            freqs = np.fft.fftfreq(n, 1 / fs)
            spec = np.fft.fft(x)
            if kind == "tsaresidual":
                half = 0.5 * shaft
                keep = np.ones(n, dtype=bool)
                for c in centers:
                    for h in range(1, num_harm + 1):
                        keep &= np.abs(
                            np.abs(freqs) - h * c) > half
                out_spec = spec * keep
            else:
                half = shaft * (num_side + 0.5)
                keep = np.zeros(n, dtype=bool)
                for c in centers:
                    for h in range(1, num_harm + 1):
                        keep |= np.abs(
                            np.abs(freqs) - h * c) <= half
                regular_spec = spec * keep
                out_spec = regular_spec \
                    if kind == "tsaregular" \
                    else spec - regular_spec
            y = np.fft.ifft(out_spec).real
            s = out_spec / n
            if like is not None:
                _, times = timetable_matrix(name, like)
                y_out = make_timetable(
                    [var_name], [y.reshape(-1, 1)], times,
                    like=like)
            else:
                y_out = y.reshape(-1, 1)
            return multi_out(it, [y_out,
                                  s.reshape(-1, 1)])
        return fn

    def phase_of_rpm(x_len, fs, rpm):
        t = np.arange(x_len) / fs
        if np.isscalar(rpm):
            rpm_vec = np.full(x_len, float(rpm))
        else:
            rpm_vec = np.asarray(rpm, dtype=float).ravel()
            if len(rpm_vec) != x_len:
                err("order", "rpm هم‌طول x باشد")
        if np.any(rpm_vec <= 0):
            err("order", "rpm مثبت باشد")
        rev = np.zeros(x_len)
        rev[1:] = np.cumsum(
            (rpm_vec[1:] + rpm_vec[:-1]) / 2 / 60 / fs)
        return t, rpm_vec, rev

    def orderspectrum_fn(it, a):
        name = "orderspectrum"
        if len(a) < 2:
            err(name, "spec = orderspectrum(x,fs,rpm) "
                "می‌خواهد")
        # map form: orderspectrum(map,order[,amp])
        if len(a) >= 2 and text_of(a[1]) is None:
            second = as_array(a[1])
            first = as_array(a[0])
            if isinstance(second, np.ndarray) and \
                    second.size > 1 and \
                    isinstance(first, np.ndarray) and \
                    first.ndim == 2 and \
                    first.shape[0] == second.size and \
                    (len(a) == 2 or text_of(a[2]) is not None
                     or (isinstance(as_array(a[2]),
                                    np.ndarray)
                         and as_array(a[2]).size == 1
                         and len(a) == 3
                         and first.shape[1] > 1
                         and second.size != 1)):
                # ambiguous with (x,fs,rpm) only when fs is a
                # vector, which it never is; map form wins
                # when second arg is a vector
                order = np.asarray(second, dtype=float).ravel()
                amp = "rms"
                rest = list(a[2:])
                if rest and text_of(rest[0]) is not None:
                    amp = text_of(rest.pop(0)).strip().lower()
                opts = nv_pairs(name, rest, ["Window",
                                "OverlapPercent"])
                if amp not in ("rms", "peak", "power"):
                    err(name, "amp یکی از 'rms' و 'peak' و "
                        "'power' باشد")
                m = np.asarray(first, dtype=float)
                if amp == "rms":
                    spec = np.sqrt(np.mean(m ** 2, axis=1))
                elif amp == "peak":
                    spec = np.max(np.abs(m), axis=1)
                else:
                    spec = np.mean(m ** 2, axis=1)
                return multi_out(it, [
                    spec.reshape(-1, 1),
                    order.reshape(-1, 1)])
        if len(a) < 3:
            err(name, "spec = orderspectrum(x,fs,rpm) "
                "می‌خواهد")
        x = real_arr(name, a[0], "x").ravel()
        fs = pos_scalar(name, a[1], "fs")
        rpm_arr = real_arr(name, a[2], "rpm")
        rpm = float(rpm_arr.ravel()[0]) \
            if rpm_arr.size == 1 else rpm_arr.ravel()
        opts = nv_pairs(name, a[3:], ["Window",
                        "OverlapPercent"])
        window = text_opt(name, opts, "Window",
                          ("flattop", "hann", "rectangular"),
                          "flattop")
        if "OverlapPercent" in opts:
            ov = scalar(name, opts["OverlapPercent"],
                        "OverlapPercent")
            if ov != 0:
                err(name, "OverlapPercent ناصفر در این گام "
                    "ساخته نشده است (نیمه‌بستهٔ D2)")
        t, rpm_vec, rev = phase_of_rpm(len(x), fs, rpm)
        total_rev = int(math.floor(rev[-1]))
        if total_rev < 1:
            err(name, "دست‌کم یک دور کامل لازم است")
        per_rev = max(8, int(math.floor(
            fs / (np.max(rpm_vec) / 60))))
        grid = np.arange(total_rev * per_rev) / per_rev
        xg = np.interp(grid, rev, x)
        n = len(xg)
        if window == "flattop":
            # standard 5-term flat-top coefficients
            coeff = [0.21557895, 0.41663158, 0.277263158,
                     0.083578947, 0.006947368]
            nn = np.arange(n)
            w = coeff[0] - coeff[1] * np.cos(
                2 * np.pi * nn / (n - 1)) \
                + coeff[2] * np.cos(4 * np.pi * nn / (n - 1)) \
                - coeff[3] * np.cos(6 * np.pi * nn / (n - 1)) \
                + coeff[4] * np.cos(8 * np.pi * nn / (n - 1))
        elif window == "hann":
            w = np.hanning(n)
        else:
            w = np.ones(n)
        spec_full = np.fft.rfft(xg * w)
        spec = math.sqrt(2) * np.abs(spec_full) / np.sum(w)
        spec[0] = np.abs(spec_full[0]) / np.sum(w)
        order = np.arange(len(spec)) / total_rev
        return multi_out(it, [spec.reshape(-1, 1),
                              order.reshape(-1, 1)])

    def ordertrack_fn(it, a):
        name = "ordertrack"
        if len(a) < 4:
            err(name, "mag = ordertrack(x,fs,rpm,orderlist) "
                "می‌خواهد")
        # map form: ordertrack(map,order,rpm,time,orderlist)
        second = as_array(a[1]) if text_of(a[1]) is None \
            else None
        if isinstance(second, np.ndarray) and \
                second.size > 1 and len(a) >= 5:
            m = real_arr(name, a[0], "map")
            order = np.asarray(second, dtype=float).ravel()
            rpm_vec = real_arr(name, a[2], "rpm").ravel()
            time_vec = real_arr(name, a[3], "time").ravel()
            order_list = real_arr(
                name, a[4], "orderlist").ravel()
            if m.shape[0] != len(order) or \
                    m.shape[1] != len(time_vec):
                err(name, "ابعاد map با order و time "
                    "بخواند")
            mag = np.array([
                np.array([np.interp(q, order, m[:, j])
                          for j in range(m.shape[1])])
                for q in order_list])
            return multi_out(it, [mag,
                                  rpm_vec.reshape(-1, 1),
                                  time_vec.reshape(-1, 1)])
        x = real_arr(name, a[0], "x").ravel()
        fs = pos_scalar(name, a[1], "fs")
        rpm_arr = real_arr(name, a[2], "rpm")
        rpm = float(rpm_arr.ravel()[0]) \
            if rpm_arr.size == 1 else rpm_arr.ravel()
        order_list = real_arr(name, a[3], "orderlist").ravel()
        if order_list.size == 0 or np.any(order_list < 0):
            err(name, "orderlist نامنفی باشد")
        rest = list(a[4:])
        if rest and text_of(rest[0]) is None:
            err(name, "صورت rpmrefidx (Wold-Kalman) در این "
                "گام ساخته نشده است (نیمه‌بستهٔ D2)")
        opts = nv_pairs(name, rest, ["Window",
                        "OverlapPercent"])
        if opts:
            err(name, "گزینه‌های ordertrack در این گام "
                "ساخته نشده است (نیمه‌بستهٔ D2)")
        t, rpm_vec, rev = phase_of_rpm(len(x), fs, rpm)
        max_order = fs / (2 * np.max(rpm_vec) / 60)
        if np.any(order_list > max_order):
            err(name, "orderlist از حد نایکوئیست مرتبه‌ای "
                "بزرگ‌تر است")
        total_rev = int(math.floor(rev[-1]))
        if total_rev < 1:
            err(name, "دست‌کم یک دور کامل لازم است")
        per_rev = max(16, int(math.floor(
            fs / (np.max(rpm_vec) / 60))))
        grid = np.arange(total_rev * per_rev) / per_rev
        xg = np.interp(grid, rev, x)
        mag = np.zeros((len(order_list), total_rev))
        for qi, q in enumerate(order_list):
            demod = xg * np.exp(-2j * np.pi * q * grid)
            # one-revolution moving average (phase domain)
            kernel = np.ones(per_rev) / per_rev
            avg = np.convolve(
                np.pad(demod, per_rev, mode="edge"),
                kernel, mode="same")[per_rev:-per_rev]
            centers = (np.arange(total_rev) + 0.5) * per_rev
            # demod average of A*cos is A/2; RMS = A/sqrt(2)
            mag[qi] = math.sqrt(2) * np.abs(
                avg[np.clip(centers.astype(int), 0,
                            len(avg) - 1)])
        rev_centers = np.arange(total_rev) + 0.5
        time_out = np.interp(rev_centers, rev, t)
        rpm_out = np.interp(rev_centers, rev, rpm_vec)
        return multi_out(it, [mag,
                              rpm_out.reshape(-1, 1),
                              time_out.reshape(-1, 1)])

    # ---------- feature extractors (D3) ----------
    TIME_FEATURES = ["Mean", "RMS", "PeakValue",
                     "StandardDeviation", "ShapeFactor",
                     "CrestFactor", "ImpulseFactor",
                     "ClearanceFactor", "Skewness",
                     "Kurtosis"]
    TIME_UNSUPPORTED = ["SNR", "SINAD", "THD"]
    FREQ_FEATURES = ["MeanFrequency", "MedianFrequency",
                     "BandPower", "OccupiedBandwidth",
                     "PowerBandwidth", "PeakAmplitude",
                     "PeakLocation", "WelchPSD"]

    def extractor_fn(kind, features, unsupported):
        def fn(it, a):
            name = kind
            allowed = ["SampleRate", "FrameSize",
                       "FrameRate", "FrameOverlapLength",
                       "FeatureFormat"] + features + \
                unsupported
            opts = nv_pairs(name, a, allowed)
            fields = {
                "SampleRate": opts.get(
                    "SampleRate", np.zeros((0, 0))),
                "FrameSize": opts.get(
                    "FrameSize", np.zeros((0, 0))),
                "FrameRate": opts.get(
                    "FrameRate", np.zeros((0, 0))),
                "FrameOverlapLength": opts.get(
                    "FrameOverlapLength", np.zeros((0, 0))),
                "FeatureFormat": text_of(
                    opts["FeatureFormat"])
                if "FeatureFormat" in opts else "matrix",
            }
            if fields["FeatureFormat"] not in \
                    ("matrix", "table"):
                err(name, "FeatureFormat 'matrix' یا "
                    "'table' باشد")
            for f in features + unsupported:
                fields[f] = np.array([[
                    logical_of(name, opts[f], f)
                    if f in opts else False]])
            return make_obj(kind, fields)
        return fn

    def frames_of(name, fields, x):
        n = x.shape[0]
        fs_val = fields.get("SampleRate")
        fs = None
        if isinstance(fs_val, np.ndarray) and fs_val.size:
            fs = pos_scalar(name, fs_val, "SampleRate")
        frame_size = n
        fv = fields.get("FrameSize")
        if isinstance(fv, np.ndarray) and fv.size:
            frame_size = pos_int(name, fv, "FrameSize")
        hop = frame_size
        rv = fields.get("FrameRate")
        ov = fields.get("FrameOverlapLength")
        if isinstance(rv, np.ndarray) and rv.size:
            hop = pos_int(name, rv, "FrameRate")
        elif isinstance(ov, np.ndarray) and ov.size:
            hop = frame_size - nonneg_int(
                name, ov, "FrameOverlapLength")
            if hop < 1:
                err(name, "FrameOverlapLength از FrameSize "
                    "کوچک‌تر باشد")
        starts = list(range(0, n - frame_size + 1, hop)) \
            if n >= frame_size else []
        if not starts:
            err(name, "سیگنال از FrameSize کوتاه‌تر است")
        limits = np.array([[s + 1, s + frame_size]
                           for s in starts], dtype=float)
        return fs, starts, frame_size, limits

    def time_feature_values(x):
        peak = np.max(np.abs(x))
        rms = math.sqrt(np.mean(x ** 2))
        mean_abs = np.mean(np.abs(x))
        std = float(np.std(x, ddof=1)) if len(x) > 1 else 0.0
        centered = x - np.mean(x)
        m2 = np.mean(centered ** 2)
        return {
            "Mean": float(np.mean(x)),
            "RMS": float(rms),
            "PeakValue": float(peak),
            "StandardDeviation": std,
            "ShapeFactor": float(rms / mean_abs)
            if mean_abs else float("nan"),
            "CrestFactor": float(peak / rms)
            if rms else float("nan"),
            "ImpulseFactor": float(peak / mean_abs)
            if mean_abs else float("nan"),
            "ClearanceFactor": float(
                peak / np.mean(np.sqrt(np.abs(x))) ** 2)
            if np.mean(np.sqrt(np.abs(x))) else float("nan"),
            "Skewness": float(
                np.mean(centered ** 3) / m2 ** 1.5)
            if m2 else float("nan"),
            "Kurtosis": float(
                np.mean(centered ** 4) / m2 ** 2)
            if m2 else float("nan"),
        }

    def welch_psd(x, fs):
        n = len(x)
        w = np.hanning(n)
        spec = np.fft.rfft(x * w)
        psd = np.abs(spec) ** 2 / (fs * np.sum(w ** 2))
        if n % 2 == 0:
            psd[1:-1] *= 2
        else:
            psd[1:] *= 2
        freq = np.fft.rfftfreq(n, 1 / fs)
        return psd, freq

    def freq_feature_values(x, fs):
        psd, freq = welch_psd(x, fs)
        total = (getattr(np, "trapezoid", None) or np.trapz)(psd, freq)
        centroid = (getattr(np, "trapezoid", None) or np.trapz)(freq * psd, freq) / total \
            if total else float("nan")
        cum = np.cumsum(psd)
        cum = cum / cum[-1] if cum[-1] else cum
        median_f = float(np.interp(0.5, cum, freq))
        lo_f = float(np.interp(0.005, cum, freq))
        hi_f = float(np.interp(0.995, cum, freq))
        j = int(np.argmax(psd))
        half = psd[j] / 2
        left = j
        while left > 0 and psd[left] > half:
            left -= 1
        right = j
        while right < len(psd) - 1 and psd[right] > half:
            right += 1
        return {
            "MeanFrequency": float(centroid),
            "MedianFrequency": median_f,
            "BandPower": float(total),
            "OccupiedBandwidth": float(hi_f - lo_f),
            "PowerBandwidth": float(freq[right] - freq[left]),
            "PeakAmplitude": float(psd[j]),
            "PeakLocation": float(freq[j]),
        }, psd, freq

    def extract533(it, a):
        if not a or kind_of(a[0]) not in (
                "signalTimeFeatureExtractor",
                "signalFrequencyFeatureExtractor"):
            return ORIG["extract"](it, a)
        kind = kind_of(a[0])
        name = "extract"
        if len(a) < 2:
            err(name, "features = extract(sFE,x) می‌خواهد")
        fields = fields_of(a[0])
        features = TIME_FEATURES \
            if kind == "signalTimeFeatureExtractor" \
            else FREQ_FEATURES
        unsupported = TIME_UNSUPPORTED \
            if kind == "signalTimeFeatureExtractor" else []
        for f in unsupported:
            if logical_of(name, fields.get(f, False), f):
                err(name, f"ویژگی {f} در این گام ساخته نشده "
                    "است (نیمه‌بستهٔ D3)")
        enabled = [f for f in features
                   if logical_of(name, fields.get(f, False),
                                 f)]
        if not enabled:
            err(name, "هیچ ویژگی‌ای فعال نیست؛ دست‌کم یک "
                "ویژگی true شود")
        if is_table(a[1]):
            x, times = timetable_matrix(name, a[1])
            if fields.get("SampleRate") is None or \
                    (isinstance(fields["SampleRate"],
                                np.ndarray)
                     and fields["SampleRate"].size == 0):
                fields = dict(fields)
                fields["SampleRate"] = num(
                    fs_from_times(name, times))
        else:
            x = real_arr(name, a[1], "x")
            if x.shape[0] == 1 and x.shape[1] > 1:
                x = x.T
        fs, starts, frame_size, limits = frames_of(
            name, fields, x)
        if kind == "signalFrequencyFeatureExtractor" \
                and fs is None:
            fs = 1.0
        rows = []
        info_pairs = []
        col = 1
        for f in enabled:
            info_pairs.append((f, num(col)))
            col += x.shape[1]
        for s in starts:
            frame = x[s:s + frame_size]
            row = []
            for f in enabled:
                for ch in range(x.shape[1]):
                    if kind == \
                            "signalTimeFeatureExtractor":
                        row.append(time_feature_values(
                            frame[:, ch])[f])
                    elif f == "WelchPSD":
                        psd, _ = welch_psd(frame[:, ch], fs)
                        row.extend(psd.tolist())
                    else:
                        vals, _, _ = freq_feature_values(
                            frame[:, ch], fs)
                        row.append(vals[f])
            rows.append(row)
        matrix = np.array(rows, dtype=float)
        fmt = fields.get("FeatureFormat", "matrix")
        if fmt == "table":
            names = []
            for f in enabled:
                if x.shape[1] == 1:
                    names.append(f)
                else:
                    names.extend(
                        f"{f}_{ch + 1}"
                        for ch in range(x.shape[1]))
            if matrix.shape[1] == len(names):
                out = TableArray(
                    names,
                    [matrix[:, j:j + 1]
                     for j in range(len(names))])
            else:
                out = matrix
        else:
            out = matrix
        return multi_out(it, [out, struct_of(info_pairs),
                              limits])

    def diagnostic_designer_fn(it, a):
        name = "diagnosticFeatureDesigner"
        session = ""
        if a:
            session = text_of(a[0])
            if session is None or len(a) > 1:
                err(name, "diagnosticFeatureDesigner یا "
                    "diagnosticFeatureDesigner(sessionFile) "
                    "می‌خواهد")
        return make_obj(name, {
            "SessionFile": session,
            "App": "Diagnostic Feature Designer",
        })

    # ---------- identity overrides ----------
    def class533(it, a):
        k = kind_of(a[0]) if a else None
        if k in CLASS_OF:
            return CLASS_OF[k]
        return ORIG["class"](it, a)

    def isa533(it, a):
        k = kind_of(a[0]) if a else None
        if k in CLASS_OF and len(a) == 2:
            t = text_of(a[1])
            if t is not None:
                return np.array([[t.strip() == CLASS_OF[k]]])
        return ORIG["isa"](it, a)

    def isobject533(it, a):
        if a and kind_of(a[0]) in CLASS_OF:
            return np.array([[True]])
        return ORIG["isobject"](it, a)

    def fieldnames533(it, a):
        if a and kind_of(a[0]) in CLASS_OF:
            names = [f for f in a[0].fields
                     if f not in ("PmKind", "Cursor", "Data")]
            return CellArray([[n] for n in names])
        return ORIG["fieldnames"](it, a)

    def properties533(it, a):
        if a and kind_of(a[0]) in CLASS_OF:
            names = [f for f in a[0].fields
                     if f not in ("PmKind", "Cursor", "Data")]
            return CellArray([[n] for n in names])
        return ORIG["properties"](it, a)

    # ---------- registration ----------
    S = {}

    def reg(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, cat)

    def override(name, fn, note):
        S[name] = (fn, ORIG_HELP.get(name, name) + note,
                   ORIG_ARITY.get(name, (-1, 1)),
                   ORIG_CAT.get(name, cat))

    note = "\nگام ۵۳۳: صورت جدول/timetable/ensemble و " \
        "ستون نام‌دار نیز هست (compat533-fa.md)."
    override("faultBandMetrics", fault_band_metrics533, note)
    override("gearConditionMetrics",
             gear_condition_metrics533, note)
    for nm in ("phaseSpaceReconstruction",
               "approximateEntropy", "correlationDimension",
               "lyapunovExponent"):
        override(nm, nonlinear533(nm), note)
    override("class", class533, note)
    override("isa", isa533, note)
    override("isobject", isobject533, note)
    override("fieldnames", fieldnames533, note)
    override("properties", properties533, note)
    S["extract"] = (extract533,
                    ORIG_HELP.get("extract", "extract")
                    + note, (-1, 3),
                    ORIG_CAT.get("extract", cat))
    override("read", read533, note)
    override("readall", readall533, note)
    override("reset", reset533, note)
    override("hasdata", hasdata533, note)

    reg("envspectrum", envspectrum_fn,
        "es = envspectrum(x,fs) یا envspectrum(xt)\n"
        "طیف پوش برای تشخیص ماشین؛ Method پیش‌فرض 'demod' و "
        "Band پیش‌فرض [fs/4 3fs/8] و FilterOrder پیش‌فرض "
        "50؛ [es,f,env,t] نیز مستند است.\n"
        "مثال: fs=1000; t=(0:999)'/fs; "
        "x=(1+0.5*cos(2*pi*10*t)).*cos(2*pi*300*t); "
        "[es,f]=envspectrum(x,fs,'Band',[250 350]); "
        "s=max(es)", (-1, 4))
    reg("tsa", tsa_fn,
        "ta = tsa(x,fs,tp) یا tsa(xt,tp)\n"
        "میانگین هم‌زمان با چرخش؛ Method پیش‌فرض 'linear' و "
        "NumRotations و PulsesPerRotation و ResampleFactor "
        "پیش‌فرض 1؛ [ta,t,p,rpm] نیز مستند است.\n"
        "مثال: fs=500; t=(0:9999)'/fs; "
        "y=sin(2*pi*10*t); ta=tsa(y,fs,0:0.1:19.9); "
        "s=max(ta)", (-1, 4))
    reg("tachorpm", tachorpm_fn,
        "rpm = tachorpm(x,fs)\n"
        "استخراج سرعت چرخش از پالس تاخومتر؛ PulsesPerRev "
        "پیش‌فرض 1 و FitType پیش‌فرض 'smooth'؛ "
        "[rpm,t,tp] نیز مستند است.\n"
        "مثال: fs=1000; t=(0:1999)'/fs; "
        "x=double(mod(t,0.1)<0.05); "
        "[r,tt,tp]=tachorpm(x,fs); s=r(1000)", (-1, 3))
    for nm, desc in (
            ("tsaregular", "سیگنال منظم TSA؛ مؤلفه‌های "
             "orderList و هارمونیک‌ها و باندهای جانبی "
             "NumSidebands (پیش‌فرض 1) نگه داشته می‌شود"),
            ("tsaresidual", "سیگنال ماندهٔ TSA؛ مؤلفه‌های "
             "orderList و هارمونیک‌ها حذف می‌شود"),
            ("tsadifference", "سیگنال تفاضلی TSA؛ سیگنال "
             "منظم و باندهای جانبی حذف می‌شود")):
        reg(nm, tsa_filter(nm),
            f"Y = {nm}(X,fs,rpm,orderList) یا "
            f"{nm}(XT,rpm,orderList)\n{desc}؛ NumHarmonics "
            "پیش‌فرض 2 و Domain پیش‌فرض 'order'؛ [Y,S] نیز "
            "مستند است.\n"
            f"مثال: fs=1000; t=(0:999)'/fs; "
            "X=sin(2*pi*3*t)+sin(2*pi*30*t); "
            f"Y={nm}(X,fs,180,[17]); s=max(Y)", (-1, 2))
    reg("orderspectrum", orderspectrum_fn,
        "spec = orderspectrum(x,fs,rpm) یا "
        "orderspectrum(map,order)\n"
        "طیف میانگین بر حسب مرتبه؛ Window پیش‌فرض "
        "'flattop'؛ [spec,order] نیز مستند است.\n"
        "مثال: fs=1000; t=(0:9999)'/fs; "
        "x=sin(2*pi*30*t); [sp,o]=orderspectrum(x,fs,"
        "600*ones(10000,1)); s=max(sp)", (-1, 2))
    reg("ordertrack", ordertrack_fn,
        "mag = ordertrack(x,fs,rpm,orderlist) یا "
        "ordertrack(map,order,rpm,time,orderlist)\n"
        "ردیابی دامنهٔ RMS مرتبه‌ها؛ [mag,rpm,time] نیز "
        "مستند است.\n"
        "مثال: fs=1000; t=(0:9999)'/fs; "
        "x=2*sin(2*pi*30*t); [m,r,tt]=ordertrack(x,fs,"
        "600*ones(10000,1),3); s=m(1)", (-1, 3))
    reg("signalTimeFeatureExtractor",
        extractor_fn("signalTimeFeatureExtractor",
                     TIME_FEATURES, TIME_UNSUPPORTED),
        "sFE = signalTimeFeatureExtractor(Name,Value)\n"
        "استخراج ویژگی زمانی؛ ویژگی‌ها با true فعال "
        "می‌شوند (Mean و RMS و PeakValue و "
        "StandardDeviation و ShapeFactor و CrestFactor و "
        "ImpulseFactor و ClearanceFactor و Skewness و "
        "Kurtosis) و extract آن‌ها را می‌گیرد.\n"
        "مثال: sFE=signalTimeFeatureExtractor("
        "'SampleRate',1000,'Mean',true,'RMS',true); "
        "f=extract(sFE,[1;2;3;4]); s=f(2)")
    reg("signalFrequencyFeatureExtractor",
        extractor_fn("signalFrequencyFeatureExtractor",
                     FREQ_FEATURES, []),
        "sFE = signalFrequencyFeatureExtractor(Name,Value)\n"
        "استخراج ویژگی فرکانسی از PSD ولچ؛ ویژگی‌ها "
        "MeanFrequency و MedianFrequency و BandPower و "
        "OccupiedBandwidth و PowerBandwidth و "
        "PeakAmplitude و PeakLocation و WelchPSD.\n"
        "مثال: sFE=signalFrequencyFeatureExtractor("
        "'SampleRate',1000,'MeanFrequency',true); "
        "f=extract(sFE,sin(2*pi*0.1*(1:100)')); s=f(1)")
    reg("diagnosticFeatureDesigner",
        diagnostic_designer_fn,
        "diagnosticFeatureDesigner یا "
        "diagnosticFeatureDesigner(sessionFile)\n"
        "برنامهٔ گرافیکی طراحی ویژگی تشخیصی؛ در تراز GUI "
        "باز نمی‌شود و شیء نشست برمی‌گردد (نیمه‌بسته).\n"
        "مثال: app=diagnosticFeatureDesigner; "
        "s=app.App", (0, 1))
    reg("fileEnsembleDatastore", file_ensemble_fn,
        "ens = fileEnsembleDatastore(location,extension)\n"
        "ensemble فایل‌ها؛ ReadFcn و DataVariables و "
        "SelectedVariables و ReadSize تنظیم می‌شود و "
        "read/readall/reset/hasdata دارد.\n"
        "مثال: ens=fileEnsembleDatastore('.','.mat'); "
        "s=ens.NumMembers")
    reg("workspaceEnsemble", workspace_ensemble_fn,
        "ens = workspaceEnsemble(data,Name,Value)\n"
        "ensemble دادهٔ حافظه (جدول یا سلول جدول‌ها)؛ "
        "DataVariables و SelectedVariables و ReadSize و "
        "read/readMember/writeMember/findIndex دارد.\n"
        "مثال: T=table({[1;2]},{[0;1]}); "
        "ens=workspaceEnsemble(T); s=ens.NumMembers")
    reg("readMember", read_member_fn,
        "data = readMember(ensemble,index)\n"
        "خواندن عضو شمارهٔ index ensemble.\n"
        "مثال: T=table({[1;2]},{[0;1]}); "
        "ens=workspaceEnsemble(T); d=readMember(ens,1); "
        "s=height(d)")
    reg("writeMember", write_member_fn,
        "writeMember(wensemble,index,data)\n"
        "نوشتن داده در عضو workspaceEnsemble.\n"
        "مثال: T=table({[1;2]},{[0;1]}); "
        "ens=workspaceEnsemble(T); "
        "writeMember(ens,1,struct('Var1',[5;6])); "
        "d=readMember(ens,1); s=height(d)")
    reg("findIndex", find_index_fn,
        "index = findIndex(ensemble,varname,value)\n"
        "شمارهٔ اعضایی که متغیرشان مقدار داده‌شده است.\n"
        "مثال: T=table([1;2],[10;20]); "
        "ens=workspaceEnsemble(T); "
        "s=findIndex(ens,'Var1',2); s=s(1)")
    reg("refresh", refresh_fn,
        "refresh(ensemble)\nبه‌روزکردن شمار اعضای "
        "ensemble.\n"
        "مثال: T=table([1;2]); ens=workspaceEnsemble(T); "
        "ens=refresh(ens); s=ens.NumMembers")
    reg("writeToLastMemberRead", write_last_fn,
        "writeToLastMemberRead(ensemble,data)\n"
        "نوشتن در آخرین عضو خوانده‌شده.\n"
        "مثال: T=table({[1;2]}); ens=workspaceEnsemble(T); "
        "d=read(ens); writeToLastMemberRead(ens,"
        "struct('Var1',[5;6])); s=ens.NumMembers")
    return S
