% Multi-level continuous sampling plan
% MLP of Lieberman and Solomon (1955)
% (step 925): clearance number i,
% promotion number k = i, sampling
% levels f, f/2, f/4, AFI/AOQ curves,
% design under an AOQL cap and an
% inspection-burden cap, comparison
% with the CSP-1 plan of step 909 and
% the CSP-T plans of step 921,
% sensitivity in the promotion number
% and in the number of levels, cycle
% dynamics, regime heterogeneity and
% level occupancy, imperfect
% inspection and finite-horizon
% start-up.
%
% Attribution, verified against the
% literature: MLP is the multi-level
% plan of Lieberman and Solomon
% (1955).  It is NOT the tightened
% plan of step 921: Derman, Littauer
% and Solomon (1957) tightened MLP
% into MLP-T, whose three-level case
% with fractions f, f/2, f/4 is the
% CSP-T of Fordice (1972) in
% MIL-STD-1235C.  The difference is
% the demotion rule.  Procedure here:
% inspect 100% until i consecutive
% units are found conforming; then
% sample at level 1 with fraction f;
% when k consecutively sampled units
% at level j < L are conforming,
% drop to level j+1 with half the
% fraction; a defective found at
% level j before that reverts the
% plan only ONE level, to level
% j-1 (level 0 is 100% screening),
% where CSP-T reverts all the way to
% screening.  At the last level L
% sampling continues until a
% defective is found, which demotes
% to level L-1.  The promotion
% number k is kept as its own
% parameter (original k = i) and the
% number of levels L is kept general
% (L = 1 is exactly CSP-1, L = 3 is
% the case comparable with step 921),
% so both prices can be measured.
% Found defectives are replaced by
% good units.  Skip-lot SkSP-1 was
% already step 901, so it is not
% repeated here.
%
% Level-visit derivation.  An entry
% to sampling level j < L is a trial:
% with probability b = q^k the next
% k sampled units are conforming and
% the plan promotes, else a defective
% demotes it one level; the trial
% averages (1-b)/p inspected units,
% (1-b)/(p f_j) produced units at
% fraction f_j = f/2^(j-1).  The last
% level averages 1/p inspected,
% 1/(p f_L) produced, and then
% demotes.  Screening averages
% u = (1-a)/(p a) produced units,
% a = q^i, and then promotes for
% certain.  Visit counts of the
% level random walk obey detailed
% balance: with pi_0 = 1 screening
% visit, pi_1 = 1/(1-b),
% pi_j = (b/(1-b))^(j-1)/(1-b) for
% 1 <= j < L and pi_L = b pi_(L-1).
% Time weights are pi_j times the
% mean sojourn at level j, and
%   AFI(p) = sum_j w_j f_j / sum_j w_j
% with f_0 = 1, AOQ(p) = p(1-AFI(p)).
% The witness re-derives both from
% the stationary distribution of the
% (i + (L-1)k + 1)-state Markov chain
% (screening counts, k promotion
% counts at each of levels 1..L-1,
% last level), with one-level
% demotion transitions.  Against
% CSP-T with the same i and f, the
% one-level demotion keeps the plan
% in sampling longer, so AFI falls
% and AOQ and the AOQL rise: the
% same outgoing cap must be rebought
% with a larger clearance number, and
% the question of the step is what
% the forgiveness of MLP buys and
% what it costs.
%
% Design points as in steps 909, 913,
% 917 and 921, so the plans are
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
% (B) curves: designed MLP against
% the CSP-1 design of step 909
% (i = 110, f = 0.1), the CSP-T
% design of step 921 (i = k = 46,
% f = 0.5), the CSP-T plan at
% f = 0.1 (i = k = 118) and MLP with
% those same numbers, which isolates
% the one-level demotion.
% (C) design per f and the chosen
% plans; kind 10 denotes MLP, kind 9
% CSP-T, kind 1 CSP-1.
% (D) sensitivity in the AOQL cap, in
% the burden cap, in the promotion
% ratio k/i at f = 0.1 and in the
% number of levels at f = 0.1.
% (E) level sweep at fixed i = 110,
% f = 0.1.  (F) cycle dynamics of
% the designed plan: one cycle is
% entry to screening until the next
% entry to screening.  (G) regime
% heterogeneity (long blocks,
% quasi-static) against the CSP-T
% design of step 921, and level
% reach and occupancy of the
% designed plan.  (H) imperfect
% inspection and finite-horizon
% start-up from 100%.
%
% Output is numbers only, in the order
% the witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.005; afimax = 0.20; aoqlcap = 0.01;
hdr = [p1 afimax aoqlcap 3 0.02 0.05];
for j = 1:6, k = k + 1; V(k) = hdr(j); end

% ---------- (A) ladder, k = i, L = 3 ----------
cls = [46 59 75 118 150];
fs = [0.5 0.25 0.1 0.05];
for a = 1:5
    for b = 1:4
        cl = cls(a); f = fs(b);
        r = aoqlM(cl, f, cl, 3);
        row = [cl f afiM(cl, f, p1, cl, 3) ...
               aoqM(cl, f, p1, cl, 3) ...
               afiM(cl, f, 0.02, cl, 3) ...
               aoqM(cl, f, 0.02, cl, 3) ...
               afiM(cl, f, 0.05, cl, 3) r(1) r(2)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) curves ----------
% Designed in (C): MLP i = k = 59,
% f = 0.5.  Step 909 CSP-1: i = 110,
% f = 0.1.  Step 921 CSP-T design:
% i = k = 46, f = 0.5; CSP-T at
% f = 0.1: i = k = 118.  MLP with the
% CSP-T f = 0.1 numbers isolates the
% one-level demotion.
ps = [0.001 0.002 0.005 0.01 0.015 0.02 ...
      0.03 0.05 0.08 0.10 0.15 0.20];
for a = 1:12
    p = ps(a);
    row = [p afiM(59, 0.5, p, 59, 3) ...
           aoqM(59, 0.5, p, 59, 3) ...
           afi1(110, 0.1, p) aoq1(110, 0.1, p) ...
           afiT(46, 0.5, p, 46, 3) ...
           aoqT(46, 0.5, p, 46, 3) ...
           afiT(118, 0.1, p, 118, 3) ...
           aoqT(118, 0.1, p, 118, 3) ...
           afiM(118, 0.1, p, 118, 3) ...
           aoqM(118, 0.1, p, 118, 3)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design, k = i, L = 3 ----------
fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
for a = 1:7
    f = fstd(a);
    d = design_f(f, aoqlcap);
    feas = 0;
    if afiM(d(1), f, p1, d(1), 3) <= afimax
        feas = 1;
    end
    row = [f d(1) d(3) afiM(d(1), f, p1, d(1), 3) ...
           afiM(d(1), f, 0.02, d(1), 3) feas];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% chosen MLP, CSP-1 of step 909,
% CSP-T design of step 921, CSP-T at
% f = 0.1, MLP at f = 0.1
% row: [kind f i k aoql pstar afi(p1)
%       afi(0.02) afi(0.05) aoq(p1)
%       aoq(0.02)], kind 10 = MLP,
% kind 9 = CSP-T, kind 1 = CSP-1
r = aoqlM(59, 0.5, 59, 3);
row = [10 0.5 59 59 r(2) r(1) ...
       afiM(59, 0.5, p1, 59, 3) ...
       afiM(59, 0.5, 0.02, 59, 3) ...
       afiM(59, 0.5, 0.05, 59, 3) ...
       aoqM(59, 0.5, p1, 59, 3) ...
       aoqM(59, 0.5, 0.02, 59, 3)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoql1(110, 0.1);
row = [1 0.1 110 0 r(2) r(1) ...
       afi1(110, 0.1, p1) afi1(110, 0.1, 0.02) ...
       afi1(110, 0.1, 0.05) aoq1(110, 0.1, p1) ...
       aoq1(110, 0.1, 0.02)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoqlT(46, 0.5, 46, 3);
row = [9 0.5 46 46 r(2) r(1) ...
       afiT(46, 0.5, p1, 46, 3) ...
       afiT(46, 0.5, 0.02, 46, 3) ...
       afiT(46, 0.5, 0.05, 46, 3) ...
       aoqT(46, 0.5, p1, 46, 3) ...
       aoqT(46, 0.5, 0.02, 46, 3)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoqlT(118, 0.1, 118, 3);
row = [9 0.1 118 118 r(2) r(1) ...
       afiT(118, 0.1, p1, 118, 3) ...
       afiT(118, 0.1, 0.02, 118, 3) ...
       afiT(118, 0.1, 0.05, 118, 3) ...
       aoqT(118, 0.1, p1, 118, 3) ...
       aoqT(118, 0.1, 0.02, 118, 3)];
for j = 1:11, k = k + 1; V(k) = row(j); end
r = aoqlM(126, 0.1, 126, 3);
row = [10 0.1 126 126 r(2) r(1) ...
       afiM(126, 0.1, p1, 126, 3) ...
       afiM(126, 0.1, 0.02, 126, 3) ...
       afiM(126, 0.1, 0.05, 126, 3) ...
       aoqM(126, 0.1, p1, 126, 3) ...
       aoqM(126, 0.1, 0.02, 126, 3)];
for j = 1:11, k = k + 1; V(k) = row(j); end

% ---------- (D) sensitivity ----------
caps = [0.005 0.0075 0.01 0.015 0.02];
for a = 1:5
    d = design_best(caps(a), afimax, p1);
    row = [caps(a) d(1) d(2) d(3) d(4) ...
           afiM(d(2), d(1), 0.02, d(2), 3)];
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
           afiM(d(1), 0.1, p1, d(2), 3) ...
           afiM(d(1), 0.1, 0.02, d(2), 3)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% number of levels L at f = 0.1,
% k = i: smallest i meeting the cap;
% L = 1 is CSP-1
for lv = 1:5
    d = design_levels(lv, aoqlcap);
    row = [lv d(1) d(2) ...
           afiM(d(1), 0.1, p1, d(1), lv) ...
           afiM(d(1), 0.1, 0.02, d(1), lv)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (E) level sweep ----------
% fixed i = k = 110, f = 0.1 (the
% CSP-1 numbers): what each added
% level buys and costs under
% one-level demotion
for lv = 1:6
    r = aoqlM(110, 0.1, 110, lv);
    row = [lv r(2) r(1) ...
           afiM(110, 0.1, p1, 110, lv) ...
           afiM(110, 0.1, 0.02, 110, lv) ...
           aoqM(110, 0.1, 0.02, 110, lv)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (F) cycle dynamics ----------
% Designed plan i = k = 59, f = 0.5.
% One cycle: entry to screening
% until the next entry to screening.
% Level times are the visit-weighted
% means of the header, pi_0 = 1.
% reach2 = b, the probability an
% excursion promotes from level 1;
% reach3 is the gambler's-ruin
% probability of hitting level 3
% before screening from level 1,
% (1-rho)/(1-rho^3), rho = (1-b)/b.
ps = [0.005 0.01 0.02 0.05];
for a1 = 1:4
    p = ps(a1); cl = 59; f = 0.5; q = 1 - p;
    b = q^cl;
    tt = cycle_times(cl, f, p, cl, 3);
    cyc = tt(1) + tt(2) + tt(3) + tt(4);
    rho = (1 - b)/b;
    reach3 = (1 - rho)/(1 - rho^3);
    row = [p tt(1) tt(2) tt(3) tt(4) cyc ...
           afiM(cl, f, p, cl, 3) ...
           aoqM(cl, f, p, cl, 3) ...
           cyc*aoqM(cl, f, p, cl, 3) ...
           cyc*afiM(cl, f, p, cl, 3) ...
           b reach3];
    for j = 1:12, k = k + 1; V(k) = row(j); end
end

% ---------- (G) regime heterogeneity ----------
% Long blocks: fraction w at p_bad,
% the rest at p_good = 0.002; blocks
% long against the cycle, so the
% plan is quasi-static in each.  Last
% two columns: the CSP-T design of
% step 921 under the same blocks.
pbads = [0.03 0.05 0.10];
ws = [0.05 0.10 0.20];
for a = 1:3
    for b = 1:3
        pb = pbads(a); w = ws(b); pg = 0.002;
        mu = (1 - w)*pg + w*pb;
        eafi = (1 - w)*afiM(59, 0.5, pg, 59, 3) ...
               + w*afiM(59, 0.5, pb, 59, 3);
        eaoq = (1 - w)*aoqM(59, 0.5, pg, 59, 3) ...
               + w*aoqM(59, 0.5, pb, 59, 3);
        eafiT = (1 - w)*afiT(46, 0.5, pg, 46, 3) ...
                + w*afiT(46, 0.5, pb, 46, 3);
        eaoqT = (1 - w)*aoqT(46, 0.5, pg, 46, 3) ...
                + w*aoqT(46, 0.5, pb, 46, 3);
        row = [pb w mu eafi eaoq ...
               afiM(59, 0.5, mu, 59, 3) ...
               aoqM(59, 0.5, mu, 59, 3) ...
               afiM(59, 0.5, pb, 59, 3) ...
               eafiT eaoqT];
        for j = 1:10, k = k + 1; V(k) = row(j); end
    end
end
% level reach and occupancy of the
% designed plan: reach2 = b,
% reach3 as in (F), effective
% sampling fraction inside the
% sampling phase, and the steady
% time fractions at screening and
% levels 1..3
ps = [0.005 0.02 0.05 0.10 0.20];
for a = 1:5
    p = ps(a); q = 1 - p; b = q^59;
    tt = cycle_times(59, 0.5, p, 59, 3);
    cyc = tt(1) + tt(2) + tt(3) + tt(4);
    rho = (1 - b)/b;
    reach3 = (1 - rho)/(1 - rho^3);
    eff = (tt(2)*0.5 + tt(3)*0.25 ...
           + tt(4)*0.125) ...
          /(tt(2) + tt(3) + tt(4));
    row = [p b reach3 eff tt(1)/cyc ...
           tt(2)/cyc tt(3)/cyc tt(4)/cyc ...
           afiM(59, 0.5, p, 59, 3)];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end

% ---------- (H) imperfect inspection ----------
% A defective under inspection is
% missed with probability e and then
% counts as good toward clearance and
% toward promotion, and escapes.
% Detected-defective probability
% pd = p(1-e): the inspection
% fraction is the perfect-inspection
% AFI at pd, and escapes are the
% undetected defectives plus the
% missed inspected ones,
% AOQ = p(1 - AFI(1-e)).
ps = [0.005 0.02];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        row = [p e afi_imp(59, 0.5, p, e) ...
               aoq_imp(59, 0.5, p, e)];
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
        r = startup(59, 0.5, p, M);
        row = [p M r(1) r(2) r(3)];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function tt = cycle_times(cl, f, p, kk, lv)
    % Expected produced units at
    % screening and levels 1..lv per
    % screening entry (pi_0 = 1), for
    % lv >= 2; entry [1] screening,
    % entry [j+1] level j.
    q = 1 - p;
    a = q^cl;
    b = q^kk;
    tt = zeros(1, lv + 1);
    tt(1) = (1 - a)/(p*a);
    for j = 1:lv - 1
        pij = (b/(1 - b))^(j - 1)/(1 - b);
        tt(j + 1) = pij*(1 - b)/(p*f/2^(j - 1));
    end
    piL = b*(b/(1 - b))^(lv - 2)/(1 - b);
    tt(lv + 1) = piL/(p*f/2^(lv - 1));
end

function y = afiM(cl, f, p, kk, lv)
    if lv == 1
        y = f/(f + (1 - f)*(1 - p)^cl);
    else
        tt = cycle_times(cl, f, p, kk, lv);
        num = tt(1);
        den = tt(1);
        for j = 1:lv
            num = num + tt(j + 1)*f/2^(j - 1);
            den = den + tt(j + 1);
        end
        y = num/den;
    end
end

function y = aoqM(cl, f, p, kk, lv)
    y = p*(1 - afiM(cl, f, p, kk, lv));
end

function y = afi1(cl, f, p)
    y = f/(f + (1 - f)*(1 - p)^cl);
end

function y = aoq1(cl, f, p)
    y = p*(1 - afi1(cl, f, p));
end

function y = afiT(cl, f, p, kk, lv)
    % CSP-T of step 921 (tightened:
    % defective at any level returns
    % to screening), renewal form.
    q = 1 - p;
    a = q^cl;
    b = q^kk;
    u = (1 - a)/(p*a);
    v = 0;
    if lv > 1
        for j = 1:lv - 1
            v = v + b^(j - 1)*(1 - b) ...
                /(p*f/2^(j - 1));
        end
    end
    v = v + b^(lv - 1)/(p*f/2^(lv - 1));
    y = (u + 1/p)/(u + v);
end

function y = aoqT(cl, f, p, kk, lv)
    y = p*(1 - afiT(cl, f, p, kk, lv));
end

function r = aoqlM(cl, f, kk, lv)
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
        if aoqM(cl, f, c, kk, lv) ...
                < aoqM(cl, f, d, kk, lv)
            a = c;
        else
            b = d;
        end
        c = b - gr*(b - a);
        d = a + gr*(b - a);
    end
    pstar = (a + b)/2;
    r = [pstar aoqM(cl, f, pstar, kk, lv)];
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

function r = aoqlT(cl, f, kk, lv)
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

function r = design_f(f, cap)
    % Smallest clearance i = k in
    % 1..900 with AOQL <= cap at
    % L = 3, by bisection (AOQL
    % decreases in i).
    % r = [i pstar aoql].
    lo = 1; hi = 900;
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoqlM(mid, f, mid, 3);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoqlM(lo, f, lo, 3);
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
        af = afiM(d(1), f, p1, d(1), 3);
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
        rr = aoqlM(mid, 0.1, w, 3);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    w = round(ratio*lo);
    if w < 1, w = 1; end
    rr = aoqlM(lo, 0.1, w, 3);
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
        rr = aoqlM(mid, 0.1, mid, lv);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoqlM(lo, 0.1, lo, lv);
    r = [lo rr(2)];
end

function y = afi_imp(cl, f, p, e)
    y = afiM(cl, f, p*(1 - e), cl, 3);
end

function y = aoq_imp(cl, f, p, e)
    y = p*(1 - afi_imp(cl, f, p, e)*(1 - e));
end

function r = startup(cl, f, p, M)
    % Exact recursion, k = cl, L = 3,
    % one-level demotion.  States
    % 1..cl: screening with 0..cl-1
    % consecutive good; states
    % cl+1..2cl: level 1 with 0..cl-1
    % inspected good since entry;
    % states 2cl+1..3cl: level 2 the
    % same; state 3cl+1: level 3.
    % A defective at level 1 returns
    % to screening, at level 2 to
    % level 1 count 0, at level 3 to
    % level 2 count 0.  Start at state
    % 1.  r = [mean AFI, mean AOQ,
    % P(not screening)] over / after
    % the first M units.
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
        nw(1) = p*scr + f*p*l1;
        nw(2:cl) = (1 - p)*pi(1:cl - 1);
        nw(cl + 1) = (1 - p)*pi(cl) ...
                     + (1 - f)*pi(cl + 1) ...
                     + f/2*p*l2;
        nw(cl + 2:2*cl) = (1 - f) ...
            *pi(cl + 2:2*cl) ...
            + f*(1 - p)*pi(cl + 1:2*cl - 1);
        nw(2*cl + 1) = f*(1 - p)*pi(2*cl) ...
                       + (1 - f/2)*pi(2*cl + 1) ...
                       + f/4*p*l3;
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
