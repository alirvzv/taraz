"""گام ۶۵۰ — هستهٔ محاسباتی Database Toolbox.

۲۴ نام مستند و غایب در آغاز لاین (builtin=5130):
sqlite و isopen و execute و exec و fetch و fetchmulti و
sqlread و sqlwrite و sqlupdate و sqlfind و datainsert و
fastinsert و commit و rollback و sqlinnerjoin و
sqlouterjoin و rowfilter و databaseImportOptions و
databaseConnectionOptions و testConnection و
listDataSources و splitsqlquery و executeSQLScript و
sqltableinfo.
قراردادها از صفحه‌های رسمی MathWorks؛ موتور SQLite
(کتابخانهٔ استاندارد پایتون) و اشیا ساختارند و نتیجهٔ
خواندن جدول (table) است. انحراف‌ها D1 تا D8 در
fuzz650-fa.md. ثبت با glob خودکار ext_*.py؛ mr.py دست
نخورد و هیچ نام موجودی override نمی‌شود (close از پیش
بود و دست نخورد).
"""
import math
import os
import re
import sqlite3

_CONNS = {}
_NEXT = [1]
_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    StringArray = H["StringArray"]
    TableArray = H["TableArray"]
    cat = "Database"

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def one(x):
        return np.array([[float(x)]])

    def struct(d):
        d = {k: (one(v) if isinstance(v, (int, float))
                 and not isinstance(v, bool) else v)
             for k, v in d.items()}
        return StructArray(list(d.keys()), [[d]])

    def fields_of(name, v, what="cfg"):
        if not (isinstance(v, StructArray)
                and v.shape == (1, 1)):
            err(name, f"{what} ساختار است")
        return v.data[0][0]

    def text_arg(name, v, what):
        t = text_of(v)
        if t is None:
            err(name, f"{what} رشته است")
        return t.strip()

    def scalar(name, v, what="ورودی"):
        t = text_of(v)
        if t is not None or isinstance(
                v, (CellArray, StructArray, StringArray,
                    TableArray)):
            err(name, f"{what} اسکالر عددی است")
        a = np.asarray(as_array(v), dtype=float)
        if a.size != 1 or not np.isfinite(a.ravel()[0]):
            err(name, f"{what} اسکالر متناهی است")
        return float(a.ravel()[0])

    def cellstr(name, v, what="نام‌ها"):
        t = text_of(v)
        if t is not None:
            return [t.strip()]
        if isinstance(v, StringArray):
            return [x for row in v.data for x in row]
        if isinstance(v, CellArray):
            out = []
            for row in v.data:
                for x in row:
                    tx = text_of(x)
                    if tx is None:
                        err(name, f"{what} سلول رشته‌ای است")
                    out.append(tx.strip())
            return out
        err(name, f"{what} رشته یا سلول رشته‌ای است")

    def cell_of_strs(strs):
        return CellArray([[s for s in strs]])

    def nv_pairs(name, args):
        if len(args) % 2:
            err(name, "جفت نام-مقدار ناقص است")
        out = {}
        for i in range(0, len(args), 2):
            out[text_arg(name, args[i],
                         "نام گزینه").lower()] = args[i + 1]
        return out

    def ident(name, s, what="نام"):
        if not _IDENT.match(s or ""):
            err(name, f"{what} نامعتبر است: {s!r}")
        return '"' + s + '"'

    # ---------- connection registry ----------
    def conn_of(name, v):
        d = fields_of(name, v, "conn")
        if "ConnectionId" not in d:
            err(name, "conn اتصال sqlite است")
        cid = int(np.asarray(as_array(d["ConnectionId"]),
                             dtype=float).ravel()[0])
        rec = _CONNS.get(cid)
        if rec is None or rec["conn"] is None:
            err(name, "اتصال بسته است")
        return cid, rec, d

    def autocommit_off(d):
        t = text_of(d.get("AutoCommit", "on"))
        return (t or "on").strip().lower() == "off"

    def maybe_begin(rec, d):
        if autocommit_off(d) and not rec["conn"].in_transaction:
            rec["conn"].execute("BEGIN")

    def run_sql(name, rec, d, sql, params=()):
        maybe_begin(rec, d)
        try:
            cur = rec["conn"].execute(sql, list(params))
        except sqlite3.Error as e:
            err(name, f"خطای SQL: {e}")
        return cur

    def b_sqlite(it, a):
        name = "sqlite"
        if not 1 <= len(a) <= 2:
            err(name, "sqlite(dbfile) یا sqlite(dbfile,mode)")
        path = text_arg(name, a[0], "dbfile")
        mode = (text_arg(name, a[1], "mode").lower()
                if len(a) == 2 else "connect")
        if mode not in ("connect", "readonly", "create"):
            err(name, "mode یکی از connect/readonly/create است")
        if path != ":memory:":
            if mode in ("connect", "readonly") \
                    and not os.path.exists(path):
                err(name, f"فایل پایگاه داده نیست: {path}")
            if mode == "create" and os.path.exists(path):
                err(name, f"فایل از پیش هست: {path}")
        try:
            if mode == "readonly" and path != ":memory:":
                conn = sqlite3.connect(
                    "file:" + path + "?mode=ro", uri=True,
                    isolation_level=None)
            else:
                conn = sqlite3.connect(path,
                                       isolation_level=None)
        except sqlite3.Error as e:
            err(name, f"اتصال نشد: {e}")
        cid = _NEXT[0]
        _NEXT[0] += 1
        _CONNS[cid] = {"conn": conn, "path": path}
        return struct({
            "Database": path,
            "IsOpen": 1.0,
            "IsReadOnly": 1.0 if mode == "readonly" else 0.0,
            "AutoCommit": "on",
            "Message": "",
            "ConnectionId": float(cid)})

    def b_isopen(it, a):
        name = "isopen"
        if len(a) != 1:
            err(name, "isopen(conn)")
        try:
            conn_of(name, a[0])
            return np.array([[True]])
        except EvalError:
            d = fields_of(name, a[0], "conn")
            if "ConnectionId" in d:
                return np.array([[False]])
            raise

    # ---------- value conversion ----------
    def sanitize(names):
        out, seen = [], {}
        for n in names:
            s = re.sub(r"[^A-Za-z0-9_]", "_", str(n))
            if not s or s[0].isdigit():
                s = "x" + s
            if s in seen:
                seen[s] += 1
                s = f"{s}_{seen[s]}"
            else:
                seen[s] = 1
            out.append(s)
        return out

    def rows_to_table(names, rows):
        names = sanitize(names)
        cols = []
        for j in range(len(names)):
            vals = [r[j] for r in rows]
            if any(isinstance(v, str) for v in vals):
                cols.append(CellArray(
                    [[("" if v is None else str(v))]
                     for v in vals]))
            else:
                cols.append(np.array(
                    [[math.nan if v is None else float(v)]
                     for v in vals], dtype=float)
                    .reshape(len(vals), 1))
        return TableArray(names, cols)

    def format_rows(name, names, rows, fmt):
        fmt = (fmt or "table").lower()
        if fmt == "table":
            return rows_to_table(names, rows)
        if fmt == "cellarray":
            return CellArray(
                [[(one(v) if isinstance(v, (int, float))
                   else ("" if v is None else str(v)))
                  for v in r] for r in rows])
        if fmt == "numeric":
            if any(isinstance(v, str) for r in rows
                   for v in r):
                err(name, "DataReturnFormat numeric با "
                          "ستون متنی نمی‌شود")
            return np.array(
                [[math.nan if v is None else float(v)
                  for v in r] for r in rows],
                dtype=float).reshape(len(rows), len(names))
        if fmt == "structure":
            sn = sanitize(names)
            d = {}
            for j, nm in enumerate(sn):
                vals = [r[j] for r in rows]
                if any(isinstance(v, str) for v in vals):
                    d[nm] = CellArray(
                        [[("" if v is None else str(v))]
                         for v in vals])
                else:
                    d[nm] = np.array(
                        [[math.nan if v is None
                          else float(v)] for v in vals])
            return struct(d)
        err(name, f"DataReturnFormat نامعتبر: {fmt}")

    def col_values(name, col, height):
        """One table column -> list of python values."""
        if isinstance(col, CellArray):
            out = []
            for row in col.data:
                v = row[0] if row else ""
                t = text_of(v)
                if t is not None:
                    out.append(t)
                else:
                    arr = np.asarray(as_array(v), dtype=float)
                    out.append(float(arr.ravel()[0])
                               if arr.size else None)
            return out
        if isinstance(col, StringArray):
            return [row[0] if row else "" for row in col.data]
        arr = np.asarray(as_array(col), dtype=float)
        if arr.ndim == 1:
            arr = arr.reshape(-1, 1)
        return arr  # 2-D numeric block

    def data_to_rows(name, data, colnames=None):
        """-> (names, rows[list of lists])"""
        if isinstance(data, TableArray):
            names, columns = [], []
            for nm, col in zip(data.names, data.cols):
                v = col_values(name, col, data.height)
                if isinstance(v, np.ndarray):
                    if v.shape[1] == 1:
                        names.append(nm)
                        columns.append(
                            [float(x) for x in v.ravel()])
                    else:
                        for k in range(v.shape[1]):
                            names.append(f"{nm}_{k + 1}")
                            columns.append(
                                [float(x) for x in v[:, k]])
                else:
                    names.append(nm)
                    columns.append(v)
            rows = [[columns[j][i] for j in range(len(names))]
                    for i in range(data.height)]
            return (colnames or names), rows
        if isinstance(data, StructArray) and data.shape == (1, 1):
            d = data.data[0][0]
            names = list(d.keys())
            columns = []
            height = None
            for nm in names:
                v = d[nm]
                t = text_of(v)
                if t is not None:
                    columns.append([t])
                    height = height or 1
                elif isinstance(v, (CellArray, StringArray)):
                    cv = col_values(name, v, 0)
                    columns.append(cv)
                    height = len(cv)
                else:
                    arr = np.asarray(as_array(v), dtype=float)
                    columns.append([float(x)
                                    for x in arr.ravel()])
                    height = arr.size
            rows = [[columns[j][i] for j in range(len(names))]
                    for i in range(height or 0)]
            return (colnames or names), rows
        if isinstance(data, CellArray):
            rows = []
            for row in data.data:
                r = []
                for v in row:
                    t = text_of(v)
                    if t is not None:
                        r.append(t)
                    else:
                        arr = np.asarray(as_array(v),
                                         dtype=float)
                        r.append(float(arr.ravel()[0])
                                 if arr.size else None)
                rows.append(r)
            w = len(rows[0]) if rows else len(colnames or [])
            return (colnames or
                    [f"Var{k + 1}" for k in range(w)]), rows
        t = text_of(data)
        if t is not None:
            err(name, "data جدول یا ماتریس یا سلول است")
        arr = np.asarray(as_array(data), dtype=float)
        if arr.ndim == 1:
            arr = arr.reshape(-1, 1)
        rows = [[float(x) for x in r] for r in arr]
        return (colnames or
                [f"Var{k + 1}" for k in range(arr.shape[1])]), rows

    def py_param(v):
        if isinstance(v, float) and math.isnan(v):
            return None
        return v

    def ensure_table(name, rec, d, table, names, rows):
        cols = []
        for j, nm in enumerate(names):
            typ = "REAL"
            for r in rows:
                if isinstance(r[j], str):
                    typ = "TEXT"
                    break
                if r[j] is not None:
                    break
            cols.append(f"{ident(name, nm, 'ستون')} {typ}")
        run_sql(name, rec, d,
                f"CREATE TABLE IF NOT EXISTS "
                f"{ident(name, table, 'جدول')} "
                f"({', '.join(cols)})")

    def insert_rows(name, rec, d, table, names, rows):
        ensure_table(name, rec, d, table, names, rows)
        if not rows:
            return 0
        sql = (f"INSERT INTO {ident(name, table, 'جدول')} "
               f"({', '.join(ident(name, n, 'ستون') for n in names)}) "
               f"VALUES ({', '.join('?' * len(names))})")
        maybe_begin(rec, d)
        try:
            rec["conn"].executemany(
                sql, [[py_param(v) for v in r] for r in rows])
        except sqlite3.Error as e:
            err(name, f"خطای SQL: {e}")
        return len(rows)

    def table_columns(name, rec, table):
        cur = rec["conn"].execute(
            f"PRAGMA table_info({ident(name, table, 'جدول')})")
        info = cur.fetchall()
        if not info:
            err(name, f"جدول نیست: {table}")
        return info  # cid,name,type,notnull,dflt,pk

    # ---------- row filter / import options ----------
    def b_rowfilter(it, a):
        name = "rowfilter"
        if len(a) == 1:
            cols = cellstr(name, a[0], "ستون")
            return struct({
                "VariableNames": cell_of_strs(cols),
                "Column": cols[0], "Operator": "",
                "Value": np.empty((0, 0))})
        if len(a) == 3:
            col = text_arg(name, a[0], "ستون")
            op = text_arg(name, a[1], "عملگر")
            return struct({
                "VariableNames": cell_of_strs([col]),
                "Column": col, "Operator": op,
                "Value": a[2]})
        err(name, "rowfilter(cols) یا rowfilter(col,op,value)")

    def where_of(name, rf):
        """RowFilter struct -> (sql_fragment, params) or None."""
        if rf is None:
            return None
        if isinstance(rf, np.ndarray) and rf.size == 0:
            return None
        t = text_of(rf)
        if t is not None:
            return (t, [])
        d = fields_of(name, rf, "RowFilter")
        col = text_of(d.get("Column", "")) or ""
        op = (text_of(d.get("Operator", "")) or "").strip()
        if not col or not op:
            return None
        if op not in ("=", "<>", "!=", "<", "<=", ">", ">=",
                      "between"):
            err(name, f"عملگر RowFilter نامعتبر: {op}")
        v = d.get("Value")
        tv = text_of(v)
        if op == "between":
            arr = np.asarray(as_array(v), dtype=float).ravel()
            if arr.size != 2:
                err(name, "between دو مقدار می‌خواهد")
            return (f"{ident(name, col, 'ستون')} BETWEEN ? "
                    f"AND ?", [float(arr[0]), float(arr[1])])
        if tv is not None:
            return (f"{ident(name, col, 'ستون')} {op} ?",
                    [tv])
        arr = np.asarray(as_array(v), dtype=float).ravel()
        if arr.size != 1:
            err(name, "مقدار RowFilter اسکالر است")
        return (f"{ident(name, col, 'ستون')} {op} ?",
                [float(arr[0])])

    def opts_of(name, v):
        d = fields_of(name, v, "opts")
        if "SelectedVariableNames" not in d:
            err(name, "opts از databaseImportOptions است")
        return d

    def b_import_options(it, a):
        name = "databaseImportOptions"
        if len(a) < 2:
            err(name, "databaseImportOptions(conn,source)")
        cid, rec, d = conn_of(name, a[0])
        source = text_arg(name, a[1], "source")
        if _IDENT.match(source):
            names = [r[1] for r in
                     table_columns(name, rec, source)]
        else:
            cur = run_sql(name, rec, d,
                          f"SELECT * FROM ({source}) LIMIT 0")
            names = [c[0] for c in cur.description or []]
        opts = {
            "Source": source,
            "VariableNames": cell_of_strs(names),
            "SelectedVariableNames": cell_of_strs(names),
            "ExcludeDuplicates": 0.0,
            "RowFilter": np.empty((0, 0)),
            "VariableNamingRule": "modify"}
        for k, v in nv_pairs(name, a[2:]).items():
            canon = {x.lower(): x for x in opts}
            if k not in canon:
                err(name, f"گزینهٔ ناشناخته: {k}")
            opts[canon[k]] = v
        return struct(opts)

    def read_query(name, rec, d, base_sql, opts, nv,
                   wrap_where=True):
        """Apply opts/NV (MaxRows, RowFilter,
        DataReturnFormat, SelectedVariableNames,
        ExcludeDuplicates) around base_sql."""
        maxrows = None
        fmt = "table"
        rf = None
        selected = None
        distinct = False
        if opts is not None:
            selected = cellstr(
                name, opts["SelectedVariableNames"],
                "SelectedVariableNames")
            allnames = cellstr(name, opts["VariableNames"],
                               "VariableNames")
            if selected == allnames:
                selected = None
            ed = opts.get("ExcludeDuplicates", 0)
            distinct = bool(np.asarray(
                as_array(ed), dtype=float).ravel()[0]) \
                if text_of(ed) is None else \
                text_of(ed).lower() in ("true", "on")
            rf = opts.get("RowFilter")
        for k, v in nv.items():
            if k == "maxrows":
                maxrows = int(scalar(name, v, "MaxRows"))
            elif k == "datareturnformat":
                fmt = text_arg(name, v, "DataReturnFormat")
            elif k == "rowfilter":
                rf = v
            elif k == "selectedvariablenames":
                selected = cellstr(name, v,
                                   "SelectedVariableNames")
            elif k == "excludeduplicates":
                distinct = bool(scalar(
                    name, v, "ExcludeDuplicates"))
            elif k in ("catalog", "schema", "variablenamingrule"):
                pass
            else:
                err(name, f"گزینهٔ ناشناخته: {k}")
        sql = base_sql
        params = []
        w = where_of(name, rf)
        if selected or distinct or w:
            cols = (", ".join(ident(name, c, "ستون")
                              for c in selected)
                    if selected else "*")
            sql = (f"SELECT {'DISTINCT ' if distinct else ''}"
                   f"{cols} FROM ({base_sql})")
            if w:
                sql += f" WHERE {w[0]}"
                params += w[1]
        if maxrows is not None:
            if maxrows < 0:
                err(name, "MaxRows نامنفی است")
            sql += f" LIMIT {maxrows}"
        cur = run_sql(name, rec, d, sql, params)
        names = [c[0] for c in cur.description or []]
        rows = cur.fetchall()
        return format_rows(name, names, rows, fmt)

    # ---------- execute / fetch ----------
    def split_statements(sql):
        parts, buf, quote = [], [], None
        for ch in sql:
            if quote:
                buf.append(ch)
                if ch == quote:
                    quote = None
            elif ch in ("'", '"'):
                quote = ch
                buf.append(ch)
            elif ch == ";":
                s = "".join(buf).strip()
                if s:
                    parts.append(s)
                buf = []
            else:
                buf.append(ch)
        s = "".join(buf).strip()
        if s:
            parts.append(s)
        return parts

    def b_execute(it, a):
        name = "execute"
        if len(a) not in (2, 3):
            err(name, "execute(conn,sqlquery)")
        cid, rec, d = conn_of(name, a[0])
        sql = text_arg(name, a[1], "sqlquery")
        params = []
        if len(a) == 3:
            _, rows = data_to_rows(name, a[2])
            params = [py_param(v) for r in rows for v in r]
        for stmt in split_statements(sql):
            cur = run_sql(name, rec, d, stmt, params)
            cur.fetchall()
            params = []
        return a[0]

    def b_exec(it, a):
        name = "exec"
        if len(a) != 2:
            err(name, "exec(conn,sqlquery)")
        cid, rec, d = conn_of(name, a[0])
        sql = text_arg(name, a[1], "sqlquery")
        cur = run_sql(name, rec, d, sql)
        if cur.description:
            names = [c[0] for c in cur.description]
            data = rows_to_table(names, cur.fetchall())
        else:
            data = rows_to_table([], [])
        return struct({"Data": data, "Message": "",
                       "SQLQuery": sql,
                       "ConnectionId": float(cid)})

    def b_fetch(it, a):
        name = "fetch"
        if len(a) < 1:
            err(name, "fetch(conn,sqlquery)")
        # fetch(cursor) legacy form
        if isinstance(a[0], StructArray) and a[0].shape == (1, 1) \
                and "SQLQuery" in a[0].data[0][0] \
                and "Data" in a[0].data[0][0]:
            return a[0].data[0][0]["Data"]
        if len(a) < 2:
            err(name, "fetch(conn,sqlquery)")
        cid, rec, d = conn_of(name, a[0])
        sql = text_arg(name, a[1], "sqlquery")
        rest = list(a[2:])
        opts = None
        if rest and isinstance(rest[0], StructArray):
            opts = opts_of(name, rest.pop(0))
        return read_query(name, rec, d, sql, opts,
                          nv_pairs(name, rest))

    def multi_results(name, rec, d, sql, fmt, store_errors):
        out = []
        for stmt in split_statements(sql):
            msg = ""
            try:
                cur = run_sql(name, rec, d, stmt)
                if cur.description:
                    names = [c[0] for c in cur.description]
                    data = format_rows(name, names,
                                       cur.fetchall(), fmt)
                else:
                    data = format_rows(name, [], [], fmt)
            except EvalError as e:
                if not store_errors:
                    raise
                msg = str(e)
                data = format_rows(name, [], [], fmt)
            out.append({"Data": data, "Message": msg,
                        "SQLQuery": stmt})
        if not out:
            out = [{"Data": format_rows(name, [], [], fmt),
                    "Message": "", "SQLQuery": ""}]
        return StructArray(["Data", "Message", "SQLQuery"],
                           [out])

    def b_fetchmulti(it, a):
        name = "fetchmulti"
        if len(a) < 2:
            err(name, "fetchmulti(conn,sqlquery)")
        cid, rec, d = conn_of(name, a[0])
        sql = text_arg(name, a[1], "sqlquery")
        nv = nv_pairs(name, a[2:])
        fmt = "table"
        for k, v in nv.items():
            if k == "datareturnformat":
                fmt = text_arg(name, v, "DataReturnFormat")
            elif k == "variablenamingrule":
                pass
            else:
                err(name, f"گزینهٔ ناشناخته: {k}")
        res = multi_results(name, rec, d, sql, fmt, False)
        # documented fields are Data and Metadata
        out = []
        for cell in res.data[0]:
            data = cell["Data"]
            if isinstance(data, TableArray):
                meta = struct({
                    "VariableNames": cell_of_strs(data.names),
                    "NumRows": float(data.height)})
            else:
                meta = struct({
                    "VariableNames": cell_of_strs([]),
                    "NumRows": 0.0})
            out.append({"Data": data, "Metadata": meta})
        return StructArray(["Data", "Metadata"], [out])

    def b_execute_script(it, a):
        name = "executeSQLScript"
        if len(a) < 2:
            err(name, "executeSQLScript(conn,scriptfile)")
        cid, rec, d = conn_of(name, a[0])
        path = text_arg(name, a[1], "scriptfile")
        if not os.path.exists(path):
            err(name, f"فایل اسکریپت نیست: {path}")
        with open(path, encoding="utf-8") as f:
            sql = f.read()
        if len(sql) > 25000:
            err(name, "اسکریپت از 25000 نویسه بلندتر است")
        nv = nv_pairs(name, a[2:])
        fmt, store = "table", False
        for k, v in nv.items():
            if k == "datareturnformat":
                fmt = text_arg(name, v, "DataReturnFormat")
            elif k == "errorhandling":
                store = text_arg(
                    name, v, "ErrorHandling").lower() == "store"
            else:
                err(name, f"گزینهٔ ناشناخته: {k}")
        return multi_results(name, rec, d, sql, fmt, store)

    # ---------- sqlread/write/update/find ----------
    def b_sqlread(it, a):
        name = "sqlread"
        if len(a) < 2:
            err(name, "sqlread(conn,tablename)")
        cid, rec, d = conn_of(name, a[0])
        table = text_arg(name, a[1], "tablename")
        table_columns(name, rec, table)
        rest = list(a[2:])
        opts = None
        if rest and isinstance(rest[0], StructArray):
            opts = opts_of(name, rest.pop(0))
        base = f"SELECT * FROM {ident(name, table, 'جدول')}"
        return read_query(name, rec, d, base, opts,
                          nv_pairs(name, rest))

    def b_sqlwrite(it, a):
        name = "sqlwrite"
        if len(a) < 3:
            err(name, "sqlwrite(conn,tablename,data)")
        cid, rec, d = conn_of(name, a[0])
        table = text_arg(name, a[1], "tablename")
        nv = nv_pairs(name, a[3:])
        for k in nv:
            if k not in ("catalog", "schema", "columntype"):
                err(name, f"گزینهٔ ناشناخته: {k}")
        names, rows = data_to_rows(name, a[2])
        insert_rows(name, rec, d, table, names, rows)
        return a[0]

    def b_insert_like(name):
        def fn(it, a):
            if len(a) != 4:
                err(name, f"{name}(conn,tablename,"
                          "columnnames,data)")
            cid, rec, d = conn_of(name, a[0])
            table = text_arg(name, a[1], "tablename")
            cols = cellstr(name, a[2], "columnnames")
            names, rows = data_to_rows(name, a[3], cols)
            if rows and len(rows[0]) != len(cols):
                err(name, "پهنای data با columnnames نمی‌خواند")
            insert_rows(name, rec, d, table, cols, rows)
            return a[0]
        return fn

    def b_sqlupdate(it, a):
        name = "sqlupdate"
        if len(a) != 4:
            err(name, "sqlupdate(conn,tablename,data,filter)")
        cid, rec, d = conn_of(name, a[0])
        table = text_arg(name, a[1], "tablename")
        table_columns(name, rec, table)
        names, rows = data_to_rows(name, a[2])
        w = where_of(name, a[3])
        if w is None:
            err(name, "filter شرط RowFilter می‌خواهد")
        for r in rows:
            sets = ", ".join(
                f"{ident(name, n, 'ستون')} = ?" for n in names)
            run_sql(name, rec, d,
                    f"UPDATE {ident(name, table, 'جدول')} "
                    f"SET {sets} WHERE {w[0]}",
                    [py_param(v) for v in r] + w[1])
        return a[0]

    def b_sqlfind(it, a):
        name = "sqlfind"
        if len(a) not in (1, 2):
            err(name, "sqlfind(conn)")
        cid, rec, d = conn_of(name, a[0])
        sql = ("SELECT 'main', '', name, type FROM "
               "sqlite_master WHERE type IN ('table','view') "
               "AND name NOT LIKE 'sqlite_%'")
        params = []
        if len(a) == 2:
            pat = text_arg(name, a[1], "pattern")
            sql += " AND name LIKE ?"
            params.append(pat)
        sql += " ORDER BY name"
        cur = run_sql(name, rec, d, sql, params)
        return rows_to_table(
            ["Catalog", "Schema", "Table", "Type"],
            cur.fetchall())

    def b_sqltableinfo(it, a):
        name = "sqltableinfo"
        if len(a) != 2:
            err(name, "sqltableinfo(conn,tablename)")
        cid, rec, d = conn_of(name, a[0])
        table = text_arg(name, a[1], "tablename")
        info = table_columns(name, rec, table)
        cur = run_sql(name, rec, d,
                      f"SELECT COUNT(*) FROM "
                      f"{ident(name, table, 'جدول')}")
        nrows = cur.fetchone()[0]
        return struct({
            "TableName": table,
            "VariableNames": cell_of_strs(
                [r[1] for r in info]),
            "VariableTypes": cell_of_strs(
                [(r[2] or "") for r in info]),
            "PrimaryKey": cell_of_strs(
                [r[1] for r in info if r[5]]),
            "NumRows": float(nrows),
            "NumVariables": float(len(info))})

    def join_impl(name, outer):
        def fn(it, a):
            if len(a) < 3:
                err(name, f"{name}(conn,lefttable,righttable)")
            cid, rec, d = conn_of(name, a[0])
            left = text_arg(name, a[1], "lefttable")
            right = text_arg(name, a[2], "righttable")
            lcols = [r[1] for r in
                     table_columns(name, rec, left)]
            rcols = [r[1] for r in
                     table_columns(name, rec, right)]
            nv = nv_pairs(name, a[3:])
            keys = lkeys = rkeys = None
            maxrows = None
            rf = None
            for k, v in nv.items():
                if k == "keys":
                    keys = cellstr(name, v, "Keys")
                elif k == "leftkeys":
                    lkeys = cellstr(name, v, "LeftKeys")
                elif k == "rightkeys":
                    rkeys = cellstr(name, v, "RightKeys")
                elif k == "maxrows":
                    maxrows = int(scalar(name, v, "MaxRows"))
                elif k == "rowfilter":
                    rf = v
                elif k in ("leftcatalog", "leftschema",
                           "rightcatalog", "rightschema",
                           "variablenamingrule"):
                    pass
                else:
                    err(name, f"گزینهٔ ناشناخته: {k}")
            if keys is not None:
                lkeys = rkeys = keys
            if lkeys is None:
                lkeys = [c for c in lcols if c in rcols]
                rkeys = list(lkeys)
            if not lkeys or len(lkeys) != len(rkeys):
                err(name, "کلید مشترک برای join نیست")
            rkeep = [c for c in rcols if c not in rkeys]
            sel = [f"l.{ident(name, c, 'ستون')}" for c in lcols]
            sel += [f"r.{ident(name, c, 'ستون')}"
                    for c in rkeep]
            on = " AND ".join(
                f"l.{ident(name, lk, 'ستون')} = "
                f"r.{ident(name, rk, 'ستون')}"
                for lk, rk in zip(lkeys, rkeys))
            jt = "LEFT OUTER JOIN" if outer else "INNER JOIN"
            sql = (f"SELECT {', '.join(sel)} FROM "
                   f"{ident(name, left, 'جدول')} l {jt} "
                   f"{ident(name, right, 'جدول')} r ON {on}")
            return read_query(name, rec, d, sql, None,
                              {"maxrows": one(maxrows)}
                              if maxrows is not None else {})
        return fn

    # ---------- transactions ----------
    def txn_impl(name, verb):
        def fn(it, a):
            if len(a) != 1:
                err(name, f"{name}(conn)")
            cid, rec, d = conn_of(name, a[0])
            if rec["conn"].in_transaction:
                rec["conn"].execute(verb)
            return a[0]
        return fn

    # ---------- options / misc ----------
    def b_conn_options(it, a):
        name = "databaseConnectionOptions"
        if len(a) < 1:
            err(name, "databaseConnectionOptions(interface)")
        iface = text_arg(name, a[0], "interface")
        opts = {"Interface": iface, "DataSourceName": "",
                "Server": "", "PortNumber": 0.0,
                "DatabaseName": "", "Vendor": ""}
        canon = {k.lower(): k for k in opts}
        for k, v in nv_pairs(name, a[1:]).items():
            if k not in canon:
                err(name, f"گزینهٔ ناشناخته: {k}")
            opts[canon[k]] = v
        return struct(opts)

    def b_test_connection(it, a):
        name = "testConnection"
        if len(a) < 1:
            err(name, "testConnection(opts)")
        d = fields_of(name, a[0], "opts")
        if "ConnectionId" in d:
            try:
                conn_of(name, a[0])
                return np.array([[True]])
            except EvalError:
                return np.array([[False]])
        iface = (text_of(d.get("Interface", "")) or "").lower()
        dbname = text_of(d.get("DatabaseName", "")) or ""
        ok = iface == "sqlite" and (
            dbname == ":memory:" or os.path.exists(dbname))
        return np.array([[bool(ok)]])

    def b_list_datasources(it, a):
        name = "listDataSources"
        if a:
            err(name, "listDataSources()")
        return rows_to_table(["Name", "Vendor", "Type"], [])

    def b_splitsqlquery(it, a):
        name = "splitsqlquery"
        if len(a) < 2:
            err(name, "splitsqlquery(conn,sqlquery)")
        cid, rec, d = conn_of(name, a[0])
        sql = text_arg(name, a[1], "sqlquery").rstrip(";")
        size = 100000
        for k, v in nv_pairs(name, a[2:]).items():
            if k == "splitsize":
                size = int(scalar(name, v, "SplitSize"))
            else:
                err(name, f"گزینهٔ ناشناخته: {k}")
        if size <= 0:
            err(name, "SplitSize مثبت است")
        cur = run_sql(name, rec, d,
                      f"SELECT COUNT(*) FROM ({sql})")
        total = cur.fetchone()[0]
        if total <= size:
            return StringArray([[sql]])
        queries = [[f"SELECT * FROM ({sql}) "
                    f"LIMIT {size} OFFSET {off}"]
                   for off in range(0, total, size)]
        return StringArray(queries)

    S = {}

    def reg(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, cat)

    pre = ("conn=sqlite(':memory:'); "
           "execute(conn,'CREATE TABLE t (a REAL, b TEXT)'); "
           "sqlwrite(conn,'t',table([1;2],{'x';'y'},"
           "'VariableNames',{'a','b'})); ")
    reg("sqlite", b_sqlite,
        "conn = sqlite(dbfile,mode)\nاتصال SQLite؛ mode "
        "یکی از connect/readonly/create.\n"
        "مثال: conn=sqlite(':memory:'); s=isopen(conn)",
        (1, 1))
    reg("isopen", b_isopen,
        "tf = isopen(conn)\nبازبودن اتصال.\n"
        "مثال: conn=sqlite(':memory:'); s=isopen(conn)",
        (1, 1))
    reg("execute", b_execute,
        "execute(conn,sqlquery)\nاجرای SQL.\n"
        "مثال: conn=sqlite(':memory:'); "
        "execute(conn,'CREATE TABLE t (a REAL)'); "
        "s=isopen(conn)", (2, 1))
    reg("exec", b_exec,
        "curs = exec(conn,sqlquery)\nاجرای SQL و کرسر "
        "ساختاری با Data.\n"
        f"مثال: {pre}c=exec(conn,'SELECT a FROM t'); "
        "s=c.Data.a", (2, 1))
    reg("fetch", b_fetch,
        "data = fetch(conn,sqlquery)\nواردکردن نتیجهٔ SQL "
        "به جدول.\n"
        f"مثال: {pre}d=fetch(conn,'SELECT a FROM t'); "
        "s=d.a", (1, 1))
    reg("fetchmulti", b_fetchmulti,
        "r = fetchmulti(conn,sqlquery)\nچند کوئری؛ ساختار "
        "Data و Metadata.\n"
        f"مثال: {pre}r=fetchmulti(conn,"
        "'SELECT a FROM t; SELECT b FROM t'); "
        "s=r(1).Metadata.NumRows", (2, 1))
    reg("sqlread", b_sqlread,
        "data = sqlread(conn,tablename)\nخواندن جدول پایگاه "
        "داده.\n"
        f"مثال: {pre}d=sqlread(conn,'t'); s=d.a", (2, 1))
    reg("sqlwrite", b_sqlwrite,
        "sqlwrite(conn,tablename,data)\nنوشتن داده در جدول؛ "
        "جدول نیست ساخته می‌شود.\n"
        f"مثال: {pre}d=sqlread(conn,'t'); s=sum(d.a)",
        (3, 1))
    reg("sqlupdate", b_sqlupdate,
        "sqlupdate(conn,tablename,data,filter)\nبه‌روزکردن "
        "ردیف‌های منطبق با RowFilter.\n"
        f"مثال: {pre}sqlupdate(conn,'t',"
        "table(9,'VariableNames',{'a'}),"
        "rowfilter('b','=','x')); d=sqlread(conn,'t'); "
        "s=d.a(1)", (4, 1))
    reg("sqlfind", b_sqlfind,
        "info = sqlfind(conn)\nفرادادهٔ اشیای پایگاه داده.\n"
        f"مثال: {pre}d=sqlfind(conn); s=height(d)", (1, 1))
    reg("datainsert", b_insert_like("datainsert"),
        "datainsert(conn,tablename,columnnames,data)\n"
        "درج داده با نام ستون‌ها.\n"
        "مثال: conn=sqlite(':memory:'); "
        "execute(conn,'CREATE TABLE t (a REAL)'); "
        "datainsert(conn,'t',{'a'},[3;4]); "
        "d=sqlread(conn,'t'); s=sum(d.a)", (4, 1))
    reg("fastinsert", b_insert_like("fastinsert"),
        "fastinsert(conn,tablename,columnnames,data)\n"
        "درج سریع داده با نام ستون‌ها.\n"
        "مثال: conn=sqlite(':memory:'); "
        "execute(conn,'CREATE TABLE t (a REAL)'); "
        "fastinsert(conn,'t',{'a'},[3;4]); "
        "d=sqlread(conn,'t'); s=sum(d.a)", (4, 1))
    reg("commit", txn_impl("commit", "COMMIT"),
        "commit(conn)\nپایدارکردن تراکنش (AutoCommit off).\n"
        "مثال: conn=sqlite(':memory:'); commit(conn); "
        "s=isopen(conn)", (1, 1))
    reg("rollback", txn_impl("rollback", "ROLLBACK"),
        "rollback(conn)\nواگردانی تراکنش (AutoCommit off).\n"
        "مثال: conn=sqlite(':memory:'); rollback(conn); "
        "s=isopen(conn)", (1, 1))
    reg("sqlinnerjoin", join_impl("sqlinnerjoin", False),
        "data = sqlinnerjoin(conn,left,right)\nپیوند درونی "
        "دو جدول بر کلید مشترک.\n"
        f"مثال: {pre}execute(conn,'CREATE TABLE u "
        "(a REAL, c REAL)'); sqlwrite(conn,'u',"
        "table([1;3],[10;30],'VariableNames',{'a','c'})); "
        "d=sqlinnerjoin(conn,'t','u'); s=d.c", (3, 1))
    reg("sqlouterjoin", join_impl("sqlouterjoin", True),
        "data = sqlouterjoin(conn,left,right)\nپیوند بیرونی "
        "چپ دو جدول بر کلید مشترک.\n"
        f"مثال: {pre}execute(conn,'CREATE TABLE u "
        "(a REAL, c REAL)'); sqlwrite(conn,'u',"
        "table([1;3],[10;30],'VariableNames',{'a','c'})); "
        "d=sqlouterjoin(conn,'t','u'); s=height(d)", (3, 1))
    reg("rowfilter", b_rowfilter,
        "rf = rowfilter(col,op,value)\nشرط ردیف برای "
        "sqlread و sqlupdate.\n"
        f"مثال: {pre}d=sqlread(conn,'t','RowFilter',"
        "rowfilter('a','>',1)); s=d.a", (1, 1))
    reg("databaseImportOptions", b_import_options,
        "opts = databaseImportOptions(conn,source)\nگزینه‌های "
        "واردکردن داده.\n"
        f"مثال: {pre}o=databaseImportOptions(conn,'t'); "
        "s=numel(o.VariableNames)", (2, 1))
    reg("databaseConnectionOptions", b_conn_options,
        "opts = databaseConnectionOptions(interface)\n"
        "گزینه‌های اتصال پایگاه داده.\n"
        "مثال: o=databaseConnectionOptions('sqlite',"
        "'DatabaseName',':memory:'); s=testConnection(o)",
        (1, 1))
    reg("testConnection", b_test_connection,
        "tf = testConnection(opts)\nآزمودن اتصال.\n"
        "مثال: conn=sqlite(':memory:'); "
        "s=testConnection(conn)", (1, 1))
    reg("listDataSources", b_list_datasources,
        "ds = listDataSources()\nفهرست منابع دادهٔ ثبت‌شده "
        "(اینجا تهی).\n"
        "مثال: d=listDataSources(); s=height(d)", (0, 1))
    reg("splitsqlquery", b_splitsqlquery,
        "q = splitsqlquery(conn,sqlquery,'SplitSize',n)\n"
        "شکستن کوئری به صفحه‌ها.\n"
        f"مثال: {pre}q=splitsqlquery(conn,"
        "'SELECT * FROM t','SplitSize',1); s=numel(q)",
        (2, 1))
    reg("executeSQLScript", b_execute_script,
        "r = executeSQLScript(conn,scriptfile)\nاجرای فایل "
        "اسکریپت SQL.\n"
        "مثال: conn=sqlite(':memory:'); "
        "f=fullfile(tempdir,'taraz650.sql'); "
        "fid=fopen(f,'w'); fprintf(fid,'SELECT 1 AS a;'); "
        "fclose(fid); r=executeSQLScript(conn,f); "
        "s=r.Data.a", (2, 1))
    reg("sqltableinfo", b_sqltableinfo,
        "info = sqltableinfo(conn,tablename)\nفرادادهٔ جدول.\n"
        f"مثال: {pre}i=sqltableinfo(conn,'t'); "
        "s=i.NumRows", (2, 1))
    return S
