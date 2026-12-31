# -*- coding: utf-8 -*-
"""گام ۱۱۱۴ — خانوادهٔ graph و digraph: بستن رده‌های واقعی
فازینگ ۱۱۱۰ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). mr.py دست نخورد
(لاین دیگری مالک آن است)؛ اصلاح‌ها رهگیری و پچ در همین
فایل‌اند، چون ext_compat1114 در ترتیب الفبایی بارگذاری پیش
از بیشتر ماژول‌های compat می‌نشیند و override بازگشتی زیر
overrideهای بعدی (از جمله ext_compat341) می‌ماند. شاهد پیش
از اصلاح، همان اسکریپت fuzz/fuzz1110.py با بذر 11101110 روی
همین ماشین: ۱۱٬۵۴۷ مورد، ۱۵۸٬۲۳۶ عنصر، ۲٬۲۶۴ ناهمخوانی در
۱۶ رده (D01 تا D16)، سنگین‌ترین D16 با ۱٬۱۵۱ ناهمخوانی.

ریشهٔ مشترک بیشتر رده‌ها این بود که گراف در درون فقط ماتریس
مجاورت بود: جهت‌داری از تقارن حدس زده می‌شد، یال چندگانه و
پادموازی ادغام می‌شد، یال وزن صفر ناپدید می‌شد و نام گره و
سطح شیء جایی نداشت. اکنون graph/digraph شیء واقعی است
(زیرکلاس ndarray با دادهٔ مجاورت وزن‌دار برای سازگاری
خواندن‌های قدیمی، و فرادادهٔ صریح: جهت‌داری، فهرست یال
مرتب‌شده به ترتیب مستند متلب، نام گره‌ها، وزن‌دار بودن).
صورت ماتریس مجاورت سادهٔ قدیمی تراز (centrality(A,...) و
مانند آن، سنجاق‌شده در تست‌های ۳۴۱ و ۲۵۴ و ۳۳۸) دست نخورد
و به مسیر پیشین می‌رود؛ رهگیری فقط روی شیء گراف و سازنده‌ها
و چهار تابع تازه است.

بسته‌شده (هر ۱۶ رده، با معنای مستند MathWorks که لاین
فازینگ خوانده بود):
- D01 shortestpath پیش‌فرض auto: [P,d,edgepath] درست، مقصد
  دست‌نیافتنی مسیر تهی و فاصلهٔ Inf، روش‌های auto و
  unweighted و positive و mixed.
- D02 چندگراف: یال تکراری و پادموازی در ساخت و addedge
  نگه داشته می‌شود؛ numedges و degree و findedge و
  incidence و ismultigraph درست‌اند؛ adjacency وزن‌دار روی
  چندگراف خطاست و simplify با sum و mean و first و last و
  min و max کار می‌کند.
- D03 یال وزن صفر یال موجود با هزینهٔ صفر است.
- D04 نام گره: ساخت با cellstr و string، صورت نام‌ها در
  ساخت عددی و ماتریسی، findnode و neighbors و distances با
  نام، addnode و addedge با نام تازه.
- D05 سطح شیء: class و isa، جدول‌های G.Edges و G.Nodes با
  EndNodes و Weight و Name و height، انتساب
  G.Edges.Weight و G.Nodes.Name، و G+G و عملگرهای دیگر و
  ترانهاده خطا می‌دهند؛ size و numel و length اسکالر شیء
  است و صورت متدی G.degree() نیز کار می‌کند.
- D06 adjacency و incidence و laplacian تنک برمی‌گردانند.
- D07 نرمال‌سازی مرکزیت: betweenness بی‌نرمال‌سازی (بی‌جهت
  تقسیم بر دو)، eigenvector با جمع یک در هر مؤلفه و مقیاس
  سهم مؤلفه و ۱/N برای گره منزوی.
- D08 فراخوانی نوع نادرست خطاست: گونه‌های مرکزیت هر نوع،
  minspantree و laplacian و degree و neighbors و
  biconncomp روی دی‌گراف، maxflow و flipedge و isdag و
  toposort و condensation و indegree و outdegree و
  successors و predecessors و transclosure و
  transreduction روی گراف بی‌جهت.
- D09 conncomp دی‌گراف پیش‌فرض مؤلفه‌های قوی است؛ Type
  weak و strong و OutputForm cell نیز هست.
- D10 صورت‌های ساخت: addedge گره تازه را خودکار می‌افزاید،
  graph و digraph تهی، وزن تهی [] با شمار یا نام گره، و
  omitselfloops در ساخت و simplify.
- D11 تابع و گزینهٔ غایب: edgecount و biconncomp و
  transclosure و transreduction افزوده شد؛ flipedge(G)
  همهٔ یال‌ها را وارونه می‌کند؛ adjacency(G,weights) بردار
  وزن، nearest با Direction و Method، و shortestpathtree
  با 'all' و OutputForm tree و cell و vector.
- D12 inedges و outedges شاخص یال برمی‌گردانند.
- D13 خروجی دوم minspantree بردار پیشین است و خروجی سوم
  shortestpathtree بردار منطقی شاخص یال‌های درخت.
- D14 laplacian وزن‌ها را نادیده می‌گیرد و روی چندگراف و
  خودحلقه خطا می‌دهد.
- D15 مرکزیت جهت‌دار متقارن نمی‌شود: incloseness و
  outcloseness و pagerank جهت‌دار واقعی‌اند.
- D16 مرکزیت پیش‌فرض وزن همهٔ یال‌ها را یک می‌انگارد مگر
  Cost یا Importance داده شود؛ FollowProbability و
  Tolerance و MaxIterations برای pagerank پذیرفته می‌شود.

محدودیت‌های صادقانه: plot و highlight و چیدمان پیاده نشد
(فراخوانی روی شیء گراف به مسیر ماتریسی پیشین می‌رود و رسم
گراف نیست)؛ ساخت با جدول یال و گره صورت پایه‌اش هست ولی
ستون‌های افزودهٔ جدول نگه داشته نمی‌شود؛ نام categorical
نیست؛ جدول رویدادهای bfsearch و dfsearch روی شیء گراف از
مسیر ماتریسی می‌آید و شاخص یال رویداد در چندگراف شاخص یال
ادغام‌شده است؛ توابع عمومی عددی روی شیء گراف (sum و مانند
آن) هنوز دادهٔ مجاورت را می‌خوانند و خطای مستند نمی‌دهند؛
transreduction با حذف آزمایشی و وارسی رسیدن‌پذیری است و
برای گراف بسیار بزرگ کند می‌شود. وابستگی تازه جز numpy
نیست؛ scipy نیز به کار نرفت.
"""
import heapq
from collections import deque


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    TableArray = H["TableArray"]
    SparseArray = H["SparseArray"]

    import mr as _mr

    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for nm in names:
            CATEGORY[nm] = title
    CAT = CATEGORY.get("graph", "گراف")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # -------------------------------------------------- object
    class GraphObj(np.ndarray):
        """MATLAB graph/digraph object.  The ndarray payload is
        the weighted adjacency matrix (parallel weights summed)
        so legacy matrix reads keep working; the truth lives in
        the metadata: directed flag, sorted edge list
        [(s, t, w)] 0-based, node names or None, weighted flag
        (whether Edges has a Weight column)."""

        def __new__(cls, adj, directed, edges, names, weighted):
            obj = np.asarray(adj, dtype=float).view(cls)
            obj._directed = bool(directed)
            obj._edges = list(edges)
            obj._names = list(names) if names is not None else None
            obj._weighted = bool(weighted)
            return obj

        def __array_finalize__(self, obj):
            if obj is None:
                return
            self._directed = getattr(obj, "_directed", False)
            self._edges = getattr(obj, "_edges", [])
            self._names = getattr(obj, "_names", None)
            self._weighted = getattr(obj, "_weighted", False)

        @property
        def n(self):
            return int(self.shape[0]) if self.ndim == 2 else 0

        @property
        def m(self):
            return len(self._edges)

        def copy(self):
            return make_graph(self._directed, self.n,
                              list(self._edges), self._names,
                              self._weighted)

    class GraphTable(TableArray):
        """Edges/Nodes table: height is the row count even when
        there are no variables (unnamed Nodes is n x 0)."""

        _h = 0

        @property
        def height(self):
            return self._h

        def copy(self):
            out = GraphTable(self.names,
                             [_mr._copy_value(c) for c in self.cols],
                             self.rownames)
            out._h = self._h
            return out

    def sorted_edges(directed, edges):
        # MATLAB sorts edges by source then target; undirected
        # EndNodes have s <= t.  Stable: parallel edges keep
        # insertion order (simplify 'first' depends on it).
        norm = []
        for (s, t, w) in edges:
            if not directed and s > t:
                s, t = t, s
            norm.append((int(s), int(t), float(w)))
        norm.sort(key=lambda e: (e[0], e[1]))
        return norm

    def make_graph(directed, n, edges, names=None, weighted=False):
        edges = sorted_edges(directed, edges)
        adj = np.zeros((n, n))
        for (s, t, w) in edges:
            adj[s, t] += w
            if not directed and s != t:
                adj[t, s] += w
        if names is not None:
            names = list(names)
            if len(names) < n:
                names = names + [""] * (n - len(names))
            names = names[:n]
        return GraphObj(adj, directed, edges, names, weighted)

    def rebuild(G, edges=None, n=None, names="keep",
                weighted=None, directed=None):
        return make_graph(
            G._directed if directed is None else directed,
            G.n if n is None else n,
            G._edges if edges is None else edges,
            G._names if names == "keep" else names,
            G._weighted if weighted is None else weighted)

    # -------------------------------------------------- values
    def is_graph(v):
        return isinstance(v, GraphObj)

    def plain(v):
        """Dense float matrix of a numeric/logical/sparse value,
        or None."""
        if isinstance(v, SparseArray):
            a = v.full()
        elif type(v) is np.ndarray:
            a = v
        else:
            return None
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                return None
            a = a.real
        return np.asarray(a, dtype=float)

    def names_of(v):
        """List of names from cellstr / string array / char, or
        None when v is not name-shaped."""
        t = text_of(v)
        if t is not None:
            return [t]
        if isinstance(v, CellArray):
            flat = [x for row in v.data for x in row]
            if all(isinstance(x, str) for x in flat):
                return flat
            return None
        if isinstance(v, StringArray):
            flat = [x for row in v.data for x in row]
            if all(isinstance(x, str) for x in flat):
                return flat
            return None
        return None

    def num_vec(name, v, what):
        a = plain(v)
        if a is None:
            err(name, f"{what} بردار عددی است")
        return a.ravel(order="F")

    def scalar_num(name, v, what):
        a = plain(v)
        if a is None or a.size != 1:
            err(name, f"{what} عدد اسکالر است")
        return float(a.ravel()[0])

    def col(vals, dtype=float):
        return np.array(list(vals), dtype=dtype).reshape(-1, 1)

    def row(vals, dtype=float):
        return np.array([list(vals)], dtype=dtype)

    def num(x):
        return np.array([[float(x)]])

    def logical(x):
        return np.array([[bool(x)]])

    def parse_opts(name, args, keys):
        """Split trailing name-value pairs; keys lowercase.
        Returns (positional, opts dict lowercase->value)."""
        opts = {}
        pos = list(args)
        i = 0
        while i < len(pos):
            t = text_of(pos[i])
            if t is not None and t.strip().lower() in keys \
                    and i + 1 < len(pos):
                opts[t.strip().lower()] = pos[i + 1]
                del pos[i:i + 2]
            else:
                i += 1
        return pos, opts

    def opt_text(name, opts, key, allowed, default=None):
        if key not in opts:
            return default
        t = text_of(opts[key])
        if t is None or t.strip().lower() not in allowed:
            err(name, f"{key} یکی از "
                + " و ".join(f"'{a}'" for a in allowed) + " است")
        return t.strip().lower()

    # -------------------------------------------------- nodes
    def resolve_node(name, G, v, what="گره"):
        t = text_of(v)
        if t is None and isinstance(v, StringArray) \
                and v.shape == (1, 1):
            t = v.data[0][0]
        if t is not None:
            if G._names is not None and t in G._names:
                return G._names.index(t)
            err(name, f"{what} با نام '{t}' در گراف نیست")
        a = plain(v)
        if a is None or a.size != 1:
            err(name, f"{what} شماره یا نام یک گره است")
        x = float(a.ravel()[0])
        if x != int(x) or not 1 <= x <= G.n:
            err(name, f"{what} عدد صحیح میان 1 و {G.n} است")
        return int(x) - 1

    def resolve_nodes(name, G, v, what="گره‌ها"):
        t = text_of(v)
        if t is not None:
            return [resolve_node(name, G, t, what)]
        nm = names_of(v) if isinstance(
            v, (CellArray, StringArray)) else None
        if nm is not None:
            return [resolve_node(name, G, x, what) for x in nm]
        a = plain(v)
        if a is None:
            err(name, f"{what} بردار شماره یا نام گره است")
        if a.dtype == bool or (a.size and np.all(
                (a == 0) | (a == 1)) and a.size == G.n
                and isinstance(v, np.ndarray)
                and v.dtype == bool):
            mask = a.ravel(order="F") != 0
            if mask.size != G.n:
                err(name, f"ماسک منطقی {what} طول {G.n} می‌خواهد")
            return [i for i in range(G.n) if mask[i]]
        vals = a.ravel(order="F")
        out = []
        for x in vals:
            if x != int(x) or not 1 <= x <= G.n:
                err(name, f"{what} عددهای صحیح میان 1 و {G.n}‌اند")
            out.append(int(x) - 1)
        return out

    def wrong_type(name, G, want):
        have = "digraph" if G._directed else "graph"
        err(name, f"تابع برای ورودی {have} تعریف نشده است "
            f"(undefined function '{name}' for input arguments "
            f"of type '{have}'); {want} می‌خواهد")

    def need_directed(name, G):
        if not G._directed:
            wrong_type(name, G, "digraph")

    def need_undirected(name, G):
        if G._directed:
            wrong_type(name, G, "graph")

    # -------------------------------------------------- tables
    def edges_table(G):
        end_nodes = np.array(
            [[s + 1, t + 1] for (s, t, w) in G._edges],
            dtype=float).reshape(-1, 2)
        if G._names is not None:
            # MATLAB EndNodes holds names when nodes are named
            cells = [[G._names[s], G._names[t]]
                     for (s, t, w) in G._edges]
            end_nodes = CellArray(cells, ncols=2)
        names = ["EndNodes"]
        cols = [end_nodes]
        if G._weighted:
            names.append("Weight")
            cols.append(col([w for (s, t, w) in G._edges]))
        out = GraphTable(names, cols)
        out._h = G.m
        return out

    def nodes_table(G):
        if G._names is not None:
            out = GraphTable(
                ["Name"],
                [CellArray([[x] for x in G._names], ncols=1)])
        else:
            out = GraphTable([], [])
        out._h = G.n
        return out

    # -------------------------------------------------- construction
    def check_names(name, names):
        seen = set()
        for x in names:
            if not isinstance(x, str) or x == "":
                err(name, "نام گره رشتهٔ ناتهی است")
            if x in seen:
                err(name, f"نام گره '{x}' دوبار آمده است")
            seen.add(x)

    def edges_from_matrix(name, directed, A, upper=None,
                          omit_loops=False):
        if A.ndim != 2 or A.shape[0] != A.shape[1]:
            err(name, "ماتریس مجاورت مربعی می‌خواهد")
        if np.any(np.isnan(A)):
            err(name, "وزن NaN نمی‌شود")
        n = A.shape[0]
        edges = []
        if directed:
            for i in range(n):
                for j in range(n):
                    if A[i, j] != 0 and not (omit_loops and i == j):
                        edges.append((i, j, float(A[i, j])))
        else:
            if upper is None:
                if not np.array_equal(A, A.T):
                    err(name, "ماتریس مجاورت گراف بی‌جهت باید "
                        "متقارن باشد؛ برای مثلث 'upper' یا "
                        "'lower' بده")
                upper = True
            for i in range(n):
                js = range(i, n) if upper else range(0, i + 1)
                for j in js:
                    if A[i, j] != 0 and not (omit_loops and i == j):
                        edges.append((i, j, float(A[i, j])))
        return n, edges

    def table_edges(name, directed, T):
        """(edges, names, weighted, n) from an EdgeTable."""
        if "EndNodes" not in T.names:
            err(name, "جدول یال ستون EndNodes می‌خواهد")
        end = T.cols[T.names.index("EndNodes")]
        weighted = "Weight" in T.names
        weights = None
        if weighted:
            weights = plain(T.cols[T.names.index("Weight")])
            if weights is None:
                err(name, "ستون Weight عددی است")
            weights = weights.ravel(order="F")
        pairs = []
        names = None
        if isinstance(end, (CellArray, StringArray)):
            rows = end.data
            order = []
            for r in rows:
                pair = []
                for x in r:
                    if x not in order:
                        order.append(x)
                    pair.append(order.index(x))
                pairs.append(tuple(pair))
            names = order
            n = len(order)
        else:
            a = plain(end)
            if a is None or a.ndim != 2 or a.shape[1] != 2:
                err(name, "EndNodes ماتریس m در 2 است")
            pairs = [(int(r[0]) - 1, int(r[1]) - 1) for r in a]
            n = int(a.max()) if a.size else 0
        edges = []
        for k, (s, t) in enumerate(pairs):
            w = float(weights[k]) if weighted else 1.0
            edges.append((s, t, w))
        return edges, names, weighted, n

    def construct(name, directed, args):
        ensure_display_patch()
        args = list(args)
        omit_loops = False
        upper = None
        rest = []
        for a in args:
            t = text_of(a)
            if t is not None and t.strip().lower() \
                    == "omitselfloops":
                omit_loops = True
            elif t is not None and t.strip().lower() in (
                    "upper", "lower") and not directed:
                if upper is not None:
                    err(name, "'upper' و 'lower' با هم نمی‌آیند")
                upper = t.strip().lower() == "upper"
            else:
                rest.append(a)
        args = rest
        if not args:
            return make_graph(directed, 0, [], None, False)
        # graph(G) / digraph(G) conversion
        if len(args) == 1 and is_graph(args[0]):
            G = args[0]
            if G._directed == directed:
                return G.copy()
            if directed:
                edges = []
                for (s, t, w) in G._edges:
                    edges.append((s, t, w))
                    if s != t:
                        edges.append((t, s, w))
            else:
                edges = list(G._edges)
            if omit_loops:
                edges = [e for e in edges if e[0] != e[1]]
            return make_graph(directed, G.n, edges, G._names,
                              G._weighted)
        # EdgeTable [, NodeTable]
        if isinstance(args[0], TableArray) and len(args) <= 2:
            edges, names, weighted, n = table_edges(
                name, directed, args[0])
            if len(args) == 2:
                T = args[1]
                if not isinstance(T, TableArray):
                    err(name, "ورودی دوم جدول گره است")
                if "Name" in T.names:
                    names = names_of(T.cols[T.names.index("Name")])
                    if names is None:
                        err(name, "ستون Name نام گره‌هاست")
                    check_names(name, names)
                    n = len(names)
                else:
                    n = max(n, T.height)
            if omit_loops:
                edges = [e for e in edges if e[0] != e[1]]
            return make_graph(directed, n, edges, names, weighted)
        # adjacency matrix form: A [, names]
        first = plain(args[0])
        if first is not None and first.ndim == 2 \
                and first.shape[0] == first.shape[1] \
                and (first.size != 1 or len(args) == 1) and len(args) <= 2 \
                and (len(args) == 1
                     or names_of(args[1]) is not None):
            logical_in = isinstance(args[0], np.ndarray) \
                and args[0].dtype == bool
            n, edges = edges_from_matrix(
                name, directed, first, upper, omit_loops)
            names = None
            if len(args) == 2:
                names = names_of(args[1])
                if len(names) != n:
                    err(name, "شمار نام‌ها با اندازهٔ ماتریس "
                        "نمی‌خواند")
                check_names(name, names)
            return make_graph(directed, n, edges, names,
                              not logical_in)
        if upper is not None:
            err(name, "'upper' و 'lower' فقط با ماتریس مجاورت "
                "می‌آیند")
        # edge-list form: s, t [, weights [, numnodes|names]]
        if not 2 <= len(args) <= 4:
            err(name, f"{name}(s,t[,weights[,numnodes]]) یا "
                f"{name}(A) یا {name}()")
        s_names = names_of(args[0]) \
            if not isinstance(args[0], np.ndarray) else None
        t_names = names_of(args[1]) \
            if not isinstance(args[1], np.ndarray) else None
        names = None
        if (s_names is None) != (t_names is None):
            err(name, "سرهای یال هر دو شماره یا هر دو نام‌اند")
        if s_names is not None:
            if len(s_names) != len(t_names):
                err(name, "s و t هم‌طول‌اند")
            order = []
            pairs = []
            for x, y in zip(s_names, t_names):
                for v in (x, y):
                    if v not in order:
                        order.append(v)
                pairs.append((order.index(x), order.index(y)))
            names = order
            n = len(order)
        else:
            sv = num_vec(name, args[0], "s")
            tv = num_vec(name, args[1], "t")
            if sv.size != tv.size:
                err(name, "s و t هم‌طول‌اند")
            pairs = []
            for x, y in zip(sv, tv):
                if x != int(x) or y != int(y) or x < 1 or y < 1:
                    err(name, "شمارهٔ گره عدد صحیح مثبت است")
                pairs.append((int(x) - 1, int(y) - 1))
            n = max([max(p) + 1 for p in pairs], default=0)
        weights = None
        weighted = False
        if len(args) >= 3:
            w = plain(args[2])
            if w is None:
                err(name, "وزن‌ها بردار عددی یا []‌اند")
            if w.size:
                weights = w.ravel(order="F")
                if weights.size == 1 and len(pairs) > 1:
                    weights = np.full(len(pairs), weights[0])
                if weights.size != len(pairs):
                    err(name, "شمار وزن‌ها با شمار یال‌ها "
                        "نمی‌خواند")
                if np.any(np.isnan(weights)):
                    err(name, "وزن NaN نمی‌شود")
                weighted = True
        if len(args) == 4:
            extra_names = names_of(args[3]) \
                if not isinstance(args[3], np.ndarray) else None
            if extra_names is not None:
                check_names(name, extra_names)
                if names is not None:
                    # named s/t plus full node list: remap
                    for x in names:
                        if x not in extra_names:
                            err(name, f"نام '{x}' در فهرست "
                                "گره‌ها نیست")
                    pairs = [(extra_names.index(names[s]),
                              extra_names.index(names[t]))
                             for (s, t) in pairs]
                    names = extra_names
                    n = len(names)
                else:
                    if len(extra_names) < n:
                        err(name, "نام‌ها از بزرگ‌ترین شمارهٔ "
                            "گره کمترند")
                    names = extra_names
                    n = len(names)
            else:
                cnt = scalar_num(name, args[3], "numnodes")
                if cnt != int(cnt) or cnt < n:
                    err(name, "numnodes عدد صحیح و دست‌کم "
                        "بزرگ‌ترین شمارهٔ گره است")
                n = int(cnt)
        edges = []
        for k, (s, t) in enumerate(pairs):
            if omit_loops and s == t:
                continue
            w = float(weights[k]) if weighted else 1.0
            edges.append((s, t, w))
        return make_graph(directed, n, edges, names, weighted)

    # -------------------------------------------------- matrices
    def is_multi(G):
        seen = set()
        for (s, t, w) in G._edges:
            if (s, t) in seen:
                return True
            seen.add((s, t))
        return False

    def adjacency_matrix(G, mode="count", weights=None):
        A = np.zeros((G.n, G.n))
        for k, (s, t, w) in enumerate(G._edges):
            if mode == "weighted":
                v = w
            elif mode == "vector":
                v = float(weights[k])
            else:
                v = 1.0
            A[s, t] += v
            if not G._directed and s != t:
                A[t, s] += v
        return A

    def incidence_matrix(G):
        A = np.zeros((G.n, G.m))
        for k, (s, t, w) in enumerate(G._edges):
            if G._directed:
                A[s, k] -= 1.0
                A[t, k] += 1.0
            elif s == t:
                A[s, k] += 2.0
            else:
                A[s, k] += 1.0
                A[t, k] += 1.0
        return A

    def out_adj(G, reverse=False, costs=None):
        """Adjacency list [(to, cost, edge_index)] per node.
        Undirected edges traverse both ways; reverse flips
        directed edges.  Self-loops appear once."""
        adj = [[] for _ in range(G.n)]
        for k, (s, t, w) in enumerate(G._edges):
            c = float(costs[k]) if costs is not None else w
            a, b = (t, s) if reverse else (s, t)
            adj[a].append((b, c, k))
            if not G._directed and s != t:
                adj[b].append((a, c, k))
        for lst in adj:
            lst.sort(key=lambda e: (e[0], e[2]))
        return adj

    def neighbor_ids(G, node, direction="out"):
        out = set()
        for (s, t, w) in G._edges:
            if G._directed:
                if direction == "out" and s == node:
                    out.add(t)
                if direction == "in" and t == node:
                    out.add(s)
            else:
                if s == node:
                    out.add(t)
                if t == node:
                    out.add(s)
        return sorted(out)

    def degrees(G, kind):
        d = np.zeros(G.n)
        for (s, t, w) in G._edges:
            if kind == "degree":
                d[s] += 1
                d[t] += 1
            elif kind == "indegree":
                d[t] += 1
            else:
                d[s] += 1
        return d

    # -------------------------------------------------- shortest paths
    def method_costs(name, G, method):
        """Per-edge costs for a Method, or error.  Returns
        (costs list, unweighted flag)."""
        weights = [w for (s, t, w) in G._edges]
        if method == "unweighted":
            return [1.0] * G.m, True
        if method == "positive" and any(w < 0 for w in weights):
            err(name, "روش 'positive' وزن منفی نمی‌پذیرد؛ "
                "'mixed' را به کار ببر")
        if not G._directed and any(w < 0 for w in weights):
            err(name, "گراف بی‌جهت با وزن منفی کوتاه‌ترین مسیر "
                "ندارد؛ 'Method','unweighted' را به کار ببر")
        return weights, False

    def sssp(name, G, src, method="auto", reverse=False,
              costs=None):
        """(dist, pred_node, pred_edge) from src.  costs, when
        given, are per-edge costs replacing the weights (the
        centrality Cost path); method then only selects the
        algorithm family."""
        if costs is None:
            costs, unweighted = method_costs(name, G, method)
        else:
            unweighted = method == "unweighted"
            if unweighted:
                costs = [1.0] * G.m
        adj = out_adj(G, reverse=reverse, costs=costs)
        n = G.n
        dist = np.full(n, np.inf)
        pred_node = [-1] * n
        pred_edge = [-1] * n
        if n == 0:
            return dist, pred_node, pred_edge
        dist[src] = 0.0
        if any(c < 0 for c in costs):
            # Bellman-Ford (mixed); negative cycle is an error
            for _ in range(n - 1):
                changed = False
                for u in range(n):
                    if not np.isfinite(dist[u]):
                        continue
                    for (v, c, k) in adj[u]:
                        if dist[u] + c < dist[v] - 1e-12:
                            dist[v] = dist[u] + c
                            pred_node[v] = u
                            pred_edge[v] = k
                            changed = True
                if not changed:
                    break
            for u in range(n):
                if not np.isfinite(dist[u]):
                    continue
                for (v, c, k) in adj[u]:
                    if dist[u] + c < dist[v] - 1e-12:
                        err(name, "گراف چرخهٔ منفی دارد؛ "
                            "کوتاه‌ترین مسیر تعریف نمی‌شود")
            return dist, pred_node, pred_edge
        if unweighted:
            dq = deque([src])
            seen = [False] * n
            seen[src] = True
            while dq:
                u = dq.popleft()
                for (v, c, k) in adj[u]:
                    if not seen[v]:
                        seen[v] = True
                        dist[v] = dist[u] + 1.0
                        pred_node[v] = u
                        pred_edge[v] = k
                        dq.append(v)
            return dist, pred_node, pred_edge
        pq = [(0.0, src)]
        done = [False] * n
        while pq:
            d, u = heapq.heappop(pq)
            if done[u]:
                continue
            done[u] = True
            for (v, c, k) in adj[u]:
                nd = d + c
                if nd < dist[v] - 1e-12:
                    dist[v] = nd
                    pred_node[v] = u
                    pred_edge[v] = k
                    heapq.heappush(pq, (nd, v))
        return dist, pred_node, pred_edge

    def all_distances(name, G, method="auto", reverse=False,
                      costs=None):
        if G.n == 0:
            return np.zeros((0, 0))
        return np.array([
            sssp(name, G, s, method, reverse, costs)[0]
            for s in range(G.n)])

    def path_to(pred_node, pred_edge, src, dst):
        """(node list, edge index list) src..dst or ([], [])."""
        if dst == src:
            return [src], []
        if pred_node[dst] < 0:
            return [], []
        nodes = [dst]
        edges = []
        cur = dst
        while cur != src:
            edges.append(pred_edge[cur])
            cur = pred_node[cur]
            if cur < 0:
                return [], []
            nodes.append(cur)
        return nodes[::-1], edges[::-1]

    def parse_method(name, opts):
        return opt_text(name, opts, "method",
                        ("auto", "unweighted", "positive",
                         "mixed"), "auto")

    # -------------------------------------------------- centrality
    _CENT_GRAPH = ("degree", "closeness", "betweenness",
                   "eigenvector", "pagerank")
    _CENT_DIGRAPH = ("indegree", "outdegree", "incloseness",
                     "outcloseness", "betweenness", "pagerank",
                     "hubs", "authorities")

    def edge_vector_opt(name, G, opts, key):
        if key not in opts:
            return None
        v = num_vec(name, opts[key], key)
        if v.size != G.m:
            err(name, f"{key} بردار طول numedges={G.m} است")
        if np.any(np.isnan(v)) or np.any(v < 0):
            err(name, f"{key} نامنفی است")
        return [float(x) for x in v]

    def closeness_values(D):
        n = D.shape[0]
        out = np.zeros(n)
        for i in range(n):
            reach = [j for j in range(n)
                     if j != i and np.isfinite(D[i, j])]
            if reach and n > 1:
                total = sum(D[i, j] for j in reach)
                if total > 0:
                    out[i] = len(reach) ** 2 / ((n - 1) * total)
        return out

    def betweenness_values(G, costs):
        """Brandes, unnormalized; undirected total halved.
        Parallel edges count as distinct shortest paths."""
        adj = out_adj(G, costs=costs)
        n = G.n
        cb = np.zeros(n)
        for s in range(n):
            dist = [np.inf] * n
            sigma = [0.0] * n
            pred = [[] for _ in range(n)]
            dist[s] = 0.0
            sigma[s] = 1.0
            order = []
            pq = [(0.0, s)]
            done = [False] * n
            while pq:
                d, u = heapq.heappop(pq)
                if done[u]:
                    continue
                done[u] = True
                order.append(u)
                for (v, c, k) in adj[u]:
                    nd = d + c
                    if nd < dist[v] - 1e-12:
                        dist[v] = nd
                        sigma[v] = sigma[u]
                        pred[v] = [u]
                        heapq.heappush(pq, (nd, v))
                    elif abs(nd - dist[v]) <= 1e-12 and v != s \
                            and done[v] is False:
                        sigma[v] += sigma[u]
                        pred[v].append(u)
            delta = [0.0] * n
            for u in reversed(order):
                for p in pred[u]:
                    if sigma[u] > 0:
                        delta[p] += (sigma[p] / sigma[u]) \
                            * (1.0 + delta[u])
                if u != s:
                    cb[u] += delta[u]
        if not G._directed:
            cb /= 2.0
        return cb

    def weak_components(G):
        parent = list(range(G.n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for (s, t, w) in G._edges:
            a, b = find(s), find(t)
            if a != b:
                parent[max(a, b)] = min(a, b)
        groups = {}
        for i in range(G.n):
            groups.setdefault(find(i), []).append(i)
        return [groups[k] for k in sorted(groups)]

    def strong_components(G):
        adj = out_adj(G)
        radj = out_adj(G, reverse=True)
        seen = [False] * G.n
        order = []

        def dfs(u):
            seen[u] = True
            for (v, c, k) in adj[u]:
                if not seen[v]:
                    dfs(v)
            order.append(u)

        for i in range(G.n):
            if not seen[i]:
                dfs(i)
        comp = [-1] * G.n
        groups = []
        for u in reversed(order):
            if comp[u] >= 0:
                continue
            stack = [u]
            comp[u] = len(groups)
            group = []
            while stack:
                x = stack.pop()
                group.append(x)
                for (v, c, k) in radj[x]:
                    if comp[v] < 0:
                        comp[v] = len(groups)
                        stack.append(v)
            groups.append(sorted(group))
        groups.sort(key=lambda g: g[0])
        return groups

    # Documented name-value arguments per centrality type
    # (MathWorks centrality table, adjudicated step 1256):
    # Cost only closeness/incloseness/outcloseness/betweenness;
    # Importance degree/indegree/outdegree/pagerank/eigenvector/
    # hubs/authorities; FollowProbability pagerank only;
    # Tolerance/MaxIterations pagerank/eigenvector/hubs/
    # authorities.  'pagerank' itself is documented for BOTH
    # undirected and directed graphs.  Legacy Taraz aliases:
    # 'weights' stands in for Importance or Cost, 'damping' for
    # FollowProbability.
    _CENT_OPTS = {
        "degree": ("importance", "weights"),
        "indegree": ("importance", "weights"),
        "outdegree": ("importance", "weights"),
        "closeness": ("cost", "weights"),
        "incloseness": ("cost", "weights"),
        "outcloseness": ("cost", "weights"),
        "betweenness": ("cost", "weights"),
        "pagerank": ("importance", "weights",
                     "followprobability", "damping",
                     "tolerance", "maxiterations"),
        "eigenvector": ("importance", "weights",
                        "tolerance", "maxiterations"),
        "hubs": ("importance", "weights",
                 "tolerance", "maxiterations"),
        "authorities": ("importance", "weights",
                        "tolerance", "maxiterations"),
    }
    _CENT_OPT_LABEL = {
        "importance": "Importance", "cost": "Cost",
        "followprobability": "FollowProbability",
        "tolerance": "Tolerance",
        "maxiterations": "MaxIterations",
        "weights": "Weights", "damping": "Damping",
    }

    def centrality_values(name, G, kind, opts):
        allowed = _CENT_DIGRAPH if G._directed else _CENT_GRAPH
        if kind not in allowed:
            have = "digraph" if G._directed else "graph"
            err(name, f"مرکزیت '{kind}' برای {have} نیست؛ "
                "گونه‌های این نوع: " + " و ".join(allowed))
        for key in opts:
            if key not in _CENT_OPTS[kind]:
                err(name, f"گزینهٔ "
                    f"'{_CENT_OPT_LABEL.get(key, key)}' برای "
                    f"مرکزیت '{kind}' نیست؛ گزینه‌های مستند این "
                    "گونه: " + " و ".join(
                        _CENT_OPT_LABEL[k]
                        for k in _CENT_OPTS[kind]
                        if k not in ("weights", "damping")))
        importance = edge_vector_opt(name, G, opts, "importance")
        if importance is None:
            importance = edge_vector_opt(name, G, opts, "weights")
        cost = edge_vector_opt(name, G, opts, "cost")
        if cost is None and "weights" in opts:
            cost = importance
        ones = [1.0] * G.m
        imp = importance if importance is not None else ones
        cst = cost if cost is not None else ones
        n = G.n
        if n == 0:
            return np.zeros(0)
        if kind in ("degree", "indegree", "outdegree"):
            d = np.zeros(n)
            for k, (s, t, w) in enumerate(G._edges):
                if kind == "degree":
                    d[s] += imp[k]
                    d[t] += imp[k]
                elif kind == "indegree":
                    d[t] += imp[k]
                else:
                    d[s] += imp[k]
            return d
        if kind in ("closeness", "outcloseness"):
            D = all_distances(name, G, costs=cst)
            return closeness_values(D)
        if kind == "incloseness":
            D = all_distances(name, G, reverse=True, costs=cst)
            return closeness_values(D)
        if kind == "betweenness":
            return betweenness_values(G, cst)
        if kind == "eigenvector":
            A = adjacency_matrix(G, "vector", imp)
            out = np.zeros(n)
            for group in weak_components(G):
                if len(group) == 1:
                    out[group[0]] = 1.0 / n
                    continue
                sub = A[np.ix_(group, group)]
                vals, vecs = np.linalg.eigh(sub)
                v = np.abs(vecs[:, -1])
                if v.sum() == 0:
                    v = np.full(len(group), 1.0 / len(group))
                else:
                    v = v / v.sum()
                v = v * (len(group) / n)
                for k, i in enumerate(group):
                    out[i] = v[k]
            return out
        if kind in ("hubs", "authorities"):
            A = adjacency_matrix(G, "vector", imp)
            U, S, Vt = np.linalg.svd(A)
            v = np.abs(U[:, 0]) if kind == "hubs" \
                else np.abs(Vt[0, :])
            if v.sum() == 0:
                return np.zeros(n)
            return v / v.sum()
        if kind == "pagerank":
            follow = 0.85
            if "followprobability" in opts:
                follow = scalar_num(
                    name, opts["followprobability"],
                    "FollowProbability")
            elif "damping" in opts:
                follow = scalar_num(name, opts["damping"],
                                    "Damping")
            if not 0.0 <= follow <= 1.0:
                err(name, "FollowProbability میان 0 و 1 است")
            for key in ("tolerance", "maxiterations"):
                if key in opts:
                    v = scalar_num(name, opts[key], key)
                    if v <= 0:
                        err(name, f"{key} مثبت است")
            P = np.zeros((n, n))
            out_w = np.zeros(n)
            for k, (s, t, w) in enumerate(G._edges):
                P[s, t] += imp[k]
                out_w[s] += imp[k]
                if not G._directed and s != t:
                    P[t, s] += imp[k]
                    out_w[t] += imp[k]
            for i in range(n):
                if out_w[i] > 0:
                    P[i, :] /= out_w[i]
                else:
                    P[i, :] = 1.0 / n
            if follow == 1.0:
                # stationary distribution by power iteration
                x = np.full(n, 1.0 / n)
                for _ in range(10000):
                    y = P.T @ x
                    if np.max(np.abs(y - x)) < 1e-14:
                        x = y
                        break
                    x = y
                return x
            return np.linalg.solve(
                np.eye(n) - follow * P.T,
                np.full(n, (1.0 - follow) / n))
        err(name, f"گونهٔ مرکزیت '{kind}' شناخته نیست")

    # -------------------------------------------------- MST / flow / topo
    def spanning_forest(G, root=None):
        """Kruskal edge indices + predecessor row.  Root, when
        given, roots its tree; other components root at their
        smallest node."""
        parent = list(range(G.n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        chosen = []
        order = sorted(range(G.m),
                       key=lambda k: (G._edges[k][2], k))
        for k in order:
            s, t, w = G._edges[k]
            if s == t:
                continue
            a, b = find(s), find(t)
            if a != b:
                parent[max(a, b)] = min(a, b)
                chosen.append(k)
        chosen.sort()
        adj = [[] for _ in range(G.n)]
        for k in chosen:
            s, t, w = G._edges[k]
            adj[s].append(t)
            adj[t].append(s)
        pred = [0] * G.n
        seen = [False] * G.n
        starts = []
        if root is not None:
            starts.append(root)
        starts += [i for i in range(G.n) if i != root]
        for start in starts:
            if seen[start]:
                continue
            seen[start] = True
            dq = deque([start])
            while dq:
                u = dq.popleft()
                for v in sorted(adj[u]):
                    if not seen[v]:
                        seen[v] = True
                        pred[v] = u + 1
                        dq.append(v)
        return chosen, pred

    def max_flow(G, src, dst):
        """Dinic on capacities (weights, parallel summed).
        Returns (value, flow per edge, source-side cut set)."""
        n = G.n
        cap = {}
        for k, (s, t, w) in enumerate(G._edges):
            cap.setdefault((s, t), []).append(k)
        adj = [[] for _ in range(n)]
        # residual edges: [to, capacity, reverse index, edge ids]
        def add_edge(u, v, c, ids):
            adj[u].append([v, c, len(adj[v]), ids, 0.0])
            adj[v].append([u, 0.0, len(adj[u]) - 1, [], 0.0])

        for (s, t), ids in cap.items():
            total = sum(G._edges[k][2] for k in ids)
            if total < 0:
                err("maxflow", "ظرفیت یال نامنفی است")
            if s != t and total > 0:
                add_edge(s, t, total, ids)
        flow = 0.0
        while True:
            level = [-1] * n
            level[src] = 0
            dq = deque([src])
            while dq:
                u = dq.popleft()
                for e in adj[u]:
                    if e[1] > 1e-12 and level[e[0]] < 0:
                        level[e[0]] = level[u] + 1
                        dq.append(e[0])
            if level[dst] < 0:
                break
            it = [0] * n

            def dfs(u, f):
                if u == dst:
                    return f
                while it[u] < len(adj[u]):
                    e = adj[u][it[u]]
                    if e[1] > 1e-12 and level[e[0]] == level[u] + 1:
                        pushed = dfs(e[0], min(f, e[1]))
                        if pushed > 1e-12:
                            e[1] -= pushed
                            adj[e[0]][e[2]][1] += pushed
                            e[4] += pushed
                            return pushed
                    it[u] += 1
                return 0.0

            while True:
                pushed = dfs(src, np.inf)
                if pushed <= 1e-12:
                    break
                flow += pushed
        per_edge = [0.0] * G.m
        for u in range(n):
            for e in adj[u]:
                if e[3] and e[4] > 0:
                    # fill parallel edges in order
                    left = e[4]
                    for k in e[3]:
                        take = min(left, G._edges[k][2])
                        per_edge[k] = take
                        left -= take
        seen = [False] * n
        stack = [src]
        seen[src] = True
        while stack:
            u = stack.pop()
            for e in adj[u]:
                if e[1] > 1e-12 and not seen[e[0]]:
                    seen[e[0]] = True
                    stack.append(e[0])
        cut = [i for i in range(n) if seen[i]]
        return flow, per_edge, cut

    def topo_order(name, G):
        adj = out_adj(G)
        indeg = [0] * G.n
        for (s, t, w) in G._edges:
            indeg[t] += 1
        ready = sorted(i for i in range(G.n) if indeg[i] == 0)
        out = []
        while ready:
            u = ready.pop(0)
            out.append(u)
            for (v, c, k) in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    ready.append(v)
            ready.sort()
        if len(out) != G.n:
            err(name, "گراف چرخه دارد و ترتیب توپولوژیک ندارد")
        return out

    def reachability(G):
        adj = out_adj(G)
        reach = []
        for s in range(G.n):
            seen = [False] * G.n
            stack = [v for (v, c, k) in adj[s]]
            while stack:
                u = stack.pop()
                if seen[u]:
                    continue
                seen[u] = True
                stack.extend(v for (v, c, k) in adj[u])
            reach.append(seen)
        return reach

    # -------------------------------------------------- handlers
    # Each returns a value, or None to delegate to the previous
    # path (plain adjacency-matrix forms stay legacy).
    def h_graph(it, a, req):
        return construct("graph", False, a)

    def h_digraph(it, a, req):
        return construct("digraph", True, a)

    def h_numnodes(it, a, req):
        if a and is_graph(a[0]):
            return num(a[0].n)
        return None

    def h_numedges(it, a, req):
        if a and is_graph(a[0]):
            return num(a[0].m)
        return None

    def h_ismultigraph(it, a, req):
        if a and is_graph(a[0]):
            return logical(is_multi(a[0]))
        return None

    def degree_handler(kind):
        def run(it, a, req):
            if not a or not is_graph(a[0]):
                return None
            G = a[0]
            if kind == "degree":
                need_undirected(kind, G)
            else:
                need_directed(kind, G)
            d = degrees(G, kind)
            if len(a) == 1:
                return col(d)
            if len(a) == 2:
                nodes = resolve_nodes(kind, G, a[1])
                return col([d[i] for i in nodes])
            err(kind, f"{kind}(G) یا {kind}(G,nodeIDs)")
        return run

    def neighbors_handler(kind, direction):
        def run(it, a, req):
            if not a or not is_graph(a[0]):
                return None
            G = a[0]
            if kind == "neighbors":
                need_undirected(kind, G)
            else:
                need_directed(kind, G)
            if len(a) != 2:
                err(kind, f"{kind}(G,nodeID)")
            node = resolve_node(kind, G, a[1])
            return col([i + 1 for i in neighbor_ids(
                G, node, direction)])
        return run

    def h_adjacency(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) == 1:
            return SparseArray(adjacency_matrix(G, "count"))
        if len(a) == 2:
            t = text_of(a[1])
            if t is not None:
                mode = t.strip().lower()
                if mode == "weighted":
                    if is_multi(G):
                        err("adjacency", "adjacency وزن‌دار روی "
                            "چندگراف تعریف نمی‌شود؛ نخست simplify "
                            "کن")
                    return SparseArray(
                        adjacency_matrix(G, "weighted"))
                if mode == "unweighted":
                    return SparseArray(
                        adjacency_matrix(G, "count"))
                err("adjacency", "adjacency(G)، "
                    "adjacency(G,'weighted') یا "
                    "adjacency(G,weights)")
            w = num_vec("adjacency", a[1], "weights")
            if w.size != G.m:
                err("adjacency", "بردار وزن طول numedges است")
            if is_multi(G):
                err("adjacency", "adjacency با بردار وزن روی "
                    "چندگراف تعریف نمی‌شود؛ نخست simplify کن")
            return SparseArray(adjacency_matrix(
                G, "vector", [float(x) for x in w]))
        err("adjacency", "adjacency(G[,weights])")

    def h_incidence(it, a, req):
        if a and is_graph(a[0]) and len(a) == 1:
            return SparseArray(incidence_matrix(a[0]))
        return None

    def h_laplacian(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        need_undirected("laplacian", G)
        if is_multi(G):
            err("laplacian", "laplacian روی چندگراف تعریف "
                "نمی‌شود؛ نخست simplify کن")
        if any(s == t for (s, t, w) in G._edges):
            err("laplacian", "laplacian با خودحلقه تعریف "
                "نمی‌شود")
        A = adjacency_matrix(G, "count")
        L = np.diag(A.sum(axis=1)) - A
        return SparseArray(L)

    def h_findnode(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) != 2:
            err("findnode", "findnode(G,nodeID) یا "
                "findnode(G,nodeName)")
        nm = names_of(a[1]) if not isinstance(
            a[1], np.ndarray) else None
        if nm is not None:
            out = []
            for x in nm:
                out.append(G._names.index(x) + 1
                           if G._names is not None
                           and x in G._names else 0)
            return col(out)
        vals = num_vec("findnode", a[1], "nodeID")
        return col([int(x) if x == int(x) and 1 <= x <= G.n
                    else 0 for x in vals])

    def edge_pairs_arg(name, G, a):
        """[(s,t)] from s,t args (ids or names), scalar flag."""
        s_nm = names_of(a[0]) if not isinstance(
            a[0], np.ndarray) else None
        t_nm = names_of(a[1]) if not isinstance(
            a[1], np.ndarray) else None
        if (s_nm is None) != (t_nm is None):
            err(name, "سرهای یال هر دو شماره یا هر دو نام‌اند")
        if s_nm is not None:
            if len(s_nm) != len(t_nm):
                err(name, "s و t هم‌طول‌اند")
            return [(resolve_node(name, G, x),
                     resolve_node(name, G, y))
                    for x, y in zip(s_nm, t_nm)], len(s_nm) == 1
        sv = num_vec(name, a[0], "s")
        tv = num_vec(name, a[1], "t")
        if sv.size != tv.size:
            err(name, "s و t هم‌طول‌اند")
        pairs = []
        for x, y in zip(sv, tv):
            if x != int(x) or y != int(y) \
                    or not 1 <= x <= G.n or not 1 <= y <= G.n:
                err(name, "شمارهٔ گره میان 1 و numnodes است")
            pairs.append((int(x) - 1, int(y) - 1))
        return pairs, len(pairs) == 1

    def matching_edges(G, s, t):
        out = []
        for k, (a, b, w) in enumerate(G._edges):
            if (a, b) == (s, t) or (not G._directed
                                    and (a, b) == (t, s)):
                out.append(k)
        return out

    def h_findedge(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) == 1:
            return multi_out(it, [
                col([s + 1 for (s, t, w) in G._edges]),
                col([t + 1 for (s, t, w) in G._edges])])
        if len(a) == 2:
            idx = num_vec("findedge", a[1], "edgeID")
            ss, tt = [], []
            for x in idx:
                if x != int(x) or not 1 <= x <= G.m:
                    err("findedge", "edgeID میان 1 و "
                        "numedges است")
                s, t, w = G._edges[int(x) - 1]
                ss.append(s + 1)
                tt.append(t + 1)
            return multi_out(it, [col(ss), col(tt)])
        if len(a) == 3:
            pairs, scalar = edge_pairs_arg("findedge", G, a[1:])
            if scalar:
                hits = matching_edges(G, *pairs[0])
                return col([k + 1 for k in hits]) if hits \
                    else num(0)
            return col([
                (matching_edges(G, s, t) or [-1])[0] + 1
                for (s, t) in pairs])
        err("findedge", "findedge(G)، findedge(G,edgeID) یا "
            "findedge(G,s,t)")

    def h_edgecount(it, a, req):
        if a and is_graph(a[0]):
            G = a[0]
            if len(a) == 1:
                return num(G.m)
            if len(a) == 3:
                pairs, scalar = edge_pairs_arg(
                    "edgecount", G, a[1:])
                return col([len(matching_edges(G, s, t))
                            for (s, t) in pairs])
            err("edgecount", "edgecount(G,s,t)")
        return matrix_form("edgecount", it, a, req)

    def h_distances(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        pos, opts = parse_opts("distances", a[1:], ("method",))
        method = parse_method("distances", opts)
        if len(pos) == 0:
            return all_distances("distances", G, method)
        if len(pos) in (1, 2):
            # Documented: s and t are node subsets (scalar,
            # vector, or names); d(i,j) is the distance from
            # s(i) to t(j), and distances(G,s) is |s| x numnodes.
            srcs = resolve_nodes("distances", G, pos[0],
                                 "گرهٔ مبدأ")
            if len(set(srcs)) != len(srcs):
                err("distances", "شمارهٔ گره‌های مبدأ باید "
                    "یکتا باشد (Source node IDs must be unique)")
            rows = [sssp("distances", G, s, method)[0]
                    for s in srcs]
            if len(pos) == 1:
                return np.array(rows, dtype=float).reshape(
                    len(srcs), G.n)
            tgts = resolve_nodes("distances", G, pos[1],
                                 "گرهٔ مقصد")
            if len(set(tgts)) != len(tgts):
                err("distances", "شمارهٔ گره‌های مقصد باید "
                    "یکتا باشد (Target node IDs must be unique)")
            return np.array(
                [[r[t] for t in tgts] for r in rows],
                dtype=float).reshape(len(srcs), len(tgts))
        err("distances", "distances(G)، distances(G,s) یا "
            "distances(G,s,t)")

    def h_shortestpath(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        pos, opts = parse_opts("shortestpath", a[1:],
                               ("method",))
        if len(pos) != 2:
            err("shortestpath", "shortestpath(G,s,t)")
        method = parse_method("shortestpath", opts)
        s = resolve_node("shortestpath", G, pos[0])
        t = resolve_node("shortestpath", G, pos[1])
        dist, pred_node, pred_edge = sssp(
            "shortestpath", G, s, method)
        nodes, edges = path_to(pred_node, pred_edge, s, t)
        path = row([i + 1 for i in nodes]) if nodes \
            else np.zeros((1, 0))
        return multi_out(it, [
            path, num(dist[t]),
            row([k + 1 for k in edges]) if edges
            else np.zeros((1, 0))])

    def h_shortestpathtree(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        pos, opts = parse_opts(
            "shortestpathtree", a[1:], ("method", "outputform"))
        method = parse_method("shortestpathtree", opts)
        form = opt_text("shortestpathtree", opts, "outputform",
                        ("tree", "cell", "vector"), "tree")
        if not 1 <= len(pos) <= 2:
            err("shortestpathtree",
                "shortestpathtree(G,s[,t])")

        def is_all(v):
            t = text_of(v)
            return t is not None and t.strip().lower() == "all"

        src_all = is_all(pos[0])
        dst_all = len(pos) == 2 and is_all(pos[1])
        if src_all and len(pos) == 1:
            err("shortestpathtree", "'all' با مقصد می‌آید: "
                "shortestpathtree(G,'all',t)")
        if len(pos) == 2 and not src_all and not dst_all:
            # single target: path tree, scalar distance
            s = resolve_node("shortestpathtree", G, pos[0])
            t = resolve_node("shortestpathtree", G, pos[1])
            dist, pred_node, pred_edge = sssp(
                "shortestpathtree", G, s, method)
            nodes, edges = path_to(pred_node, pred_edge, s, t)
            tree_edges = [G._edges[k] for k in edges]
            E = np.zeros((G.m, 1), dtype=bool)
            for k in edges:
                E[k, 0] = True
            TR = rebuild(G, edges=tree_edges)
            if form == "vector":
                pred = [0] * G.n
                for i in range(1, len(nodes)):
                    pred[nodes[i]] = nodes[i - 1] + 1
                TR = row(pred)
            elif form == "cell":
                TR = CellArray(
                    [[row([i + 1 for i in nodes])]], ncols=1)
            return multi_out(it, [TR, num(dist[t]), E])
        reverse = src_all
        anchor = resolve_node(
            "shortestpathtree", G, pos[1] if src_all else pos[0])
        dist, pred_node, pred_edge = sssp(
            "shortestpathtree", G, anchor, method,
            reverse=reverse)
        tree_edges = []
        E = np.zeros((G.m, 1), dtype=bool)
        pred = [0] * G.n
        for v in range(G.n):
            if v != anchor and pred_edge[v] >= 0:
                k = pred_edge[v]
                tree_edges.append(G._edges[k])
                E[k, 0] = True
                pred[v] = pred_node[v] + 1
        if form == "vector":
            TR = row(pred)
        elif form == "cell":
            cells = []
            for v in range(G.n):
                nodes, _e = path_to(pred_node, pred_edge,
                                    anchor, v)
                if reverse:
                    nodes = nodes[::-1]
                cells.append([row([i + 1 for i in nodes])
                              if nodes else np.zeros((1, 0))])
            TR = CellArray(cells, ncols=1)
        else:
            TR = rebuild(G, edges=tree_edges)
        return multi_out(it, [TR, col(dist), E])

    def h_nearest(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        pos, opts = parse_opts(
            "nearest", a[1:], ("method", "direction"))
        if len(pos) != 2:
            err("nearest", "nearest(G,s,d)")
        method = parse_method("nearest", opts)
        direction = opt_text("nearest", opts, "direction",
                             ("outgoing", "incoming"),
                             "outgoing")
        s = resolve_node("nearest", G, pos[0])
        radius = scalar_num("nearest", pos[1], "d")
        if radius < 0:
            err("nearest", "d نامنفی است")
        dist = sssp("nearest", G, s, method,
                    reverse=direction == "incoming")[0]
        # Documented: nodes are sorted from nearest to
        # furthest; ties keep ascending node index so the
        # order is deterministic.
        hits = [(dist[i], i) for i in range(G.n)
                if i != s and dist[i] <= radius]
        hits.sort(key=lambda h: (h[0], h[1]))
        return multi_out(it, [
            col([i + 1 for (d, i) in hits]),
            col([d for (d, i) in hits])])

    def h_centrality(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) < 2 or text_of(a[1]) is None:
            err("centrality", "centrality(G,kind)")
        kind = text_of(a[1]).strip().lower()
        pos, opts = parse_opts(
            "centrality", a[2:],
            ("importance", "cost", "followprobability",
             "tolerance", "maxiterations", "weights",
             "damping"))
        if pos:
            err("centrality", "گزینهٔ ناشناخته: "
                + repr(text_of(pos[0]) or pos[0]))
        return col(centrality_values("centrality", G, kind,
                                     opts))

    def h_conncomp(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        pos, opts = parse_opts(
            "conncomp", a[1:], ("type", "outputform"))
        if pos:
            err("conncomp", "conncomp(G[,'Type',...])")
        ctype = opt_text("conncomp", opts, "type",
                         ("weak", "strong"),
                         "strong" if G._directed else "weak")
        form = opt_text("conncomp", opts, "outputform",
                        ("vector", "cell"), "vector")
        groups = strong_components(G) if ctype == "strong" \
            and G._directed else weak_components(G)
        bins = [0] * G.n
        for bi, group in enumerate(groups):
            for i in group:
                bins[i] = bi + 1
        sizes = row([len(g) for g in groups])
        if form == "cell":
            cells = [[row([i + 1 for i in g])] for g in groups]
            return multi_out(it, [
                CellArray([[c[0] for c in cells]],
                          ncols=len(cells))
                if cells else CellArray([[]]), sizes])
        return multi_out(it, [row(bins), sizes])

    def h_minspantree(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        need_undirected("minspantree", G)
        pos, opts = parse_opts(
            "minspantree", a[1:], ("type", "method", "root"))
        if pos:
            err("minspantree", "minspantree(G[,'Type',...])")
        ttype = opt_text("minspantree", opts, "type",
                         ("forest", "tree"), "forest")
        opt_text("minspantree", opts, "method",
                 ("sparse", "dense"), "sparse")
        root = None
        if "root" in opts:
            root = resolve_node("minspantree", G, opts["root"])
        chosen, pred = spanning_forest(G, root)
        if ttype == "tree" and len(chosen) != max(G.n - 1, 0):
            err("minspantree", "گراف همبند نیست و درخت پوشای "
                "یگانه ندارد؛ 'Type','forest' را به کار ببر")
        T = rebuild(G, edges=[G._edges[k] for k in chosen])
        return multi_out(it, [T, row(pred)])

    def h_maxflow(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        need_directed("maxflow", G)
        if len(a) != 3:
            err("maxflow", "maxflow(G,s,t)")
        s = resolve_node("maxflow", G, a[1])
        t = resolve_node("maxflow", G, a[2])
        if s == t:
            err("maxflow", "مبدأ و مقصد یکی نیستند")
        value, per_edge, cut = max_flow(G, s, t)
        flow_edges = []
        for k, (x, y, w) in enumerate(G._edges):
            if per_edge[k] > 0:
                flow_edges.append((x, y, per_edge[k]))
        GF = rebuild(G, edges=flow_edges, weighted=True)
        rest = [i for i in range(G.n) if i not in cut]
        return multi_out(it, [
            num(value), GF,
            col([i + 1 for i in cut]),
            col([i + 1 for i in rest])])

    def h_toposort(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        need_directed("toposort", G)
        pos, opts = parse_opts("toposort", a[1:], ("order",))
        opt_text("toposort", opts, "order",
                 ("stable", "unstable"), "stable")
        return row([i + 1 for i in topo_order("toposort", G)])

    def h_isdag(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        need_directed("isdag", a[0])
        try:
            topo_order("isdag", a[0])
            return logical(True)
        except EvalError:
            return logical(False)

    def h_condensation(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        need_directed("condensation", G)
        groups = strong_components(G)
        comp = [0] * G.n
        for bi, group in enumerate(groups):
            for i in group:
                comp[i] = bi
        edges = []
        seen = set()
        for (s, t, w) in G._edges:
            if comp[s] != comp[t] \
                    and (comp[s], comp[t]) not in seen:
                seen.add((comp[s], comp[t]))
                edges.append((comp[s], comp[t], 1.0))
        return make_graph(True, len(groups), edges, None, False)

    def h_inedges_outedges(kind):
        def run(it, a, req):
            if not a or not is_graph(a[0]):
                return None
            G = a[0]
            if len(a) != 2:
                err(kind, f"{kind}(G,nodeID)")
            node = resolve_node(kind, G, a[1])
            out = []
            for k, (s, t, w) in enumerate(G._edges):
                if kind == "inedges" and (t == node or (
                        not G._directed and s == node)):
                    out.append(k + 1)
                if kind == "outedges" and (s == node or (
                        not G._directed and t == node)):
                    out.append(k + 1)
            return col(out)
        return run

    def grow_names(G, new_names):
        names = list(G._names) if G._names is not None \
            else [""] * G.n
        return names + list(new_names)

    def h_addedge(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) == 2 and isinstance(a[1], TableArray):
            edges, names, weighted, n = table_edges(
                "addedge", G._directed, a[1])
            if names is not None:
                err("addedge", "جدول یال با نام گره در این "
                    "صورت پشتیبانی نمی‌شود")
            new_n = max(G.n, n)
            return rebuild(
                G, edges=G._edges + edges, n=new_n,
                weighted=G._weighted or weighted)
        if not 3 <= len(a) <= 4:
            err("addedge", "addedge(G,s,t[,weights])")
        s_nm = names_of(a[1]) if not isinstance(
            a[1], np.ndarray) else None
        t_nm = names_of(a[2]) if not isinstance(
            a[2], np.ndarray) else None
        names = G._names
        n = G.n
        if (s_nm is None) != (t_nm is None):
            err("addedge", "سرهای یال هر دو شماره یا هر دو "
                "نام‌اند")
        if s_nm is not None:
            if len(s_nm) != len(t_nm):
                err("addedge", "s و t هم‌طول‌اند")
            order = list(names) if names is not None \
                else [""] * n
            pairs = []
            for x, y in zip(s_nm, t_nm):
                for v in (x, y):
                    if v not in order:
                        order.append(v)
                pairs.append((order.index(x), order.index(y)))
            names = order
            n = len(order)
        else:
            sv = num_vec("addedge", a[1], "s")
            tv = num_vec("addedge", a[2], "t")
            if sv.size != tv.size:
                err("addedge", "s و t هم‌طول‌اند")
            pairs = []
            for x, y in zip(sv, tv):
                if x != int(x) or y != int(y) or x < 1 or y < 1:
                    err("addedge", "شمارهٔ گره عدد صحیح مثبت است")
                pairs.append((int(x) - 1, int(y) - 1))
            if pairs:
                n = max(n, max(max(p) for p in pairs) + 1)
            if names is not None and n > G.n:
                names = list(names) + [""] * (n - G.n)
        weights = None
        weighted = G._weighted
        if len(a) == 4:
            w = num_vec("addedge", a[3], "weights")
            if w.size == 1 and len(pairs) > 1:
                w = np.full(len(pairs), w[0])
            if w.size != len(pairs):
                err("addedge", "شمار وزن‌ها با شمار یال‌ها "
                    "نمی‌خواند")
            if np.any(np.isnan(w)):
                err("addedge", "وزن NaN نمی‌شود")
            weights = [float(x) for x in w]
            weighted = True
        edges = list(G._edges)
        for k, (s, t) in enumerate(pairs):
            edges.append((s, t, weights[k] if weights else 1.0))
        return rebuild(G, edges=edges, n=n, names=names,
                       weighted=weighted)

    def h_addnode(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) == 2 and isinstance(a[1], TableArray):
            T = a[1]
            if "Name" in T.names:
                nm = names_of(T.cols[T.names.index("Name")])
                if nm is None:
                    err("addnode", "ستون Name نام گره‌هاست")
                return h_addnode(it, [G, CellArray([nm])], req)
            return rebuild(G, n=G.n + T.height,
                           names=grow_names(
                               G, [""] * T.height)
                           if G._names is not None else None)
        if len(a) != 2:
            err("addnode", "addnode(G,n) یا addnode(G,names)")
        nm = names_of(a[1]) if not isinstance(
            a[1], np.ndarray) else None
        if nm is not None:
            check_names("addnode", nm)
            if G._names is not None:
                for x in nm:
                    if x in G._names:
                        err("addnode", f"نام '{x}' از پیش هست")
            return rebuild(G, n=G.n + len(nm),
                           names=grow_names(G, nm))
        cnt = scalar_num("addnode", a[1], "n")
        if cnt != int(cnt) or cnt < 0:
            err("addnode", "n عدد صحیح نامنفی است")
        cnt = int(cnt)
        return rebuild(
            G, n=G.n + cnt,
            names=grow_names(G, [""] * cnt)
            if G._names is not None else None)

    def remap_graph(G, keep):
        """Subgraph on keep (old ids, order preserved)."""
        pos = {old: i for i, old in enumerate(keep)}
        edges = [(pos[s], pos[t], w) for (s, t, w) in G._edges
                 if s in pos and t in pos]
        names = [G._names[i] for i in keep] \
            if G._names is not None else None
        return rebuild(G, edges=edges, n=len(keep), names=names)

    def h_rmnode(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) != 2:
            err("rmnode", "rmnode(G,nodeIDs)")
        drop = set(resolve_nodes("rmnode", G, a[1]))
        return remap_graph(
            G, [i for i in range(G.n) if i not in drop])

    def h_subgraph(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) != 2:
            err("subgraph", "subgraph(G,nodeIDs)")
        keep = resolve_nodes("subgraph", G, a[1])
        if len(set(keep)) != len(keep):
            err("subgraph", "گره‌ها تکرار نمی‌شوند")
        return remap_graph(G, keep)

    def h_reordernodes(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) != 2:
            err("reordernodes", "reordernodes(G,order)")
        order = resolve_nodes("reordernodes", G, a[1])
        if sorted(order) != list(range(G.n)):
            err("reordernodes", "order جایگشت همهٔ گره‌هاست")
        return remap_graph(G, order)

    def h_rmedge(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        if len(a) == 2:
            idx = num_vec("rmedge", a[1], "edgeID")
            drop = set()
            for x in idx:
                if x != int(x) or not 1 <= x <= G.m:
                    err("rmedge", "edgeID میان 1 و numedges است")
                drop.add(int(x) - 1)
            return rebuild(G, edges=[
                e for k, e in enumerate(G._edges)
                if k not in drop])
        if len(a) == 3:
            pairs, _scalar = edge_pairs_arg("rmedge", G, a[1:])
            drop = set()
            for (s, t) in pairs:
                drop.update(matching_edges(G, s, t))
            return rebuild(G, edges=[
                e for k, e in enumerate(G._edges)
                if k not in drop])
        err("rmedge", "rmedge(G,s,t) یا rmedge(G,edgeID)")

    def h_simplify(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        mode = "first"
        keep_loops = False
        for v in a[1:]:
            t = text_of(v)
            if t is None:
                err("simplify", "simplify(G[,'sum'|'mean'|"
                    "'first'|'last'|'min'|'max']"
                    "[,'keepselfloops'|'omitselfloops'])")
            key = t.strip().lower()
            if key in ("sum", "mean", "first", "last", "min",
                       "max"):
                mode = key
            elif key == "keepselfloops":
                keep_loops = True
            elif key == "omitselfloops":
                keep_loops = False
            else:
                err("simplify", f"گزینهٔ '{t}' شناخته نیست")
        groups = {}
        order = []
        for (s, t, w) in G._edges:
            if s == t and not keep_loops:
                continue
            if (s, t) not in groups:
                groups[(s, t)] = []
                order.append((s, t))
            groups[(s, t)].append(w)
        edges = []
        for (s, t) in order:
            ws = groups[(s, t)]
            w = {"first": ws[0], "last": ws[-1],
                 "sum": sum(ws), "mean": sum(ws) / len(ws),
                 "min": min(ws), "max": max(ws)}[mode]
            edges.append((s, t, w))
        return rebuild(G, edges=edges)

    def h_flipedge(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        need_directed("flipedge", G)
        if len(a) == 1:
            return rebuild(G, edges=[(t, s, w)
                                     for (s, t, w) in G._edges])
        if len(a) == 2:
            idx = num_vec("flipedge", a[1], "edgeID")
            flip = set()
            for x in idx:
                if x != int(x) or not 1 <= x <= G.m:
                    err("flipedge", "edgeID میان 1 و numedges "
                        "است")
                flip.add(int(x) - 1)
            return rebuild(G, edges=[
                (t, s, w) if k in flip else (s, t, w)
                for k, (s, t, w) in enumerate(G._edges)])
        if len(a) == 3:
            pairs, _scalar = edge_pairs_arg("flipedge", G, a[1:])
            flip = set()
            for (s, t) in pairs:
                flip.update(matching_edges(G, s, t))
            return rebuild(G, edges=[
                (t, s, w) if k in flip else (s, t, w)
                for k, (s, t, w) in enumerate(G._edges)])
        err("flipedge", "flipedge(G)، flipedge(G,edgeID) یا "
            "flipedge(G,s,t)")

    def h_allpaths(it, a, req):
        if not a or not is_graph(a[0]):
            return None
        G = a[0]
        pos, opts = parse_opts(
            "allpaths", a[1:],
            ("maxnumpaths", "maxpathlength"))
        if len(pos) != 2:
            err("allpaths", "allpaths(G,s,t)")
        s = resolve_node("allpaths", G, pos[0])
        t = resolve_node("allpaths", G, pos[1])
        max_paths = np.inf
        if "maxnumpaths" in opts:
            max_paths = scalar_num("allpaths",
                                   opts["maxnumpaths"],
                                   "MaxNumPaths")
        max_len = np.inf
        if "maxpathlength" in opts:
            max_len = scalar_num("allpaths",
                                 opts["maxpathlength"],
                                 "MaxPathLength")
        adj = out_adj(G)
        paths = []

        def dfs(u, path, seen):
            if len(paths) >= max_paths:
                return
            if u == t and len(path) > 1:
                paths.append(list(path))
                return
            if len(path) - 1 >= max_len:
                return
            for (v, c, k) in adj[u]:
                if v == t and s == t:
                    if len(path) >= 1:
                        paths.append(path + [v])
                    continue
                if v not in seen:
                    seen.add(v)
                    path.append(v)
                    dfs(v, path, seen)
                    path.pop()
                    seen.discard(v)

        if s == t:
            dfs(s, [s], {s})
        else:
            dfs(s, [s], {s})
        if len(paths) >= 100000 and max_paths == np.inf:
            err("allpaths", "شمار مسیرها از سقف ایمنی گذشت؛ "
                "'MaxNumPaths' بده")
        cells = [[row([i + 1 for i in p])] for p in paths]
        return CellArray(cells, ncols=1) if cells \
            else CellArray([], ncols=1)

    def as_graph_like(name, G, v):
        if is_graph(v):
            return v
        A = plain(v)
        if A is not None and A.ndim == 2 \
                and A.shape[0] == A.shape[1]:
            n, edges = edges_from_matrix(
                name, G._directed, A,
                upper=True if not G._directed else None)
            return make_graph(G._directed, n, edges, None, True)
        err(name, "ورودی دوم گراف است")

    def isomorphism_map(G1, G2):
        if G1.n != G2.n or G1.m != G2.m \
                or G1._directed != G2._directed:
            return None
        n = G1.n

        def signature(G, i):
            loops = sum(1 for (s, t, w) in G._edges
                        if s == t == i)
            if G._directed:
                return (int(degrees(G, "indegree")[i]),
                        int(degrees(G, "outdegree")[i]), loops)
            return (int(degrees(G, "degree")[i]), loops)

        sig1 = [signature(G1, i) for i in range(n)]
        sig2 = [signature(G2, i) for i in range(n)]
        if sorted(sig1) != sorted(sig2):
            return None
        A1 = adjacency_matrix(G1, "weighted"
                              if G1._weighted and G2._weighted
                              else "count")
        A2 = adjacency_matrix(G2, "weighted"
                              if G1._weighted and G2._weighted
                              else "count")
        order = sorted(range(n), key=lambda i: -sig1[i][0])
        mapping = [-1] * n
        used = [False] * n

        def consistent(u, v):
            if sig1[u] != sig2[v]:
                return False
            if A1[u, u] != A2[v, v]:
                return False
            for x in range(n):
                if mapping[x] >= 0:
                    if A1[u, x] != A2[v, mapping[x]]:
                        return False
                    if A1[x, u] != A2[mapping[x], v]:
                        return False
            return True

        def search(k):
            if k == n:
                return True
            u = order[k]
            for v in range(n):
                if not used[v] and consistent(u, v):
                    mapping[u] = v
                    used[v] = True
                    if search(k + 1):
                        return True
                    mapping[u] = -1
                    used[v] = False
            return False

        return mapping if search(0) else None

    def h_isisomorphic(it, a, req):
        if not a or not is_graph(a[0]) or len(a) != 2:
            return None
        G2 = as_graph_like("isisomorphic", a[0], a[1])
        mapping = isomorphism_map(a[0], G2)
        p = col([i + 1 for i in mapping]) if mapping is not None \
            else np.zeros((0, 1))
        return multi_out(it, [logical(mapping is not None), p])

    def h_isomorphism(it, a, req):
        if not a or not is_graph(a[0]) or len(a) != 2:
            return None
        G2 = as_graph_like("isomorphism", a[0], a[1])
        mapping = isomorphism_map(a[0], G2)
        if mapping is None:
            return multi_out(it, [np.zeros((0, 0)),
                                  np.zeros((0, 1))])
        # edge permutation: edge k of G1 -> matching edge of G2
        used = [False] * G2.m
        eperm = []
        for (s, t, w) in a[0]._edges:
            ms, mt = mapping[s], mapping[t]
            for k, (x, y, w2) in enumerate(G2._edges):
                if not used[k] and ((x, y) == (ms, mt) or (
                        not a[0]._directed
                        and (x, y) == (mt, ms))):
                    used[k] = True
                    eperm.append(k + 1)
                    break
        return multi_out(it, [
            col([i + 1 for i in mapping]), col(eperm)])

    def biconn_components(G):
        """Biconnected components (blocks) of an undirected
        graph, Hopcroft-Tarjan edge-stack DFS: when a child v
        of u finishes with low[v] >= disc[u], the edges on the
        stack down to (u, v) form one block, so two cyclic
        blocks sharing only the cut vertex u stay separate
        (the old bridge/union-find binning merged them).
        Returns (bins, components, cut_vertices): bins[k] is
        the 1-based block of edge k, 0 for self-loops
        (documented); components[j] is the sorted 0-based
        node list of block j+1; cut_vertices is the sorted
        0-based articulation list."""
        adj = [[] for _ in range(G.n)]
        for k, (s, t, w) in enumerate(G._edges):
            if s == t:
                continue
            adj[s].append((t, k))
            adj[t].append((s, k))
        disc = [-1] * G.n
        low = [0] * G.n
        timer = [0]
        stack = []
        components = []
        edge_bin = [0] * G.m
        cut = set()

        def dfs(u, parent_edge):
            disc[u] = low[u] = timer[0]
            timer[0] += 1
            children = 0
            for (v, k) in adj[u]:
                if k == parent_edge:
                    continue
                if disc[v] >= 0:
                    # back edge to an ancestor only, so each
                    # undirected edge is pushed exactly once
                    if disc[v] < disc[u]:
                        stack.append(k)
                        low[u] = min(low[u], disc[v])
                    continue
                children += 1
                stack.append(k)
                dfs(v, k)
                low[u] = min(low[u], low[v])
                if low[v] >= disc[u]:
                    comp_edges = []
                    while True:
                        e = stack.pop()
                        comp_edges.append(e)
                        if e == k:
                            break
                    nodes = set()
                    for e in comp_edges:
                        nodes.add(G._edges[e][0])
                        nodes.add(G._edges[e][1])
                    components.append(
                        (min(comp_edges), sorted(nodes),
                         comp_edges))
                    if parent_edge >= 0:
                        cut.add(u)
            if parent_edge < 0 and children > 1:
                cut.add(u)

        for i in range(G.n):
            if disc[i] < 0:
                dfs(i, -1)
        # Number blocks by their smallest edge index, so bin
        # numbering is stable and a tree reads 1..m in edge
        # order (MATLAB leaves numbering free).
        components.sort(key=lambda c: c[0])
        for bi, (_first, _nodes, comp_edges) in enumerate(
                components):
            for e in comp_edges:
                edge_bin[e] = bi + 1
        return edge_bin, [c[1] for c in components], \
            sorted(cut)

    def biconn_bins(G):
        bins, components, _cut = biconn_components(G)
        sizes = [0] * len(components)
        for b in bins:
            if b > 0:
                sizes[b - 1] += 1
        return bins, sizes

    def h_biconncomp(it, a, req):
        if a and is_graph(a[0]):
            G = a[0]
            need_undirected("biconncomp", G)
            pos, opts = parse_opts("biconncomp", a[1:],
                                   ("outputform",))
            if pos:
                err("biconncomp",
                    "biconncomp(G[,'OutputForm',form])")
            form = opt_text("biconncomp", opts, "outputform",
                            ("vector", "cell"), "vector")
            bins, components, cut = biconn_components(G)
            if form == "cell":
                cells = [row([i + 1 for i in comp])
                         for comp in components]
                first = CellArray([cells], ncols=len(cells)) \
                    if cells else CellArray([[]])
            else:
                first = row(bins)
            # Documented second output is iC, the cut
            # vertices (not bin sizes).
            return multi_out(it, [first,
                                  row([i + 1 for i in cut])])
        return matrix_form("biconncomp", it, a, req)

    def h_transclosure(it, a, req):
        if a and is_graph(a[0]):
            G = a[0]
            need_directed("transclosure", G)
            omit = any(text_of(v) is not None
                       and text_of(v).strip().lower()
                       == "omitselfloops" for v in a[1:])
            reach = reachability(G)
            edges = [(i, j, 1.0) for i in range(G.n)
                     for j in range(G.n)
                     if reach[i][j] and not (omit and i == j)]
            return make_graph(True, G.n, edges, G._names, False)
        return matrix_form("transclosure", it, a, req)

    def h_transreduction(it, a, req):
        if a and is_graph(a[0]):
            G = a[0]
            need_directed("transreduction", G)
            edges = list(G._edges)
            base = reachability(G)
            k = 0
            while k < len(edges):
                trial = edges[:k] + edges[k + 1:]
                probe = make_graph(True, G.n, trial, None, False)
                if reachability(probe) == base:
                    edges = trial
                else:
                    k += 1
            return rebuild(G, edges=edges)
        return matrix_form("transreduction", it, a, req)

    def matrix_form(name, it, a, req):
        """Legacy adjacency-matrix reading for the four new
        names, so plain-matrix scripts keep a Taraz form."""
        if not a:
            err(name, f"{name}(G,...)")
        A = plain(a[0])
        if A is None or A.ndim != 2 or A.shape[0] != A.shape[1]:
            err(name, f"{name} گراف یا ماتریس مجاورت می‌خواهد")
        if name == "edgecount":
            directed = not np.array_equal(A != 0, (A != 0).T)
            n, edges = edges_from_matrix(
                name, directed, A, upper=True)
            G = make_graph(directed, n, edges, None, True)
            return h_edgecount(it, [G] + list(a[1:]), req)
        if name == "biconncomp":
            n, edges = edges_from_matrix(
                name, False, A, upper=True)
            G = make_graph(False, n, edges, None, True)
            return h_biconncomp(it, [G] + list(a[1:]), req)
        n, edges = edges_from_matrix(name, True, A)
        G = make_graph(True, n, edges, None, True)
        if name == "transclosure":
            H = h_transclosure(it, [G] + list(a[1:]), req)
            return adjacency_matrix(H, "count")
        H = h_transreduction(it, [G], req)
        return adjacency_matrix(H, "weighted")

    # -------------------------------------------------- object surface
    def h_class(it, a, req):
        if a and is_graph(a[0]):
            return "digraph" if a[0]._directed else "graph"
        return None

    def h_isa(it, a, req):
        if a and is_graph(a[0]) and len(a) == 2:
            t = text_of(a[1])
            if t is None:
                err("isa", "isa(x,'className')")
            have = "digraph" if a[0]._directed else "graph"
            return logical(t.strip() == have)
        return None

    def h_size(it, a, req):
        if a and is_graph(a[0]):
            if len(a) == 1:
                return row([1, 1])
            dim = scalar_num("size", a[1], "dim")
            if dim < 1 or dim != int(dim):
                err("size", "dim عدد صحیح مثبت است")
            return num(1)
        return None

    def scalar_object_handler(name, value):
        def run(it, a, req):
            if a and is_graph(a[0]) and len(a) == 1:
                return value() if callable(value) else value
            return None
        return run

    def h_height_width(name):
        def run(it, a, req):
            if a and isinstance(a[0], GraphTable):
                return num(a[0]._h if name == "height"
                           else len(a[0].names))
            if a and is_graph(a[0]):
                err(name, f"{name} برای جدول است، نه گراف؛ "
                    "G.Edges و G.Nodes جدول‌اند")
            return None
        return run

    def undefined_for_graph(name):
        def run(it, a, req):
            if a and is_graph(a[0]):
                have = "digraph" if a[0]._directed else "graph"
                err(name, f"تابع برای ورودی {have} تعریف نشده "
                    f"است (undefined function '{name}' for "
                    f"input arguments of type '{have}')")
            return None
        return run

    def h_isequal(it, a, req):
        if any(is_graph(v) for v in a):
            if len(a) < 2 or not all(is_graph(v) for v in a):
                return logical(False)
            first = a[0]
            same = all(
                v._directed == first._directed
                and v.n == first.n
                and v._edges == first._edges
                and v._names == first._names
                and v._weighted == first._weighted
                for v in a[1:])
            return logical(same)
        return None

    HANDLERS = {
        "graph": h_graph,
        "digraph": h_digraph,
        "numnodes": h_numnodes,
        "numedges": h_numedges,
        "ismultigraph": h_ismultigraph,
        "degree": degree_handler("degree"),
        "indegree": degree_handler("indegree"),
        "outdegree": degree_handler("outdegree"),
        "neighbors": neighbors_handler("neighbors", "out"),
        "successors": neighbors_handler("successors", "out"),
        "predecessors": neighbors_handler("predecessors", "in"),
        "adjacency": h_adjacency,
        "incidence": h_incidence,
        "laplacian": h_laplacian,
        "findnode": h_findnode,
        "findedge": h_findedge,
        "edgecount": h_edgecount,
        "distances": h_distances,
        "shortestpath": h_shortestpath,
        "shortestpathtree": h_shortestpathtree,
        "nearest": h_nearest,
        "centrality": h_centrality,
        "conncomp": h_conncomp,
        "minspantree": h_minspantree,
        "maxflow": h_maxflow,
        "toposort": h_toposort,
        "isdag": h_isdag,
        "condensation": h_condensation,
        "inedges": h_inedges_outedges("inedges"),
        "outedges": h_inedges_outedges("outedges"),
        "addedge": h_addedge,
        "addnode": h_addnode,
        "rmnode": h_rmnode,
        "rmedge": h_rmedge,
        "subgraph": h_subgraph,
        "reordernodes": h_reordernodes,
        "simplify": h_simplify,
        "flipedge": h_flipedge,
        "allpaths": h_allpaths,
        "isisomorphic": h_isisomorphic,
        "isomorphism": h_isomorphism,
        "biconncomp": h_biconncomp,
        "transclosure": h_transclosure,
        "transreduction": h_transreduction,
        "class": h_class,
        "isa": h_isa,
        "size": h_size,
        "numel": scalar_object_handler("numel", lambda: num(1)),
        "length": scalar_object_handler("length",
                                        lambda: num(1)),
        "isempty": scalar_object_handler(
            "isempty", lambda: logical(False)),
        "isscalar": scalar_object_handler(
            "isscalar", lambda: logical(True)),
        "isvector": scalar_object_handler(
            "isvector", lambda: logical(True)),
        "ismatrix": scalar_object_handler(
            "ismatrix", lambda: logical(True)),
        "height": h_height_width("height"),
        "width": h_height_width("width"),
        "double": undefined_for_graph("double"),
        "single": undefined_for_graph("single"),
        "full": undefined_for_graph("full"),
        "logical": undefined_for_graph("logical"),
        "isequal": h_isequal,
    }

    # -------------------------------------------------- display
    _display_state = {}

    def graph_text(G):
        kind = "digraph" if G._directed else "graph"
        ew = 3 if G._weighted else 2
        nw = 1 if G._names is not None else 0
        return (f"{kind} with properties:\n\n"
                f"    Edges: [{G.m}x{ew} table]\n"
                f"    Nodes: [{G.n}x{nw} table]")

    def format_value(v):
        if is_graph(v):
            return graph_text(v)
        return _display_state["orig"](v)

    def ensure_display_patch():
        if "orig" in _display_state:
            return
        orig = getattr(_mr, "format_value", None)
        if orig is None or orig is format_value:
            return
        _display_state["orig"] = orig
        _mr.format_value = format_value

    # -------------------------------------------------- patches
    def install_patches():
        if getattr(_mr, "_compat1114_installed", False):
            return
        _mr._compat1114_installed = True
        Interp = _mr.Interpreter
        _orig_call_named = Interp.call_named
        _orig_field_value = Interp._field_value
        _orig_assign_path = Interp._assign_path
        _orig_eval = Interp.eval
        _orig_eval_bin = Interp.eval_bin
        _orig_eval_index = Interp.eval_index
        _orig_grid_iassign = Interp._exec_grid_iassign
        _orig_iassign_value = Interp._exec_iassign_value

        def guarded(self, name):
            return name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            handler = HANDLERS.get(name)
            if handler is not None and guarded(self, name):
                out = handler(self, list(args), requested)
                if out is not None:
                    return out
            return _orig_call_named(self, name, args, requested)

        def field_value(self, base, name):
            if is_graph(base):
                if name == "Edges":
                    return edges_table(base)
                if name == "Nodes":
                    return nodes_table(base)
                handler = HANDLERS.get(name)
                if handler is not None and name not in (
                        "graph", "digraph", "class", "isa"):
                    out = handler(self, [base], 1)
                    if out is not None:
                        return out
                have = "digraph" if base._directed else "graph"
                raise EvalError(
                    f"{have} ویژگی {name} ندارد؛ Edges و Nodes "
                    "ویژگی‌اند و متدها با پرانتز می‌آیند")
            return _orig_field_value(self, base, name)

        def assign_path(self, value, steps, val):
            if is_graph(value) and steps \
                    and steps[0][0] in ("index", "cell"):
                if steps[0][0] == "index" and len(steps) == 1 \
                        and is_graph(val):
                    args = self._eval_args(steps[0][1])
                    a = plain(args[0]) if len(args) == 1 else None
                    if a is not None and a.size == 1 \
                            and float(a.ravel()[0]) == 1:
                        return val
                raise EvalError(
                    "گراف با اندیس نوشته نمی‌شود؛ addedge و "
                    "rmedge و G.Edges.Weight را به کار ببر")
            if is_graph(value) and steps \
                    and steps[0][0] == "field":
                head = steps[0][1]
                if head == "Edges" and len(steps) == 2 \
                        and steps[1][0] == "field" \
                        and steps[1][1] == "Weight":
                    w = num_vec("graph", val, "G.Edges.Weight")
                    if w.size != value.m:
                        raise EvalError(
                            "G.Edges.Weight بردار طول numedges "
                            "است")
                    if np.any(np.isnan(w)):
                        raise EvalError("وزن NaN نمی‌شود")
                    edges = [(s, t, float(w[k]))
                             for k, (s, t, old)
                             in enumerate(value._edges)]
                    return rebuild(value, edges=edges,
                                   weighted=True)
                if head == "Nodes" and len(steps) == 2 \
                        and steps[1][0] == "field" \
                        and steps[1][1] == "Name":
                    nm = names_of(val)
                    if nm is None or len(nm) != value.n:
                        raise EvalError(
                            "G.Nodes.Name نام همهٔ گره‌هاست")
                    check_names("graph", nm)
                    return rebuild(value, names=nm)
                if head == "Edges" and len(steps) == 1 \
                        and isinstance(val, TableArray):
                    edges, names, weighted, n = table_edges(
                        "graph", value._directed, val)
                    if names is not None and value._names \
                            is not None and names != value._names:
                        raise EvalError(
                            "نام‌های EndNodes با گره‌های گراف "
                            "نمی‌خواند")
                    if n > value.n:
                        raise EvalError(
                            "EndNodes گره بیرون از گراف دارد")
                    return rebuild(value, edges=edges,
                                   weighted=weighted)
                if head == "Nodes" and len(steps) == 1 \
                        and isinstance(val, TableArray):
                    if "Name" not in val.names:
                        raise EvalError(
                            "جدول Nodes ستون Name می‌خواهد")
                    nm = names_of(
                        val.cols[val.names.index("Name")])
                    if nm is None or len(nm) != value.n:
                        raise EvalError(
                            "نام‌ها شمار گره‌ها را می‌خواهند")
                    check_names("graph", nm)
                    return rebuild(value, names=nm)
                raise EvalError(
                    "روی گراف فقط G.Edges.Weight و "
                    "G.Nodes.Name و خود جدول‌های Edges و Nodes "
                    "نوشته می‌شود")
            return _orig_assign_path(self, value, steps, val)

        def eval_node(self, node):
            kind = node[0]
            if kind == "var" and node[1] in ("graph", "digraph") \
                    and node[1] not in self.env \
                    and guarded(self, node[1]):
                # bare constructor: G = graph is graph() in
                # MATLAB, not a variable read
                return construct(node[1], node[1] == "digraph",
                                 [])
            if kind == "call_expr" and node[1][0] == "field" \
                    and not node[1][3] \
                    and node[1][1][0] == "var":
                base = self.env.get(node[1][1][1])
                name = node[1][2]
                if is_graph(base) and name in HANDLERS \
                        and name not in ("graph", "digraph"):
                    args = self._eval_args(node[2])
                    out = HANDLERS[name](
                        self, [base] + list(args),
                        self._nout_stack[-1])
                    if out is not None:
                        return out
            if kind in ("un", "transpose", "ctranspose"):
                # peek only at a plain variable operand so no
                # expression is evaluated twice
                child = node[2] if kind == "un" else node[1]
                if child[0] == "var":
                    base = self.env.get(child[1])
                    if is_graph(base):
                        have = "digraph" if base._directed \
                            else "graph"
                        op = node[1] if kind == "un" else "'"
                        raise EvalError(
                            f"عملگر {op} روی {have} کار نمی‌کند")
            return _orig_eval(self, node)

        def eval_bin(self, op, ln, rn):
            if op in ("&&", "||"):
                return _orig_eval_bin(self, op, ln, rn)
            lv = self.eval_child(ln)
            rv = self.eval_child(rn)
            if is_graph(lv) or is_graph(rv):
                have = "digraph" if (lv if is_graph(lv)
                                     else rv)._directed \
                    else "graph"
                raise EvalError(
                    f"عملگر {op} روی {have} کار نمی‌کند؛ "
                    "adjacency(G) ماتریسش را می‌دهد")
            return _orig_eval_bin(self, op, ("value", lv),
                                  ("value", rv))

        def eval_index(self, arr, argnodes):
            if is_graph(arr):
                if len(argnodes) == 1 \
                        and argnodes[0][0] == "colon":
                    return arr
                args = self._eval_args(argnodes)
                if len(args) == 1:
                    a = plain(args[0])
                    if a is not None and a.size == 1 \
                            and float(a.ravel()[0]) == 1:
                        return arr
                raise EvalError(
                    "گراف شیء اسکالر است و اندیسش فقط 1 است")
            return _orig_eval_index(self, arr, argnodes)

        def grid_iassign(self, name, existing, argnodes,
                         raw_val):
            if is_graph(existing):
                raise EvalError(
                    "گراف با اندیس نوشته نمی‌شود؛ addedge و "
                    "rmedge و G.Edges.Weight را به کار ببر")
            return _orig_grid_iassign(
                self, name, existing, argnodes, raw_val)

        def iassign_value(self, name, argnodes, raw_val):
            existing = self.env.get(name)
            if is_graph(existing):
                if is_graph(raw_val) and len(argnodes) == 1:
                    args = self._eval_args(argnodes)
                    a = plain(args[0])
                    if a is not None and a.size == 1 \
                            and float(a.ravel()[0]) == 1:
                        self.env[name] = raw_val
                        return
                raise EvalError(
                    "گراف با اندیس نوشته نمی‌شود؛ addedge و "
                    "rmedge و G.Edges.Weight را به کار ببر")
            if is_graph(raw_val):
                raise EvalError(
                    "گراف در آرایهٔ عددی نمی‌نشیند؛ خودش را "
                    "مقدار بده: G2 = G")
            return _orig_iassign_value(
                self, name, argnodes, raw_val)

        Interp._exec_iassign_value = iassign_value
        Interp.call_named = call_named
        Interp._field_value = field_value
        Interp._assign_path = assign_path
        Interp.eval = eval_node
        Interp.eval_bin = eval_bin
        Interp.eval_index = eval_index
        Interp._exec_grid_iassign = grid_iassign

    install_patches()

    def entry(name, fn, help_text, arity=(-1, 1)):
        return (fn, help_text, arity, CAT)

    def new_entry(name, handler, help_text, arity):
        def run(it, a):
            requested = it._nout_stack[-1] \
                if getattr(it, "_nout_stack", None) else 1
            return handler(it, list(a), requested)
        return entry(name, run, help_text, arity)

    return {
        "edgecount": new_entry(
            "edgecount", h_edgecount,
            "c = edgecount(G,s,t)\n"
            "شمار یال‌های میان s و t در گراف یا دی‌گراف؛ "
            "یال چندگانه شمرده می‌شود و s و t بردار یا نام "
            "گره‌اند.\n"
            "مثال: c = edgecount(graph([1 1],[2 2]),1,2)",
            (-3, 1)),
        "biconncomp": new_entry(
            "biconncomp", h_biconncomp,
            "[bins,iC] = biconncomp(G)\n"
            "مؤلفه‌های دوهمبند گراف بی‌جهت: هر یال شمارهٔ "
            "مؤلفه‌اش را می‌گیرد، خودحلقه سطل 0، یال پل "
            "مؤلفهٔ خودش است و iC گره‌های برشی‌اند؛ "
            "'OutputForm','cell' گره‌های هر مؤلفه را می‌دهد.\n"
            "مثال: bins = biconncomp(graph([1 2],[2 3]))",
            (-1, 2)),
        "transclosure": new_entry(
            "transclosure", h_transclosure,
            "H = transclosure(G)\n"
            "بستار تعدی دی‌گراف: یال i به j هست اگر مسیری از "
            "i به j باشد؛ 'omitselfloops' خودحلقه‌ها را "
            "برمی‌دارد.\n"
            "مثال: H = transclosure(digraph([1 2],[2 3]))",
            (-2, 1)),
        "transreduction": new_entry(
            "transreduction", h_transreduction,
            "H = transreduction(G)\n"
            "کاهش تعدی دی‌گراف: کمینهٔ یال‌ها با همان "
            "رسیدن‌پذیری.\n"
            "مثال: H = transreduction(digraph([1 1 2],[2 3 3]))",
            (-1, 1)),
    }
