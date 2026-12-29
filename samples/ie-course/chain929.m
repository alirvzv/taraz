% Continuous sampling plan CSP-V
% with a reduced clearance number
% (step 929): clearance number i,
% sampling fraction f never reduced,
% reduced clearance number x < i
% earned by a long sampling run,
% AFI/AOQ curves, design under an
% AOQL cap and an inspection-burden
% cap, comparison with the CSP-1
% design of step 909 and the MLP
% designs of step 925, sensitivity
% in the reduced-clearance ratio
% and in the earning ratio, cycle
% dynamics, regime heterogeneity,
% imperfect inspection and
% finite-horizon start-up.
%
% Attribution, verified against the
% literature: CSP-V is the plan of
% Aasheim (1972), "CSP-V: a
% continuous sampling plan with a
% provision for a reduced clearance
% number", taken into MIL-STD-1235C
% as sampling plan 105, the
% single-level alternative to CSP-T
% for good-quality situations where
% reducing the sampling frequency
% has no economic merit: CSP-T and
% MLP (steps 921 and 925) spend good
% quality on a smaller f, CSP-V
% spends it on a smaller clearance
% number and f is never reduced.
% Procedure: inspect 100% until i
% consecutive units are conforming;
% then sample at fraction f; a
% defective found in sampling
% returns the plan to 100%, but if
% at least k sampled units in a row
% were conforming immediately before
% that defective, the return is with
% the reduced clearance number x < i:
% x consecutive conforming units
% re-enter sampling, while a
% defective during the reduced
% clearance forfeits the privilege
% and the full clearance i is
% required again.  A defective found
% before k consecutive sampled
% conforming units returns the plan
% to the full clearance i at once.
% Found defectives are replaced by
% good units.  The exact standard
% tables of x against i and AQL were
% not in hand, so the earning and
% reduction rules are the explicit
% operational formulation of this
% step, k = i and x = ceil(i/3),
% with both ratios swept separately
% in part (D); no standard table
% value is claimed.
%
% Renewal derivation.  One sampling
% episode averages v = 1/(p f)
% produced units and ends in a
% defective; the privilege is earned
% with probability b = q^k, q = 1-p.
% The screening that follows averages
% b(1-q^x)/p units in the reduced
% attempt (which ends in a defective
% with probability 1-q^x, forfeiting
% to full clearance) plus
% u(1-b q^x) units of full clearance,
% u = (1-q^i)/(p q^i).  The fraction
% of production accepted on a
% sampling basis is therefore
%   Pa = q^i / (q^i + f(1-q^i
%        + q^k (q^i - q^x))),
% the CSP-V operating characteristic
% as published, AFI = 1-(1-f) Pa and
% AOQ = p (1-f) Pa.  The witness
% re-derives both from the stationary
% distribution of the
% (i + x + k + 1)-state Markov chain
% (full-clearance counts,
% reduced-clearance counts, sampled
% conforming streak capped at k).
% Two reductions are exact: x = i is
% CSP-1 (the privilege is worth
% nothing) and k infinite is CSP-1
% (the privilege is never earned).
% Because f is never reduced, AFI
% tends to f, not below it, as
% p -> 0: at f = 0.5 no clearance
% number can meet a burden cap of
% 0.20, and the question of the step
% is what the reduced clearance buys
% where it can be afforded, against
% the reduced frequency of MLP.
%
% Design points as in steps 909, 913,
% 917, 921 and 925, so the plans are
% comparable: good quality p1 = 0.005
% with burden cap AFI(p1) <= 0.20 and
% outgoing cap AOQL <= 0.01, f on
% the standard ladder 1/2, 1/3, 1/4,
% 1/5, 1/10, 1/20, 1/50, k = i,
% x = ceil(i/3), i the smallest value
% meeting the AOQL cap at that f, and
% among f meeting the burden cap the
% design minimises i (fastest
% clearance).
%
% Parts: (A) ladder over i = k and f.
% (B) curves: designed CSP-V against
% the CSP-1 design of step 909
% (i = 110, f = 0.1), CSP-V with
% those same numbers, which isolates
% the reduced clearance, and the MLP
% designs of step 925 (i = k = 59,
% f = 0.5 and i = k = 126, f = 0.1).
% (C) design per f and the chosen
% plans; kind 11 denotes CSP-V,
% kind 10 MLP, kind 1 CSP-1.
% (D) sensitivity in the AOQL cap, in
% the burden cap, in the
% reduced-clearance ratio x/i and in
% the earning ratio k/i, both at
% f = 0.1.  (E) reduced-clearance
% sweep at fixed i = k = 110, f = 0.1
% (the CSP-1 numbers).  (F) cycle
% dynamics of the designed plan: one
% cycle is entry to sampling until
% the next entry to sampling.
% (G) regime heterogeneity (long
% blocks, quasi-static) against the
% MLP design of step 925, and phase
% occupancy of the designed plan.
% (H) imperfect inspection and
% finite-horizon start-up from 100%.
%
% Output is numbers only, in the order
% the witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.005; afimax = 0.20; aoqlcap = 0.01;
hdr = [p1 afimax aoqlcap 11 0.02 0.05];
for j = 1:6, k = k + 1; V(k) = hdr(j); end

% ---------- (A) ladder, k = i, x = ceil(i/3) ----------
cls = [46 59 75 110 150];
fs = [0.5 0.25 0.1 0.05];
for a = 1:5
    for b = 1:4
        cl = cls(a); f = fs(b);
        r = aoqlV(cl, f, cl, ceil(cl/3));
        row = [cl f afiV(cl, f, p1, cl, ceil(cl/3)) ...
               aoqV(cl, f, p1, cl, ceil(cl/3)) ...
               afiV(cl, f, 0.02, cl, ceil(cl/3)) ...
               aoqV(cl, f, 0.02, cl, ceil(cl/3)) ...
               afiV(cl, f, 0.05, cl, ceil(cl/3)) ...
               r(1) r(2)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) curves ----------
% Designed in (C): CSP-V i = k = 112,
% x = 38, f = 0.1.  Step 909 CSP-1:
% i = 110, f = 0.1; CSP-V with those
% numbers (x = 37) isolates the
% reduced clearance.  Step 925 MLP:
% i = k = 59, f = 0.5 and i = k = 126,
% f = 0.1.
ps = [0.001 0.002 0.005 0.01 0.015 0.02 ...
      0.03 0.05 0.08 0.10 0.15 0.20];
for a = 1:12
    p = ps(a);
    row = [p afiV(112, 0.1, p, 112, 38) ...
           aoqV(112, 0.1, p, 112, 38) ...
           afi1(110, 0.1, p) aoq1(110, 0.1, p) ...
           afiV(110, 0.1, p, 110, 37) ...
           aoqV(110, 0.1, p, 110, 37) ...
           afiM(59, 0.5, p) aoqM(59, 0.5, p) ...
           afiM(126, 0.1, p) aoqM(126, 0.1, p)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design, k = i, x = ceil(i/3) ----------
fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
for a = 1:7
    f = fstd(a);
    d = design_f(f, aoqlcap);
    feas = 0;
    if afiV(d(1), f, p1, d(1), d(2)) <= afimax
        feas = 1;
    end
    row = [f d(1) d(2) d(4) ...
           afiV(d(1), f, p1, d(1), d(2)) ...
           afiV(d(1), f, 0.02, d(1), d(2)) feas];
    for j = 1:7, k = k + 1; V(k) = row(j); end
end
% chosen CSP-V, CSP-1 of step 909,
% MLP designs of step 925, CSP-V at
% f = 0.5 (burden-infeasible)
% row: [kind f i k x aoql pstar
%       afi(p1) afi(0.02) afi(0.05)
%       aoq(p1) aoq(0.02)], kind 11 =
% CSP-V, kind 10 = MLP, kind 1 =
% CSP-1; x = 0 where not applicable
r = aoqlV(112, 0.1, 112, 38);
row = [11 0.1 112 112 38 r(2) r(1) ...
       afiV(112, 0.1, p1, 112, 38) ...
       afiV(112, 0.1, 0.02, 112, 38) ...
       afiV(112, 0.1, 0.05, 112, 38) ...
       aoqV(112, 0.1, p1, 112, 38) ...
       aoqV(112, 0.1, 0.02, 112, 38)];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoql1(110, 0.1);
row = [1 0.1 110 0 0 r(2) r(1) ...
       afi1(110, 0.1, p1) afi1(110, 0.1, 0.02) ...
       afi1(110, 0.1, 0.05) aoq1(110, 0.1, p1) ...
       aoq1(110, 0.1, 0.02)];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoqlM(59, 0.5);
row = [10 0.5 59 59 0 r(2) r(1) ...
       afiM(59, 0.5, p1) afiM(59, 0.5, 0.02) ...
       afiM(59, 0.5, 0.05) aoqM(59, 0.5, p1) ...
       aoqM(59, 0.5, 0.02)];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoqlM(126, 0.1);
row = [10 0.1 126 126 0 r(2) r(1) ...
       afiM(126, 0.1, p1) afiM(126, 0.1, 0.02) ...
       afiM(126, 0.1, 0.05) aoqM(126, 0.1, p1) ...
       aoqM(126, 0.1, 0.02)];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoqlV(30, 0.5, 30, 10);
row = [11 0.5 30 30 10 r(2) r(1) ...
       afiV(30, 0.5, p1, 30, 10) ...
       afiV(30, 0.5, 0.02, 30, 10) ...
       afiV(30, 0.5, 0.05, 30, 10) ...
       aoqV(30, 0.5, p1, 30, 10) ...
       aoqV(30, 0.5, 0.02, 30, 10)];
for j = 1:12, k = k + 1; V(k) = row(j); end

% ---------- (D) sensitivity ----------
caps = [0.005 0.0075 0.01 0.015 0.02];
for a = 1:5
    d = design_best(caps(a), afimax, p1);
    row = [caps(a) d(1) d(2) d(3) d(4) ...
           afiV(d(2), d(1), 0.02, d(2), d(3))];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
bmax = [0.05 0.10 0.15 0.20 0.35];
for a = 1:5
    d = design_best(aoqlcap, bmax(a), p1);
    row = [bmax(a) d(1) d(2) d(3) d(5)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% reduced-clearance ratio x/i at
% f = 0.1, k = i: smallest i meeting
% the AOQL cap, x = round(ratio*i);
% ratio 1 is exactly CSP-1
ratios = [1 0.75 0.5 1/3 0.25 0.1];
for a = 1:6
    d = design_xratio(ratios(a), aoqlcap);
    row = [ratios(a) d(1) d(2) d(3) ...
           afiV(d(1), 0.1, p1, d(1), d(2)) ...
           afiV(d(1), 0.1, 0.02, d(1), d(2))];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% earning ratio k/i at f = 0.1,
% x = ceil(i/3): smallest i meeting
% the AOQL cap, k = round(ratio*i)
ratios = [0.25 0.5 0.75 1 1.5 2];
for a = 1:6
    d = design_kratio(ratios(a), aoqlcap);
    row = [ratios(a) d(1) d(2) d(3) ...
           afiV(d(1), 0.1, p1, d(2), ceil(d(1)/3)) ...
           afiV(d(1), 0.1, 0.02, d(2), ceil(d(1)/3))];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (E) reduced-clearance sweep ----------
% fixed i = k = 110, f = 0.1 (the
% CSP-1 numbers): what each step of
% reduction buys and costs
xs = [110 82 55 37 28 11];
for a = 1:6
    x = xs(a);
    r = aoqlV(110, 0.1, 110, x);
    row = [x r(2) r(1) afiV(110, 0.1, p1, 110, x) ...
           afiV(110, 0.1, 0.02, 110, x) ...
           aoqV(110, 0.1, 0.02, 110, x)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (F) cycle dynamics ----------
% Designed plan i = k = 112, x = 38,
% f = 0.1.  One cycle: entry to
% sampling until the next entry to
% sampling.  v = 1/(p f) sampling,
% red = b(1-q^x)/p reduced-clearance
% attempt, full = u(1-b q^x) full
% clearance, b = q^k the earning
% probability, q^x the reduced
% attempt success probability.
% Escapes per cycle are (1-f)/f = 9
% identically, since AOQ = p(1-f)Pa
% and Pa = v/cycle.
ps = [0.005 0.01 0.02 0.05];
for a1 = 1:4
    p = ps(a1); cl = 112; f = 0.1; x = 38;
    q = 1 - p;
    b = q^cl;
    v = 1/(p*f);
    u = (1 - q^cl)/(p*q^cl);
    red = b*(1 - q^x)/p;
    full = u*(1 - b*q^x);
    cyc = v + red + full;
    row = [p v red full cyc ...
           afiV(cl, f, p, cl, x) ...
           aoqV(cl, f, p, cl, x) ...
           cyc*aoqV(cl, f, p, cl, x) ...
           cyc*afiV(cl, f, p, cl, x) ...
           b q^x b*q^x];
    for j = 1:12, k = k + 1; V(k) = row(j); end
end

% ---------- (G) regime heterogeneity ----------
% Long blocks: fraction w at p_bad,
% the rest at p_good = 0.002; blocks
% long against the cycle, so the
% plan is quasi-static in each.  Last
% two columns: the MLP design of
% step 925 under the same blocks.
pbads = [0.03 0.05 0.10];
ws = [0.05 0.10 0.20];
for a = 1:3
    for b = 1:3
        pb = pbads(a); w = ws(b); pg = 0.002;
        mu = (1 - w)*pg + w*pb;
        eafi = (1 - w)*afiV(112, 0.1, pg, 112, 38) ...
               + w*afiV(112, 0.1, pb, 112, 38);
        eaoq = (1 - w)*aoqV(112, 0.1, pg, 112, 38) ...
               + w*aoqV(112, 0.1, pb, 112, 38);
        eafiM = (1 - w)*afiM(59, 0.5, pg) ...
                + w*afiM(59, 0.5, pb);
        eaoqM = (1 - w)*aoqM(59, 0.5, pg) ...
                + w*aoqM(59, 0.5, pb);
        row = [pb w mu eafi eaoq ...
               afiV(112, 0.1, mu, 112, 38) ...
               aoqV(112, 0.1, mu, 112, 38) ...
               afiV(112, 0.1, pb, 112, 38) ...
               eafiM eaoqM];
        for j = 1:10, k = k + 1; V(k) = row(j); end
    end
end
% phase occupancy of the designed
% plan: Pa sampling mass, screening
% mass 1-Pa, earning probability b,
% reduced success q^x, probability
% the next sampling entry is through
% the reduced clearance b q^x, and
% the sampling fraction inside the
% sampling phase, which is f itself
ps = [0.005 0.02 0.05 0.10 0.20];
for a = 1:5
    p = ps(a); q = 1 - p; b = q^112;
    pa = paV(112, 0.1, p, 112, 38);
    row = [p pa 1 - pa afiV(112, 0.1, p, 112, 38) ...
           b q^38 b*q^38 0.1];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

% ---------- (H) imperfect inspection ----------
% A defective under inspection is
% missed with probability e and then
% counts as good toward clearance,
% toward the sampled streak, and
% escapes.  Detected-defective
% probability pd = p(1-e): the
% inspection fraction is the
% perfect-inspection AFI at pd, and
% escapes are the undetected
% defectives plus the missed
% inspected ones,
% AOQ = p(1 - AFI(1-e)).
ps = [0.005 0.02];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        row = [p e afi_imp(p, e) aoq_imp(p, e)];
        for j = 1:4, k = k + 1; V(k) = row(j); end
    end
end
% finite-horizon start-up from 100%:
% mean inspected and escaping
% fractions over the first M units,
% and P(sampling) after M units, by
% exact state recursion.
Ms = [200 500 2000 5000];
for a = 1:2
    for b = 1:4
        p = ps(a); M = Ms(b);
        r = startup(p, M);
        row = [p M r(1) r(2) r(3)];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function y = paV(cl, f, p, kk, x)
    q = 1 - p;
    y = q^cl/(q^cl + f*(1 - q^cl ...
          + q^kk*(q^cl - q^x)));
end

function y = afiV(cl, f, p, kk, x)
    y = 1 - (1 - f)*paV(cl, f, p, kk, x);
end

function y = aoqV(cl, f, p, kk, x)
    y = p*(1 - f)*paV(cl, f, p, kk, x);
end

function y = afi1(cl, f, p)
    y = f/(f + (1 - f)*(1 - p)^cl);
end

function y = aoq1(cl, f, p)
    y = p*(1 - afi1(cl, f, p));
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

function r = aoqlV(cl, f, kk, x)
    % AOQL by golden-section
    % maximisation of AOQ on p in
    % [0, 0.25]; r = [pstar aoql].  The
    % bracket stops at 0.25, not 0.5:
    % at large i both golden points
    % near 0.5 underflow to AOQ = 0 and
    % the search walks to the wrong
    % end.  AOQ is unimodal (witness
    % checks on a grid and by scipy
    % optimisation).
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    for t = 1:80
        if aoqV(cl, f, c, kk, x) ...
                < aoqV(cl, f, d, kk, x)
            a = c;
        else
            b = d;
        end
        c = b - gr*(b - a);
        d = a + gr*(b - a);
    end
    pstar = (a + b)/2;
    r = [pstar aoqV(cl, f, pstar, kk, x)];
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

function r = aoqlM(cl, f)
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    for t = 1:80
        if aoqM(cl, f, c) < aoqM(cl, f, d)
            a = c;
        else
            b = d;
        end
        c = b - gr*(b - a);
        d = a + gr*(b - a);
    end
    pstar = (a + b)/2;
    r = [pstar aoqM(cl, f, pstar)];
end

function r = design_f(f, cap)
    % Smallest clearance i = k in
    % 1..900 with AOQL <= cap at
    % x = ceil(i/3), by bisection
    % (AOQL decreases in i).
    % r = [i x pstar aoql].
    lo = 1; hi = 900;
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoqlV(mid, f, mid, ceil(mid/3));
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoqlV(lo, f, lo, ceil(lo/3));
    r = [lo ceil(lo/3) rr(1) rr(2)];
end

function r = design_best(cap, afimax, p1)
    % Over the standard f ladder,
    % k = i, x = ceil(i/3): smallest i
    % meeting the AOQL cap at each f,
    % keep those with AFI(p1) <= afimax,
    % minimise i.
    % r = [f i x aoql afi(p1)], zeros if
    % none.
    fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
    r = [0 0 0 0 0];
    besti = 100000;
    for a = 1:7
        f = fstd(a);
        d = design_f(f, cap);
        af = afiV(d(1), f, p1, d(1), d(2));
        if af <= afimax && d(1) < besti
            besti = d(1);
            r = [f d(1) d(2) d(4) af];
        end
    end
end

function r = design_xratio(ratio, cap)
    % f = 0.1, k = i, x = round(ratio*i):
    % smallest i in 1..400 meeting the
    % AOQL cap, by bisection.
    % r = [i x aoql].
    lo = 1; hi = 400;
    while lo < hi
        mid = floor((lo + hi)/2);
        w = round(ratio*mid);
        if w < 1, w = 1; end
        rr = aoqlV(mid, 0.1, mid, w);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    w = round(ratio*lo);
    if w < 1, w = 1; end
    rr = aoqlV(lo, 0.1, lo, w);
    r = [lo w rr(2)];
end

function r = design_kratio(ratio, cap)
    % f = 0.1, x = ceil(i/3),
    % k = round(ratio*i): smallest i in
    % 1..400 meeting the AOQL cap, by
    % bisection.  r = [i k aoql].
    lo = 1; hi = 400;
    while lo < hi
        mid = floor((lo + hi)/2);
        w = round(ratio*mid);
        if w < 1, w = 1; end
        rr = aoqlV(mid, 0.1, w, ceil(mid/3));
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    w = round(ratio*lo);
    if w < 1, w = 1; end
    rr = aoqlV(lo, 0.1, w, ceil(lo/3));
    r = [lo w rr(2)];
end

function y = afi_imp(p, e)
    y = afiV(112, 0.1, p*(1 - e), 112, 38);
end

function y = aoq_imp(p, e)
    y = p*(1 - afi_imp(p, e)*(1 - e));
end

function r = startup(p, M)
    % Exact recursion, designed plan
    % i = k = 112, x = 38, f = 0.1.
    % States 1..112: full clearance
    % with 0..111 consecutive good;
    % states 113..150: reduced
    % clearance with 0..37; states
    % 151..263: sampling with sampled
    % conforming streak 0..112, the
    % last state streak >= 112
    % (privilege earned).  A defective
    % in sampling from streak < 112
    % returns to full clearance, from
    % the earned state to reduced
    % clearance; a defective in reduced
    % clearance forfeits to full.
    % Start at state 1.
    % r = [mean AFI, mean AOQ,
    % P(sampling)] over / after the
    % first M units.
    cl = 112; x = 38; f = 0.1;
    n = cl + x + cl + 1;
    pi = zeros(1, n);
    pi(1) = 1;
    insp = 0; esc = 0;
    for t = 1:M
        full = sum(pi(1:cl));
        red = sum(pi(cl + 1:cl + x));
        samp = sum(pi(cl + x + 1:n));
        insp = insp + full + red + f*samp;
        esc = esc + p*(1 - f)*samp;
        nw = zeros(1, n);
        nw(1) = p*full + p*red ...
                + f*p*sum(pi(cl + x + 1:n - 1));
        nw(2:cl) = (1 - p)*pi(1:cl - 1);
        nw(cl + 1) = f*p*pi(n);
        nw(cl + 2:cl + x) = (1 - p) ...
            *pi(cl + 1:cl + x - 1);
        nw(cl + x + 1) = (1 - p)*pi(cl) ...
            + (1 - p)*pi(cl + x) ...
            + (1 - f)*pi(cl + x + 1);
        nw(cl + x + 2:n - 1) = (1 - f) ...
            *pi(cl + x + 2:n - 1) ...
            + f*(1 - p)*pi(cl + x + 1:n - 2);
        nw(n) = (1 - f*p)*pi(n) ...
                + f*(1 - p)*pi(n - 1);
        pi = nw;
    end
    r = [insp/M esc/M ...
         sum(pi(cl + x + 1:n))];
end
