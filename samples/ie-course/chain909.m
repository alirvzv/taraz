% Dodge continuous sampling plan CSP-1
% (step 909): clearance number i, sampling
% fraction f, AFI/AOQ curves, design under
% an AOQL cap and an inspection-burden cap,
% cycle dynamics, regime heterogeneity,
% imperfect inspection and start-up.
%
% The course set had single (acceptsamp.m),
% double (doublesamp893.m), multiple
% (multisamp897.m), sequential (sprt.m),
% variables (varsamp889.m), skip-lot
% (skiplot901.m) and chain (chain905.m)
% plans, but no continuous sampling: Dodge's
% CSP-1 for a stream of units (not lots)
% where production runs on and inspection
% must adapt to the quality it sees.
% Montgomery, Introduction to Statistical
% Quality Control, ch. 15 (continuous
% sampling plans): inspect 100% until i
% consecutive units are good (the clearance
% number), then inspect a random fraction f
% of units; the first defective found under
% sampling sends the plan back to 100%.
% Found defectives are replaced by good
% units.  Parameters (i, f), f = 1/k.
%
% Renewal derivation.  A cycle is a 100%
% phase plus a sampling phase.  The 100%
% phase ends at the i-th consecutive good
% unit, so with q = 1-p its mean length is
% the waiting time for i successes in a row,
%   E[T100] = (1 - q^i)/(p q^i).
% The sampling phase ends at the first
% inspected defective, a geometric wait with
% success probability f p per unit:
%   E[Ts] = 1/(f p).
% Inspected units per cycle average
% E[T100] + f E[Ts] = 1/(p q^i), units per
% cycle average E[T100] + E[Ts], and the
% quotient collapses to the average fraction
% inspected
%   AFI(p) = f/(f + (1-f) q^i).
% (This is the expression sometimes printed
% as Pa for CSP-1; it is not an acceptance
% probability -- there are no lots to accept
% -- it is the long-run inspected fraction.
% The long-run fraction of units produced
% under sampling is q^i/(f + (1-f) q^i).)
% Defectives escape only uninspected, under
% sampling, so the average outgoing quality
% is p times the uninspected fraction:
%   AOQ(p) = p (1-f) q^i/(f + (1-f) q^i)
%          = p (1 - AFI(p)).
% AFI rises from f at p = 0 to 1 as p grows:
% the plan inspects little exactly when the
% process is good and everything when it is
% bad.  AOQ starts at 0, rises to the AOQL
% and falls back, because at bad quality the
% plan is almost always back at 100%.
%
% Design points: good quality p1 = 0.005
% with an inspection-burden cap AFI(p1) <=
% 0.20, and an outgoing cap AOQL <= 0.01.
% AOQL alone does not pin down f: a smaller
% f with a larger i meets the same AOQL at a
% lower AFI(p1) but clears more slowly after
% every return to 100%.  So f is restricted
% to the standard ladder 1/2, 1/3, 1/4, 1/5,
% 1/10, 1/20, 1/50, i is the smallest value
% meeting the AOQL cap at that f, and among
% the f meeting the burden cap the design
% minimises i (fastest clearance).
%
% Parts: (A) ladder over i and f: AFI/AOQ at
% p1, 0.02, 0.05 and the AOQL.  (B) AFI/AOQ
% curves of the designed plan against the
% f = 1/4 plan of the same AOQL and against
% fixed 10% sampling with no return rule.
% (C) design: smallest i per f, burden-cap
% feasibility, the chosen plan and the f = 1/4
% alternative.  (D) sensitivity of the design
% in the AOQL cap and in the burden cap.
% (E) AOQL of five plans.  (F) cycle dynamics
% of the designed plan.  (G) regime
% heterogeneity: long blocks at p = 0.002
% mixed with blocks at a bad p, quasi-static
% E[AFI] and E[AOQ] against the homogeneous
% plan at the same mean p.  (H) imperfect
% inspection (a found defective is missed
% with probability e) and the finite-horizon
% start-up from 100% inspection.
%
% Output is numbers only, in the order the
% witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.005; afimax = 0.20; aoqlcap = 0.01;
hdr = [p1 afimax aoqlcap 0.02 0.05];
for j = 1:5, k = k + 1; V(k) = hdr(j); end

% ---------- (A) ladder ----------
cls = [25 50 75 110 150];
fs = [0.5 0.25 0.1 0.05];
for a = 1:5
    for b = 1:4
        cl = cls(a); f = fs(b);
        r = aoql_csp(cl, f);
        row = [cl f afi_csp(cl, f, p1) ...
               aoq_csp(cl, f, p1) ...
               afi_csp(cl, f, 0.02) ...
               aoq_csp(cl, f, 0.02) ...
               afi_csp(cl, f, 0.05) r(1) r(2)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) curves ----------
% Designed in (C): i = 110, f = 0.1.
% Same-AOQL alternative: i = 60, f = 0.25.
ps = [0.001 0.002 0.005 0.01 0.015 0.02 ...
      0.03 0.05 0.08 0.10 0.15 0.20];
for a = 1:12
    p = ps(a);
    row = [p afi_csp(110, 0.1, p) ...
           aoq_csp(110, 0.1, p) ...
           afi_csp(60, 0.25, p) ...
           aoq_csp(60, 0.25, p) ...
           p*0.9 0.1];
    for j = 1:7, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design ----------
fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
for a = 1:7
    f = fstd(a);
    d = design_f(f, aoqlcap);
    feas = 0;
    if afi_csp(d(1), f, p1) <= afimax, feas = 1; end
    row = [f d(1) d(3) afi_csp(d(1), f, p1) ...
           afi_csp(d(1), f, 0.02) feas];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% chosen plan, then the f = 1/4 alternative
plansc = [110 0.1; 60 0.25];
for a = 1:2
    cl = plansc(a, 1); f = plansc(a, 2);
    r = aoql_csp(cl, f);
    row = [f cl r(2) r(1) afi_csp(cl, f, p1) ...
           afi_csp(cl, f, 0.02) ...
           afi_csp(cl, f, 0.05) ...
           aoq_csp(cl, f, p1) aoq_csp(cl, f, 0.02)];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end

% ---------- (D) sensitivity ----------
caps = [0.005 0.0075 0.01 0.015 0.02];
for a = 1:5
    d = design_best(caps(a), afimax, p1);
    row = [caps(a) d(1) d(2) d(3) d(4) ...
           afi_csp(d(2), d(1), 0.02)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
bmax = [0.10 0.15 0.20 0.35];
for a = 1:4
    d = design_best(aoqlcap, bmax(a), p1);
    row = [bmax(a) d(1) d(2) d(3) d(4)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (E) AOQL of five plans ----------
planse = [110 0.1; 60 0.25; 152 0.05; ...
          50 0.1; 110 0.05];
for a = 1:5
    cl = planse(a, 1); f = planse(a, 2);
    r = aoql_csp(cl, f);
    row = [cl f r(1) r(2) afi_csp(cl, f, p1)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (F) cycle dynamics, i=110 f=0.1 ----------
ps = [0.005 0.01 0.02 0.05];
for a = 1:4
    p = ps(a); cl = 110; f = 0.1; q = 1 - p;
    t100 = (1 - q^cl)/(p*q^cl);
    ts = 1/(f*p);
    cyc = t100 + ts;
    row = [p t100 ts cyc ts/cyc ...
           afi_csp(cl, f, p) aoq_csp(cl, f, p) ...
           cyc*aoq_csp(cl, f, p) ...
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
        eafi = (1 - w)*afi_csp(110, 0.1, pg) ...
               + w*afi_csp(110, 0.1, pb);
        eaoq = (1 - w)*aoq_csp(110, 0.1, pg) ...
               + w*aoq_csp(110, 0.1, pb);
        row = [pb w mu eafi eaoq ...
               afi_csp(110, 0.1, mu) ...
               aoq_csp(110, 0.1, mu) ...
               afi_csp(110, 0.1, pb)];
        for j = 1:8, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (H) imperfect inspection ----------
% A defective under inspection is missed with
% probability e and then counts as good
% toward clearance and escapes.  Apparent-good
% probability qa = 1 - p(1-e), detected-
% defective probability pd = p(1-e); the
% renewal means use (qa, pd), escapes add
% the missed defectives in both phases.
ps = [0.005 0.02];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        row = [p e afi_imp(110, 0.1, p, e) ...
               aoq_imp(110, 0.1, p, e)];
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
        r = startup(110, 0.1, p, M);
        row = [p M r(1) r(2) r(3)];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function y = afi_csp(cl, f, p)
    y = f/(f + (1 - f)*(1 - p)^cl);
end

function y = aoq_csp(cl, f, p)
    q = (1 - p)^cl;
    y = p*(1 - f)*q/(f + (1 - f)*q);
end

function r = aoql_csp(cl, f)
    % AOQL by golden-section maximisation of
    % AOQ on p in [0, 0.5]; r = [pstar aoql].
    % AOQ is unimodal (witness checks this on
    % a grid and by scipy optimisation).
    a = 0; b = 0.5;
    gr = (sqrt(5) - 1)/2;
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    for t = 1:60
        if aoq_csp(cl, f, c) < aoq_csp(cl, f, d)
            a = c;
        else
            b = d;
        end
        c = b - gr*(b - a);
        d = a + gr*(b - a);
    end
    pstar = (a + b)/2;
    r = [pstar aoq_csp(cl, f, pstar)];
end

function r = design_f(f, cap)
    % Smallest clearance i in 1..600 with
    % AOQL(i, f) <= cap, by bisection (AOQL
    % decreases in i).  r = [i pstar aoql].
    lo = 1; hi = 600;
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoql_csp(mid, f);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoql_csp(lo, f);
    r = [lo rr(1) rr(2)];
end

function r = design_best(cap, afimax, p1)
    % Over the standard f ladder: smallest i
    % meeting the AOQL cap at each f, keep
    % those with AFI(p1) <= afimax, minimise i.
    % r = [f i aoql afi(p1)], zeros if none.
    fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
    r = [0 0 0 0];
    besti = 100000;
    for a = 1:7
        f = fstd(a);
        d = design_f(f, cap);
        af = afi_csp(d(1), f, p1);
        if af <= afimax && d(1) < besti
            besti = d(1);
            r = [f d(1) d(3) af];
        end
    end
end

function y = afi_imp(cl, f, p, e)
    qa = 1 - p*(1 - e);
    y = f/(f + (1 - f)*qa^cl);
end

function y = aoq_imp(cl, f, p, e)
    qa = 1 - p*(1 - e);
    pd = p*(1 - e);
    t100 = (1 - qa^cl)/(pd*qa^cl);
    ts = 1/(f*pd);
    esc = t100*p*e + ts*p*((1 - f) + f*e);
    y = esc/(t100 + ts);
end

function r = startup(cl, f, p, M)
    % Exact recursion over states 0..cl-1
    % (consecutive good so far, at 100%) and
    % the sampling state; start at state 0.
    % r = [mean AFI, mean AOQ, P(sampling)]
    % over / after the first M units.
    pi = zeros(1, cl + 1);
    pi(1) = 1;
    insp = 0; esc = 0;
    for t = 1:M
        scr = 1 - pi(cl + 1);
        insp = insp + scr + f*pi(cl + 1);
        esc = esc + pi(cl + 1)*(1 - f)*p;
        nw = zeros(1, cl + 1);
        nw(1) = p*scr + f*p*pi(cl + 1);
        nw(2:cl) = (1 - p)*pi(1:cl - 1);
        nw(cl + 1) = (1 - p)*pi(cl) ...
                     + (1 - f*p)*pi(cl + 1);
        pi = nw;
    end
    r = [insp/M esc/M pi(cl + 1)];
end
