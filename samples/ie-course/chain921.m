% Tightened three-level continuous
% sampling plan CSP-T (step 921):
% clearance number i, promotion number
% k = i, sampling levels f, f/2, f/4,
% AFI/AOQ curves, design under an AOQL
% cap and an inspection-burden cap,
% comparison with the CSP-1 plan of
% step 909, the CSP-2 plan of step 913
% and the CSP-3 plan of step 917,
% sensitivity in the promotion number
% and in the number of levels, cycle
% dynamics, regime heterogeneity and
% level reach, imperfect inspection and
% finite-horizon start-up.
%
% CSP-T is not a Dodge and Torrey plan
% and T is not truncated: it is the
% tightened three-level plan proposed
% by Fordice (1972), in MIL-STD-1235C
% (1988), the three-level case of the
% tightened multilevel plans of Derman
% et al. (1957).  Procedure: inspect
% 100% until i consecutive units are
% found conforming; then sample at
% level 1 with fraction f; when i
% consecutively sampled units at
% level 1 are conforming, drop to
% level 2 with fraction f/2; when i
% consecutively sampled units at
% level 2 are conforming, drop to
% level 3 with fraction f/4.  A
% defective found at any sampling
% level returns the plan to 100%
% screening at once, as in CSP-1.
% The promotion number k is kept as
% its own parameter (standard k = i)
% and the number of levels L is kept
% general (standard L = 3; L = 1 is
% exactly CSP-1), so both prices can
% be measured.  Found defectives are
% replaced by good units.
%
% Renewal derivation.  With q = 1-p,
% a = q^i and b = q^k, the screening
% phase averages u = (1-a)/(p*a)
% produced units.  At sampling level
% j < L the inspected count until a
% defective or k conforming sampled
% units averages (1-b)/p, reached
% with probability b^(j-1), at
% fraction f/2^(j-1); at the last
% level the inspected count averages
% 1/p, reached with probability
% b^(L-1).  Hence the sampling phase
% averages
%   v = sum_{j<L} b^(j-1) (1-b)/(p f_j)
%       + b^(L-1)/(p f_L),
% and for the standard k = i, L = 3
% this is v = (1 + a + 2 a^2)/(p f).
% Exactly one defective is found per
% sampling phase and the inspected
% count there averages 1/p, so with
% Pa = v/(u+v) the sampling-basis
% fraction,
%   AFI(p) = (u + 1/p)/(u + v),
%   AOQ(p) = p (1 - AFI(p)).
% The witness re-derives both from
% the stationary distribution of the
% (i + 2k + 1)-state Markov chain
% (screening counts, k level-1 and
% k level-2 promotion counts, level
% 3).  Against CSP-1 with the same
% i and f, the reduced levels lengthen
% sampling, so AFI falls and AOQ and
% the AOQL rise: the same outgoing
% cap must be rebought with a larger
% clearance number, and the question
% of the step is whether the burden
% saved at good quality pays for it.
%
% Design points as in steps 909, 913
% and 917, so the four plans are
% comparable: good quality p1 = 0.005
% with burden cap AFI(p1) <= 0.20 and
% outgoing cap AOQL <= 0.01, f on
% the standard ladder 1/2, 1/3, 1/4,
% 1/5, 1/10, 1/20, 1/50, k = i,
% L = 3, i the smallest value meeting
% the AOQL cap at that f, and among
% f meeting the burden cap the design
% minimises i (fastest clearance).
%
% Parts: (A) ladder over i = k and f.
% (B) curves: designed CSP-T against
% the CSP-1 design of step 909
% (i = 110, f = 0.1), the CSP-2
% design of step 913 (i = k = 146,
% f = 0.1), the CSP-3 design of
% step 917 (i = k = 143, f = 0.1) and
% CSP-T with the CSP-1 numbers, which
% isolates the level reduction.
% (C) design per f and the chosen
% plans; kind 9 denotes CSP-T.
% (D) sensitivity in the AOQL cap, in
% the burden cap, in the promotion
% ratio k/i at f = 0.1 and in the
% number of levels at f = 0.1.
% (E) level sweep at fixed i = 110,
% f = 0.1.  (F) cycle dynamics of
% the designed plan.  (G) regime
% heterogeneity (long blocks,
% quasi-static) against CSP-3, and
% level reach of the designed plan.
% (H) imperfect inspection and
% finite-horizon start-up from 100%.
%
% Output is numbers only, in the order
% the witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.005; afimax = 0.20; aoqlcap = 0.01;
hdr = [p1 afimax aoqlcap 3 0.02 0.05];
for j = 1:6, k = k + 1; V(k) = hdr(j); end

% ---------- (A) ladder, k = i, L = 3 ----------
cls = [40 46 75 110 150];
fs = [0.5 0.25 0.1 0.05];
for a = 1:5
    for b = 1:4
        cl = cls(a); f = fs(b);
        r = aoqlT(cl, f, cl, 3);
        row = [cl f afiT(cl, f, p1, cl, 3) ...
               aoqT(cl, f, p1, cl, 3) ...
               afiT(cl, f, 0.02, cl, 3) ...
               aoqT(cl, f, 0.02, cl, 3) ...
               afiT(cl, f, 0.05, cl, 3) r(1) r(2)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) curves ----------
% Designed in (C): CSP-T i = k = 46,
% f = 0.5.  Step 909 CSP-1: i = 110,
% f = 0.1.  Step 913 CSP-2: i = k =
% 146, f = 0.1.  Step 917 CSP-3:
% i = k = 143, m = 4, f = 0.1.  CSP-T
% with the CSP-1 numbers isolates the
% level reduction.
ps = [0.001 0.002 0.005 0.01 0.015 0.02 ...
      0.03 0.05 0.08 0.10 0.15 0.20];
for a = 1:12
    p = ps(a);
    row = [p afiT(46, 0.5, p, 46, 3) ...
           aoqT(46, 0.5, p, 46, 3) ...
           afi1(110, 0.1, p) aoq1(110, 0.1, p) ...
           afi2(146, 146, 0.1, p) ...
           aoq2(146, 146, 0.1, p) ...
           afi3(143, 143, 0.1, p) ...
           aoq3(143, 143, 0.1, p) ...
           afiT(110, 0.1, p, 110, 3) ...
           aoqT(110, 0.1, p, 110, 3)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design, k = i, L = 3 ----------
fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
for a = 1:7
    f = fstd(a);
    d = design_f(f, aoqlcap);
    feas = 0;
    if afiT(d(1), f, p1, d(1), 3) <= afimax
        feas = 1;
    end
    row = [f d(1) d(3) afiT(d(1), f, p1, d(1), 3) ...
           afiT(d(1), f, 0.02, d(1), 3) feas];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% chosen CSP-T, CSP-1 of step 909,
% CSP-2 of step 913, CSP-3 of step
% 917, CSP-T at f = 0.1
% row: [kind f i k aoql pstar afi(p1)
%       afi(0.02) afi(0.05) aoq(p1)
%       aoq(0.02)], kind 9 = CSP-T
r = aoqlT(46, 0.5, 46, 3);
row = [9 0.5 46 46 r(2) r(1) ...
       afiT(46, 0.5, p1, 46, 3) ...
       afiT(46, 0.5, 0.02, 46, 3) ...
       afiT(46, 0.5, 0.05, 46, 3) ...
       aoqT(46, 0.5, p1, 46, 3) ...
       aoqT(46, 0.5, 0.02, 46, 3)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoql1(110, 0.1);
row = [1 0.1 110 0 r(2) r(1) ...
       afi1(110, 0.1, p1) afi1(110, 0.1, 0.02) ...
       afi1(110, 0.1, 0.05) aoq1(110, 0.1, p1) ...
       aoq1(110, 0.1, 0.02)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoql2(146, 146, 0.1);
row = [2 0.1 146 146 r(2) r(1) ...
       afi2(146, 146, 0.1, p1) ...
       afi2(146, 146, 0.1, 0.02) ...
       afi2(146, 146, 0.1, 0.05) ...
       aoq2(146, 146, 0.1, p1) ...
       aoq2(146, 146, 0.1, 0.02)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoql3(143, 143, 0.1);
row = [3 0.1 143 143 r(2) r(1) ...
       afi3(143, 143, 0.1, p1) ...
       afi3(143, 143, 0.1, 0.02) ...
       afi3(143, 143, 0.1, 0.05) ...
       aoq3(143, 143, 0.1, p1) ...
       aoq3(143, 143, 0.1, 0.02)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoqlT(118, 0.1, 118, 3);
row = [9 0.1 118 118 r(2) r(1) ...
       afiT(118, 0.1, p1, 118, 3) ...
       afiT(118, 0.1, 0.02, 118, 3) ...
       afiT(118, 0.1, 0.05, 118, 3) ...
       aoqT(118, 0.1, p1, 118, 3) ...
       aoqT(118, 0.1, 0.02, 118, 3)];
for j = 1:11, k = k + 1; V(k) = row(j); end

% ---------- (D) sensitivity ----------
caps = [0.005 0.0075 0.01 0.015 0.02];
for a = 1:5
    d = design_best(caps(a), afimax, p1);
    row = [caps(a) d(1) d(2) d(3) d(4) ...
           afiT(d(2), d(1), 0.02, d(2), 3)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
bmax = [0.05 0.10 0.15 0.20 0.35];
for a = 1:5
    d = design_best(aoqlcap, bmax(a), p1);
    row = [bmax(a) d(1) d(2) d(3) d(4)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% promotion ratio k/i at f = 0.1,
% L = 3: smallest i meeting the AOQL
% cap, k = round(ratio*i)
ratios = [0.25 0.5 0.75 1 1.5 2];
for a = 1:6
    d = design_ratio(ratios(a), aoqlcap);
    row = [ratios(a) d(1) d(2) d(3) ...
           afiT(d(1), 0.1, p1, d(2), 3) ...
           afiT(d(1), 0.1, 0.02, d(2), 3)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% number of levels L at f = 0.1,
% k = i: smallest i meeting the cap;
% L = 1 is CSP-1
for lv = 1:5
    d = design_levels(lv, aoqlcap);
    row = [lv d(1) d(2) ...
           afiT(d(1), 0.1, p1, d(1), lv) ...
           afiT(d(1), 0.1, 0.02, d(1), lv)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (E) level sweep ----------
% fixed i = k = 110, f = 0.1 (the
% CSP-1 numbers): what each added
% level buys and costs
for lv = 1:6
    r = aoqlT(110, 0.1, 110, lv);
    row = [lv r(2) r(1) ...
           afiT(110, 0.1, p1, 110, lv) ...
           afiT(110, 0.1, 0.02, 110, lv) ...
           aoqT(110, 0.1, 0.02, 110, lv)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (F) cycle dynamics ----------
% Designed plan i = k = 46, f = 0.5.
% Level times are the reached-
% weighted means of the header:
% t1 = (1-a)/(p f), t2 = a (1-a)/
% (p f/2), t3 = a^2/(p f/4), a = q^i.
ps = [0.005 0.01 0.02 0.05];
for a1 = 1:4
    p = ps(a1); cl = 46; f = 0.5; q = 1 - p;
    aa = q^cl;
    t100 = (1 - aa)/(p*aa);
    t1 = (1 - aa)/(p*f);
    t2 = aa*(1 - aa)/(p*f/2);
    t3 = aa^2/(p*f/4);
    cyc = t100 + t1 + t2 + t3;
    row = [p t100 t1 t2 t3 cyc ...
           afiT(cl, f, p, cl, 3) ...
           aoqT(cl, f, p, cl, 3) ...
           cyc*aoqT(cl, f, p, cl, 3) ...
           t100 + 1/p aa aa aa^2];
    for j = 1:13, k = k + 1; V(k) = row(j); end
end

% ---------- (G) regime heterogeneity ----------
% Long blocks: fraction w at p_bad,
% the rest at p_good = 0.002; blocks
% long against the cycle, so the
% plan is quasi-static in each.  Last
% two columns: the CSP-3 design of
% step 917 under the same blocks.
pbads = [0.03 0.05 0.10];
ws = [0.05 0.10 0.20];
for a = 1:3
    for b = 1:3
        pb = pbads(a); w = ws(b); pg = 0.002;
        mu = (1 - w)*pg + w*pb;
        eafi = (1 - w)*afiT(46, 0.5, pg, 46, 3) ...
               + w*afiT(46, 0.5, pb, 46, 3);
        eaoq = (1 - w)*aoqT(46, 0.5, pg, 46, 3) ...
               + w*aoqT(46, 0.5, pb, 46, 3);
        eafi3 = (1 - w)*afi3(143, 143, 0.1, pg) ...
                + w*afi3(143, 143, 0.1, pb);
        eaoq3 = (1 - w)*aoq3(143, 143, 0.1, pg) ...
                + w*aoq3(143, 143, 0.1, pb);
        row = [pb w mu eafi eaoq ...
               afiT(46, 0.5, mu, 46, 3) ...
               aoqT(46, 0.5, mu, 46, 3) ...
               afiT(46, 0.5, pb, 46, 3) ...
               eafi3 eaoq3];
        for j = 1:10, k = k + 1; V(k) = row(j); end
    end
end
% level reach of the designed plan:
% P(reach level 2) = q^i, P(reach
% level 3) = q^(2i), and the
% effective sampling fraction inside
% the sampling phase, (1/p)/v
ps = [0.005 0.02 0.05 0.10 0.20];
for a = 1:5
    p = ps(a); q = 1 - p; aa = q^46;
    row = [p aa aa^2 ...
           (1/p)/v_of(46, 0.5, p, 46, 3) ...
           afiT(46, 0.5, p, 46, 3)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (H) imperfect inspection ----------
% A defective under inspection is
% missed with probability e and then
% counts as good toward clearance and
% toward promotion, and escapes.
% Detected-defective probability
% pd = p(1-e), apparent-good
% qa = 1 - pd; the renewal means are
% evaluated at (qa, pd), the inspected
% count in sampling averages 1/pd,
% and escapes are the missed
% defectives in screening plus the
% undetected defectives in sampling.
ps = [0.005 0.02];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        row = [p e afi_imp(46, 0.5, p, e) ...
               aoq_imp(46, 0.5, p, e)];
        for j = 1:4, k = k + 1; V(k) = row(j); end
    end
end
% finite-horizon start-up from 100%:
% mean inspected and escaping
% fractions over the first M units,
% and P(not screening) after M units,
% by exact state recursion.
Ms = [200 500 2000 5000];
for a = 1:2
    for b = 1:4
        p = ps(a); M = Ms(b);
        r = startup(46, 0.5, p, M);
        row = [p M r(1) r(2) r(3)];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function y = u_of(cl, p)
    a = (1 - p)^cl;
    y = (1 - a)/(p*a);
end

function y = v_of(cl, f, p, kk, lv)
    b = (1 - p)^kk;
    y = 0;
    if lv > 1
        for j = 1:lv - 1
            y = y + b^(j - 1)*(1 - b) ...
                /(p*f/2^(j - 1));
        end
    end
    y = y + b^(lv - 1)/(p*f/2^(lv - 1));
end

function y = afiT(cl, f, p, kk, lv)
    u = u_of(cl, p);
    v = v_of(cl, f, p, kk, lv);
    y = (u + 1/p)/(u + v);
end

function y = aoqT(cl, f, p, kk, lv)
    y = p*(1 - afiT(cl, f, p, kk, lv));
end

function y = afi1(cl, f, p)
    y = f/(f + (1 - f)*(1 - p)^cl);
end

function y = aoq1(cl, f, p)
    y = p*(1 - afi1(cl, f, p));
end

function y = afi2(i1, i2, f, p)
    q = 1 - p;
    pa = q^i1*(2 - q^i2) / ...
        (f*(1 - q^i1)*(1 - q^i2) ...
         + q^i1*(2 - q^i2));
    y = 1 - (1 - f)*pa;
end

function y = aoq2(i1, i2, f, p)
    y = p*(1 - afi2(i1, i2, f, p));
end

function y = afi3(cl, kk, f, p)
    q = 1 - p;
    num = q^cl*(1 + q^4 - q^(kk + 4));
    pa = num / (f*(1 - q^cl)*(1 - q^(kk + 4)) ...
                + num + 4*f*p*q^cl);
    y = 1 - (1 - f)*pa;
end

function y = aoq3(cl, kk, f, p)
    y = p*(1 - afi3(cl, kk, f, p));
end

function r = aoqlT(cl, f, kk, lv)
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
        if aoqT(cl, f, c, kk, lv) ...
                < aoqT(cl, f, d, kk, lv)
            a = c;
        else
            b = d;
        end
        c = b - gr*(b - a);
        d = a + gr*(b - a);
    end
    pstar = (a + b)/2;
    r = [pstar aoqT(cl, f, pstar, kk, lv)];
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

function r = aoql2(i1, i2, f)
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

function r = aoql3(cl, kk, f)
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    for t = 1:80
        if aoq3(cl, kk, f, c) < aoq3(cl, kk, f, d)
            a = c;
        else
            b = d;
        end
        c = b - gr*(b - a);
        d = a + gr*(b - a);
    end
    pstar = (a + b)/2;
    r = [pstar aoq3(cl, kk, f, pstar)];
end

function r = design_f(f, cap)
    % Smallest clearance i = k in
    % 1..900 with AOQL <= cap at
    % L = 3, by bisection (AOQL
    % decreases in i).
    % r = [i pstar aoql].
    lo = 1; hi = 900;
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoqlT(mid, f, mid, 3);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoqlT(lo, f, lo, 3);
    r = [lo rr(1) rr(2)];
end

function r = design_best(cap, afimax, p1)
    % Over the standard f ladder,
    % k = i, L = 3: smallest i meeting
    % the AOQL cap at each f, keep
    % those with AFI(p1) <= afimax,
    % minimise i.
    % r = [f i aoql afi(p1)], zeros if
    % none.
    fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
    r = [0 0 0 0];
    besti = 100000;
    for a = 1:7
        f = fstd(a);
        d = design_f(f, cap);
        af = afiT(d(1), f, p1, d(1), 3);
        if af <= afimax && d(1) < besti
            besti = d(1);
            r = [f d(1) d(3) af];
        end
    end
end

function r = design_ratio(ratio, cap)
    % f = 0.1, L = 3, k = round(ratio*i):
    % smallest i in 1..400 meeting the
    % AOQL cap, by bisection.
    % r = [i k aoql].
    lo = 1; hi = 400;
    while lo < hi
        mid = floor((lo + hi)/2);
        w = round(ratio*mid);
        if w < 1, w = 1; end
        rr = aoqlT(mid, 0.1, w, 3);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    w = round(ratio*lo);
    if w < 1, w = 1; end
    rr = aoqlT(lo, 0.1, w, 3);
    r = [lo w rr(2)];
end

function r = design_levels(lv, cap)
    % f = 0.1, k = i, lv levels:
    % smallest i in 1..400 meeting the
    % AOQL cap, by bisection.
    % r = [i aoql].
    lo = 1; hi = 400;
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoqlT(mid, 0.1, mid, lv);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoqlT(lo, 0.1, lo, lv);
    r = [lo rr(2)];
end

function y = afi_imp(cl, f, p, e)
    pd = p*(1 - e);
    qa = 1 - pd;
    a = qa^cl;
    u = (1 - a)/(pd*a);
    v = (1 + a + 2*a^2)/(pd*f);
    y = (u + 1/pd)/(u + v);
end

function y = aoq_imp(cl, f, p, e)
    pd = p*(1 - e);
    qa = 1 - pd;
    a = qa^cl;
    u = (1 - a)/(pd*a);
    v = (1 + a + 2*a^2)/(pd*f);
    y = (u*p*e + v*p - 1)/(u + v);
end

function r = startup(cl, f, p, M)
    % Exact recursion, k = cl, L = 3.
    % States 1..cl: screening with
    % 0..cl-1 consecutive good; states
    % cl+1..2cl: level 1 with 0..cl-1
    % inspected good since entry;
    % states 2cl+1..3cl: level 2 the
    % same; state 3cl+1: level 3.
    % Start at state 1.  r = [mean AFI,
    % mean AOQ, P(not screening)] over
    % / after the first M units.
    n = 3*cl + 1;
    pi = zeros(1, n);
    pi(1) = 1;
    insp = 0; esc = 0;
    for t = 1:M
        scr = sum(pi(1:cl));
        l1 = sum(pi(cl + 1:2*cl));
        l2 = sum(pi(2*cl + 1:3*cl));
        l3 = pi(n);
        insp = insp + scr + f*l1 ...
               + f/2*l2 + f/4*l3;
        esc = esc + p*((1 - f)*l1 ...
               + (1 - f/2)*l2 ...
               + (1 - f/4)*l3);
        nw = zeros(1, n);
        nw(1) = p*scr + f*p*l1 ...
                + f/2*p*l2 + f/4*p*l3;
        nw(2:cl) = (1 - p)*pi(1:cl - 1);
        nw(cl + 1) = (1 - p)*pi(cl) ...
                     + (1 - f)*pi(cl + 1);
        nw(cl + 2:2*cl) = (1 - f) ...
            *pi(cl + 2:2*cl) ...
            + f*(1 - p)*pi(cl + 1:2*cl - 1);
        nw(2*cl + 1) = f*(1 - p)*pi(2*cl) ...
                       + (1 - f/2)*pi(2*cl + 1);
        nw(2*cl + 2:3*cl) = (1 - f/2) ...
            *pi(2*cl + 2:3*cl) ...
            + f/2*(1 - p) ...
              *pi(2*cl + 1:3*cl - 1);
        nw(n) = f/2*(1 - p)*pi(3*cl) ...
                + (1 - f/4*p)*pi(n);
        pi = nw;
    end
    r = [insp/M esc/M 1 - sum(pi(1:cl))];
end
