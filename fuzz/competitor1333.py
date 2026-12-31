#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Lane-5 competitor re-measure step 1333: cell build/read/sum n=2000
(largest gap at 1321: build 14.38x Julia, sum 10.64x) + 3 core ops
(scalar sin loop n=20000, matmul 100x100, FFT n=16/call).
Same scripts/inputs as bench1321/1327 for comparability. Interleaved
rotating in-process arms (Taraz/Python-list/NumPy-object for cell;
Taraz/NumPy-or-Python for core), CPU process_time medians; Julia
native equivalents in fresh processes (median of 3, each median of 7).
Octave same-source if present (absent = not measured, no number
invented). Prints JSON to stdout; writes no files. No product code."""
import datetime, json, math, os, shutil, statistics, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JULIA = os.path.expanduser("~/.juliaup/bin/julia")
if not os.path.exists(JULIA):
    JULIA = shutil.which("julia")
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")

def stamp(label):
    head = subprocess.run(["git","rev-parse","--short","HEAD"],cwd=ROOT,
                          capture_output=True,text=True).stdout.strip()
    la = open('/proc/loadavg').read().split()[:3]
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    print(f"[{label}] {now} HEAD={head} loadavg={la}",file=sys.stderr,flush=True)
    return {"label":label,"time":now,"head":head,"loadavg":la}

def _jl(body):
    return ("function main() f(); ts=Float64[]; out=nothing; "
            "for _ in 1:7 GC.gc(); t0=time_ns(); out=f(); "
            "push!(ts,(time_ns()-t0)/1e9) end; sort!(ts); "
            "println(ts[4]); println(out) end; " + body + "; main()")

def julia_median(code,name):
    ts,check=[],[]
    for _ in range(3):
        r=subprocess.run([JULIA,"-e",code],capture_output=True,text=True,timeout=180)
        if r.returncode!=0: raise RuntimeError(f"julia {name}: {r.stderr[-500:]}")
        lines=r.stdout.splitlines(); ts.append(float(lines[0])); check=lines[1]
    return statistics.median(ts),check

def octave_median(src,check_tail):
    oc=("ts=zeros(1,7); for r=1:7, clear st s out c s2 y; tic; "+src+
        "; ts(r)=toc; end; ts_med=median(ts); "+check_tail)
    ts,check=[],[]
    for _ in range(3):
        r=subprocess.run([OCTAVE,"--no-gui","--quiet","--eval",oc],
                         capture_output=True,text=True,timeout=300)
        if r.returncode!=0: raise RuntimeError(f"octave: {r.stderr[-500:]}")
        p=r.stdout.strip().split(); ts.append(float(p[0])); check=" ".join(p[1:])
    return statistics.median(ts),check

JULIA_CELL=("function med(f) f(); ts=Float64[]; out=nothing; for _ in 1:7 "
 "GC.gc(); t0=time_ns(); out=f(); push!(ts,(time_ns()-t0)/1e9) "
 "end; sort!(ts); (ts[4],out) end; "
 "build()=(c=Vector{Any}(undef,2000); for i in 1:2000 c[i]=i end; c); "
 "c=build(); readf()=(s=0; for i in 1:2000 s+=c[i] end; s); "
 "concatf()=sum(c); "
 "for f in (build,readf,concatf) t,out=med(f); "
 "println(t); println(f===build ? sum(out) : out) end")

def cell_timing():
    import mr, numpy as np
    n,rounds=2000,21
    it=mr.Interpreter()
    it.run(mr.parse_source("c=cell(1,10); for i=1:10; c{i}=i; end; s=0; "
                           "for i=1:10; s=s+c{i}; end; s2=sum([c{:}]);"))
    ast={"build":mr.parse_source(f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;"),
         "read":mr.parse_source(f"s=0; for i=1:{n}; s=s+c{{i}}; end;"),
         "concat_sum":mr.parse_source("s2=sum([c{:}]);")}
    # step1333: cell-sum Rust kernel (ext_speed1325) landed since 1327,
    # async build on first eligible form. Warm it to steady state before
    # timing and record the state, so concat_sum is the default-path
    # steady state a user sees after the first eligible call.
    kernel={"state_before":dict(getattr(mr,"_speed1325_state",{}) or {})}
    kernel["state_before"].pop("dll",None)
    t0=time.time(); it.run(ast["build"]); it.run(ast["concat_sum"])
    kernel["first_eligible_s"]=time.time()-t0
    deadline=time.time()+60
    while time.time()<deadline:
        st=(getattr(mr,"_speed1325_state",{}) or {}).get("status")
        if st in ("ready","failed"): break
        time.sleep(0.05); it.run(ast["concat_sum"])
    kernel["wait_s"]=time.time()-t0
    kernel["state_after"]={k:v for k,v in
        (getattr(mr,"_speed1325_state",{}) or {}).items() if k!="dll"}
    def taraz():
        t={}
        for p,a in ast.items():
            t0=time.process_time(); it.run(a); t[p]=time.process_time()-t0
        return t,(float(np.asarray(it.env["s"]).ravel()[0]),
                  float(np.asarray(it.env["s2"]).ravel()[0]))
    def pylist():
        t={}; t0=time.process_time(); c=[None]*n
        for i in range(1,n+1): c[i-1]=i
        t["build"]=time.process_time()-t0
        t0=time.process_time(); s=0
        for i in range(n): s+=c[i]
        t["read"]=time.process_time()-t0
        t0=time.process_time(); s2=sum(c); t["concat_sum"]=time.process_time()-t0
        return t,(float(s),float(s2))
    def npobj():
        t={}; t0=time.process_time(); c=np.empty(n,dtype=object)
        for i in range(1,n+1): c[i-1]=i
        t["build"]=time.process_time()-t0
        t0=time.process_time(); s=0
        for i in range(n): s+=c[i]
        t["read"]=time.process_time()-t0
        t0=time.process_time(); s2=np.sum(c); t["concat_sum"]=time.process_time()-t0
        return t,(float(s),float(s2))
    arms={"taraz":taraz,"python_list":pylist,"numpy_object":npobj}
    raw={a:{p:[] for p in ast} for a in arms}; names=list(arms)
    for r in range(rounds):
        for arm in names[r%3:]+names[:r%3]:
            t,chk=arms[arm](); assert chk==(2001000.0,2001000.0),(arm,chk)
            for p in ast: raw[arm][p].append(t[p])
    med={a:{p:statistics.median(raw[a][p]) for p in ast} for a in arms}
    out={"n":n,"rounds":rounds,"cpu_median_s":med,"checksum":2001000.0,
         "speed1325_kernel":kernel,
         "ratio_vs_python_list":{p:med["taraz"][p]/med["python_list"][p] for p in ast},
         "ratio_vs_numpy_object":{p:med["taraz"][p]/med["numpy_object"][p] for p in ast}}
    if JULIA:
        per={p:[] for p in ast}; checks={}
        for _ in range(3):
            r=subprocess.run([JULIA,"-e",JULIA_CELL],capture_output=True,text=True,timeout=180)
            if r.returncode!=0: raise RuntimeError(r.stderr[-500:])
            lines=r.stdout.splitlines()
            for i,p in enumerate(ast): per[p].append(float(lines[2*i])); checks[p]=lines[2*i+1]
        jm={p:statistics.median(per[p]) for p in ast}
        out.update(julia_vector_any_s_median=jm,check_julia=checks,
                   ratio_vs_julia={p:med["taraz"][p]/jm[p] for p in ast})
    else: out["julia"]="not measured: absent"
    if OCTAVE:
        oo={}
        for phase,src,chk in (
          ("build",f"c=cell(1,{n}); for i=1:{n}; c{{i}}=i; end;",
           "printf('%.17g %d\\n',ts_med,sum([c{:}]));"),
          ("read",f"c=num2cell(1:{n}); s=0; for i=1:{n}; s=s+c{{i}}; end;",
           "printf('%.17g %d\\n',ts_med,s);"),
          ("concat_sum",f"c=num2cell(1:{n}); s2=sum([c{{:}}]);",
           "printf('%.17g %d\\n',ts_med,s2);")):
            m,c=octave_median(src,chk); oo[phase]={"s_median":m,"check":c,
                "ratio_vs_octave":med["taraz"][phase]/m,
                "note":"read/concat include num2cell setup" if phase!="build" else ""}
        out["octave"]=oo
    else: out["octave"]="not measured: absent"
    return out

def core_timing():
    import mr, numpy as np
    # 1) scalar impure loop sin n=20000
    src="s=0; for i=1:20000, s=s+sin(i); end"
    for _ in range(2): env=mr.run_source(src).env
    chk_t=float(np.asarray(env["s"]).ravel()[0])
    tar,py,npy=[],[],[]
    x20=np.arange(1,20001,dtype=float)
    for r in range(15):
        order=["tar","py","npy"] if r%2==0 else ["npy","py","tar"]
        for k in order:
            t0=time.process_time()
            if k=="tar": mr.run_source(src); tar.append(time.process_time()-t0)
            elif k=="py":
                s=0.0
                for i in range(1,20001): s+=math.sin(i)
                py.append(time.process_time()-t0)
            else:
                s2=float(np.sum(np.sin(x20))); npy.append(time.process_time()-t0)
    loop={"taraz_s_median":statistics.median(tar),"check_taraz":chk_t,
          "python_s_median":statistics.median(py),"check_python":float(s),
          "numpy_vectorised_s_median":statistics.median(npy),"check_numpy":s2}
    loop["ratio_vs_python"]=loop["taraz_s_median"]/loop["python_s_median"]
    loop["ratio_vs_numpy_vectorised"]=loop["taraz_s_median"]/loop["numpy_vectorised_s_median"]
    # 2) matmul 100x100 (same inputs as 1321 breadth) + 3) FFT n=16/call
    A=np.sin(np.outer(np.arange(1,101)*0.1,np.ones(100))+np.outer(np.ones(100),np.arange(1,101)))
    B=np.cos(np.outer(np.arange(1,101)*0.07,np.ones(100))+np.outer(np.ones(100),np.arange(1,101)*0.3))
    it=mr.Interpreter(); it.env["A"]=A.copy(); it.env["B"]=B.copy()
    prog=mr.parse_source("C=A*B; s=sum(C(:));"); it.run(prog)
    tar,py=[],[]
    for r in range(21):
        for k in (["tar","py"] if r%2==0 else ["py","tar"]):
            t0=time.process_time()
            if k=="tar": it.run(prog); tar.append(time.process_time()-t0)
            else: chk_py=float(np.sum(A@B)); py.append(time.process_time()-t0)
    mat={"taraz_s_median":statistics.median(tar),
         "check_taraz":float(np.asarray(it.env["s"]).ravel()[0]),
         "numpy_s_median":statistics.median(py),"check_numpy":chk_py}
    mat["ratio_vs_numpy"]=mat["taraz_s_median"]/mat["numpy_s_median"]
    n,reps=16,2000; x=np.sin(np.arange(1,n+1,dtype=float))
    it2=mr.Interpreter(); it2.env["x"]=x.reshape(1,-1)
    fp=mr.parse_source("y = fft(x);"); it2.run(fp)
    tar,py=[],[]
    for r in range(11):
        for k in (["tar","py"] if r%2==0 else ["py","tar"]):
            t0=time.process_time()
            if k=="tar":
                for _ in range(reps): it2.run(fp)
                tar.append((time.process_time()-t0)/reps)
            else:
                for _ in range(reps): np.fft.fft(x)
                py.append((time.process_time()-t0)/reps)
    fft={"n":n,"taraz_s_per_call_median":statistics.median(tar),
         "numpy_s_per_call_median":statistics.median(py),
         "check_taraz_real_y1":float(np.real(np.asarray(it2.env["y"]).ravel()[0])),
         "check_numpy_real_y1":float(np.real(np.fft.fft(x)[0]))}
    fft["ratio_vs_numpy"]=fft["taraz_s_per_call_median"]/fft["numpy_s_per_call_median"]
    out={"scalar_loop_sin20k":loop,"matmul100":mat,"fft_n16":fft}
    julia={"scalar_loop_sin20k":_jl("f()=(s=0.0; for i in 1:20000 s+=sin(i) end; s)"),
           "matmul100":_jl("A=[sin(i*0.1+j) for i in 1:100, j in 1:100]; "
                           "B=[cos(i*0.07+j*0.3) for i in 1:100, j in 1:100]; f()=sum(A*B)")}
    for name,code in julia.items():
        if JULIA:
            m,c=julia_median(code,name)
            out[name].update(julia_s_median=m,check_julia=c,
                             ratio_vs_julia=out[name]["taraz_s_median"]/m)
        else: out[name]["julia"]="not measured: absent"
    if JULIA:
        jl=(f"using FFTW; x=sin.(1:{n}); fft(x); t=@elapsed for i in 1:{reps} fft(x) end; "
            f"println(t/{reps}); println(real(fft(x)[1]))")
        per,chk=[],[]
        for _ in range(3):
            r=subprocess.run([JULIA,"-e",jl],capture_output=True,text=True,timeout=180)
            lines=r.stdout.splitlines(); per.append(float(lines[0])); chk=float(lines[1])
        fft.update(julia_fftw_s_per_call_median=statistics.median(per),
                   ratio_vs_julia=fft["taraz_s_per_call_median"]/statistics.median(per),
                   check_julia_real_y1=chk)
    else: fft["julia"]="not measured: absent"
    oct_src={"scalar_loop_sin20k":(src,"printf('%.17g %.17g\\n',ts_med,s);"),
             "matmul100":("A=sin((1:100)'*0.1*ones(1,100)+ones(100,1)*(1:100)); "
                          "B=cos((1:100)'*0.07*ones(1,100)+ones(100,1)*((1:100)*0.3)); "
                          "C=A*B; s=sum(C(:));","printf('%.17g %.17g\\n',ts_med,s);")}
    for name,(s_,c_) in oct_src.items():
        if OCTAVE:
            m,c=octave_median(s_,c_)
            out[name].update(octave_s_median=m,check_octave=c,
                             ratio_vs_octave=out[name]["taraz_s_median"]/m,
                             octave_note="setup inside timed region" if name=="matmul100" else "")
        else: out[name]["octave"]="not measured: absent"
    fft["octave"]="not measured: absent" if not OCTAVE else "see script"
    return out

def main():
    stamps=[stamp("start")]
    import numpy as np
    payload={"step":1333,"date":datetime.date.today().isoformat(),
      "julia_path":JULIA,"octave_path":OCTAVE,
      "python_version":sys.version.split()[0],"numpy_version":np.__version__,
      "scilab_present":bool(shutil.which("scilab")),
      "matlab_present":bool(shutil.which("matlab")),
      "cpus":os.cpu_count(),"machine":os.uname().machine}
    if JULIA:
        payload["julia_version"]=subprocess.run([JULIA,"--version"],capture_output=True,text=True).stdout.strip()
    payload["cell_n2000"]=cell_timing(); stamps.append(stamp("after-cell"))
    payload["core"]=core_timing(); stamps.append(stamp("end"))
    payload["stamps"]=stamps
    print(json.dumps(payload,indent=1))

if __name__=="__main__":
    main()
