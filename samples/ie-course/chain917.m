% Dodge continuous sampling plan CSP-3
% (step 917): clearance number i, defect
% window k, burst length m = 4, sampling
% fraction f, AFI/AOQ curves, design under
% an AOQL cap and an inspection-burden cap,
% comparison with the CSP-1 plan of step 909
% and the CSP-2 plan of step 913, sensitivity
% in the window and in the burst, cycle
% dynamics, regime heterogeneity and surge
% catch, imperfect inspection and
% finite-horizon start-up.
%
% CSP-2 (chain913.m) tolerates a first
% defective found under sampling and returns
% to 100% inspection only if a second
% defective is found within the next k
% inspected (sample) units.  Dodge and
% Torrey (1951) proposed CSP-3 as the same
% plan with one addition, against surges of
% spotty quality: when a defective is found
% under sampling, the next m = 4 units are
% all inspected (the burst is completed as a
% batch, as in the Dodge-Torrey formula);
% if any of the four is defective the plan
% returns to 100% until i consecutive good
% units clear it, and if all four are good
% sampling continues under the CSP-2 rule,
% so a second defective within the next k
% inspected sample units still returns the
% plan to 100%.  The standard choices are
% k = i and m = 4; here k and m are kept as
% their own parameters so their prices can
% be measured.  Found defectives are replaced
% by good units.  Parameters (i, k, m, f),
% f = 1/n.
%
% With q = 1-p, the long-run fraction of
% units produced on a sampling basis (clean
% sampling plus alert sampling; screening
% and burst units are inspected for sure),
% from the Dodge-Torrey AOQ expression for
% CSP-3, is
%   Pa(p) = q^i (1 + q^m - q^(k+m)) /
%     ( f (1 - q^i)(1 - q^(k+m))
%       + q^i (1 + q^m - q^(k+m))
%       + m f p q^i ).
% The last denominator term is the burst:
% m fully inspected units per tolerated
% defective.  At m = 0 the expression is
% exactly the CSP-2 Pa of step 913.  Units
% on a sampling basis are inspected with
% probability f and all other units always,
% and defectives escape only uninspected on
% a sampling basis, so
%   AFI(p) = 1 - (1-f) Pa(p),
%   AOQ(p) = p (1-f) Pa(p) = p (1 - AFI(p)).
% The witness re-derives both from the
% stationary distribution of the
% (i + 1 + 2m + k)-state Markov chain
% (screening counts, clean sampling, burst
% states with and without a defective seen,
% and k alert states).  The burst lowers
% AOQ and the AOQL against CSP-2 with the
% same i, k and f, and raises AFI: under
% constant p the gain is small, because a
% burst of four catches a second defective
% with probability only 1 - q^4; its real
% purchase is against clustered, spotty
% quality, which sections (E) and (G)
% measure.
%
% Design points as in steps 909 and 913, so
% the three plans are comparable: good
% quality p1 = 0.005 with burden cap
% AFI(p1) <= 0.20 and outgoing cap
% AOQL <= 0.01, f on the standard ladder
% 1/2, 1/3, 1/4, 1/5, 1/10, 1/20, 1/50,
% k = i, m = 4, i the smallest value meeting
% the AOQL cap at that f, and among f
% meeting the burden cap the design
% minimises i (fastest clearance).
%
% Parts: (A) ladder over i = k and f.
% (B) curves: designed CSP-3 against the
% CSP-1 design of step 909 (i = 110, f = 0.1),
% the CSP-2 design of step 913 (i = k = 146,
% f = 0.1) and CSP-3 with those CSP-2
% numbers.  (C) design per f, the chosen
% plan, the CSP-1 and CSP-2 designs and the
% f = 1/4 CSP-3.  (D) sensitivity in the
% AOQL cap, in the burden cap, in the window
% ratio k/i and in the burst length m, both
% at f = 0.1.  (E) burst sweep at fixed
% i = k = 146, f = 0.1.  (F) cycle dynamics
% of the designed plan.  (G) regime
% heterogeneity (long blocks, quasi-static)
% against CSP-2, and surge catch after a
% first defective.  (H) imperfect inspection
% and finite-horizon start-up from 100%.
%
% Output is numbers only, in the order the
% witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.005; afimax = 0.20; aoqlcap = 0.01;
hdr = [p1 afimax aoqlcap 4 0.02 0.05];
for j = 1:6, k = k + 1; V(k) = hdr(j); end

% ---------- (A) ladder, k = i, m = 4 ----------
cls = [50 75 110 143 180];
fs = [0.5 0.25 0.1 0.05];
for a = 1:5
    for b = 1:4
        cl = cls(a); f = fs(b);
        r = aoql3(cl, cl, f, 4);
        row = [cl f afi3(cl, cl, f, p1, 4) ...
               aoq3(cl, cl, f, p1, 4) ...
               afi3(cl, cl, f, 0.02, 4) ...
               aoq3(cl, cl, f, 0.02, 4) ...
               afi3(cl, cl, f, 0.05, 4) r(1) r(2)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) curves ----------
% Designed in (C): CSP-3 i = k = 143, f = 0.1.
% Step 909 CSP-1: i = 110, f = 0.1.  Step 913
% CSP-2: i = k = 146, f = 0.1; CSP-3 with
% those same numbers isolates the burst.
ps = [0.001 0.002 0.005 0.01 0.015 0.02 ...
      0.03 0.05 0.08 0.10 0.15 0.20];
for a = 1:12
    p = ps(a);
    row = [p afi3(143, 143, 0.1, p, 4) ...
           aoq3(143, 143, 0.1, p, 4) ...
           afi1(110, 0.1, p) aoq1(110, 0.1, p) ...
           afi2(146, 146, 0.1, p) ...
           aoq2(146, 146, 0.1, p) ...
           afi3(146, 146, 0.1, p, 4) ...
           aoq3(146, 146, 0.1, p, 4)];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design, k = i, m = 4 ----------
fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
for a = 1:7
    f = fstd(a);
    d = design_f(f, aoqlcap);
    feas = 0;
    if afi3(d(1), d(1), f, p1, 4) <= afimax
        feas = 1;
    end
    row = [f d(1) d(3) afi3(d(1), d(1), f, p1, 4) ...
           afi3(d(1), d(1), f, 0.02, 4) feas];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% chosen CSP-3, CSP-1 of step 909, CSP-2 of
% step 913, f = 1/4 CSP-3
% row: [kind f i k aoql pstar afi(p1)
%       afi(0.02) afi(0.05) aoq(p1) aoq(0.02)]
r = aoql3(143, 143, 0.1, 4);
row = [3 0.1 143 143 r(2) r(1) ...
       afi3(143, 143, 0.1, p1, 4) ...
       afi3(143, 143, 0.1, 0.02, 4) ...
       afi3(143, 143, 0.1, 0.05, 4) ...
       aoq3(143, 143, 0.1, p1, 4) ...
       aoq3(143, 143, 0.1, 0.02, 4)];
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
r = aoql3(83, 83, 0.25, 4);
row = [3 0.25 83 83 r(2) r(1) ...
       afi3(83, 83, 0.25, p1, 4) ...
       afi3(83, 83, 0.25, 0.02, 4) ...
       afi3(83, 83, 0.25, 0.05, 4) ...
       aoq3(83, 83, 0.25, p1, 4) ...
       aoq3(83, 83, 0.25, 0.02, 4)];
for j = 1:11, k = k + 1; V(k) = row(j); end

% ---------- (D) sensitivity ----------
caps = [0.005 0.0075 0.01 0.015 0.02];
for a = 1:5
    d = design_best(caps(a), afimax, p1);
    row = [caps(a) d(1) d(2) d(3) d(4) ...
           afi3(d(2), d(2), d(1), 0.02, 4)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
bmax = [0.10 0.15 0.20 0.35];
for a = 1:4
    d = design_best(aoqlcap, bmax(a), p1);
    row = [bmax(a) d(1) d(2) d(3) d(4)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% window ratio k/i at f = 0.1, m = 4:
% smallest i meeting the AOQL cap,
% k = round(ratio*i)
ratios = [0.25 0.5 0.75 1 1.5 2];
for a = 1:6
    d = design_ratio(ratios(a), aoqlcap);
    row = [ratios(a) d(1) d(2) d(3) ...
           afi3(d(1), d(2), 0.1, p1, 4) ...
           afi3(d(1), d(2), 0.1, 0.02, 4)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% burst length m at f = 0.1, k = i: smallest
% i meeting the AOQL cap; m = 0 is CSP-2
ms = [0 1 2 4 8 12];
for a = 1:6
    d = design_m(ms(a), aoqlcap);
    row = [ms(a) d(1) d(2) ...
           afi3(d(1), d(1), 0.1, p1, ms(a)) ...
           afi3(d(1), d(1), 0.1, 0.02, ms(a))];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (E) burst sweep, i=k=146 f=0.1 ----------
ms = [0 1 2 3 4 6 8 12 20];
for a = 1:9
    mm = ms(a);
    r = aoql3(146, 146, 0.1, mm);
    row = [mm r(2) r(1) afi3(146, 146, 0.1, p1, mm) ...
           afi3(146, 146, 0.1, 0.02, mm) ...
           aoq3(146, 146, 0.1, 0.02, mm)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (F) cycle dynamics, design ----------
% Screening mean is the run-waiting time.
% A tolerated-defective episode ends the
% sampling phase with probability
% r = 1 - q^(k+4) (defective in the burst,
% or second defective in the window), so
% episodes per cycle average 1/r; clean time
% per episode averages 1/(f p), burst time
% is exactly 4, and alert time, entered with
% probability q^4, averages (1 - q^k)/(f p).
ps = [0.005 0.01 0.02 0.05];
for a = 1:4
    p = ps(a); cl = 143; f = 0.1; q = 1 - p;
    t100 = (1 - q^cl)/(p*q^cl);
    rr = 1 - q^(cl + 4);
    tc = 1/(rr*f*p);
    tb = 4/rr;
    ta = q^4*(1 - q^cl)/(rr*f*p);
    cyc = t100 + tc + tb + ta;
    row = [p t100 tc tb ta cyc ...
           afi3(cl, cl, f, p, 4) ...
           aoq3(cl, cl, f, p, 4) ...
           cyc*aoq3(cl, cl, f, p, 4) ...
           t100 + tb + f*(tc + ta) q^cl];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (G) regime heterogeneity ----------
% Long blocks: fraction w at p_bad, the rest
% at p_good = 0.002; blocks long against the
% cycle, so the plan is quasi-static in each.
% Last two columns: the CSP-2 design of step
% 913 under the same blocks.
pbads = [0.03 0.05 0.10];
ws = [0.05 0.10 0.20];
for a = 1:3
    for b = 1:3
        pb = pbads(a); w = ws(b); pg = 0.002;
        mu = (1 - w)*pg + w*pb;
        eafi = (1 - w)*afi3(143, 143, 0.1, pg, 4) ...
               + w*afi3(143, 143, 0.1, pb, 4);
        eaoq = (1 - w)*aoq3(143, 143, 0.1, pg, 4) ...
               + w*aoq3(143, 143, 0.1, pb, 4);
        eafi2 = (1 - w)*afi2(146, 146, 0.1, pg) ...
                + w*afi2(146, 146, 0.1, pb);
        eaoq2 = (1 - w)*aoq2(146, 146, 0.1, pg) ...
                + w*aoq2(146, 146, 0.1, pb);
        row = [pb w mu eafi eaoq ...
               afi3(143, 143, 0.1, mu, 4) ...
               aoq3(143, 143, 0.1, mu, 4) ...
               afi3(143, 143, 0.1, pb, 4) ...
               eafi2 eaoq2];
        for j = 1:10, k = k + 1; V(k) = row(j); end
    end
end
% surge catch after a first defective, at the
% designed k = 143 (CSP-2 column: k = 146):
% P(defective in the burst), P(episode ends
% the sampling phase) under CSP-3 and CSP-2.
ps = [0.005 0.02 0.05 0.10 0.20];
for a = 1:5
    p = ps(a); q = 1 - p;
    row = [p 1 - q^4 1 - q^147 1 - q^146];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end

% ---------- (H) imperfect inspection ----------
% A defective under inspection is missed
% with probability e and then counts as good
% toward clearance, toward the burst and
% toward the window, and escapes.  Detected-
% defective probability pd = p(1-e), apparent-
% good qa = 1 - pd; Pa is evaluated at qa,
% and escapes add the missed defectives in
% screening and burst as well as sampling.
ps = [0.005 0.02];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        row = [p e afi_imp(143, 143, 0.1, p, e) ...
               aoq_imp(143, 143, 0.1, p, e)];
        for j = 1:4, k = k + 1; V(k) = row(j); end
    end
end
% finite-horizon start-up from 100%: mean
% inspected and escaping fractions over the
% first M units, and P(not screening) after
% M units, by exact state recursion.
Ms = [200 500 2000 5000];
for a = 1:2
    for b = 1:4
        p = ps(a); M = Ms(b);
        r = startup(143, 143, 0.1, p, M);
        row = [p M r(1) r(2) r(3)];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function y = pa3(cl, kk, f, p, mm)
    q = 1 - p;
    num = q^cl*(1 + q^mm - q^(kk + mm));
    y = num / (f*(1 - q^cl)*(1 - q^(kk + mm)) ...
               + num + mm*f*p*q^cl);
end

function y = afi3(cl, kk, f, p, mm)
    y = 1 - (1 - f)*pa3(cl, kk, f, p, mm);
end

function y = aoq3(cl, kk, f, p, mm)
    y = p*(1 - f)*pa3(cl, kk, f, p, mm);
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

function y = afi1(cl, f, p)
    y = f/(f + (1 - f)*(1 - p)^cl);
end

function y = aoq1(cl, f, p)
    y = p*(1 - afi1(cl, f, p));
end

function r = aoql3(cl, kk, f, mm)
    % AOQL by golden-section maximisation of
    % AOQ on p in [0, 0.25]; r = [pstar aoql].
    % The bracket stops at 0.25, not 0.5: at
    % large i both golden points near 0.5
    % underflow to AOQ = 0 and the search
    % walks to the wrong end.  AOQ is
    % unimodal (witness checks on a grid and
    % by scipy optimisation).
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    for t = 1:80
        if aoq3(cl, kk, f, c, mm) ...
                < aoq3(cl, kk, f, d, mm)
            a = c;
        else
            b = d;
        end
        c = b - gr*(b - a);
        d = a + gr*(b - a);
    end
    pstar = (a + b)/2;
    r = [pstar aoq3(cl, kk, f, pstar, mm)];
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
    % Smallest clearance i = k in 1..900 with
    % AOQL <= cap at m = 4, by bisection (AOQL
    % decreases in i).  r = [i pstar aoql].
    lo = 1; hi = 900;
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoql3(mid, mid, f, 4);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoql3(lo, lo, f, 4);
    r = [lo rr(1) rr(2)];
end

function r = design_best(cap, afimax, p1)
    % Over the standard f ladder, k = i, m = 4:
    % smallest i meeting the AOQL cap at each
    % f, keep those with AFI(p1) <= afimax,
    % minimise i.
    % r = [f i aoql afi(p1)], zeros if none.
    fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
    r = [0 0 0 0];
    besti = 100000;
    for a = 1:7
        f = fstd(a);
        d = design_f(f, cap);
        af = afi3(d(1), d(1), f, p1, 4);
        if af <= afimax && d(1) < besti
            besti = d(1);
            r = [f d(1) d(3) af];
        end
    end
end

function r = design_ratio(ratio, cap)
    % f = 0.1, m = 4, k = round(ratio*i):
    % smallest i in 1..400 meeting the AOQL
    % cap, by bisection.  r = [i k aoql].
    lo = 1; hi = 400;
    while lo < hi
        mid = floor((lo + hi)/2);
        w = round(ratio*mid);
        if w < 1, w = 1; end
        rr = aoql3(mid, w, 0.1, 4);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    w = round(ratio*lo);
    if w < 1, w = 1; end
    rr = aoql3(lo, w, 0.1, 4);
    r = [lo w rr(2)];
end

function r = design_m(mm, cap)
    % f = 0.1, k = i, burst length mm: smallest
    % i in 1..400 meeting the AOQL cap, by
    % bisection.  r = [i aoql].
    lo = 1; hi = 400;
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoql3(mid, mid, 0.1, mm);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoql3(lo, lo, 0.1, mm);
    r = [lo rr(2)];
end

function y = pa_imp(cl, kk, f, p, e)
    qa = 1 - p*(1 - e);
    num = qa^cl*(1 + qa^4 - qa^(kk + 4));
    y = num / (f*(1 - qa^cl)*(1 - qa^(kk + 4)) ...
               + num + 4*f*p*(1 - e)*qa^cl);
end

function y = afi_imp(cl, kk, f, p, e)
    y = 1 - (1 - f)*pa_imp(cl, kk, f, p, e);
end

function y = aoq_imp(cl, kk, f, p, e)
    pa = pa_imp(cl, kk, f, p, e);
    y = (1 - pa)*p*e ...
        + pa*p*((1 - f) + f*e);
end

function r = startup(cl, kk, f, p, M)
    % Exact recursion.  States 1..cl: screening
    % with 0..cl-1 consecutive good; state
    % cl+1: clean sampling; states cl+2..cl+5:
    % burst, 0..3 units done, none defective;
    % states cl+6..cl+9: burst, 0..3 units
    % done, a defective already seen (the batch
    % is completed, then screening); states
    % cl+10..cl+9+kk: alert, with 0..kk-1
    % inspected good sample units since the
    % tolerated defective.  Start at state 1.
    % r = [mean AFI, mean AOQ, P(not
    % screening)] over / after the first M
    % units.
    n = cl + 9 + kk;
    pi = zeros(1, n);
    pi(1) = 1;
    insp = 0; esc = 0;
    for t = 1:M
        scr = sum(pi(1:cl));
        burst = sum(pi(cl + 2:cl + 9));
        samp = 1 - scr - burst;
        insp = insp + scr + burst + f*samp;
        esc = esc + samp*(1 - f)*p;
        nw = zeros(1, n);
        alert = sum(pi(cl + 10:n));
        nw(1) = p*scr + p*pi(cl + 5) ...
            + pi(cl + 9) + f*p*alert;
        nw(2:cl) = (1 - p)*pi(1:cl - 1);
        nw(cl + 1) = (1 - p)*pi(cl) ...
            + (1 - f*p)*pi(cl + 1) ...
            + f*(1 - p)*pi(n);
        nw(cl + 2) = f*p*pi(cl + 1);
        nw(cl + 3:cl + 5) = (1 - p)*pi(cl + 2:cl + 4);
        nw(cl + 7:cl + 9) = pi(cl + 6:cl + 8) ...
            + p*pi(cl + 2:cl + 4);
        nw(cl + 10) = (1 - p)*pi(cl + 5) ...
            + (1 - f)*pi(cl + 10);
        nw(cl + 11:n) = (1 - f)*pi(cl + 11:n) ...
            + f*(1 - p)*pi(cl + 10:n - 1);
        pi = nw;
    end
    r = [insp/M esc/M 1 - sum(pi(1:cl))];
end
