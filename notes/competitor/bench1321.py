#!/usr/bin/env python3
import os as _os, sys as _sys  # repo root is two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Lane-5 competitor re-measure, step 1321 (2026-12-31).

Same operation set and method as step 1315 for comparability
(struct n=2000 forms, scalar loop, cell n=2000, FFT n=16/64,
startup), plus a breadth section: matmul 100x100, sort
n=100000, elementwise sin-sum n=100000, linear solve 100,
string concat loop n=1000, strfind on 1200 chars; deterministic
sin-based inputs identical across arms.
Julia native equivalents, NumPy/Python where same-script,
Octave same MATLAB source when present (absent = not measured,
no number invented). CPU median primary; loadavg stamped at
each section. Writes bench1321-results.json beside this script.
No product code touched."""
import datetime, json, math, os, resource, shutil, statistics
import subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")

FORMS = {
    "scalar": "for i=1:2000, s.x=i; s.y=2*i; end",
    "impure": "for i=1:2000, st(i).x=sin(i); st(i).y=2*i; end",
    "structcall": "for i=1:2000, st(i)=struct('x',i,'y',2*i); end",
    "fused": "for i=1:2000, st(i).x=i; st(i).y=2*i; end",
}
INDEXED = ["impure", "structcall", "fused"]
READALL_TAIL = "; out=[length(st) sum([st.x]) sum([st.y])];"
SCALAR_TAIL = "; s=0; for i=1:2000, s=s+st(i).x; end"

def _jl(body):
    return ("function main() f(); ts=Float64[]; out=nothing; "
            "for _ in 1:7 GC.gc(); t0=time_ns(); out=f(); "
            "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
            "println(ts[4]); println(out) end; " + body + "; main()")

def _jl_build(nt, build_expr):
    return (f"const NT={nt}; f()=(a=NT[]; for i in 1:2000 "
            f"push!(a,{build_expr}) end; a); "
            "function main() f(); ts=Float64[]; out=nothing; "
            "for _ in 1:7 GC.gc(); t0=time_ns(); out=f(); "
            "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
            "println(ts[4]); println(length(out),\" \","
            "sum(v.x for v in out),\" \",sum(v.y for v in out)) "
            "end; main()")

JULIA_STRUCT = {
    "scalar": _jl("mutable struct S x::Int; y::Int end; "
                  "f()=(s=S(0,0); for i in 1:2000 s.x=i; s.y=2i end; "
                  "(s.x,s.y))"),
    "impure": _jl_build("NamedTuple{(:x,:y),Tuple{Float64,Int}}",
                        "(x=sin(i),y=2i)"),
    "structcall": _jl_build("NamedTuple{(:x,:y),Tuple{Int,Int}}",
                            "(x=i,y=2i)"),
}
JULIA_STRUCT["fused"] = JULIA_STRUCT["structcall"]
JULIA_READALL = {
    "impure": _jl("const NT=NamedTuple{(:x,:y),Tuple{Float64,Int}}; "
                  "f()=(a=NT[]; for i in 1:2000 push!(a,(x=sin(i),y=2i)) "
                  "end; (length(a),sum(v.x for v in a),sum(v.y for v in a)))"),
    "structcall": _jl("const NT=NamedTuple{(:x,:y),Tuple{Int,Int}}; "
                      "f()=(a=NT[]; for i in 1:2000 push!(a,(x=i,y=2i)) "
                      "end; (length(a),sum(v.x for v in a),sum(v.y for v in a)))"),
}
JULIA_READALL["fused"] = JULIA_READALL["structcall"]
JULIA_SCALARREAD = {
    "impure": _jl("const NT=NamedTuple{(:x,:y),Tuple{Float64,Int}}; "
                  "f()=(a=NT[]; for i in 1:2000 push!(a,(x=sin(i),y=2i)) "
                  "end; s=0.0; for i in 1:2000 s+=a[i].x end; s)"),
    "structcall": _jl("const NT=NamedTuple{(:x,:y),Tuple{Int,Int}}; "
                      "f()=(a=NT[]; for i in 1:2000 push!(a,(x=i,y=2i)) "
                      "end; s=0; for i in 1:2000 s+=a[i].x end; s)"),
}
JULIA_SCALARREAD["fused"] = JULIA_SCALARREAD["structcall"]
JULIA_LOOP = {
    "pure100k": _jl("f()=(s=0; for i in 1:100000 s+=i end; s)"),
    "sin20k": _jl("f()=(s=0.0; for i in 1:20000 s+=sin(i) end; s)"),
}
JULIA_CELL = (
    "function med(f) f(); ts=Float64[]; out=nothing; for _ in 1:7 "
    "GC.gc(); t0=time_ns(); out=f(); push!(ts,(time_ns()-t0)/1e9) "
    "end; sort!(ts); (ts[4],out) end; "
    "build()=(c=Vector{Any}(undef,2000); for i in 1:2000 c[i]=i end; c); "
    "c=build(); readf()=(s=0; for i in 1:2000 s+=c[i] end; s); "
    "concatf()=sum(c); "
    "for f in (build,readf,concatf) t,out=med(f); "
    "println(t); println(f===build ? sum(out) : out) end")


def stamp(label):
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                          cwd=ROOT, capture_output=True,
                          text=True).stdout.strip()
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    la = open('/proc/loadavg').read().split()[:3]
    print(f"[{label}] {now} HEAD={head} loadavg={la}", flush=True)
    return {"label": label, "time": now, "head": head, "loadavg": la}


def julia_median(code, name):
    ts, check = [], None
    for _ in range(3):
        r = subprocess.run([JULIA, "-e", code], capture_output=True,
                           text=True, timeout=180)
        if r.returncode != 0:
            raise RuntimeError(f"julia {name}: {r.stderr[-500:]}")
        lines = r.stdout.splitlines()
        ts.append(float(lines[0])); check = lines[1]
    return statistics.median(ts), check


def octave_median(src, check_tail):
    oc = ("ts=zeros(1,7); for r=1:7, clear st s out c; tic; " + src +
          "; ts(r)=toc; end; ts_med=median(ts); " + check_tail)
    ts, check = [], None
    for _ in range(3):
        r = subprocess.run([OCTAVE, "--no-gui", "--quiet", "--eval", oc],
                           capture_output=True, text=True, timeout=300)
        if r.returncode != 0:
            raise RuntimeError(f"octave: {r.stderr[-500:]}")
        parts = r.stdout.strip().split()
        ts.append(float(parts[0])); check = " ".join(parts[1:])
    return statistics.median(ts), check


def add_refs(entry, julia_code, name, oct_src=None, oct_check=None):
    if JULIA:
        med, check = julia_median(julia_code, name)
        entry["julia_s_median"] = med
        entry["check_julia"] = check
        entry["ratio_vs_julia"] = entry["taraz_s_median"] / med
    else:
        entry["julia"] = "not measured: absent"
    if OCTAVE and oct_src:
        med, check = octave_median(oct_src, oct_check)
        entry["octave_s_median"] = med
        entry["check_octave"] = check
        entry["ratio_vs_octave"] = entry["taraz_s_median"] / med
    else:
        entry["octave"] = "not measured: absent"
    print(name, entry, flush=True)
    return entry


def struct_timing():
    import mr
    import numpy as np
    mr.run_source("x=1;")
    arms = dict(FORMS)
    for k in INDEXED:
        arms[k + "_readall"] = FORMS[k] + READALL_TAIL
    scalar_arms = {k + "_scalarread": FORMS[k] + SCALAR_TAIL
                   for k in INDEXED}
    for src in list(arms.values()) + list(scalar_arms.values()):
        for _ in range(5):
            mr.run_source(src)
    tar_all = {}
    for group in (arms, scalar_arms):
        for k in group:
            tar_all[k] = []
        for _ in range(41):
            for name, src in group.items():
                t0 = time.process_time(); mr.run_source(src)
                tar_all[name].append(time.process_time() - t0)
    arms.update(scalar_arms)
    tar = {}
    for name, src in arms.items():
        if name.endswith("_scalarread"):
            env = mr.run_source(src).env
            check = [float(np.asarray(env["s"]).ravel()[0])]
        elif name.endswith("_readall"):
            env = mr.run_source(src).env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        elif name == "scalar":
            env = mr.run_source(src + "; out=[s.x s.y];").env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        else:
            tail = "; out=[length(st) sum([st.x]) sum([st.y])];"
            env = mr.run_source(src + tail).env
            check = [float(v) for v in np.asarray(env["out"]).ravel()]
        tar[name] = {"taraz_s_median": statistics.median(tar_all[name]),
                     "taraz_s_min": min(tar_all[name]),
                     "check_taraz": check}
    build, readall, scalarread = {}, {}, {}
    oct_chk = {
        "scalar": "printf('%.17g %d %d\\n', ts_med, s.x, s.y);",
        "impure": "printf('%.17g %d %.17g %d\\n', ts_med, length(st), sum([st.x]), sum([st.y]));",
    }
    oct_chk["structcall"] = oct_chk["fused"] = (
        "printf('%.17g %d %d %d\\n', ts_med, length(st), sum([st.x]), sum([st.y]));")
    for name in FORMS:
        build[name] = add_refs(dict(tar[name]), JULIA_STRUCT[name],
                               "struct_" + name, FORMS[name], oct_chk[name])
    for name in INDEXED:
        readall[name] = add_refs(
            dict(tar[name + "_readall"]), JULIA_READALL[name],
            "readall_" + name, FORMS[name] + READALL_TAIL,
            "printf('%.17g %d %.17g %d\\n', ts_med, out(1), out(2), out(3));")
        scalarread[name] = add_refs(
            dict(tar[name + "_scalarread"]), JULIA_SCALARREAD[name],
            "scalarread_" + name, FORMS[name] + SCALAR_TAIL,
            "printf('%.17g %.17g\\n', ts_med, s);")
    return build, readall, scalarread


def scalar_loop_timing():
    import mr
    import numpy as np
    srcs = {"pure100k": "s=0; for i=1:100000, s=s+i; end",
            "sin20k": "s=0; for i=1:20000, s=s+sin(i); end"}
    out = {}
    for name, src in srcs.items():
        for _ in range(3):
            env = mr.run_source(src).env
        check = float(np.asarray(env["s"]).ravel()[0])
        ts = []
        for _ in range(15):
            t0 = time.process_time(); mr.run_source(src)
            ts.append(time.process_time() - t0)
        entry = {"taraz_s_median": statistics.median(ts),
                 "taraz_s_min": min(ts), "check_taraz": check}
        # Python same loop, interleaved-ish (own 15 rounds)
        pts = []
        for _ in range(15):
            t0 = time.process_time()
            if name == "pure100k":
                s = 0
                for i in range(1, 100001):
                    s += i
            else:
                s = 0.0
                for i in range(1, 20001):
                    s += math.sin(i)
            pts.append(time.process_time() - t0)
        entry["python_s_median"] = statistics.median(pts)
        entry["check_python"] = float(s)
        entry["ratio_vs_python"] = (entry["taraz_s_median"]
                                    / entry["python_s_median"])
        # NumPy vectorised equivalent (not a loop; labelled as such)
        nts = []
        for _ in range(15):
            t0 = time.process_time()
            if name == "pure100k":
                s2 = np.sum(np.arange(1, 100001, dtype=float))
            else:
                s2 = np.sum(np.sin(np.arange(1, 20001, dtype=float)))
            nts.append(time.process_time() - t0)
        entry["numpy_vectorised_s_median"] = statistics.median(nts)
        entry["check_numpy"] = float(s2)
        entry["ratio_vs_numpy_vectorised"] = (
            entry["taraz_s_median"] / entry["numpy_vectorised_s_median"])
        oct_src = src
        out[name] = add_refs(entry, JULIA_LOOP[name], "loop_" + name,
                             oct_src,
                             "printf('%.17g %.17g\\n', ts_med, s);")
    return out


def cell_timing():
    import mr
    import numpy as np
    n, rounds = 2000, 15
    it = mr.Interpreter()
    it.run(mr.parse_source(
        "c=cell(1,10); for i=1:10; c{i}=i; end; s=0; "
        "for i=1:10; s=s+c{i}; end; s2=sum([c{:}]);"))
    ast = {"build": mr.parse_source(f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;"),
           "read": mr.parse_source(f"s=0; for i=1:{n}; s=s+c{{i}}; end;"),
           "concat_sum": mr.parse_source("s2=sum([c{:}]);")}

    def taraz():
        t = {}
        for phase, a in ast.items():
            t0 = time.process_time(); it.run(a)
            t[phase] = time.process_time() - t0
        return t, (float(np.asarray(it.env["s"]).ravel()[0]),
                   float(np.asarray(it.env["s2"]).ravel()[0]))

    def pylist():
        t = {}
        t0 = time.process_time(); c = [None] * n
        for i in range(1, n + 1):
            c[i - 1] = i
        t["build"] = time.process_time() - t0
        t0 = time.process_time(); s = 0
        for i in range(n):
            s += c[i]
        t["read"] = time.process_time() - t0
        t0 = time.process_time(); s2 = sum(c)
        t["concat_sum"] = time.process_time() - t0
        return t, (float(s), float(s2))

    def npobj():
        t = {}
        t0 = time.process_time(); c = np.empty(n, dtype=object)
        for i in range(1, n + 1):
            c[i - 1] = i
        t["build"] = time.process_time() - t0
        t0 = time.process_time(); s = 0
        for i in range(n):
            s += c[i]
        t["read"] = time.process_time() - t0
        t0 = time.process_time(); s2 = np.sum(c)
        t["concat_sum"] = time.process_time() - t0
        return t, (float(s), float(s2))

    arms = {"taraz": taraz, "python_list": pylist, "numpy_object": npobj}
    raw = {a: {p: [] for p in ast} for a in arms}
    names = list(arms)
    for r in range(rounds):
        order = names[r % 3:] + names[:r % 3]
        for arm in order:
            t, chk = arms[arm]()
            assert chk == (2001000.0, 2001000.0), (arm, chk)
            for p in ast:
                raw[arm][p].append(t[p])
    med = {a: {p: statistics.median(raw[a][p]) for p in ast} for a in arms}
    out = {"n": n, "rounds": rounds, "cpu_median_s": med,
           "ratio_vs_python_list": {p: med["taraz"][p] / med["python_list"][p]
                                    for p in ast},
           "ratio_vs_numpy_object": {p: med["taraz"][p] / med["numpy_object"][p]
                                     for p in ast},
           "checksum": 2001000.0}
    if JULIA:
        per = {p: [] for p in ast}
        checks = {}
        for _ in range(3):
            r = subprocess.run([JULIA, "-e", JULIA_CELL],
                               capture_output=True, text=True, timeout=180)
            if r.returncode != 0:
                raise RuntimeError(f"julia cell: {r.stderr[-500:]}")
            lines = r.stdout.splitlines()
            for i, p in enumerate(ast):
                per[p].append(float(lines[2 * i]))
                checks[p] = lines[2 * i + 1]
        jmed = {p: statistics.median(per[p]) for p in ast}
        out["julia_vector_any_s_median"] = jmed
        out["check_julia"] = checks
        out["ratio_vs_julia"] = {p: med["taraz"][p] / jmed[p] for p in ast}
    else:
        out["julia"] = "not measured: absent"
    if OCTAVE:
        oct_out = {}
        for phase, src in (
                ("build", f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;"),
                ("read", f"c=num2cell(1:{n}); s=0; for i=1:{n}; s=s+c{{i}}; end;"),
                ("concat_sum", f"c=num2cell(1:{n}); s2=sum([c{{:}}]);")):
            chk = ("printf('%.17g %d\\n', ts_med, sum([c{:}]));"
                   if phase == "build" else
                   "printf('%.17g %d\\n', ts_med, s);" if phase == "read"
                   else "printf('%.17g %d\\n', ts_med, s2);")
            # read/concat arms include num2cell setup in Octave arm;
            # only used if Octave present, caveat recorded then.
            m, c = octave_median(src, chk)
            oct_out[phase] = {"s_median": m, "check": c}
        out["octave"] = oct_out
    else:
        out["octave"] = "not measured: absent"
    print("cell", out, flush=True)
    return out


def fft_timing(n):
    import mr
    import numpy as np
    reps = 2000
    x = np.sin(np.arange(1, n + 1, dtype=float))
    it = mr.Interpreter()
    it.env["x"] = x.reshape(1, -1)
    prog = mr.parse_source("y = fft(x);")
    it.run(prog)
    tar_ts, np_ts = [], []
    for _ in range(7):
        t0 = time.process_time()
        for _ in range(reps):
            it.run(prog)
        tar_ts.append((time.process_time() - t0) / reps)
        t0 = time.process_time()
        for _ in range(reps):
            np.fft.fft(x)
        np_ts.append((time.process_time() - t0) / reps)
    tar = statistics.median(tar_ts)
    out = {"n": n, "taraz_s_per_call_median": tar,
           "numpy_s_per_call_median": statistics.median(np_ts),
           "ratio_vs_numpy": tar / statistics.median(np_ts),
           "check_taraz_real_y1": float(np.real(
               np.asarray(it.env["y"]).ravel()[0])),
           "check_numpy_real_y1": float(np.real(np.fft.fft(x)[0]))}
    if JULIA:
        jl = (f"using FFTW; x=sin.(1:{n}); fft(x); "
              f"t=@elapsed for i in 1:{reps} fft(x) end; "
              f"println(t/{reps}); println(real(fft(x)[1]))")
        per, check = [], None
        for _ in range(3):
            r = subprocess.run([JULIA, "-e", jl], capture_output=True,
                               text=True, timeout=180)
            lines = r.stdout.splitlines()
            per.append(float(lines[0])); check = float(lines[1])
        out["julia_fftw_s_per_call_median"] = statistics.median(per)
        out["ratio_vs_julia"] = tar / statistics.median(per)
        out["check_julia_real_y1"] = check
    else:
        out["julia"] = "not measured: absent"
    if OCTAVE:
        oc = (f"x=sin(1:{n}); y=fft(x); ts=zeros(1,7); "
              f"for r=1:7, tic; for k=1:{reps}, y=fft(x); end; "
              f"ts(r)=toc/{reps}; end; "
              f"printf('%.17g\\n%.17g\\n', median(ts), real(y(1)));")
        per, check = [], None
        for _ in range(3):
            r = subprocess.run([OCTAVE, "--no-gui", "--quiet",
                                "--eval", oc], capture_output=True,
                               text=True, timeout=300)
            lines = r.stdout.strip().splitlines()
            per.append(float(lines[0])); check = float(lines[1])
        out["octave_s_per_call_median"] = statistics.median(per)
        out["ratio_vs_octave"] = tar / statistics.median(per)
        out["check_octave_real_y1"] = check
    else:
        out["octave"] = "not measured: absent"
    print(f"fft{n}", out, flush=True)
    return out


def breadth_timing():
    """Extra breadth ops, deterministic inputs, paired in-process
    Taraz vs NumPy/Python rounds; Julia native equivalents."""
    import mr
    import numpy as np
    n = 100000
    x = np.arange(1, n + 1, dtype=float)
    xs = np.sin(x)
    A = np.sin(np.outer(np.arange(1, 101) * 0.1, np.ones(100))
               + np.outer(np.ones(100), np.arange(1, 101)))
    B = np.cos(np.outer(np.arange(1, 101) * 0.07, np.ones(100))
               + np.outer(np.ones(100), np.arange(1, 101) * 0.3))
    As = A + 100 * np.eye(100)
    b = np.ones(100)
    big = "hello world " * 100
    it = mr.Interpreter()
    it.env["x"] = x.reshape(1, -1)
    it.env["xs"] = xs.reshape(1, -1)
    it.env["A"] = A.copy(); it.env["B"] = B.copy()
    it.env["As"] = As.copy(); it.env["b"] = b.reshape(-1, 1)
    progs = {
        "matmul100": mr.parse_source("C=A*B; s=sum(C(:));"),
        "sort100k": mr.parse_source("y=sort(xs); s=y(1)+y(50000)+y(end);"),
        "elem_sin_sum100k": mr.parse_source("s=sum(sin(x));"),
        "solve100": mr.parse_source("xv=As\\b; s=sum(xv);"),
        "strconcat1000": mr.parse_source(
            "st=''; for i=1:1000, st=[st 'ab']; end; s=length(st);"),
        "strfind1200": mr.parse_source(
            "st=repmat('hello world ',1,100); k=strfind(st,'world');"
            " s=length(k);"),
    }
    def py_arm(name):
        if name == "matmul100":
            return float(np.sum(A @ B))
        if name == "sort100k":
            y = np.sort(xs); return float(y[0] + y[49999] + y[-1])
        if name == "elem_sin_sum100k":
            return float(np.sum(np.sin(x)))
        if name == "solve100":
            return float(np.sum(np.linalg.solve(As, b)))
        if name == "strconcat1000":
            st = ""
            for _ in range(1000):
                st += "ab"
            return float(len(st))
        return float(big.count("world"))
    julia = {
        "matmul100": _jl("A=[sin(i*0.1+j) for i in 1:100, j in 1:100]; "
                         "B=[cos(i*0.07+j*0.3) for i in 1:100, j in 1:100]; "
                         "f()=sum(A*B)"),
        "sort100k": _jl("xs=sin.(1:100000); "
                        "f()=(y=sort(xs); y[1]+y[50000]+y[end])"),
        "elem_sin_sum100k": _jl("x=collect(1.0:100000.0); "
                                "f()=sum(sin.(x))"),
        "solve100": _jl("using LinearAlgebra; "
                        "As=[sin(i*0.1+j)+(i==j ? 100.0 : 0.0) "
                        "for i in 1:100, j in 1:100]; b=ones(100); "
                        "f()=sum(As\\b)"),
        "strconcat1000": _jl("f()=(st=\"\"; for i in 1:1000 "
                             "st*=\"ab\" end; length(st))"),
        "strfind1200": _jl("st=repeat(\"hello world \",100); "
                           "f()=length(findall(\"world\",st))"),
    }
    out = {}
    for name, prog in progs.items():
        it.run(prog)  # warm
        tar_ts, py_ts = [], []
        for r in range(15):
            arms = [("tar", prog), ("py", None)]
            if r % 2:
                arms.reverse()
            for kind, _ in arms:
                t0 = time.process_time()
                if kind == "tar":
                    it.run(prog); tar_ts.append(time.process_time() - t0)
                else:
                    chk_py = py_arm(name)
                    py_ts.append(time.process_time() - t0)
        chk_tar = float(np.asarray(it.env["s"]).ravel()[0])
        entry = {"taraz_s_median": statistics.median(tar_ts),
                 "taraz_s_min": min(tar_ts), "check_taraz": chk_tar,
                 "numpy_python_s_median": statistics.median(py_ts),
                 "check_numpy_python": chk_py,
                 "ratio_vs_numpy_python":
                     statistics.median(tar_ts) / statistics.median(py_ts)}
        out[name] = add_refs(entry, julia[name], "breadth_" + name)
    return out


def startup_timing():
    cmds = {"taraz": [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
                      "-e", "disp(1+1)"],
            "python": [sys.executable, "-c", "print(1+1)"]}
    if JULIA:
        cmds["julia"] = [JULIA, "-e", "println(1+1)"]
    if OCTAVE:
        cmds["octave"] = [OCTAVE, "--no-gui", "--quiet",
                          "--eval", "disp(1+1)"]
    data = {k: {"walls": [], "cpus": [], "output": None} for k in cmds}
    for _ in range(7):
        for name, cmd in cmds.items():
            before = resource.getrusage(resource.RUSAGE_CHILDREN)
            t0 = time.time()
            r = subprocess.run(cmd, capture_output=True, text=True,
                               timeout=60)
            data[name]["walls"].append(time.time() - t0)
            after = resource.getrusage(resource.RUSAGE_CHILDREN)
            data[name]["cpus"].append((after.ru_utime + after.ru_stime)
                                      - (before.ru_utime + before.ru_stime))
            data[name]["output"] = r.stdout.strip()
    out = {}
    for name, d in data.items():
        out[name] = {"wall_median": statistics.median(d["walls"]),
                     "cpu_median": statistics.median(d["cpus"]),
                     "output": d["output"]}
        print("startup", name, out[name], flush=True)
    for ref in ("julia", "python", "octave"):
        if ref in out:
            out[f"ratio_cpu_vs_{ref}"] = (out["taraz"]["cpu_median"]
                                          / out[ref]["cpu_median"])
            out[f"ratio_wall_vs_{ref}"] = (out["taraz"]["wall_median"]
                                           / out[ref]["wall_median"])
        else:
            out[ref] = "not measured: absent"
    return out


def version_of(cmd):
    if not cmd:
        return None
    r = subprocess.run(cmd + ["--version"], capture_output=True,
                       text=True, timeout=60)
    return (r.stdout or r.stderr).strip().splitlines()[0]


def main():
    stamps = [stamp("start")]
    import numpy as np
    payload = {"date": datetime.date.today().isoformat(), "step": 1321,
               "julia_path": JULIA,
               "julia_version": version_of([JULIA]) if JULIA else None,
               "octave_path": OCTAVE,
               "octave_version": version_of([OCTAVE]) if OCTAVE else None,
               "python_version": sys.version.split()[0],
               "numpy_version": np.__version__,
               "scilab_present": bool(shutil.which("scilab")),
               "matlab_present": bool(shutil.which("matlab")),
               "kernel": os.uname().release,
               "machine": os.uname().machine,
               "cpus": os.cpu_count()}
    print("presence", {k: payload[k] for k in
                       ("julia_version", "octave_version",
                        "scilab_present", "matlab_present")}, flush=True)
    (payload["struct_build_n2000"], payload["struct_readall_n2000"],
     payload["struct_scalarread_n2000"]) = struct_timing()
    stamps.append(stamp("after-struct"))
    payload["scalar_loop"] = scalar_loop_timing()
    stamps.append(stamp("after-scalar-loop"))
    payload["cell_n2000"] = cell_timing()
    stamps.append(stamp("after-cell"))
    payload["fft_n16"] = fft_timing(16)
    payload["fft_n64"] = fft_timing(64)
    stamps.append(stamp("after-fft"))
    payload["breadth"] = breadth_timing()
    stamps.append(stamp("after-breadth"))
    payload["startup"] = startup_timing()
    stamps.append(stamp("end"))
    payload["stamps"] = stamps
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "bench1321-results.json")
    with open(path, "w") as fh:
        json.dump(payload, fh, indent=1)
    print("wrote", path)


if __name__ == "__main__":
    main()
