% Continuous sampling with a
% screening suspension limit S
% (step 941): the discontinuation
% rule of MIL-STD-1235C carried
% into the chain.  Steps 909 to
% 937 closed CSP-1, CSP-2, CSP-3,
% CSP-T, MLP, CSP-V, CSP-F and
% CSP-R.  Of the nine schemes of
% Stephens (1979, "How to Perform
% Continuous Sampling", Vol. 2,
% ASQC) only CSP-A and CSP-M
% remain unnamed in the chain:
% CSP-M is the multiple-fraction
% family whose one-level demotion
% step 925 (MLP) already closed,
% and CSP-A is the fixed-interval
% family whose restart step 933
% (CSP-F) already closed, so
% neither is a new mechanism.
% The mechanism no step has
% closed is the suspension limit
% of MIL-STD-1235C: the length
% of the screening phase is
% limited by a constant S, and
% when the units inspected during
% screening reach S without
% clearance, inspection is
% suspended and corrective action
% is taken; step 937 recorded
% exactly this absence as its
% third deviation.  That is the
% subject of this step.  No
% standard table for S was in
% hand, so no table value is
% claimed: S = ceil(r*i) with
% main ratio r = 2 is the explicit
% operational formulation of this
% step, labelled as such, r swept
% in part (A), at the same design
% points as steps 909 to 937 so
% the plans stay comparable.
%
% Operational formulation.  The
% base plan is CSP-1 (i, f):
% 100% screening until i
% consecutive conforming units,
% then sampling at fraction f,
% a defective found in sampling
% returning the plan to screening.
% A screening episode that has
% inspected S units without
% clearance is suspended:
% production stops, corrective
% action is taken, and screening
% restarts with streak zero.
% Units are not produced during
% the suspension; its downtime
% cost is priced separately in
% part (G) in produced-unit
% equivalents.  S >= i always,
% else clearance is impossible.
% Found defectives are replaced
% by good units.  Steady state
% at constant quality p is
% reported; the corrective action
% is not credited with improving
% p in the steady formulas, so
% any steady gain shown is the
% streak-reset effect alone.
%
% Steady derivation by episodes.
% Let s_t be the probability that
% t screened units contain no run
% of i consecutive conforming
% units: s_t = 1 for t < i,
% s_i = 1 - q^i, and
% s_t = s_{t-1} - p*q^i*s_{t-i-1}
% for t > i, since a first run
% completing at unit t needs a
% defective at t-i, i conforming
% units, and no earlier run.
% A screening episode clears with
% probability a = 1 - s_S and has
% mean length E[T] =
% sum_{t=0}^{S-1} s_t; episodes
% repeat geometrically, so mean
% screening per cycle is E[T]/a
% and suspensions per cycle are
% (1-a)/a.  The sampling phase
% has mean length 1/(p*f) and
% mean inspected count 1/p.
% AFI is the inspected share of
% the cycle and AOQ = p(1-AFI)
% exactly, since the inspection
% decision at a unit is
% independent of that unit's
% quality given the state.  The
% witness re-derives every number
% from the streak-distribution
% dynamic program and the full
% unit-level Markov chain
% (episode elapsed time and
% streak), and from Monte Carlo,
% not from the s_t recurrence.
%
% Design points as in steps 909
% to 937: good quality
% p1 = 0.005 with burden cap
% AFI(p1) <= 0.20 and outgoing
% cap AOQL <= 0.01, f on the
% standard ladder 1/2, 1/3, 1/4,
% 1/5, 1/10, 1/20, 1/50, i the
% smallest value meeting the
% AOQL cap at that f and r
% (found by bisection; AOQL
% falls in i at fixed f and r,
% and the witness repeats every
% design by upward scan from
% i = 1 and checks i - 1 fails
% the cap), and among f meeting
% the
% burden cap the design
% minimises i, fastest clearance.
%
% Parts: (A) suspension ratio r
% ladder, design at f = 0.25 and
% f = 0.1.  (B) curves: designed
% plan against the CSP-1 design
% of step 909 (i = 110, f = 0.1),
% the CSP-R design of step 937
% (i = 41, f = 0.25) and the MLP
% designs of step 925 (i = k = 59,
% f = 0.5 and i = k = 126,
% f = 0.1).  (C) design per f at
% r = 2 and the chosen plans;
% kind 14 denotes CSP-1 with
% suspension limit, kind 1 CSP-1,
% kind 13 CSP-R, kind 10 MLP.
% (D) sensitivity in the AOQL cap
% at f = 0.1, in the burden cap
% over the stored f-ladder, and
% ablation designs at f = 0.1:
% r = 2, r = 1, no suspension
% (CSP-1), and suspension without
% streak reset (screening resumes
% with its streak after corrective
% action, so AFI is CSP-1's and
% only the suspension count
% remains).  (E) suspension-limit
% sweep at the designed i and f.
% (F) episode dynamics of the
% designed plan: clearance
% probability, mean episode
% length, phase shares,
% suspensions per cycle and per
% 1000 units.  (G) suspension
% downtime priced in produced-
% unit equivalents: calendar AFI
% and throughput against the
% per-produced-unit AOQ, which
% downtime does not change.
% (H) imperfect inspection, and
% quasi-static heterogeneity
% (quality spending half its time
% at mu-d and half at mu+d
% against homogeneous mu).
%
% Output is numbers only, in the
% order the witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.005; afimax = 0.20; aoqlcap = 0.01;
hdr = [p1 afimax aoqlcap 14 2 0.02 0.05];
for j = 1:7, k = k + 1; V(k) = hdr(j); end

% ---------- (A) r ladder ----------
% row: [r f i S aoql pstar afi(p1)
%       afi(0.02) aoq(0.05)
%       susp1000(p1) feas]
rs = [1 1.5 2 3 5 10];
fs = [0.25 0.1];
for a = 1:6
    for b = 1:2
        r = rs(a); f = fs(b);
        d = design_S(f, aoqlcap, r);
        st = statsS(d(1), f, p1, r);
        feas = 0;
        if st(1) <= afimax
            feas = 1;
        end
        row = [r f d(1) ceil(r*d(1)) d(3) d(2) ...
               st(1) afiS(d(1), f, 0.02, r) ...
               aoqS(d(1), f, 0.05, r) st(7) feas];
        for j = 1:11, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) curves ----------
% Designed in (C): i = 98, f = 0.1,
% S = 196.  CSP-1 step 909 i = 110,
% f = 0.1; CSP-R step 937 i = 41,
% f = 0.25; MLP step 925 i = k = 59,
% f = 0.5 and i = k = 126, f = 0.1.
ps = [0.001 0.002 0.005 0.01 0.015 0.02 ...
      0.03 0.05 0.08 0.10 0.15 0.20];
for a = 1:12
    p = ps(a);
    row = [p afiS(98, 0.1, p, 2) ...
           aoqS(98, 0.1, p, 2) ...
           afi1(110, 0.1, p) aoq1(110, 0.1, p) ...
           afiR(41, 0.25, p) aoqR(41, 0.25, p) ...
           afiM(59, 0.5, p) aoqM(59, 0.5, p) ...
           afiM(126, 0.1, p) aoqM(126, 0.1, p)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design per f ----------
% row: [f i S aoql pstar afi(p1)
%       afi(0.02) susp1000(p1)
%       clearprob(p1) feas]
fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
des = zeros(7, 10);
for a = 1:7
    f = fstd(a);
    d = design_S(f, aoqlcap, 2);
    st = statsS(d(1), f, p1, 2);
    feas = 0;
    if st(1) <= afimax
        feas = 1;
    end
    row = [f d(1) 2*d(1) d(3) d(2) st(1) ...
           afiS(d(1), f, 0.02, 2) st(7) st(2) feas];
    des(a, :) = row;
    for j = 1:10, k = k + 1; V(k) = row(j); end
end
% chosen plans
% row: [kind f i S aoql pstar afi(p1)
%       afi(0.02) afi(0.05) aoq(p1)
%       aoq(0.02) aoq(0.05) feas]
r = aoqlS(98, 0.1, 2);
row = [14 0.1 98 196 r(2) r(1) ...
       afiS(98, 0.1, p1, 2) ...
       afiS(98, 0.1, 0.02, 2) ...
       afiS(98, 0.1, 0.05, 2) ...
       aoqS(98, 0.1, p1, 2) ...
       aoqS(98, 0.1, 0.02, 2) ...
       aoqS(98, 0.1, 0.05, 2) 1];
for j = 1:13, k = k + 1; V(k) = row(j); end
r = aoql1(110, 0.1);
row = [1 0.1 110 0 r(2) r(1) ...
       afi1(110, 0.1, p1) afi1(110, 0.1, 0.02) ...
       afi1(110, 0.1, 0.05) aoq1(110, 0.1, p1) ...
       aoq1(110, 0.1, 0.02) aoq1(110, 0.1, 0.05) 1];
for j = 1:13, k = k + 1; V(k) = row(j); end
r = aoqlR(41, 0.25);
row = [13 0.25 41 0 r(2) r(1) ...
       afiR(41, 0.25, p1) afiR(41, 0.25, 0.02) ...
       afiR(41, 0.25, 0.05) aoqR(41, 0.25, p1) ...
       aoqR(41, 0.25, 0.02) aoqR(41, 0.25, 0.05) 1];
for j = 1:13, k = k + 1; V(k) = row(j); end
r = aoqlM(59, 0.5);
row = [10 0.5 59 0 r(2) r(1) ...
       afiM(59, 0.5, p1) afiM(59, 0.5, 0.02) ...
       afiM(59, 0.5, 0.05) aoqM(59, 0.5, p1) ...
       aoqM(59, 0.5, 0.02) aoqM(59, 0.5, 0.05) 1];
for j = 1:13, k = k + 1; V(k) = row(j); end
r = aoqlM(126, 0.1);
row = [10 0.1 126 0 r(2) r(1) ...
       afiM(126, 0.1, p1) afiM(126, 0.1, 0.02) ...
       afiM(126, 0.1, 0.05) aoqM(126, 0.1, p1) ...
       aoqM(126, 0.1, 0.02) aoqM(126, 0.1, 0.05) 1];
for j = 1:13, k = k + 1; V(k) = row(j); end

% ---------- (D) sensitivity ----------
caps = [0.005 0.0075 0.015 0.02];
for a = 1:4
    d = design_S(0.1, caps(a), 2);
    row = [caps(a) d(1) d(3) ...
           afiS(d(1), 0.1, p1, 2) ...
           afiS(d(1), 0.1, 0.02, 2)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% burden cap over the stored f-ladder:
% smallest i among f meeting the cap,
% zeros if none
bmax = [0.10 0.15 0.20 0.25 0.30];
for a = 1:5
    bf = 0; bi = 0; bafi = 0; exists = 0;
    for b = 1:7
        if des(b, 6) <= bmax(a) ...
                && (exists == 0 || des(b, 2) < bi)
            bf = des(b, 1); bi = des(b, 2);
            bafi = des(b, 6); exists = 1;
        end
    end
    row = [bmax(a) bf bi bafi exists];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% ablation designs at f = 0.1:
% var 1 r = 2, var 2 r = 1,
% var 3 no suspension (CSP-1),
% var 4 suspension at S = 2i without
% streak reset
% row: [var i S aoql afi(p1)
%       aoq(0.05) susp1000(p1)]
for var = 1:4
    if var == 1
        d = design_S(0.1, aoqlcap, 2);
        st = statsS(d(1), 0.1, p1, 2);
        row = [var d(1) 2*d(1) d(3) st(1) ...
               aoqS(d(1), 0.1, 0.05, 2) st(7)];
    elseif var == 2
        d = design_S(0.1, aoqlcap, 1);
        st = statsS(d(1), 0.1, p1, 1);
        row = [var d(1) d(1) d(3) st(1) ...
               aoqS(d(1), 0.1, 0.05, 1) st(7)];
    elseif var == 3
        d = design_1(0.1, aoqlcap);
        row = [var d(1) 0 d(3) ...
               afi1(d(1), 0.1, p1) ...
               aoq1(d(1), 0.1, 0.05) 0];
    else
        d = design_1(0.1, aoqlcap);
        row = [var d(1) 2*d(1) d(3) ...
               afi1(d(1), 0.1, p1) ...
               aoq1(d(1), 0.1, 0.05) ...
               suspNoReset(d(1), 0.1, p1, 2*d(1))];
    end
    for j = 1:7, k = k + 1; V(k) = row(j); end
end

% ---------- (E) limit sweep ----------
% Designed i = 98, f = 0.1, S swept.
% row: [S aoql pstar afi(p1) afi(0.02)
%       aoq(0.05) susp1000(p1)
%       clearprob(p1) susp1000(0.02)]
sls = [98 120 150 196 250 350 600];
for a = 1:7
    sl = sls(a);
    rr = aoqlSl(98, 0.1, sl);
    st = statsSl(98, 0.1, p1, sl);
    st2 = statsSl(98, 0.1, 0.02, sl);
    row = [sl rr(2) rr(1) st(1) st2(1) ...
           0.05*(1 - afiSl(98, 0.1, 0.05, sl)) ...
           st(7) st(2) st2(7)];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end

% ---------- (F) episode dynamics ----------
% Designed plan i = 98, f = 0.1,
% S = 196.
% row: [p afi aoq clearprob E[T]
%       screening share sampling share
%       susp per cycle susp per 1000
%       cycle length]
ps = [0.005 0.01 0.02 0.05];
for a = 1:4
    p = ps(a);
    st = statsS(98, 0.1, p, 2);
    row = [p st(1) p*(1 - st(1)) st(2) st(3) ...
           st(4)/st(5) 1 - st(4)/st(5) ...
           st(6) st(7) st(5)];
    for j = 1:10, k = k + 1; V(k) = row(j); end
end

% ---------- (G) downtime ----------
% Suspension downtime D in produced-
% unit equivalents.  Calendar length
% per cycle is cycle + susp*D;
% throughput is cycle/calendar and
% calendar AFI is inspected per
% cycle over calendar; AOQ per
% produced unit is unchanged.
% row: [p D calendar afi aoq
%       throughput susp per 1000]
ps = [0.005 0.02 0.05];
ds = [0 50 200 1000];
for a = 1:3
    for b = 1:4
        p = ps(a); dd = ds(b);
        st = statsS(98, 0.1, p, 2);
        cal = st(5) + st(6)*dd;
        insp = st(4) + 1/p;
        row = [p dd insp/cal p*(1 - st(1)) ...
               st(5)/cal st(7)];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (H) imperfect inspection ----------
% A defective under inspection is
% missed with probability e and then
% counts as good toward clearance
% and escapes.  Detected-defective
% probability pd = p(1-e): the
% inspection fraction is the
% perfect-inspection AFI at pd, and
% AOQ = p(1 - AFI(pd)(1-e)).
ps = [0.005 0.02];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        af = afiS(98, 0.1, p*(1 - e), 2);
        row = [p e af p*(1 - af*(1 - e))];
        for j = 1:4, k = k + 1; V(k) = row(j); end
    end
end
% quasi-static heterogeneity: half
% the time at mu-d, half at mu+d
mus = [0.01 0.02];
ds = [0 0.005 0.01 0.015];
for a = 1:2
    for b = 1:4
        mu = mus(a); d = ds(b);
        if mu - d < 0.0005
            d = mu - 0.0005;
        end
        afm = (afiS(98, 0.1, mu - d, 2) ...
             + afiS(98, 0.1, mu + d, 2))/2;
        aqm = ((mu - d)*(1 - afiS(98, 0.1, mu - d, 2)) ...
             + (mu + d)*(1 - afiS(98, 0.1, mu + d, 2)))/2;
        row = [mu d afm aqm ...
               afiS(98, 0.1, mu, 2) ...
               aoqS(98, 0.1, mu, 2)];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function sv = surv(cl, p, tt)
    % sv(t+1) = s_t for t = 0..tt:
    % probability that t screened
    % units hold no run of cl
    % consecutive conforming units.
    % Block form of the recurrence
    % s_t = s_{t-1} - p*q^cl*s_{t-cl-1}.
    q = 1 - p;
    sv = ones(1, tt + 1);
    if tt >= cl
        sv(cl + 1) = 1 - q^cl;
        c = p*q^cl;
        t = cl;
        while t < tt
            b = min(cl + 1, tt - t);
            seg = sv(t - cl + 1:t - cl + b);
            sv(t + 2:t + b + 1) = sv(t + 1) ...
                - c*cumsum(seg);
            t = t + b;
        end
    end
end

function st = statsSl(cl, f, p, sl)
    % Steady statistics at suspension
    % limit sl by episode renewal.
    % st = [afi clearprob E[T] mean
    % screening cycle length susp per
    % cycle susp per 1000 units].
    sv = surv(cl, p, sl);
    a = 1 - sv(sl + 1);
    et = sum(sv(1:sl));
    scr = et/a;
    cyc = scr + 1/(p*f);
    susp = (1 - a)/a;
    st = [(scr + 1/p)/cyc a et scr cyc ...
          susp susp/cyc*1000];
end

function st = statsS(cl, f, p, r)
    st = statsSl(cl, f, p, max(cl, ceil(r*cl)));
end

function y = afiSl(cl, f, p, sl)
    st = statsSl(cl, f, p, sl);
    y = st(1);
end

function y = afiS(cl, f, p, r)
    st = statsS(cl, f, p, r);
    y = st(1);
end

function y = aoqS(cl, f, p, r)
    y = p*(1 - afiS(cl, f, p, r));
end

function r = aoqlSl(cl, f, sl)
    % AOQL by golden-section
    % maximisation of AOQ on p in
    % [0, 0.25]; r = [pstar aoql].
    % The witness checks unimodality
    % on a grid at the design points
    % and re-maximises by scipy.
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    cc = b - gr*(b - a);
    d = a + gr*(b - a);
    fc = aoqSl(cl, f, cc, sl);
    fd = aoqSl(cl, f, d, sl);
    for t = 1:40
        if fc < fd
            a = cc; cc = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoqSl(cl, f, d, sl);
        else
            b = d; d = cc; fd = fc;
            cc = b - gr*(b - a);
            fc = aoqSl(cl, f, cc, sl);
        end
    end
    pstar = (a + b)/2;
    r = [pstar aoqSl(cl, f, pstar, sl)];
end

function y = aoqSl(cl, f, p, sl)
    y = p*(1 - afiSl(cl, f, p, sl));
end

function r = aoqlS(cl, f, r_)
    r = aoqlSl(cl, f, max(cl, ceil(r_*cl)));
end

function r = design_S(f, cap, r_)
    % Smallest clearance meeting the
    % AOQL cap at f and ratio r_, by
    % bisection on i (AOQL falls in
    % i at fixed f and r_; the
    % witness repeats the design by
    % upward scan from i = 1).
    % r = [i pstar aoql].
    lo = 1; hi = 1;
    rr = aoqlS(hi, f, r_);
    while rr(2) > cap
        lo = hi;
        hi = 2*hi;
        rr = aoqlS(hi, f, r_);
    end
    while hi - lo > 1
        mid = floor((lo + hi)/2);
        rr = aoqlS(mid, f, r_);
        if rr(2) > cap
            lo = mid;
        else
            hi = mid;
        end
    end
    rr = aoqlS(hi, f, r_);
    r = [hi rr(1) rr(2)];
end

function y = suspNoReset(cl, f, p, sl)
    % Suspensions per 1000 units when
    % suspension does not reset the
    % streak: a suspension falls at
    % screening unit k*sl exactly when
    % the episode has not cleared
    % within k*sl units, probability
    % s_{k*sl}; the cycle is CSP-1's.
    q = 1 - p;
    sv = surv(cl, p, 60*sl);
    tot = 0;
    for kk = 1:60
        tot = tot + sv(kk*sl + 1);
    end
    u = (1 - q^cl)/(p*q^cl);
    y = tot/(u + 1/(p*f))*1000;
end

function y = afi1(cl, f, p)
    y = f/(f + (1 - f)*(1 - p)^cl);
end

function y = aoq1(cl, f, p)
    y = p*(1 - afi1(cl, f, p));
end

function r = aoql1(cl, f)
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    cc = b - gr*(b - a);
    d = a + gr*(b - a);
    fc = aoq1(cl, f, cc);
    fd = aoq1(cl, f, d);
    for t = 1:40
        if fc < fd
            a = cc; cc = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoq1(cl, f, d);
        else
            b = d; d = cc; fd = fc;
            cc = b - gr*(b - a);
            fc = aoq1(cl, f, cc);
        end
    end
    pstar = (a + b)/2;
    r = [pstar aoq1(cl, f, pstar)];
end

function r = design_1(f, cap)
    lo = 1; hi = 1;
    rr = aoql1(hi, f);
    while rr(2) > cap
        lo = hi;
        hi = 2*hi;
        rr = aoql1(hi, f);
    end
    while hi - lo > 1
        mid = floor((lo + hi)/2);
        rr = aoql1(mid, f);
        if rr(2) > cap
            lo = mid;
        else
            hi = mid;
        end
    end
    rr = aoql1(hi, f);
    r = [hi rr(1) rr(2)];
end

function y = afiR(cl, f, p)
    % CSP-R of step 937, c = 1, full
    % switching, by segment rates.
    q = 1 - p;
    b = q^cl;
    iT = ceil(1.5*cl); fT = min(1, 2*f); fR = f/2;
    uT = (1 - q^iT)/(p*q^iT);
    uN = (1 - q^cl)/(p*q^cl);
    yT = (1 - b)/b; yR = b/(1 - b);
    insp = yT*uT + b*uN ...
         + (yT + 1 + yR)*(1 - b)/p;
    leng = yT*uT + b*uN ...
         + (1 - b)/p*(yT/fT + 1/f + yR/fR);
    y = insp/leng;
end

function y = aoqR(cl, f, p)
    y = p*(1 - afiR(cl, f, p));
end

function r = aoqlR(cl, f)
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    cc = b - gr*(b - a);
    d = a + gr*(b - a);
    fc = aoqR(cl, f, cc);
    fd = aoqR(cl, f, d);
    for t = 1:40
        if fc < fd
            a = cc; cc = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoqR(cl, f, d);
        else
            b = d; d = cc; fd = fc;
            cc = b - gr*(b - a);
            fc = aoqR(cl, f, cc);
        end
    end
    pstar = (a + b)/2;
    r = [pstar aoqR(cl, f, pstar)];
end

function y = afiM(cl, f, p)
    % MLP of step 925, k = cl, L = 3,
    % one-level demotion, level-visit
    % weights.
    q = 1 - p;
    a = q^cl;
    b = q^cl;
    t0 = (1 - a)/(p*a);
    t1 = (1/(1 - b))*(1 - b)/(p*f);
    t2 = (b/(1 - b)^2)*(1 - b)/(p*f/2);
    t3 = (b^2/(1 - b)^2)/(p*f/4);
    y = (t0 + t1*f + t2*f/2 + t3*f/4) ...
        /(t0 + t1 + t2 + t3);
end

function y = aoqM(cl, f, p)
    y = p*(1 - afiM(cl, f, p));
end

function r = aoqlM(cl, f)
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    cc = b - gr*(b - a);
    d = a + gr*(b - a);
    fc = aoqM(cl, f, cc);
    fd = aoqM(cl, f, d);
    for t = 1:40
        if fc < fd
            a = cc; cc = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoqM(cl, f, d);
        else
            b = d; d = cc; fd = fc;
            cc = b - gr*(b - a);
            fc = aoqM(cl, f, cc);
        end
    end
    pstar = (a + b)/2;
    r = [pstar aoqM(cl, f, pstar)];
end
