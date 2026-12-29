% Continuous sampling plan CSP-R
% (step 937): the normal /
% tightened / reduced severity
% switching of MIL-STD-105D
% carried into continuous
% sampling.  Steps 909 to 933
% closed CSP-1, CSP-2, CSP-3,
% CSP-T, MLP, CSP-V and CSP-F;
% CSP-R is the remaining named
% scheme of Stephens (1979, "How
% to Perform Continuous
% Sampling", Vol. 2, ASQC),
% which lists nine types --
% CSP-1/2/3, CSP-A and CSP-F for
% fixed production intervals,
% CSP-M and CSP-T with multiple
% sampling fractions, CSP-V, and
% CSP-R, which "incorporates a
% normal-tightened-reduced
% feature similar to
% MIL-STD-105D".  CSP-A is a
% fixed-interval scheme of the
% CSP-F family closed at step
% 933 and CSP-M is the
% multiple-fraction family of
% CSP-T/MLP closed at steps 921
% and 925, so CSP-R is the
% natural next step.  No CSP-R
% table was in hand, so no
% standard table value is
% claimed: the switching rule
% and severity ratios below are
% the explicit operational
% formulation of this step,
% labelled as such, at the same
% design points as steps 909 to
% 933 so the plans stay
% comparable.
%
% Operational formulation.  Each
% severity is a CSP-1 plan:
% normal (i, f), tightened
% (iT = ceil(3i/2), fT =
% min(1, 2f)), reduced sampling
% fraction fR = f/2.  Screening
% runs at the current severity
% until its clearance number of
% consecutive conforming units,
% then sampling at its fraction.
% In sampling, m = ceil(c*i)
% consecutive conforming sampled
% units promote the severity one
% step (tightened to normal,
% normal to reduced, reduced
% stays), the counter resets,
% and sampling continues at the
% new fraction without a new
% screening.  A defective found
% in sampling demotes one step
% (reduced to normal, normal to
% tightened, tightened stays)
% and returns the plan to 100%
% screening at the demoted
% severity's clearance.  Reduced
% therefore never screens: it is
% entered only by promotion
% inside sampling and left only
% by demotion to normal
% screening, so it has no
% clearance number.  The main
% design fixes c = 1, promotion
% after as many good sampled
% units as the normal clearance;
% c is swept in part (A).  Found
% defectives are replaced by
% good units.  The plan starts
% in normal screening; steady
% state is reported.
%
% Steady derivation by segments.
% A sampling segment at any
% severity ends in promotion
% with probability b = q^m (m
% good sampled units before a
% defective) and in demotion
% otherwise; its mean produced
% length is (1-b)/(p*f_s) and
% mean inspected count (1-b)/p.
% A screening segment at
% severity s has mean length
% u_s = (1-q^i_s)/(p*q^i_s), all
% inspected.  Flow balance over
% segment visits, with the
% normal sampling visit rate set
% to 1, gives tightened sampling
% and tightened screening rates
% (1-b)/b, normal screening rate
% b and reduced sampling rate
% b/(1-b); AFI is the inspected
% share of the rate-weighted
% segment lengths and
% AOQ = p(1-AFI) exactly, since
% the inspection decision at a
% unit is independent of that
% unit's quality given the
% state.  The witness re-derives
% every number from the full
% unit-level Markov chain
% (screening streaks and
% sampling counters) and from
% Monte Carlo, not from these
% segment rates.
%
% Design points as in steps 909
% to 933: good quality
% p1 = 0.005 with burden cap
% AFI(p1) <= 0.20 and outgoing
% cap AOQL <= 0.01, f on the
% standard ladder 1/2, 1/3, 1/4,
% 1/5, 1/10, 1/20, 1/50, i the
% smallest value meeting the
% AOQL cap at that f (found by
% upward scan, since m = ceil(i)
% ties the promotion count to
% i), and among f meeting the
% burden cap the design
% minimises i, fastest normal
% clearance.
%
% Parts: (A) promotion-count
% ratio c ladder, design at
% f = 0.25 and f = 0.1.  (B)
% curves: designed CSP-R against
% the CSP-1 design of step 909
% (i = 110, f = 0.1), CSP-1 at
% the same fraction f = 0.25
% (i = 60), and the MLP designs
% of step 925 (i = k = 59,
% f = 0.5 and i = k = 126,
% f = 0.1).  (C) design per f
% and the chosen plans; kind 13
% denotes CSP-R, kind 1 CSP-1,
% kind 10 MLP.  (D) sensitivity
% in the AOQL cap at f = 0.25,
% in the burden cap over the
% stored f-ladder, and ablation
% designs at f = 0.25: full
% switching, fraction-only
% switching (iT = i),
% clearance-only switching
% (fT = fR = f) and no switching
% (CSP-1).  (E) clearance sweep
% at f = 0.25.  (F) severity
% dynamics of the designed
% plan: promotion probability b,
% time shares of the five
% segments, returns to screening
% and promotions per 1000 units.
% (G) quality shift: the plan in
% steady state at p_a, quality
% jumps to p_b, expected AFI and
% AOQ over the first H units
% against the steady values at
% p_b, by the unit-level
% transition matrix.  (H)
% imperfect inspection, and
% quasi-static heterogeneity
% (quality spending half its
% time at mu-d and half at mu+d
% against homogeneous mu).
%
% Output is numbers only, in the
% order the witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.005; afimax = 0.20; aoqlcap = 0.01;
hdr = [p1 afimax aoqlcap 13 1 0.02 0.05];
for j = 1:7, k = k + 1; V(k) = hdr(j); end

% ---------- (A) c ladder ----------
% row: [c f i m aoql pstar afi(p1)
%       afi(0.02) aoq(0.05) feas]
cs = [0.25 0.5 1 2 4];
fs = [0.25 0.1];
for a = 1:5
    for b = 1:2
        c = cs(a); f = fs(b);
        d = design_R(f, aoqlcap, c, 1);
        feas = 0;
        if afiR(d(1), f, p1, c, 1) <= afimax
            feas = 1;
        end
        row = [c f d(1) ceil(c*d(1)) d(3) d(2) ...
               afiR(d(1), f, p1, c, 1) ...
               afiR(d(1), f, 0.02, c, 1) ...
               aoqR(d(1), f, 0.05, c, 1) feas];
        for j = 1:10, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) curves ----------
% Designed in (C): CSP-R i = m = 41,
% f = 0.25.  CSP-1 step 909 i = 110,
% f = 0.1; CSP-1 same fraction
% i = 60, f = 0.25; MLP step 925
% i = k = 59, f = 0.5 and
% i = k = 126, f = 0.1.
ps = [0.001 0.002 0.005 0.01 0.015 0.02 ...
      0.03 0.05 0.08 0.10 0.15 0.20];
for a = 1:12
    p = ps(a);
    row = [p afiR(41, 0.25, p, 1, 1) ...
           aoqR(41, 0.25, p, 1, 1) ...
           afi1(110, 0.1, p) aoq1(110, 0.1, p) ...
           afi1(60, 0.25, p) aoq1(60, 0.25, p) ...
           afiM(59, 0.5, p) aoqM(59, 0.5, p) ...
           afiM(126, 0.1, p) aoqM(126, 0.1, p)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design per f ----------
% row: [f i m iT fT fR aoql pstar
%       afi(p1) afi(0.02) feas]
fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
des = zeros(7, 11);
for a = 1:7
    f = fstd(a);
    d = design_R(f, aoqlcap, 1, 1);
    feas = 0;
    if afiR(d(1), f, p1, 1, 1) <= afimax
        feas = 1;
    end
    row = [f d(1) d(1) ceil(1.5*d(1)) ...
           min(1, 2*f) f/2 d(3) d(2) ...
           afiR(d(1), f, p1, 1, 1) ...
           afiR(d(1), f, 0.02, 1, 1) feas];
    des(a, :) = row;
    for j = 1:11, k = k + 1; V(k) = row(j); end
end
% chosen plans
% row: [kind f i aoql pstar afi(p1)
%       afi(0.02) afi(0.05) aoq(p1)
%       aoq(0.02) aoq(0.05) feas]
r = aoqlR(41, 0.25, 1, 1);
row = [13 0.25 41 r(2) r(1) ...
       afiR(41, 0.25, p1, 1, 1) ...
       afiR(41, 0.25, 0.02, 1, 1) ...
       afiR(41, 0.25, 0.05, 1, 1) ...
       aoqR(41, 0.25, p1, 1, 1) ...
       aoqR(41, 0.25, 0.02, 1, 1) ...
       aoqR(41, 0.25, 0.05, 1, 1) 1];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoql1(110, 0.1);
row = [1 0.1 110 r(2) r(1) ...
       afi1(110, 0.1, p1) afi1(110, 0.1, 0.02) ...
       afi1(110, 0.1, 0.05) aoq1(110, 0.1, p1) ...
       aoq1(110, 0.1, 0.02) aoq1(110, 0.1, 0.05) 1];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoql1(60, 0.25);
row = [1 0.25 60 r(2) r(1) ...
       afi1(60, 0.25, p1) afi1(60, 0.25, 0.02) ...
       afi1(60, 0.25, 0.05) aoq1(60, 0.25, p1) ...
       aoq1(60, 0.25, 0.02) aoq1(60, 0.25, 0.05) 0];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoqlM(59, 0.5);
row = [10 0.5 59 r(2) r(1) ...
       afiM(59, 0.5, p1) afiM(59, 0.5, 0.02) ...
       afiM(59, 0.5, 0.05) aoqM(59, 0.5, p1) ...
       aoqM(59, 0.5, 0.02) aoqM(59, 0.5, 0.05) 1];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoqlM(126, 0.1);
row = [10 0.1 126 r(2) r(1) ...
       afiM(126, 0.1, p1) afiM(126, 0.1, 0.02) ...
       afiM(126, 0.1, 0.05) aoqM(126, 0.1, p1) ...
       aoqM(126, 0.1, 0.02) aoqM(126, 0.1, 0.05) 1];
for j = 1:12, k = k + 1; V(k) = row(j); end

% ---------- (D) sensitivity ----------
caps = [0.005 0.0075 0.015 0.02];
for a = 1:4
    d = design_R(0.25, caps(a), 1, 1);
    row = [caps(a) d(1) d(3) ...
           afiR(d(1), 0.25, p1, 1, 1) ...
           afiR(d(1), 0.25, 0.02, 1, 1)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% burden cap over the stored f-ladder:
% smallest i among f meeting the cap,
% zeros if none
bmax = [0.10 0.15 0.20 0.25 0.30];
for a = 1:5
    bf = 0; bi = 0; bafi = 0; exists = 0;
    for b = 1:7
        if des(b, 9) <= bmax(a) ...
                && (exists == 0 || des(b, 2) < bi)
            bf = des(b, 1); bi = des(b, 2);
            bafi = des(b, 9); exists = 1;
        end
    end
    row = [bmax(a) bf bi bafi exists];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% ablation designs at f = 0.25, c = 1:
% variant 1 full, 2 fraction-only,
% 3 clearance-only, 4 no switching
for var = 1:4
    if var == 4
        d = design_1(0.25, aoqlcap);
        row = [var d(1) d(3) ...
               afi1(d(1), 0.25, p1) ...
               aoq1(d(1), 0.25, 0.05)];
    else
        d = design_R(0.25, aoqlcap, 1, var);
        row = [var d(1) d(3) ...
               afiR(d(1), 0.25, p1, 1, var) ...
               aoqR(d(1), 0.25, 0.05, 1, var)];
    end
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (E) clearance sweep ----------
cls = [15 25 34 41 55 75];
for a = 1:6
    cl = cls(a);
    r = aoqlR(cl, 0.25, 1, 1);
    row = [cl r(2) r(1) afiR(cl, 0.25, p1, 1, 1) ...
           afiR(cl, 0.25, 0.02, 1, 1) ...
           aoqR(cl, 0.25, 0.05, 1, 1)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (F) severity dynamics ----------
% Designed plan i = m = 41, f = 0.25.
% row: [p b afi aoq share scrT scrN
%       sampT sampN sampR returns per
%       1000 promotions per 1000]
ps = [0.005 0.01 0.02 0.05];
for a = 1:4
    p = ps(a);
    r = dynR(41, 0.25, p);
    row = [p (1 - p)^41 r(1) p*(1 - r(1)) ...
           r(2) r(3) r(4) r(5) r(6) r(7) r(8)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (G) quality shift ----------
% row: [pa pb H afi_H aoq_H
%       afi_steady(pb) aoq_steady(pb)]
pairs = [0.005 0.05; 0.05 0.005; ...
         0.005 0.02; 0.02 0.005];
Hs = [100 500 2000];
for a = 1:4
    for b = 1:3
        pa = pairs(a, 1); pb = pairs(a, 2);
        H = Hs(b);
        r = shiftR(pa, pb, H);
        row = [pa pb H r(1) r(2) ...
               afiR(41, 0.25, pb, 1, 1) ...
               aoqR(41, 0.25, pb, 1, 1)];
        for j = 1:7, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (H) imperfect inspection ----------
% A defective under inspection is
% missed with probability e and then
% counts as good toward clearance,
% promotion and escapes.  Detected-
% defective probability pd = p(1-e):
% the inspection fraction is the
% perfect-inspection AFI at pd, and
% AOQ = p(1 - AFI(pd)(1-e)).
ps = [0.005 0.02];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        af = afiR(41, 0.25, p*(1 - e), 1, 1);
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
        afm = (afiR(41, 0.25, mu - d, 1, 1) ...
             + afiR(41, 0.25, mu + d, 1, 1))/2;
        aqm = ((mu - d)*(1 - afiR(41, 0.25, mu - d, 1, 1)) ...
             + (mu + d)*(1 - afiR(41, 0.25, mu + d, 1, 1)))/2;
        row = [mu d afm aqm ...
               afiR(41, 0.25, mu, 1, 1) ...
               aoqR(41, 0.25, mu, 1, 1)];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function y = afiR(cl, f, p, c, var)
    % Steady AFI of CSP-R by segment
    % flow balance.  var 1 full,
    % 2 fraction-only (iT = cl),
    % 3 clearance-only (fT = fR = f).
    q = 1 - p;
    m = ceil(c*cl);
    b = q^m;
    iT = ceil(1.5*cl); fT = min(1, 2*f); fR = f/2;
    if var == 2
        iT = cl;
    end
    if var == 3
        fT = f; fR = f;
    end
    uT = (1 - q^iT)/(p*q^iT);
    uN = (1 - q^cl)/(p*q^cl);
    yT = (1 - b)/b; yR = b/(1 - b);
    insp = yT*uT + b*uN ...
         + (yT + 1 + yR)*(1 - b)/p;
    leng = yT*uT + b*uN ...
         + (1 - b)/p*(yT/fT + 1/f + yR/fR);
    y = insp/leng;
end

function y = aoqR(cl, f, p, c, var)
    y = p*(1 - afiR(cl, f, p, c, var));
end

function r = aoqlR(cl, f, c, var)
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
    fc = aoqR(cl, f, cc, c, var);
    fd = aoqR(cl, f, d, c, var);
    for t = 1:60
        if fc < fd
            a = cc; cc = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoqR(cl, f, d, c, var);
        else
            b = d; d = cc; fd = fc;
            cc = b - gr*(b - a);
            fc = aoqR(cl, f, cc, c, var);
        end
    end
    pstar = (a + b)/2;
    r = [pstar aoqR(cl, f, pstar, c, var)];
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
    for t = 1:60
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
    for t = 1:60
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

function r = design_R(f, cap, c, var)
    % Smallest clearance meeting the
    % AOQL cap at f, by upward scan
    % from i = 1 (m = ceil(c*i) ties
    % promotion to i, so no bisection
    % monotonicity is assumed).
    % r = [i pstar aoql].
    cl = 1;
    rr = aoqlR(cl, f, c, var);
    while rr(2) > cap
        cl = cl + 1;
        rr = aoqlR(cl, f, c, var);
    end
    r = [cl rr(1) rr(2)];
end

function r = design_1(f, cap)
    cl = 1;
    rr = aoql1(cl, f);
    while rr(2) > cap
        cl = cl + 1;
        rr = aoql1(cl, f);
    end
    r = [cl rr(1) rr(2)];
end

function r = dynR(cl, f, p)
    % Severity dynamics of the full
    % plan by segment rates.
    % r = [afi, time shares scrT scrN
    % sampT sampN sampR, returns to
    % screening per 1000 units,
    % promotions per 1000 units].
    % Promotions count tightened to
    % normal and normal to reduced;
    % reduced to reduced is not a
    % promotion.
    q = 1 - p;
    b = q^cl;
    iT = ceil(1.5*cl); fT = min(1, 2*f); fR = f/2;
    uT = (1 - q^iT)/(p*q^iT);
    uN = (1 - q^cl)/(p*q^cl);
    yT = (1 - b)/b; yR = b/(1 - b);
    lT = (1 - b)/(p*fT);
    lN = (1 - b)/(p*f);
    lR = (1 - b)/(p*fR);
    leng = yT*uT + b*uN + yT*lT + lN + yR*lR;
    insp = yT*uT + b*uN ...
         + (yT + 1 + yR)*(1 - b)/p;
    ret = (1 - b)*(yT + 1 + yR)/leng*1000;
    prom = b*(yT + 1)/leng*1000;
    r = [insp/leng yT*uT/leng b*uN/leng ...
         yT*lT/leng lN/leng yR*lR/leng ...
         ret prom];
end

function r = shiftR(pa, pb, H)
    % Quality shift of the designed
    % plan (i = m = 41, f = 0.25) by
    % the unit-level transition
    % matrix: stationary distribution
    % at pa by linear solve, then H
    % steps at pb accumulating the
    % inspected and escaping shares.
    % States: screening streaks
    % tightened (62) and normal (41),
    % sampling counters tightened,
    % normal, reduced (41 each).
    Pa = transR(pa);
    Pb = transR(pb);
    n = 226;
    insp = zeros(1, n);
    insp(1:103) = 1;
    insp(104:144) = 0.5;
    insp(145:185) = 0.25;
    insp(186:226) = 0.125;
    A = Pa' - eye(n);
    A(n, :) = 1;
    rhs = zeros(n, 1); rhs(n) = 1;
    v = (A\rhs)';
    ti = 0; te = 0;
    for t = 1:H
        ti = ti + v*insp';
        te = te + pb*(1 - v*insp');
        v = v*Pb;
    end
    r = [ti/H te/H];
end

function P = transR(p)
    % Unit-level transition matrix of
    % the designed plan at quality p.
    % Screening tightened states
    % 1..62, normal 63..103; sampling
    % tightened 104..144, normal
    % 145..185, reduced 186..226;
    % counter index is consecutive
    % good sampled units so far.
    q = 1 - p;
    n = 226;
    P = zeros(n, n);
    for c = 0:61
        s = 1 + c;
        P(s, 1) = P(s, 1) + p;
        if c + 1 < 62
            P(s, s + 1) = P(s, s + 1) + q;
        else
            P(s, 104) = P(s, 104) + q;
        end
    end
    for c = 0:40
        s = 63 + c;
        P(s, 63) = P(s, 63) + p;
        if c + 1 < 41
            P(s, s + 1) = P(s, s + 1) + q;
        else
            P(s, 145) = P(s, 145) + q;
        end
    end
    fs = [0.5 0.25 0.125];
    base = [104 145 186];
    dem = [1 1 63];
    prom = [145 186 186];
    for sev = 1:3
        for c = 0:40
            s = base(sev) + c;
            P(s, s) = P(s, s) + 1 - fs(sev);
            P(s, dem(sev)) = P(s, dem(sev)) ...
                + fs(sev)*p;
            if c + 1 < 41
                P(s, s + 1) = P(s, s + 1) ...
                    + fs(sev)*q;
            else
                P(s, prom(sev)) = P(s, prom(sev)) ...
                    + fs(sev)*q;
            end
        end
    end
end
