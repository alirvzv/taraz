#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1110 differential fuzzer: graph / digraph family (Lane 2).

This family has never been a fuzz subject (only mentioned in toolbox
notes); recent lanes covered table/timetable (1094), sparse (1099),
datetime (1105).  Random simple undirected/directed weighted graphs
are checked in batches against independent oracles, plus deterministic
edge cases (multigraph, self-loops, zero weights, node names, object
surface, wrong-type calls, missing functions/options).

Oracle: SciPy sparse csgraph (dijkstra, minimum_spanning_tree,
maximum_flow, connected_components) and hand implementations of the
documented MATLAB semantics read live this run from MathWorks pages:
graph/digraph creation (edge sorting, duplicate edges added since
R2018a, 'omitselfloops', weights/numnodes forms, node names),
shortestpath ([P,d,edgepath], Method auto/unweighted/positive/mixed),
distances, adjacency (sparse; 'weighted' and weights-vector forms
require a simple graph), laplacian (sparse, weights ignored, no
multigraph/self-loops), centrality type table (degree/closeness/
eigenvector undirected; indegree/outdegree/incloseness/outcloseness/
hubs/authorities directed; betweenness/pagerank both; betweenness
unnormalized sum with undirected /2; eigenvector sum-normalized per
component scaled by component share, isolated 1/N; hubs/authorities
singular vectors sum-normalized; closeness Ai^2/((N-1)*Ci)),
conncomp (strong default for digraph, 'Type','weak', binsizes),
addedge (new nodes added automatically), simplify (first edge kept,
'sum'/'mean', 'keepselfloops'), nearest (weighted, Direction/Method),
shortestpathtree ([TR,D,E] E logical edge vector, OutputForm
tree/cell/vector, s/t 'all'), minspantree ([T,pred] predecessor row),
maxflow/flipedge/toposort/isdag/condensation (digraph), inedges/
outedges (edge indices), edgecount/biconncomp/transclosure/
transreduction existence.

Not asserted: plot/highlight/layout, EdgeTable/NodeTable construction,
categorical node names, bfsearch/dfsearch event tables beyond node
order, conncomp bin numbering (partition + binsizes only), toposort
exact order (validity only), hubs/authorities when the top singular
value is degenerate, Inf/NaN edge weights, rmedge of a missing edge,
scalar weight broadcast, height/size of a graph object.
"""
import random
from collections import Counter, deque

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import (connected_components, dijkstra,
                                  maximum_flow, minimum_spanning_tree)

import mr

SEED = 11101110
CASES = 0
ELEMENTS = 0
MISMATCHES = []  # (class, repro, got, want)
rng = random.Random(SEED)


def val_of(v):
    return v if isinstance(v, (np.ndarray, str)) else getattr(v, "data", v)


def arr_eq(got, want):
    if isinstance(want, str):
        return got == want
    try:
        g = np.asarray(got)
        w = np.asarray(want)
    except Exception:  # noqa: BLE001
        return repr(got) == repr(want)
    if g.dtype.kind in "USO" or w.dtype.kind in "USO":
        return g.tolist() == w.tolist()
    if g.shape != w.shape:
        if g.size == 1 and w.size == 1:
            g, w = g.ravel(), w.ravel()
        else:
            return False
    if g.dtype.kind == "b" or w.dtype.kind == "b":
        return bool(np.array_equal(g.astype(bool), w.astype(bool)))
    g = g.astype(float)
    w = w.astype(float)
    both_nan = np.isnan(g) & np.isnan(w)
    close = np.isclose(g, w, rtol=1e-8, atol=1e-8, equal_nan=False)
    inf_eq = (g == w) & np.isinf(g)
    return bool(np.all(close | both_nan | inf_eq))


def record(cls, repro, got, want):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    if not arr_eq(got, want):
        MISMATCHES.append((cls, repro, repr(val_of(got))[:100],
                           repr(want)[:100]))


def check(cls, src, want, var="y"):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    try:
        got = val_of(mr.run_source(src).env[var])
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:90], repr(want)[:90]))
        return
    if not arr_eq(got, want):
        MISMATCHES.append((cls, src, repr(got)[:100], repr(want)[:100]))


def check_err(cls, src):
    global CASES
    CASES += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    MISMATCHES.append((cls, src, "no error", "error"))


def vec(v):
    return "[" + " ".join(repr(float(x)) for x in v) + "]"


def ivec(v):
    return "[" + " ".join(str(int(x)) for x in v) + "]"


# ------------------------------------------------------------------
# Oracles
# ------------------------------------------------------------------
def adj_matrix(n, edges, directed, weighted=True):
    A = np.zeros((n, n))
    for (s, t, w) in edges:
        v = w if weighted else 1.0
        A[s, t] = v
        if not directed:
            A[t, s] = v
    return A


def oracle_dist(n, edges, directed, weighted=True):
    A = adj_matrix(n, edges, directed, weighted)
    return dijkstra(csr_matrix(A), directed=directed)


def neighbors_of(n, edges, directed, reverse=False):
    nb = [[] for _ in range(n)]
    for (s, t, w) in edges:
        if directed:
            if reverse:
                nb[t].append(s)
            else:
                nb[s].append(t)
        else:
            nb[s].append(t)
            if t != s:
                nb[t].append(s)
    return [sorted(set(x)) for x in nb]


def bfs_order(n, edges, directed, src):
    nb = neighbors_of(n, edges, directed)
    seen = [False] * n
    order = []
    q = deque([src])
    seen[src] = True
    while q:
        u = q.popleft()
        order.append(u + 1)
        for v in nb[u]:
            if not seen[v]:
                seen[v] = True
                q.append(v)
    return order


def dfs_order(n, edges, directed, src):
    nb = neighbors_of(n, edges, directed)
    seen = [False] * n
    order = []

    def rec(u):
        seen[u] = True
        order.append(u + 1)
        for v in nb[u]:
            if not seen[v]:
                rec(v)

    rec(src)
    return order


def betweenness(n, edges, directed, cost=None):
    """Brandes, unnormalized; undirected total divided by 2."""
    wmap = {}
    for i, (s, t, w) in enumerate(edges):
        c = cost[i] if cost is not None else 1.0
        wmap[(s, t)] = c
        if not directed:
            wmap[(t, s)] = c
    nb = neighbors_of(n, edges, directed)
    cb = np.zeros(n)
    for s in range(n):
        # Dijkstra with path counts
        dist = [np.inf] * n
        sigma = [0.0] * n
        pred = [[] for _ in range(n)]
        dist[s] = 0.0
        sigma[s] = 1.0
        order = []
        import heapq
        pq = [(0.0, s)]
        done = [False] * n
        while pq:
            d, u = heapq.heappop(pq)
            if done[u]:
                continue
            done[u] = True
            order.append(u)
            for v in nb[u]:
                nd = d + wmap[(u, v)]
                if nd < dist[v] - 1e-12:
                    dist[v] = nd
                    sigma[v] = sigma[u]
                    pred[v] = [u]
                    heapq.heappush(pq, (nd, v))
                elif abs(nd - dist[v]) <= 1e-12 and v != s:
                    sigma[v] += sigma[u]
                    pred[v].append(u)
        delta = [0.0] * n
        for u in reversed(order):
            for p in pred[u]:
                if sigma[u] > 0:
                    delta[p] += (sigma[p] / sigma[u]) * (1.0 + delta[u])
            if u != s:
                cb[u] += delta[u]
    if not directed:
        cb /= 2.0
    return cb


def closeness_from(D):
    """D[i,j] distance i->j; MATLAB c(i)=Ai^2/((N-1)*Ci)."""
    n = D.shape[0]
    out = np.zeros(n)
    for i in range(n):
        reach = [j for j in range(n) if j != i and np.isfinite(D[i, j])]
        if reach and n > 1:
            out[i] = len(reach) ** 2 / ((n - 1) * sum(D[i, j] for j in reach))
    return out


def eigenvector_centrality(n, edges):
    A = adj_matrix(n, edges, False, weighted=False)
    _, labels = connected_components(csr_matrix(A), directed=False)
    out = np.zeros(n)
    for c in range(labels.max() + 1 if n else 0):
        idx = [i for i in range(n) if labels[i] == c]
        if len(idx) == 1:
            out[idx[0]] = 1.0 / n
            continue
        sub = A[np.ix_(idx, idx)]
        vals, vecs = np.linalg.eigh(sub)
        v = np.abs(vecs[:, -1])
        v = v / v.sum() * (len(idx) / n)
        for k, i in enumerate(idx):
            out[i] = v[k]
    return out


def pagerank(n, edges, directed, follow=0.85):
    nb = neighbors_of(n, edges, directed)
    P = np.zeros((n, n))
    for i in range(n):
        if nb[i]:
            for j in nb[i]:
                P[i, j] += 1.0 / len(nb[i])
        else:
            P[i, :] = 1.0 / n
    return np.linalg.solve(np.eye(n) - follow * P.T,
                           np.full(n, (1 - follow) / n))


def hubs_authorities(n, edges):
    A = adj_matrix(n, edges, True, weighted=False)
    U, S, Vt = np.linalg.svd(A)
    if len(S) > 1 and S[0] - S[1] < 1e-8:
        return None
    hub = np.abs(U[:, 0])
    auth = np.abs(Vt[0, :])
    if hub.sum() == 0 or auth.sum() == 0:
        return None
    return hub / hub.sum(), auth / auth.sum()


def partition_of(labels):
    groups = {}
    for i, lab in enumerate(labels):
        groups.setdefault(lab, set()).add(i)
    return {frozenset(g) for g in groups.values()}


def check_partition(cls, repro, got_labels, want_labels):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += len(want_labels)
    g = np.asarray(got_labels, dtype=float).ravel()
    if len(g) != len(want_labels) or \
            partition_of(g.tolist()) != partition_of(list(want_labels)):
        MISMATCHES.append((cls, repro, repr(g.tolist())[:100],
                           repr(list(want_labels))[:100]))


def rand_edges(n, p, directed, weighted, allow_self=False):
    edges = []
    for i in range(n):
        for j in range(n):
            if not directed and j < i:
                continue
            if i == j and not allow_self:
                continue
            if rng.random() < p:
                w = rng.randint(1, 9) if weighted else 1
                edges.append((i, j, float(w)))
    if not edges:
        edges.append((0, 1 % n, 1.0))
    return edges


def graph_src(kind, edges, weighted, n=None):
    s = ivec([e[0] + 1 for e in edges])
    t = ivec([e[1] + 1 for e in edges])
    if weighted:
        src = f"G={kind}({s},{t},{vec([e[2] for e in edges])}"
    else:
        src = f"G={kind}({s},{t}"
    if n is not None and n > max(max(e[0], e[1]) for e in edges) + 1:
        if not weighted:
            # []-weights form is itself D10; batch uses ones weights
            src = f"G={kind}({s},{t},{vec([1.0] * len(edges))}"
        src += f",{n}"
    return src + ");"


# ------------------------------------------------------------------
# 1. Random undirected simple graphs (batched)
# ------------------------------------------------------------------
for trial in range(240):
    n = rng.randint(2, 9)
    p = rng.choice([0.2, 0.35, 0.5, 0.8])
    weighted = rng.random() < 0.6
    edges = rand_edges(n, p, False, weighted)
    extra = rng.choice([0, 0, 1, 2])
    nn = n + extra
    base = graph_src("graph", edges, weighted, nn)
    A = adj_matrix(nn, edges, False, weighted)
    Aun = adj_matrix(nn, edges, False, False)
    D = oracle_dist(nn, edges, False, weighted)
    Dun = oracle_dist(nn, edges, False, False)
    deg = Aun.sum(axis=1) + np.diag(Aun)  # self-loop would count twice
    nb = neighbors_of(nn, edges, False)
    src_node = rng.randrange(nn)
    cost = [e[2] for e in edges] if weighted else None
    # MATLAB sorts graph edges by source then target (s<t form)
    sorted_edges = sorted((min(s, t), max(s, t)) for (s, t, w) in edges)
    inc = np.zeros((nn, len(sorted_edges)))
    for k, (s, t) in enumerate(sorted_edges):
        inc[s, k] += 1
        inc[t, k] += 1
    lap = np.diag(deg) - Aun
    mst_w = minimum_spanning_tree(csr_matrix(A)).sum()
    ncomp, labels = connected_components(csr_matrix(Aun), directed=False)
    binsizes = sorted(Counter(labels.tolist()).values())
    s_t = rng.randrange(nn)
    t_t = rng.randrange(nn)
    parts = [
        base,
        "y01=numnodes(G);", "y02=numedges(G);", "y03=degree(G);",
        "y04=full(adjacency(G));", "y05=full(adjacency(G,'weighted'));",
        "y06=distances(G);", "y07=distances(G,'Method','unweighted');",
        f"y08=neighbors(G,{src_node + 1});",
        f"y09=bfsearch(G,{src_node + 1});",
        f"y10=dfsearch(G,{src_node + 1});",
        "y11=centrality(G,'degree');", "y12=centrality(G,'closeness');",
        "y13=centrality(G,'betweenness');",
        "y14=centrality(G,'eigenvector');",
        "y15=centrality(G,'pagerank');",
        "y16=full(laplacian(G));", "y17=full(incidence(G));",
        "y18=conncomp(G);", "[cb,cbs]=conncomp(G); y19=sort(cbs);",
        "T=minspantree(G); y20=numedges(T);",
        "y21=sum(sum(full(adjacency(T,'weighted'))))/2;",
        f"[pp,pd]=shortestpath(G,{s_t + 1},{t_t + 1}); y22=pd;",
        f"y23=shortestpath(G,{s_t + 1},{t_t + 1},'Method','positive');",
        f"[nn2,nd]=nearest(G,{src_node + 1},3); y24=nn2;",
        "y25=ismultigraph(G);",
        f"y26=distances(G,{src_node + 1});",
    ]
    try:
        env = mr.run_source("".join(parts)).env
    except Exception as e:  # noqa: BLE001
        record("D00-batch", base, "ERR " + str(e)[:90], "batch ok")
        continue
    def R(cls, var, want):
        record(cls, base + var, val_of(env[var]), want)
    R("GREEN", "y01", [[nn]])
    R("GREEN", "y02", [[len(edges)]])
    R("GREEN", "y03", deg.reshape(-1, 1))
    R("GREEN", "y04", Aun)
    R("GREEN", "y05", A)
    R("GREEN", "y06", D)
    R("GREEN", "y07", Dun)
    R("GREEN", "y08", np.array(nb[src_node], dtype=float).reshape(-1, 1) + 1
      if nb[src_node] else np.zeros((0, 1)))
    R("GREEN", "y09", np.array(bfs_order(nn, edges, False, src_node),
                               dtype=float).reshape(-1, 1))
    R("GREEN", "y10", np.array(dfs_order(nn, edges, False, src_node),
                               dtype=float).reshape(-1, 1))
    R("GREEN", "y11", deg.reshape(-1, 1))
    R("D16-centrality-weights" if weighted else "GREEN", "y12",
      closeness_from(Dun).reshape(-1, 1))
    cc = "D16-centrality-weights" if weighted else "D07-centrality-norm"
    R(cc, "y13", betweenness(nn, edges, False).reshape(-1, 1))
    R(cc, "y14", eigenvector_centrality(nn, edges).reshape(-1, 1))
    R("D16-centrality-weights" if weighted else "GREEN", "y15",
      pagerank(nn, edges, False).reshape(-1, 1))
    R("D14-laplacian", "y16", lap)
    R("GREEN", "y17", inc)
    check_partition("GREEN", base + "conncomp", val_of(env["y18"]), labels)
    R("GREEN", "y19", np.array(binsizes, dtype=float).reshape(1, -1))
    R("GREEN", "y20", [[nn - ncomp]])
    R("GREEN", "y21", [[mst_w]])
    R("D01-shortestpath-auto", "y22", [[D[s_t, t_t]]])
    # explicit-Method path: validate endpoints/length via distance only
    path = np.asarray(val_of(env["y23"]), dtype=float).ravel()
    CASES += 1
    ELEMENTS += max(1, path.size)
    ok = True
    if np.isinf(D[s_t, t_t]):
        ok = path.size == 0
    elif s_t == t_t:
        ok = path.tolist() == [s_t + 1]
    else:
        if path.size < 2 or path[0] != s_t + 1 or path[-1] != t_t + 1:
            ok = False
        else:
            tot = 0.0
            for a, b in zip(path[:-1], path[1:]):
                w = A[int(a) - 1, int(b) - 1]
                if w == 0:
                    ok = False
                    break
                tot += w
            ok = ok and abs(tot - D[s_t, t_t]) < 1e-9
    if not ok:
        MISMATCHES.append(("GREEN", base + "shortestpath-positive",
                           repr(path.tolist())[:100],
                           f"path {s_t+1}->{t_t+1} d={D[s_t, t_t]}"))
    want_nn = sorted([j + 1 for j in range(nn)
                      if j != src_node and D[src_node, j] <= 3])
    got_nn = sorted(np.asarray(val_of(env["y24"]), dtype=float).ravel()
                    .tolist())
    CASES += 1
    ELEMENTS += max(1, len(want_nn))
    if got_nn != [float(x) for x in want_nn]:
        MISMATCHES.append(("GREEN", base + "nearest", repr(got_nn)[:100],
                           repr(want_nn)[:100]))
    R("GREEN", "y25", [[False]])
    R("GREEN", "y26", D[src_node:src_node + 1, :])

# ------------------------------------------------------------------
# 2. Random directed graphs (batched)
# ------------------------------------------------------------------
for trial in range(220):
    n = rng.randint(2, 9)
    p = rng.choice([0.15, 0.3, 0.45, 0.7])
    weighted = rng.random() < 0.6
    edges = rand_edges(n, p, True, weighted)
    extra = rng.choice([0, 0, 1])
    nn = n + extra
    base = graph_src("digraph", edges, weighted, nn)
    A = adj_matrix(nn, edges, True, weighted)
    Aun = adj_matrix(nn, edges, True, False)
    D = oracle_dist(nn, edges, True, weighted)
    Dun = oracle_dist(nn, edges, True, False)
    indeg = Aun.sum(axis=0)
    outdeg = Aun.sum(axis=1)
    succ = neighbors_of(nn, edges, True)
    pred = neighbors_of(nn, edges, True, reverse=True)
    src_node = rng.randrange(nn)
    sorted_edges = sorted((s, t) for (s, t, w) in edges)
    inc = np.zeros((nn, len(sorted_edges)))
    for k, (s, t) in enumerate(sorted_edges):
        inc[s, k] -= 1
        inc[t, k] += 1
    _, lab_strong = connected_components(csr_matrix(Aun), directed=True,
                                         connection="strong")
    _, lab_weak = connected_components(csr_matrix(Aun), directed=True,
                                       connection="weak")
    ha = hubs_authorities(nn, edges) if extra == 0 else None
    # maxflow between two nodes, integer capacities
    cap = np.zeros((nn, nn), dtype=int)
    for (s, t, w) in edges:
        cap[s, t] = int(w)
    mf_src, mf_tgt = 0, nn - 1
    mf = maximum_flow(csr_matrix(cap), mf_src, mf_tgt).flow_value \
        if nn > 1 else 0
    parts = [
        base,
        "y01=numnodes(G);", "y02=numedges(G);",
        "y03=indegree(G);", "y04=outdegree(G);",
        "y05=full(adjacency(G));", "y06=full(adjacency(G,'weighted'));",
        "y07=distances(G);",
        f"y08=successors(G,{src_node + 1});",
        f"y09=predecessors(G,{src_node + 1});",
        f"y10=bfsearch(G,{src_node + 1});",
        f"y11=dfsearch(G,{src_node + 1});",
        "y12=centrality(G,'indegree');", "y13=centrality(G,'outdegree');",
        "y14=centrality(G,'incloseness');",
        "y15=centrality(G,'outcloseness');",
        "y16=centrality(G,'betweenness');",
        "y17=centrality(G,'pagerank');",
        "y18=full(incidence(G));",
        "y19=conncomp(G);", "y20=conncomp(G,'Type','weak');",
        f"y21=maxflow(G,{mf_src + 1},{mf_tgt + 1});",
        "y22=isdag(G);",
    ]
    if ha is not None:
        parts += ["y23=centrality(G,'hubs');",
                  "y24=centrality(G,'authorities');"]
    try:
        env = mr.run_source("".join(parts)).env
    except Exception as e:  # noqa: BLE001
        record("D00-batch", base, "ERR " + str(e)[:90], "batch ok")
        continue
    def R(cls, var, want):
        record(cls, base + var, val_of(env[var]), want)
    R("GREEN", "y01", [[nn]])
    R("D02-multigraph", "y02", [[len(edges)]])
    R("GREEN", "y03", indeg.reshape(-1, 1))
    R("GREEN", "y04", outdeg.reshape(-1, 1))
    R("GREEN", "y05", Aun)
    R("GREEN", "y06", A)
    R("GREEN", "y07", D)
    R("GREEN", "y08", np.array(succ[src_node], dtype=float).reshape(-1, 1) + 1
      if succ[src_node] else np.zeros((0, 1)))
    R("GREEN", "y09", np.array(pred[src_node], dtype=float).reshape(-1, 1) + 1
      if pred[src_node] else np.zeros((0, 1)))
    R("GREEN", "y10", np.array(bfs_order(nn, edges, True, src_node),
                               dtype=float).reshape(-1, 1))
    R("GREEN", "y11", np.array(dfs_order(nn, edges, True, src_node),
                               dtype=float).reshape(-1, 1))
    R("GREEN", "y12", indeg.reshape(-1, 1))
    R("GREEN", "y13", outdeg.reshape(-1, 1))
    cd = "D16-centrality-weights" if weighted else \
        "D15-centrality-directed"
    R(cd, "y14", closeness_from(Dun.T).reshape(-1, 1))
    R(cd, "y15", closeness_from(Dun).reshape(-1, 1))
    R("D16-centrality-weights" if weighted else "D07-centrality-norm",
      "y16", betweenness(nn, edges, True).reshape(-1, 1))
    R(cd, "y17", pagerank(nn, edges, True).reshape(-1, 1))
    R("D02-multigraph", "y18", inc)
    check_partition("D09-conncomp-strong", base + "conncomp",
                    val_of(env["y19"]), lab_strong)
    check_partition("GREEN", base + "conncomp-weak",
                    val_of(env["y20"]), lab_weak)
    R("GREEN", "y21", [[mf]])
    # isdag oracle: acyclic iff every SCC is a singleton (no self-loops here)
    R("GREEN", "y22", [[len(set(lab_strong.tolist())) == nn]])
    if ha is not None:
        ch = "D16-centrality-weights" if weighted else "GREEN"
        R(ch, "y23", ha[0].reshape(-1, 1))
        R(ch, "y24", ha[1].reshape(-1, 1))

# DAG toposort validity + flipedge distances
for trial in range(60):
    n = rng.randint(3, 9)
    perm = list(range(n))
    rng.shuffle(perm)
    edges = []
    for a in range(n):
        for b in range(a + 1, n):
            if rng.random() < 0.35:
                edges.append((perm[a], perm[b], 1.0))
    if not edges:
        edges.append((perm[0], perm[1], 1.0))
    base = graph_src("digraph", edges, True, n)
    CASES += 1
    ELEMENTS += n
    try:
        got = np.asarray(val_of(mr.run_source(
            base + "y=toposort(G);").env["y"]), dtype=float).ravel()
        pos = {int(v): i for i, v in enumerate(got)}
        ok = sorted(pos) == list(range(1, n + 1)) and all(
            pos[s + 1] < pos[t + 1] for (s, t, w) in edges)
    except Exception as e:  # noqa: BLE001
        ok = False
        got = "ERR " + str(e)[:60]
    if not ok:
        MISMATCHES.append(("GREEN", base + "toposort", repr(got)[:100],
                           "valid topo order"))
    # flipedge all edges of a random digraph
    rev = [(t, s, w) for (s, t, w) in edges]
    check("D11-missing", base + "H=flipedge(G); y=distances(H);",
          oracle_dist(n, rev, True, False))

# ------------------------------------------------------------------
# 3. Deterministic edge cases
# ------------------------------------------------------------------
# D01 shortestpath default (auto) outputs
check("D01-shortestpath-auto",
      "G=graph([1 2],[2 3]); y=shortestpath(G,1,3);", [[1, 2, 3]])
check("D01-shortestpath-auto",
      "G=graph([1 1 2],[2 3 3],[5 1 2]); [p,d]=shortestpath(G,1,3); y=p;",
      [[1, 3]])
check("D01-shortestpath-auto",
      "G=graph([1 1 2],[2 3 3],[5 1 2]); [p,d]=shortestpath(G,1,3); y=d;",
      [[1]])
check("D01-shortestpath-auto",
      "G=digraph([1 2],[2 3]); [p,d,e]=shortestpath(G,1,3); y=e;",
      [[1, 2]])
check("D01-shortestpath-auto",
      "G=graph([1 2 4],[2 3 5]); [p,d]=shortestpath(G,1,5); y=d;",
      [[np.inf]])
check("D01-shortestpath-auto",
      "G=graph([1 2 4],[2 3 5]); y=numel(shortestpath(G,1,5));", [[0]])
check("D01-shortestpath-auto",
      "G=graph([1 2],[2 3]); y=shortestpath(G,1,1);", [[1]])

# D02 multigraph merging
check("D02-multigraph", "G=graph([1 1 2],[2 2 3]); y=numedges(G);", [[3]])
check("D02-multigraph", "G=graph([1 1 2],[2 2 3]); y=ismultigraph(G);",
      [[True]])
check("D02-multigraph", "G=graph([1 1 2],[2 2 3]); y=degree(G);",
      [[2], [3], [1]])
check("D02-multigraph", "G=digraph([1 1],[2 2],[3 4]); y=numedges(G);",
      [[2]])
check("D02-multigraph", "G=graph([1 1 2],[2 2 3]); y=findedge(G,1,2);",
      [[1], [2]])
check("D02-multigraph",
      "G=graph([1 2],[2 3]); G2=addedge(G,1,2,9); y=distances(G2);",
      [[0, 1, 2], [1, 0, 1], [2, 1, 0]])
check("D02-multigraph",
      "G=graph([1 1 1 1 2 3],[2 2 2 3 3 4],1:6); H=simplify(G);"
      " y=numedges(H);", [[4]])
check_err("D02-multigraph",
          "G=graph([1 1],[2 2],[3 4]); y=adjacency(G,'weighted');")
check("D02-multigraph",
      "G=graph([1 1],[2 2],[3 4]); H=simplify(G,'sum');"
      " y=full(adjacency(H,'weighted'));", [[0, 7], [7, 0]])
check("D02-multigraph",
      "G=graph([1 1],[2 2],[3 4]); H=simplify(G,'mean');"
      " y=full(adjacency(H,'weighted'));", [[0, 3.5], [3.5, 0]])
check("D11-missing",
      "G=graph([1 1 2],[2 2 3]); y=edgecount(G,1,2);", [[2]])

# D03 zero-weight edges
check("D03-zero-weight", "G=graph([1 2],[2 3],[0 1]); y=numedges(G);",
      [[2]])
check("D03-zero-weight", "G=graph([1 2],[2 3],[0 1]); y=degree(G);",
      [[1], [2], [1]])
check("D03-zero-weight", "G=graph([1 2],[2 3],[0 1]); y=distances(G);",
      [[0, 0, 1], [0, 0, 1], [1, 1, 0]])
check("D03-zero-weight",
      "G=graph([1 2],[2 3],[0 1]); y=full(adjacency(G));",
      [[0, 1, 0], [1, 0, 1], [0, 1, 0]])
check("D03-zero-weight", "G=digraph([1 2],[2 3],[0 1]); y=maxflow(G,1,3);",
      [[0]])

# D04 node names
check("D04-node-names",
      "G=graph({'a','b'},{'b','c'}); y=numnodes(G);", [[3]])
check("D04-node-names",
      "G=graph([1 2],[2 3],[1 1],{'a','b','c'}); y=findnode(G,'b');",
      [[2]])
check("D04-node-names",
      "G=graph([0 1;1 0],{'a','b'}); y=numnodes(G);", [[2]])
check("D04-node-names",
      "G=digraph([1 2],[2 3],[],{'a','b','c'}); y=distances(G,'a','c');",
      [[2]])
check("D04-node-names",
      "G=graph([1 2],[2 3]); G2=addnode(G,{'x','y'}); y=numnodes(G2);",
      [[5]])
check("D04-node-names",
      "G=graph([1 2],[2 3],[1 1],{'a','b','c'}); y=neighbors(G,'b');",
      [[1], [3]])

# D05 object surface
check("D05-object-surface", "G=graph([1 2],[2 3]); y=class(G);", "graph")
check("D05-object-surface", "G=digraph([1 2],[2 3]); y=class(G);",
      "digraph")
check("D05-object-surface", "G=graph([1 2],[2 3]); y=isa(G,'graph');",
      [[True]])
check("D05-object-surface",
      "G=graph([1 2],[2 3],[7 8]); y=G.Edges.Weight;", [[7], [8]])
check("D05-object-surface",
      "G=graph([1 2],[2 3]); y=G.Edges.EndNodes;", [[1, 2], [2, 3]])
check("D05-object-surface",
      "G=graph([1 2],[2 3]); y=height(G.Edges);", [[2]])
check("D05-object-surface",
      "G=graph([1 2],[2 3]); y=height(G.Nodes);", [[3]])
check("D05-object-surface",
      "G=graph([1 2],[2 3]); G.Edges.Weight=[5;6]; y=distances(G);",
      [[0, 5, 11], [5, 0, 6], [11, 6, 0]])
check_err("D05-object-surface", "G=graph([1 2],[2 3]); y=G+G;")

# D06 sparse returns
check("D06-sparse-return",
      "G=graph([1 2],[2 3]); y=issparse(adjacency(G));", [[True]])
check("D06-sparse-return",
      "G=graph([1 2],[2 3]); y=issparse(incidence(G));", [[True]])
check("D06-sparse-return",
      "G=graph([1 2],[2 3]); y=issparse(laplacian(G));", [[True]])

# D08 wrong-type acceptance
check_err("D08-wrong-type", "G=graph([1 2],[2 3]); y=centrality(G,'hubs');")
check_err("D08-wrong-type",
          "G=graph([1 2],[2 3]); y=centrality(G,'indegree');")
check_err("D08-wrong-type",
          "G=graph([1 2],[2 3]); y=centrality(G,'incloseness');")
check_err("D08-wrong-type",
          "G=digraph([1 2],[2 3]); y=centrality(G,'degree');")
check_err("D08-wrong-type",
          "G=digraph([1 2],[2 3]); y=centrality(G,'closeness');")
check_err("D08-wrong-type",
          "G=digraph([1 2],[2 3]); y=centrality(G,'eigenvector');")
check_err("D08-wrong-type", "G=digraph([1 2],[2 3]); y=minspantree(G);")
check_err("D08-wrong-type", "G=graph([1 2],[2 3]); y=maxflow(G,1,3);")
check_err("D08-wrong-type", "G=graph([1 2],[2 3]); y=flipedge(G,1,2);")
check_err("D08-wrong-type", "G=graph([1 2],[2 3]); y=isdag(G);")
check_err("D08-wrong-type", "G=graph([1 2],[2 3]); y=toposort(G);")
check_err("D08-wrong-type", "G=graph([1 2],[2 3]); y=condensation(G);")

# D09 conncomp strong (deterministic)
check("D09-conncomp-strong",
      "G=digraph([1 2 3],[2 3 2]); [b,bs]=conncomp(G); y=sort(bs);",
      [[1, 2]])
check("D09-conncomp-strong",
      "G=digraph([1 2 3],[2 3 2]); y=numel(unique(conncomp(G)));", [[2]])

# D10 construction forms / addedge new node / omitselfloops
check("D10-construction",
      "G=graph([1 2],[2 3]); G2=addedge(G,3,4); y=numnodes(G2);", [[4]])
check("D10-construction",
      "G=graph([1 2],[2 3]); G2=addedge(G,[1 3],[3 4],[5 6]);"
      " y=[numnodes(G2) numedges(G2)];", [[4, 4]])
check("D10-construction", "G=graph; y=numnodes(G);", [[0]])
check("D10-construction", "G=digraph; y=numedges(G);", [[0]])
check("D10-construction", "G=graph([],[],[],5); y=numnodes(G);", [[5]])
check("D10-construction", "G=graph([1 2],[2 3],[],5); y=numnodes(G);",
      [[5]])
check("D10-construction",
      "G=graph([1 1],[1 2],'omitselfloops'); y=numedges(G);", [[1]])
check("D10-construction",
      "G=digraph([1 1],[1 2],'omitselfloops'); y=numedges(G);", [[1]])
check("D10-construction",
      "G=graph([1 1],[1 2]); H=simplify(G,'omitselfloops');"
      " y=numedges(H);", [[1]])
check("D10-construction",
      "G=graph([1 1],[1 2]); H=simplify(G,'keepselfloops');"
      " y=numedges(H);", [[2]])

# D11 missing functions / options
check("D11-missing", "G=graph([1 2],[2 3]); y=edgecount(G,1,2);", [[1]])
check("D11-missing", "G=graph([1 2 2],[2 3 4]); y=biconncomp(G);",
      [[1, 2, 3]])
check("D11-missing",
      "G=digraph([1 2],[2 3]); H=transclosure(G); y=distances(H);",
      [[0, 1, 1], [np.inf, 0, 1], [np.inf, np.inf, 0]])
check("D11-missing",
      "G=digraph([1 1 2],[2 3 3]); H=transreduction(G); y=numedges(H);",
      [[2]])
check("D11-missing",
      "G=graph([1 2],[2 3]); y=full(adjacency(G,[7 8]));",
      [[0, 7, 0], [7, 0, 8], [0, 8, 0]])
check("D11-missing",
      "G=digraph([1 2 3],[2 3 4]); y=nearest(G,4,2,'Direction','incoming');",
      [[2], [3]])
check("D11-missing",
      "G=graph([1 2 3],[2 3 4],[5 1 1]);"
      " y=nearest(G,1,2,'Method','unweighted');", [[2], [3]])
check("D11-missing",
      "G=graph([1 2],[2 3]); [T,D]=shortestpathtree(G,1,'all'); y=D;",
      [[0], [1], [2]])
check("D11-missing",
      "G=graph([1 2],[2 3]); [T,D]=shortestpathtree(G,'all',3); y=D;",
      [[2], [1], [0]])
check("D11-missing",
      "G=graph([1 2],[2 3]); y=shortestpathtree(G,1,'OutputForm','vector');",
      [[0, 1, 2]])
check("D13-secondary-outputs",
      "G=graph([1 2],[2 3]); [T,D,E]=shortestpathtree(G,1); y=E;",
      [[True], [True]])

# D12 inedges/outedges indices
check("D12-inedges-outedges", "G=graph([1 2],[2 3]); y=inedges(G,2);",
      [[1], [2]])
check("D12-inedges-outedges", "G=digraph([1 2],[2 3]); y=outedges(G,2);",
      [[2]])
check("D12-inedges-outedges", "G=digraph([1 2],[2 3]); y=inedges(G,2);",
      [[1]])
check("D12-inedges-outedges", "G=graph([1 2],[2 3]); y=outedges(G,2);",
      [[1], [2]])

# D13 minspantree pred
check("D13-secondary-outputs",
      "G=graph([1 2],[2 3],[5 1]); [T,pred]=minspantree(G); y=pred;",
      [[0, 1, 2]])
check("D13-secondary-outputs",
      "G=graph([1 2 4],[2 3 5],[1 1 1]); [T,pred]=minspantree(G); y=pred;",
      [[0, 1, 2, 0, 4]])

# D14 laplacian weights ignored / self-loop error
check("D14-laplacian",
      "G=graph([1 2],[2 3],[5 6]); y=full(laplacian(G));",
      [[1, -1, 0], [-1, 2, -1], [0, -1, 1]])
check_err("D14-laplacian", "G=graph([1 1],[1 2]); y=laplacian(G);")

# Self-loops (green-or-defect probe, class GREEN)
check("GREEN", "G=graph([1 1],[1 2]); y=degree(G);", [[3], [1]])
check("GREEN", "G=graph([1],[1]); y=full(adjacency(G));", [[1]])
check("GREEN", "G=graph([1 1],[1 2]); y=full(incidence(G));",
      [[2, 1], [0, 1]])
check("GREEN", "G=digraph([1 1],[1 2]); y=indegree(G);", [[1], [1]])
check("GREEN", "G=graph([1 2],[2 3]); y=allpaths(G,1,3);",
      np.array([[np.array([[1.0, 2.0, 3.0]])]], dtype=object))
check("GREEN",
      "G=digraph([1 2],[2 3],[-5 1]); y=distances(G);",
      [[0, -5, -4], [np.inf, 0, 1], [np.inf, np.inf, 0]])
check_err("GREEN", "G=digraph([1 2 3],[2 3 1],[1 1 -5]); y=distances(G);")
check("GREEN",
      "G=graph([1 2 3],[2 3 4]); H=subgraph(G,[4 2]); y=degree(H);",
      [[0], [0]])
check("GREEN",
      "G=graph([1 2],[2 3]); G2=rmnode(G,2); y=[numnodes(G2) numedges(G2)];",
      [[2, 0]])

# ------------------------------------------------------------------
print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
      f"mismatches={len(MISMATCHES)}")
cnt = Counter(c for c, *_ in MISMATCHES)
sub = Counter()
for c, repro, *_ in MISMATCHES:
    tail = repro.rsplit(";", 1)[-1][:28]
    sub[(c, tail)] += 1
for (c, tail), k in sorted(sub.items()):
    if k >= 5:
        print(f"    [{c}] {tail}: {k}")
for cls in sorted(cnt):
    print(f"  {cls}: {cnt[cls]}")
    shown = 0
    for c, repro, got, want in MISMATCHES:
        if c == cls and shown < 3:
            print(f"    {repro[:110]} got={got} want={want}")
            shown += 1
