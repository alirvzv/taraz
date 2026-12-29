% Dodge continuous sampling plan CSP-2
% (step 913): clearance number i1, defect
% window i2, sampling fraction f, AFI/AOQ
% curves, design under an AOQL cap and an
% inspection-burden cap, comparison with the
% CSP-1 plan of step 909, sensitivity in the
% window i2, cycle dynamics, regime
% heterogeneity, imperfect inspection and
% finite-horizon start-up.
%
% CSP-1 (chain909.m) returns to 100%
% inspection at the first defective found
% under sampling.  Dodge and Torrey (1951)
% proposed CSP-2 to delay that return, so
% that an isolated accidental defective does
% not force a full screening phase: inspect
% 100% until i1 consecutive units are good,
% then inspect a random fraction f; a first
% defective found under sampling is tolerated
% and sampling continues, but if a second
% defective is found within the next i2
% inspected (sample) units, the plan returns
% to 100% until i1 consecutive good units
% clear it again.  The standard choice is
% i2 = i1; here i2 is kept as its own
% parameter so its price can be measured.
% Found defectives are replaced by good
% units.  Parameters (i1, i2, f), f = 1/k.
%
% With q = 1-p, the long-run fraction of
% units produced under sampling (Dodge and
% Torrey's Pa expression for CSP-2) is
%   Pa(p) = q^i1 (2 - q^i2) /
%     ( f (1 - q^i1)(1 - q^i2)
%       + q^i1 (2 - q^i2) ).
% Units under sampling are inspected with
% probability f and units under screening
% always, and defectives escape only
% uninspected under sampling, so
%   AFI(p) = 1 - (1-f) Pa(p),
%   AOQ(p) = p (1-f) Pa(p) = p (1 - AFI(p)).
% The witness re-derives both from the
% stationary distribution of the
% (i1 + 1 + i2)-state Markov chain
% (screening counts, clean sampling, and
% i2 alert states counting inspected good
% units since the tolerated defective).
% Tolerating one defective lowers AFI at
% every p against CSP-1 with the same i1
% and f, and raises AOQ and the AOQL: the
% same outgoing cap must then be bought
% back with a larger clearance number.
%
% Design points as in step 909, so the two
% plans are comparable: good quality
% p1 = 0.005 with burden cap AFI(p1) <= 0.20
% and outgoing cap AOQL <= 0.01, f on the
% standard ladder 1/2, 1/3, 1/4, 1/5, 1/10,
% 1/20, 1/50, i2 = i1, i1 the smallest
% value meeting the AOQL cap at that f, and
% among f meeting the burden cap the design
% minimises i1 (fastest clearance).
%
% Parts: (A) ladder over i1 = i2 and f.
% (B) curves: designed CSP-2 against the
% CSP-1 design of step 909 (i = 110, f = 0.1)
% and against CSP-2 with those same numbers.
% (C) design per f, the chosen plan, the
% CSP-1 design and the f = 1/4 CSP-2.
% (D) sensitivity in the AOQL cap, in the
% burden cap, and in the window ratio
% i2/i1 at f = 0.1.  (E) window sweep at
% fixed i1 = 110, f = 0.1.  (F) cycle
% dynamics of the designed plan.
% (G) regime heterogeneity (long blocks,
% quasi-static).  (H) imperfect inspection
% and finite-horizon start-up from 100%.
%
% Output is numbers only, in the order the
% witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.005; afimax = 0.20; aoqlcap = 0.01;
hdr = [p1 afimax aoqlcap 0.02 0.05];
for j = 1:5, k = k + 1; V(k) = hdr(j); end

% ---------- (A) ladder, i2 = i1 ----------
cls = [50 75 110 146 180];
fs = [0.5 0.25 0.1 0.05];
for a = 1:5
    for b = 1:4
        cl = cls(a); f = fs(b);
        r = aoql2(cl, cl, f);
        row = [cl f afi2(cl, cl, f, p1) ...
               aoq2(cl, cl, f, p1) ...
               afi2(cl, cl, f, 0.02) ...
               aoq2(cl, cl, f, 0.02) ...
               afi2(cl, cl, f, 0.05) r(1) r(2)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) curves ----------
% Designed in (C): CSP-2 i1 = i2 = 146,
% f = 0.1.  Step 909 CSP-1: i = 110, f = 0.1.
% Same numbers under CSP-2: i1 = i2 = 110.
ps = [0.001 0.002 0.005 0.01 0.015 0.02 ...
      0.03 0.05 0.08 0.10 0.15 0.20];
for a = 1:12
    p = ps(a);
    row = [p afi2(146, 146, 0.1, p) ...
           aoq2(146, 146, 0.1, p) ...
           afi1(110, 0.1, p) aoq1(110, 0.1, p) ...
           afi2(110, 110, 0.1, p) ...
           aoq2(110, 110, 0.1, p)];
    for j = 1:7, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design, i2 = i1 ----------
fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
for a = 1:7
    f = fstd(a);
    d = design_f(f, aoqlcap);
    feas = 0;
    if afi2(d(1), d(1), f, p1) <= afimax
        feas = 1;
    end
    row = [f d(1) d(3) afi2(d(1), d(1), f, p1) ...
           afi2(d(1), d(1), f, 0.02) feas];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% chosen CSP-2, CSP-1 of step 909, f = 1/4 CSP-2
% row: [kind f i1 i2 aoql pstar afi(p1)
%       afi(0.02) afi(0.05) aoq(p1) aoq(0.02)]
r = aoql2(146, 146, 0.1);
row = [2 0.1 146 146 r(2) r(1) ...
       afi2(146, 146, 0.1, p1) ...
       afi2(146, 146, 0.1, 0.02) ...
       afi2(146, 146, 0.1, 0.05) ...
       aoq2(146, 146, 0.1, p1) ...
       aoq2(146, 146, 0.1, 0.02)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoql1(110, 0.1);
row = [1 0.1 110 0 r(2) r(1) ...
       afi1(110, 0.1, p1) afi1(110, 0.1, 0.02) ...
       afi1(110, 0.1, 0.05) aoq1(110, 0.1, p1) ...
       aoq1(110, 0.1, 0.02)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoql2(86, 86, 0.25);
row = [2 0.25 86 86 r(2) r(1) ...
       afi2(86, 86, 0.25, p1) ...
       afi2(86, 86, 0.25, 0.02) ...
       afi2(86, 86, 0.25, 0.05) ...
       aoq2(86, 86, 0.25, p1) ...
       aoq2(86, 86, 0.25, 0.02)];
for j = 1:11, k = k + 1; V(k) = row(j); end

% ---------- (D) sensitivity ----------
caps = [0.005 0.0075 0.01 0.015 0.02];
for a = 1:5
    d = design_best(caps(a), afimax, p1);
    row = [caps(a) d(1) d(2) d(3) d(4) ...
           afi2(d(2), d(2), d(1), 0.02)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
bmax = [0.10 0.15 0.20 0.35];
for a = 1:4
    d = design_best(aoqlcap, bmax(a), p1);
    row = [bmax(a) d(1) d(2) d(3) d(4)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% window ratio i2/i1 at f = 0.1: smallest i1
% meeting the AOQL cap, i2 = round(ratio*i1)
ratios = [0.25 0.5 0.75 1 1.5 2];
for a = 1:6
    d = design_ratio(ratios(a), aoqlcap);
    row = [ratios(a) d(1) d(2) d(3) ...
           afi2(d(1), d(2), 0.1, p1) ...
           afi2(d(1), d(2), 0.1, 0.02)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (E) window sweep, i1=110 f=0.1 ----------
ws = [1 5 10 25 50 75 110 150 220 400];
for a = 1:10
    w = ws(a);
    r = aoql2(110, w, 0.1);
    row = [w r(2) r(1) afi2(110, w, 0.1, p1) ...
           afi2(110, w, 0.1, 0.02) ...
           aoq2(110, w, 0.1, 0.02)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (F) cycle dynamics, design ----------
% Screening mean is the run-waiting time;
% sampling mean follows from Pa, the
% long-run sampled fraction of the cycle:
% Ts = T100 * Pa/(1 - Pa).
ps = [0.005 0.01 0.02 0.05];
for a = 1:4
    p = ps(a); cl = 146; f = 0.1; q = 1 - p;
    t100 = (1 - q^cl)/(p*q^cl);
    pa = pa2(cl, cl, f, p);
    ts = t100*pa/(1 - pa);
    cyc = t100 + ts;
    row = [p t100 ts cyc ts/cyc ...
           afi2(cl, cl, f, p) aoq2(cl, cl, f, p) ...
           cyc*aoq2(cl, cl, f, p) ...
           t100 + f*ts q^cl];
    for j = 1:10, k = k + 1; V(k) = row(j); end
end

% ---------- (G) regime heterogeneity ----------
% Long blocks: fraction w at p_bad, the rest
% at p_good = 0.002; blocks long against the
% cycle, so the plan is quasi-static in each.
pbads = [0.03 0.05 0.10];
ws = [0.05 0.10 0.20];
for a = 1:3
    for b = 1:3
        pb = pbads(a); w = ws(b); pg = 0.002;
        mu = (1 - w)*pg + w*pb;
        eafi = (1 - w)*afi2(146, 146, 0.1, pg) ...
               + w*afi2(146, 146, 0.1, pb);
        eaoq = (1 - w)*aoq2(146, 146, 0.1, pg) ...
               + w*aoq2(146, 146, 0.1, pb);
        row = [pb w mu eafi eaoq ...
               afi2(146, 146, 0.1, mu) ...
               aoq2(146, 146, 0.1, mu) ...
               afi2(146, 146, 0.1, pb)];
        for j = 1:8, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (H) imperfect inspection ----------
% A defective under inspection is missed
% with probability e and then counts as good
% toward clearance and toward the window,
% and escapes.  Detected-defective
% probability pd = p(1-e), apparent-good
% qa = 1 - pd; Pa is evaluated at qa, and
% escapes add the missed defectives in both
% phases.
ps = [0.005 0.02];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        row = [p e afi_imp(146, 146, 0.1, p, e) ...
               aoq_imp(146, 146, 0.1, p, e)];
        for j = 1:4, k = k + 1; V(k) = row(j); end
    end
end
% finite-horizon start-up from 100%: mean
% inspected and escaping fractions over the
% first M units, and P(under sampling) after
% M units, by exact state recursion.
Ms = [200 500 2000 5000];
for a = 1:2
    for b = 1:4
        p = ps(a); M = Ms(b);
        r = startup(146, 146, 0.1, p, M);
        row = [p M r(1) r(2) r(3)];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function y = pa2(i1, i2, f, p)
    q = 1 - p;
    y = q^i1*(2 - q^i2) / ...
        (f*(1 - q^i1)*(1 - q^i2) ...
         + q^i1*(2 - q^i2));
end

function y = afi2(i1, i2, f, p)
    y = 1 - (1 - f)*pa2(i1, i2, f, p);
end

function y = aoq2(i1, i2, f, p)
    y = p*(1 - f)*pa2(i1, i2, f, p);
end

function y = afi1(cl, f, p)
    y = f/(f + (1 - f)*(1 - p)^cl);
end

function y = aoq1(cl, f, p)
    y = p*(1 - afi1(cl, f, p));
end

function r = aoql2(i1, i2, f)
    % AOQL by golden-section maximisation of
    % AOQ on p in [0, 0.25]; r = [pstar aoql].
    % The bracket stops at 0.25, not 0.5: at
    % large i1 both golden points near 0.5
    % underflow to AOQ = 0 and the search
    % walks to the wrong end.  AOQ is
    % unimodal (witness checks on a grid and
    % by scipy optimisation).
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    for t = 1:80
        if aoq2(i1, i2, f, c) < aoq2(i1, i2, f, d)
            a = c;
        else
            b = d;
        end
        c = b - gr*(b - a);
        d = a + gr*(b - a);
    end
    pstar = (a + b)/2;
    r = [pstar aoq2(i1, i2, f, pstar)];
end

function r = aoql1(cl, f)
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    for t = 1:80
        if aoq1(cl, f, c) < aoq1(cl, f, d)
            a = c;
        else
            b = d;
        end
        c = b - gr*(b - a);
        d = a + gr*(b - a);
    end
    pstar = (a + b)/2;
    r = [pstar aoq1(cl, f, pstar)];
end

function r = design_f(f, cap)
    % Smallest clearance i1 = i2 in 1..900
    % with AOQL <= cap, by bisection (AOQL
    % decreases in i1).  r = [i1 pstar aoql].
    lo = 1; hi = 900;
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoql2(mid, mid, f);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoql2(lo, lo, f);
    r = [lo rr(1) rr(2)];
end

function r = design_best(cap, afimax, p1)
    % Over the standard f ladder, i2 = i1:
    % smallest i1 meeting the AOQL cap at
    % each f, keep those with AFI(p1) <=
    % afimax, minimise i1.
    % r = [f i1 aoql afi(p1)], zeros if none.
    fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
    r = [0 0 0 0];
    besti = 100000;
    for a = 1:7
        f = fstd(a);
        d = design_f(f, cap);
        af = afi2(d(1), d(1), f, p1);
        if af <= afimax && d(1) < besti
            besti = d(1);
            r = [f d(1) d(3) af];
        end
    end
end

function r = design_ratio(ratio, cap)
    % f = 0.1, i2 = round(ratio*i1): smallest
    % i1 in 1..400 meeting the AOQL cap, by
    % bisection.  r = [i1 i2 aoql].
    lo = 1; hi = 400;
    while lo < hi
        mid = floor((lo + hi)/2);
        w = round(ratio*mid);
        if w < 1, w = 1; end
        rr = aoql2(mid, w, 0.1);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    w = round(ratio*lo);
    if w < 1, w = 1; end
    rr = aoql2(lo, w, 0.1);
    r = [lo w rr(2)];
end

function y = pa_imp(i1, i2, f, p, e)
    qa = 1 - p*(1 - e);
    y = qa^i1*(2 - qa^i2) / ...
        (f*(1 - qa^i1)*(1 - qa^i2) ...
         + qa^i1*(2 - qa^i2));
end

function y = afi_imp(i1, i2, f, p, e)
    y = 1 - (1 - f)*pa_imp(i1, i2, f, p, e);
end

function y = aoq_imp(i1, i2, f, p, e)
    pa = pa_imp(i1, i2, f, p, e);
    y = (1 - pa)*p*e ...
        + pa*p*((1 - f) + f*e);
end

function r = startup(i1, i2, f, p, M)
    % Exact recursion.  States 1..i1:
    % screening with 0..i1-1 consecutive good;
    % state i1+1: clean sampling; states
    % i1+2..i1+1+i2: alert, with 0..i2-1
    % inspected good units since the tolerated
    % defective.  Start at state 1.
    % r = [mean AFI, mean AOQ, P(sampling)]
    % over / after the first M units.
    n = i1 + 1 + i2;
    pi = zeros(1, n);
    pi(1) = 1;
    insp = 0; esc = 0;
    for t = 1:M
        scr = sum(pi(1:i1));
        samp = 1 - scr;
        insp = insp + scr + f*samp;
        esc = esc + samp*(1 - f)*p;
        nw = zeros(1, n);
        alert = sum(pi(i1 + 2:n));
        nw(1) = p*scr + f*p*alert;
        nw(2:i1) = (1 - p)*pi(1:i1 - 1);
        nw(i1 + 1) = (1 - p)*pi(i1) ...
            + (1 - f*p)*pi(i1 + 1) ...
            + f*(1 - p)*pi(n);
        nw(i1 + 2) = f*p*pi(i1 + 1) ...
            + (1 - f)*pi(i1 + 2);
        nw(i1 + 3:n) = (1 - f)*pi(i1 + 3:n) ...
            + f*(1 - p)*pi(i1 + 2:n - 1);
        pi = nw;
    end
    r = [insp/M esc/M 1 - sum(pi(1:i1))];
end
