#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Lane-5 competitor NON-timing re-measure 2026-12-30l (step 1201).

Fixed corpus of 100 small MATLAB scripts (8 areas x 10 + 20 advanced). Each script
assigns a real numeric row vector `out`. Every script runs in GNU
Octave (one fresh process per script) and in Taraz (run_source);
outputs compare elementwise (rtol 1e-9, atol 1e-9, NaN==NaN, Inf sign).
Verdicts per script: pass / diverge / taraz_error / octave_error /
both_error. Also a 30-name MATLAB toolbox spot-check: presence in
Taraz BUILTINS vs Octave exist() with no Forge packages installed.
Timing is deliberately not measured (parallel lanes contaminate it).
Writes notes/bench/competitor2026-12-30l-results.json.
"""
import json
import math
import os
import subprocess
import tempfile

CORPUS = {
"matrix": [
 ("mat01", "A=[1 2;3 4]; B=[5 6;7 8]; out=[A*B, A.*B, A.^2]; out=out(:)';"),
 ("mat02", "A=[2 1;1 3]; out=[det(A) trace(A) rank(A) cond(A) norm(A)];"),
 ("mat03", "A=[4 1;1 4]; e=sort(real(eig(A)))'; out=[e sum(e) prod(e)];"),
 ("mat04", "A=[1 2 3;4 5 6]; s=svd(A)'; out=[s sum(s)];"),
 ("mat05", "A=[3 1;1 2]; x=A\\[5;5]; out=[x' (A*x)'];"),
 ("mat06", "A=[1 2;3 4]; out=[inv(A)(:)'];"),
 ("mat07", "A=magic(4); out=[sum(A) sum(A,2)' sum(diag(A)) sum(diag(flipud(A)))];"),
 ("mat08", "A=[1 2;3 4]; [Q,R]=qr(A); out=[abs(diag(R))' norm(Q'*Q-eye(2))];"),
 ("mat09", "A=reshape(1:12,3,4); out=[size(A) numel(A) ndims(A) length(A)];"),
 ("mat10", "A=[1 0 2;0 3 0]; out=[nnz(A) any(A(:)) all(A(:)) sum(A(:)>1)];"),
],
"indexing": [
 ("idx01", "A=reshape(1:20,4,5); out=[A(2,3) A(end,end) A(1,:) A(:,end)'];"),
 ("idx02", "A=1:10; out=[A(2:2:end) A(end:-1:6)];"),
 ("idx03", "A=[5 3 8 1 9 2]; out=[A(A>4) sum(A>4) find(A>4)];"),
 ("idx04", "A=[10 20 30 40]; A([1 3])=[]; out=[A length(A)];"),
 ("idx05", "A=zeros(3); A(2,2)=7; A(1,:)=[1 2 3]; out=A(:)';"),
 ("idx06", "A=reshape(1:9,3,3); out=[diag(A)' triu(A)(:)' tril(A)(:)'];"),
 ("idx07", "A=[3 1 4 1 5 9 2 6]; [v,i]=sort(A); out=[v i];"),
 ("idx08", "A=[3 1 4 1 5 9 2 6]; [mx,imx]=max(A); [mn,imn]=min(A); out=[mx imx mn imn];"),
 ("idx09", "A=ones(2,3); B=2*ones(2,3); C=[A B; B A]; out=[size(C) C(3,4) sum(C(:))];"),
 ("idx10", "A=reshape(1:24,2,3,4); out=[size(A) A(2,3,4) sum(A(:)) squeeze(A(:,1,:))(:)'];"),
],
"structcell": [
 ("sc01", "s.x=3; s.y=4; out=[s.x s.y numel(fieldnames(s)) isfield(s,'x') isfield(s,'z')];"),
 ("sc02", "for i=1:3, st(i).a=i; st(i).b=i*i; end; out=[[st.a] [st.b] length(st)];"),
 ("sc03", "c={1,'ab',[1 2 3]}; out=[c{1} length(c{2}) sum(c{3}) numel(c) iscell(c)];"),
 ("sc04", "c=num2cell([10 20 30]); out=[c{1} c{2} c{3} size(c)];"),
 ("sc05", "s=struct('a',{1,2,3},'b',{4,5,6}); out=[[s.a] [s.b] numel(s)];"),
 ("sc06", "c={{1,2},{3,4,5}}; out=[c{1}{2} c{2}{3} numel(c{2})];"),
 ("sc07", "s.a.b.c=42; out=[s.a.b.c isstruct(s.a) isstruct(s.a.b)];"),
 ("sc08", "c={'x','yy','zzz'}; L=cellfun(@length,c); out=[L sum(L)];"),
 ("sc09", "s=struct('p',1,'q',2,'r',3); s=rmfield(s,'q'); out=[numel(fieldnames(s)) s.p s.r isfield(s,'q')];"),
 ("sc10", "A=[1 2;3 4]; c=mat2cell(A,[1 1],[1 1]); out=[c{1,1} c{2,2} numel(c) sum(cellfun(@sum,c))];"),
],
"string": [
 ("str01", "t='hello'; out=[length(t) double(t)];"),
 ("str02", "t=['ab' 'cd' 'ef']; out=[length(t) double(t)];"),
 ("str03", "out=[strcmp('abc','abc') strcmp('abc','abd') strncmp('abcd','abc',3) strcmpi('AbC','aBc')];"),
 ("str04", "t=upper('aBc'); u=lower('AbC'); out=[double(t) double(u)];"),
 ("str05", "t=strrep('a-b-c','-','+'); out=[length(t) double(t)];"),
 ("str06", "k=strfind('banana','an'); out=[k length(k)];"),
 ("str07", "t=sprintf('%d-%05.2f-%s',7,3.14159,'xy'); out=[length(t) double(t)];"),
 ("str08", "n=str2double('3.25'); m=str2double('1e3'); out=[n m isnan(str2double('abc'))];"),
 ("str09", "t=num2str(12345); out=[length(t) double(t)];"),
 ("str10", "parts=strsplit('a,bb,ccc',','); out=[numel(parts) length(parts{1}) length(parts{2}) length(parts{3})];"),
],
"stats": [
 ("sta01", "x=[2 4 4 4 5 5 7 9]; out=[mean(x) median(x) std(x) var(x) range(x)];"),
 ("sta02", "x=1:100; out=[prctile(x,25) prctile(x,50) prctile(x,75) iqr(x)];"),
 ("sta03", "x=[1 2 3 4 5]; y=[2 4 5 4 5]; C=corrcoef(x,y); out=[C(1,2) C(2,1)];"),
 ("sta04", "x=[3 1 4 1 5 9 2 6 5 3]; out=[mode(x) sum(x==5) skewness(x) kurtosis(x)];"),
 ("sta05", "out=[normpdf(0) normcdf(1) norminv(0.975) tcdf(2,10) chi2cdf(3,2)];"),
 ("sta06", "x=[1 2 3 4 5 6]; out=[cumsum(x) cumprod(x) diff(x)];"),
 ("sta07", "A=[1 2;3 4;5 6]; out=[mean(A) std(A) sum(A) prod(A)];"),
 ("sta08", "x=[10 20 30 40]; w=[1 2 3 4]; out=[sum(x.*w)/sum(w) trapz(x) trapz(w,x)];"),
 ("sta09", "p=polyfit([0 1 2 3],[1 3 7 13],2); out=[p polyval(p,4)];"),
 ("sta10", "out=[factorial(10) nchoosek(10,3) gamma(0.5) beta(2,3) gcd(48,36) lcm(4,6)];"),
],
"signal": [
 ("sig01", "x=sin(2*pi*(0:7)/8); y=fft(x); out=[abs(y) sum(abs(y))];"),
 ("sig02", "x=[1 2 3 4]; out=[real(ifft(fft(x))) fftshift(x)];"),
 ("sig03", "a=[1 2 3]; b=[1 1]; out=[conv(a,b) length(conv(a,b))];"),
 ("sig04", "x=ones(1,8); y=filter([0.5 0.5],1,x); out=y;"),
 ("sig05", "out=[nextpow2(100) nextpow2(128) nextpow2(129) pow2(10)];"),
 ("sig06", "x=[0 1 0 -1 0 1 0 -1]; out=[abs(fft(x))];"),
 ("sig07", "t=0:0.1:1; y=sin(2*pi*t); out=[length(t) sum(y) max(y) min(y)];"),
 ("sig08", "x=[5 4 3 2 1]; out=[flip(x) fliplr(x) flipud(x')'];"),
 ("sig09", "A=[1 2;3 4]; out=[rot90(A)(:)' rot90(A,2)(:)'];"),
 ("sig10", "x=1:10; out=[movmean(x,3)];"),
],
"control": [
 ("ctl01", "s=0; for i=1:100, s=s+i; end; out=[s];"),
 ("ctl02", "n=1; while n<1000, n=n*2; end; out=[n log2(n)];"),
 ("ctl03", "x=7; if x>10, r=1; elseif x>5, r=2; else, r=3; end; out=[r];"),
 ("ctl04", "r=0; switch 3, case 1, r=10; case {2,3}, r=30; otherwise, r=99; end; out=[r];"),
 ("ctl05", "s=0; for i=1:10, if mod(i,3)==0, continue; end; if i>8, break; end; s=s+i; end; out=[s];"),
 ("ctl06", "try, error('boom'); catch ME, out=[length(ME.message) double(ME.message)]; end;"),
 ("ctl07", "A=zeros(3,4); for i=1:3, for j=1:4, A(i,j)=i*10+j; end; end; out=A(:)';"),
 ("ctl08", "f=@(x) x.^2+1; out=[f(3) f([1 2 3])];"),
 ("ctl09", "x=[1 -2 3 -4 5]; out=[sum(x>0) sum(x<0) sum(abs(x)) sign(x)];"),
 ("ctl10", "out=[1==1 1~=2 3>2 3<=3 (1<2)&&(2<3) (1>2)||(2<3) ~(1>2)];"),
],
"functions": [
 ("fun01", "out=[sin(pi/2) cos(0) tan(pi/4) exp(1) log(exp(2)) log10(1000) sqrt(2)];"),
 ("fun02", "out=[floor(3.7) ceil(3.2) round(3.5) round(-3.5) fix(-3.7) rem(17,5) mod(-17,5)];"),
 ("fun03", "z=3+4i; out=[real(z) imag(z) abs(z) angle(z) conj(z)==3-4i];"),
 ("fun04", "out=[isprime(97) isprime(91) primes(20)];"),
 ("fun05", "x=linspace(0,1,5); y=logspace(0,2,3); out=[x y];"),
 ("fun06", "out=[zeros(1,3) ones(1,2) eye(2)(:)' repmat(7,1,3)];"),
 ("fun07", "A=[1.5 2.5;3.5 4.5]; out=[round(A)(:)' floor(A)(:)'];"),
 ("fun08", "out=[hypot(3,4) atan2(1,1) sinh(0) cosh(0) erf(0) erfc(0)];"),
 ("fun09", "x=[2 3 5 7 11]; out=[arrayfun(@(v) v*v,x) sum(arrayfun(@isprime,x))];"),
 ("fun10", "out=[bitand(12,10) bitor(12,10) bitxor(12,10) bitshift(1,4) strcmp(dec2bin(13),'1101')];"),
],
"advanced": [
 ("adv01", "A=sparse([1 0 2;0 3 0]); out=[nnz(A) full(A)(:)' issparse(A) sum(full(A(:)))];"),
 ("adv02", "s=\"hello\"; out=[strlength(s) double(char(s))];"),
 ("adv03", "t=table([1;2;3],[4;5;6],'VariableNames',{'a','b'}); out=[height(t) width(t) sum(t.a) sum(t.b)];"),
 ("adv04", "d=datetime(2026,12,30); out=[year(d) month(d) day(d) weekday(d)];"),
 ("adv05", "m=containers.Map({'a','b'},{1,2}); out=[m('a') m('b') m.Count isKey(m,'a')];"),
 ("adv06", "A=[1 2 3]; B=[10;20]; C=A+B; out=[size(C) C(:)'];"),
 ("adv07", "A=reshape(1:8,2,2,2); B=pagemtimes(A,A); out=[size(B) B(:)'];"),
 ("adv08", "f=@(t,y) -y; [t,y]=ode45(f,[0 1],1); out=[round(y(end)*1e6)/1e6 round(exp(-1)*1e6)/1e6];"),
 ("adv09", "x=fminsearch(@(v) (v(1)-3)^2+(v(2)+1)^2,[0 0]); out=[round(x*1e4)/1e4];"),
 ("adv10", "xq=interp1([0 1 2],[0 1 4],[0.5 1.5],'spline'); out=[xq];"),
 ("adv11", "[X,Y]=meshgrid(1:3,1:2); out=[size(X) sum(X(:)) sum(Y(:))];"),
 ("adv12", "subs=[1;2;1;2;1]; vals=[10;20;30;40;50]; out=[accumarray(subs,vals)' sum(vals)];"),
 ("adv13", "t=regexprep('a1b22c333','\\d+','#'); out=[length(t) double(t)];"),
 ("adv14", "j=jsonencode(struct('a',1,'b',2)); out=[length(j) double(j)];"),
 ("adv15", "c=categorical({'red','blue','red'}); out=[numel(categories(c)) sum(c=='red')];"),
 ("adv16", "A=[3 1 2]; B=sortrows([A' (1:3)'],1); out=[B(:)'];"),
 ("adv17", "x=[1 2 3 4 5]; out=[movstd(x,3) movmax(x,3)];"),
 ("adv18", "g=graph([1 2 3],[2 3 1]); out=[numnodes(g) numedges(g) degree(g)'];"),
 ("adv19", "s=string({'ab','cde'}); out=[strlength(s) numel(s)];"),
 ("adv20", "A=[1 2;3 4]; d=decomposition(A); out=[(d\\[5;11])'];"),
],
}

TOOLBOX30 = [
 ("signal", ["butter", "filtfilt", "spectrogram", "pwelch", "fir1", "freqz", "chirp", "hilbert"]),
 ("stats", ["fitdist", "normfit", "anova1", "regress", "kmeans", "pca", "glmfit", "tcdf"]),
 ("optim", ["fmincon", "quadprog", "fsolve", "lsqnonlin", "linprog", "intlinprog"]),
 ("control", ["tf", "ss", "step", "bode", "lqr", "pole"]),
 ("image", ["rgb2gray", "edge"]),
]
assert sum(len(v) for _, v in TOOLBOX30) == 30


def octave_run(src, tmp):
    path = os.path.join(tmp, "case.m")
    with open(path, "w") as fh:
        fh.write(src + "\n")
        fh.write("printf('OUT'); printf(' %.17g', double(out)); printf('\\n');\n")
    try:
        r = subprocess.run(["octave", "--no-gui", "--quiet", path],
                           capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired:
        return None, "timeout"
    for line in r.stdout.splitlines():
        if line.startswith("OUT"):
            vals = [float(t) for t in line[3:].split()]
            return vals, None
    err = (r.stderr.strip().splitlines() or ["no output"])[-1][:200]
    return None, err


def taraz_run(src):
    import signal

    import mr

    def _boom(signum, frame):
        raise TimeoutError("taraz timeout 20s")

    signal.signal(signal.SIGALRM, _boom)
    signal.alarm(20)
    try:
        env = mr.run_source(src).env
    except Exception as exc:  # noqa: BLE001 - verdict records any failure
        return None, f"{type(exc).__name__}: {exc}"[:200]
    finally:
        signal.alarm(0)
    if "out" not in env:
        return None, "out not assigned"
    import numpy as np
    v = np.asarray(env["out"], dtype=float).ravel()
    return [float(x) for x in v], None


def close(a, b):
    if len(a) != len(b):
        return False
    for x, y in zip(a, b):
        if math.isnan(x) and math.isnan(y):
            continue
        if math.isinf(x) or math.isinf(y):
            if x != y:
                return False
            continue
        if abs(x - y) > 1e-9 + 1e-9 * abs(y):
            return False
    return True


def main():
    import mr
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        for area, cases in CORPUS.items():
            for cid, src in cases:
                oct_vals, oct_err = octave_run(src, tmp)
                tar_vals, tar_err = taraz_run(src)
                if oct_vals is not None and tar_vals is not None:
                    verdict = "pass" if close(tar_vals, oct_vals) else "diverge"
                elif oct_vals is None and tar_vals is None:
                    verdict = "both_error"
                elif tar_vals is None:
                    verdict = "taraz_error"
                else:
                    verdict = "octave_error"
                results.append({
                    "id": cid, "area": area, "src": src, "verdict": verdict,
                    "octave": oct_vals, "taraz": tar_vals,
                    "octave_err": oct_err, "taraz_err": tar_err,
                })
                print(cid, verdict, flush=True)
    # toolbox spot-check
    names = [n for _, ns in TOOLBOX30 for n in ns]
    probe = "for n={" + ",".join(f"'{n}'" for n in names) + \
            "}, printf('%s %d\\n', n{1}, exist(n{1})); end"
    r = subprocess.run(["octave", "--no-gui", "--quiet", "--eval", probe],
                       capture_output=True, text=True, timeout=60)
    oct_exist = {}
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) == 2 and parts[1].isdigit():
            oct_exist[parts[0]] = int(parts[1])
    toolbox = []
    for group, ns in TOOLBOX30:
        for n in ns:
            toolbox.append({"name": n, "group": group,
                            "taraz": n in mr.BUILTINS,
                            "octave_exist": oct_exist.get(n)})
    summary = {}
    for area in CORPUS:
        rows = [x for x in results if x["area"] == area]
        summary[area] = {v: sum(1 for x in rows if x["verdict"] == v)
                         for v in ("pass", "diverge", "taraz_error",
                                   "octave_error", "both_error")}
    payload = {"date": "2026-12-30l", "step": 1201, "summary": summary,
               "results": results, "toolbox": toolbox}
    out_path = os.path.join(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__))), "notes", "bench",
        "competitor2026-12-30l-results.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as fh:
        json.dump(payload, fh, indent=1)
    print(json.dumps(summary, indent=1))
    print("toolbox taraz", sum(t["taraz"] for t in toolbox), "/30",
          "octave", sum(1 for t in toolbox if t["octave_exist"]), "/30")
    print("wrote", out_path)


if __name__ == "__main__":
    main()
