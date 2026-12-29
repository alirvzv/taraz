% Continuous sampling plan CSP-F
% for a finite production run
% (step 933): the CSP-1 procedure
% indexed also by the run length
% N, so a smaller clearance number
% i is permitted than the steady
% CSP-1 design, AFI/AOQ over the
% finite run, design under an
% AOQL cap and an inspection-burden
% cap at run length N = 1000,
% comparison with the CSP-1 design
% of step 909 and the MLP designs
% of step 925, sensitivity in the
% AOQL cap, the burden cap and the
% run length, two-segment quality
% (order matters in a finite run),
% imperfect inspection and the
% restart penalty.
%
% Attribution, verified against the
% literature: CSP-F is one of the
% five continuous sampling plans of
% MIL-STD-1235B (1981), carried
% into ASTM E2819, described there
% as a variation of CSP-1 applied
% to a relatively short run of
% product, thereby permitting
% smaller clearance numbers to be
% used.  Blackwell (1977, "The
% effect of short production runs
% on CSP-1", Technometrics 19(3))
% states the mechanism: CSP-F is
% the same as CSP-1 in operation
% but is indexed by the two
% parameters i and f and also by
% the production run size; for
% short runs the AFI is higher
% because of the starting
% procedure, since the plan is
% restarted with every new run.
% Steps 909 to 929 closed CSP-1,
% CSP-2, CSP-3, CSP-T, MLP and
% CSP-V, all steady-state; CSP-F
% is the remaining documented plan
% of the standard and the only one
% whose index set contains the run
% length.  Procedure, as CSP-1:
% inspect 100% until i consecutive
% units are conforming; then sample
% at fraction f; a defective found
% in sampling returns the plan to
% 100% at once.  Found defectives
% are replaced by good units.  The
% run starts in 100% inspection
% and ends after N units, in
% whatever phase it then is; the
% next run restarts the plan.
% The exact AQL tables of the
% standard were not in hand, so no
% standard table value is claimed:
% the design points below are the
% explicit operational formulation
% of this step, the same points as
% steps 909 to 929 so the plans
% stay comparable.
%
% Finite-run derivation.  States
% are the screening streak
% 0..i-1 and sampling.  With
% a_t = P(sampling at unit t),
% AFI_N = 1 - (1-f)(1/N) sum a_t
% and AOQ_N = p(1 - AFI_N)
% exactly, because the inspection
% decision at a unit is independent
% of that unit's quality given the
% state, so escapes are the
% defective share of the uninspected
% units.  AOQL_N = max_p AOQ_N(p).
% The script evaluates AFI_N from
% the augmented transition matrix
% power M^N, whose last component
% accumulates the inspected count;
% the witness re-derives every
% number from the state recursion
% and from a scalar delay
% recurrence, not from matrix
% powers.  Because the run starts
% in screening, AFI_N exceeds the
% steady AFI and AOQL_N is below
% the steady AOQL at the same
% (i, f), which is exactly the
% smaller clearance number CSP-F
% permits; as N grows both tend to
% the CSP-1 steady values of step
% 909.  The price is the burden:
% the starting clearance is paid
% inside every run, so at short N
% no f on the ladder meets the
% burden cap that the steady
% designs met easily.
%
% Design points as in steps 909,
% 913, 917, 921, 925 and 929:
% good quality p1 = 0.005 with
% burden cap AFI_N(p1) <= 0.20 and
% outgoing cap AOQL_N <= 0.01, f
% on the standard ladder 1/2, 1/3,
% 1/4, 1/5, 1/10, 1/20, 1/50, i
% the smallest value meeting the
% AOQL_N cap at that f and run
% length, and among f meeting the
% burden cap the design minimises
% i (fastest clearance).  The main
% run length is N = 1000; run
% lengths 200 to 5000 are swept.
%
% Parts: (A) ladder over i and N at
% f = 0.1.  (B) curves at N = 1000:
% designed CSP-F against the CSP-1
% numbers of step 909 (i = 110,
% f = 0.1) run finite, the same
% numbers steady, and the MLP
% designs of step 925 steady
% (i = k = 59, f = 0.5 and
% i = k = 126, f = 0.1).  (C)
% design per f at N = 1000 and the
% chosen plans; kind 12 denotes
% CSP-F, kind 1 CSP-1, kind 10 MLP,
% N = 0 denotes the steady state.
% (C2) design over run length at
% f = 0.1.  (D) sensitivity in the
% AOQL cap at f = 0.1, in the
% burden cap over the stored
% f-ladder, and the f-ladder design
% at the short run N = 500.
% (E) clearance sweep at f = 0.1,
% N = 1000.  (F) run dynamics of
% the designed plan: inspected and
% escaping units per run, sampling
% probability at the end, expected
% returns to screening and entries
% to sampling, and the probability
% that clearance never completes
% inside the run.  (G) two-segment
% quality: a bad segment of length
% wN at the end of the run against
% the same segment at the start and
% against homogeneous quality with
% the same mean; in a finite run
% the order matters.  (H) imperfect
% inspection, and the restart
% penalty: a total of 5000 units
% split into restarted runs.
%
% Output is numbers only, in the
% order the witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.005; afimax = 0.20; aoqlcap = 0.01;
N0 = 1000;
hdr = [p1 afimax aoqlcap 12 N0 0.02 0.05];
for j = 1:7, k = k + 1; V(k) = hdr(j); end

% ---------- (A) ladder, f = 0.1 ----------
cls = [50 88 110];
Ns = [200 500 1000 2000 5000];
for a = 1:3
    for b = 1:5
        cl = cls(a); N = Ns(b);
        r = aoqlN(cl, 0.1, N);
        row = [cl N afiN(cl, 0.1, p1, N) ...
               aoqN(cl, 0.1, p1, N) ...
               afiN(cl, 0.1, 0.02, N) ...
               aoqN(cl, 0.1, 0.02, N) ...
               r(2) r(1)];
        for j = 1:8, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) curves at N = 1000 ----------
% Designed in (C): CSP-F i = 117,
% f = 0.02, N = 1000.  Step 909
% CSP-1 numbers i = 110, f = 0.1,
% finite and steady.  Step 925 MLP
% steady: i = k = 59, f = 0.5 and
% i = k = 126, f = 0.1.
ps = [0.001 0.002 0.005 0.01 0.015 0.02 ...
      0.03 0.05 0.08 0.10 0.15 0.20];
for a = 1:12
    p = ps(a);
    row = [p afiN(117, 0.02, p, N0) ...
           aoqN(117, 0.02, p, N0) ...
           afiN(110, 0.1, p, N0) ...
           aoqN(110, 0.1, p, N0) ...
           afi1(110, 0.1, p) aoq1(110, 0.1, p) ...
           afiM(59, 0.5, p) aoqM(59, 0.5, p) ...
           afiM(126, 0.1, p) aoqM(126, 0.1, p)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design per f, N = 1000 ----------
fstd = [0.5 1/3 0.25 0.2 0.1 0.05 0.02];
des = zeros(7, 7);
for a = 1:7
    f = fstd(a);
    d = design_fN(f, N0, aoqlcap);
    feas = 0;
    if afiN(d(1), f, p1, N0) <= afimax
        feas = 1;
    end
    row = [f d(1) d(3) d(2) ...
           afiN(d(1), f, p1, N0) ...
           afiN(d(1), f, 0.02, N0) feas];
    des(a, :) = row;
    for j = 1:7, k = k + 1; V(k) = row(j); end
end
% chosen CSP-F, CSP-1 numbers finite
% and steady, MLP designs steady
% row: [kind f i N aoql pstar
%       afi(p1) afi(0.02) afi(0.05)
%       aoq(p1) aoq(0.02) feas]
r = aoqlN(117, 0.02, N0);
row = [12 0.02 117 N0 r(2) r(1) ...
       afiN(117, 0.02, p1, N0) ...
       afiN(117, 0.02, 0.02, N0) ...
       afiN(117, 0.02, 0.05, N0) ...
       aoqN(117, 0.02, p1, N0) ...
       aoqN(117, 0.02, 0.02, N0) 1];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoqlN(110, 0.1, N0);
row = [1 0.1 110 N0 r(2) r(1) ...
       afiN(110, 0.1, p1, N0) ...
       afiN(110, 0.1, 0.02, N0) ...
       afiN(110, 0.1, 0.05, N0) ...
       aoqN(110, 0.1, p1, N0) ...
       aoqN(110, 0.1, 0.02, N0) 0];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoql1(110, 0.1);
row = [1 0.1 110 0 r(2) r(1) ...
       afi1(110, 0.1, p1) afi1(110, 0.1, 0.02) ...
       afi1(110, 0.1, 0.05) aoq1(110, 0.1, p1) ...
       aoq1(110, 0.1, 0.02) 1];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoqlM(59, 0.5);
row = [10 0.5 59 0 r(2) r(1) ...
       afiM(59, 0.5, p1) afiM(59, 0.5, 0.02) ...
       afiM(59, 0.5, 0.05) aoqM(59, 0.5, p1) ...
       aoqM(59, 0.5, 0.02) 1];
for j = 1:12, k = k + 1; V(k) = row(j); end
r = aoqlM(126, 0.1);
row = [10 0.1 126 0 r(2) r(1) ...
       afiM(126, 0.1, p1) afiM(126, 0.1, 0.02) ...
       afiM(126, 0.1, 0.05) aoqM(126, 0.1, p1) ...
       aoqM(126, 0.1, 0.02) 1];
for j = 1:12, k = k + 1; V(k) = row(j); end

% ---------- (C2) design over N, f = 0.1 ----------
% saved = 110 - i against the steady
% CSP-1 clearance of step 909
for b = 1:5
    N = Ns(b);
    d = design_fN(0.1, N, aoqlcap);
    feas = 0;
    if afiN(d(1), 0.1, p1, N) <= afimax
        feas = 1;
    end
    row = [N d(1) d(3) d(2) ...
           afiN(d(1), 0.1, p1, N) ...
           afiN(d(1), 0.1, 0.02, N) ...
           feas 110 - d(1)];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

% ---------- (D) sensitivity ----------
caps = [0.005 0.0075 0.015 0.02];
for a = 1:4
    d = design_fN(0.1, N0, caps(a));
    row = [caps(a) d(1) d(3) ...
           afiN(d(1), 0.1, p1, N0) ...
           afiN(d(1), 0.1, 0.02, N0)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% burden cap over the stored f-ladder
% at N = 1000: smallest i among f
% meeting the cap, zeros if none
bmax = [0.15 0.20 0.25 0.30 0.60];
for a = 1:5
    bf = 0; bi = 0; bafi = 0; exists = 0;
    for b = 1:7
        if des(b, 5) <= bmax(a) ...
                && (exists == 0 || des(b, 2) < bi)
            bf = des(b, 1); bi = des(b, 2);
            bafi = des(b, 5); exists = 1;
        end
    end
    row = [bmax(a) bf bi bafi exists];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% f-ladder design at the short run
% N = 500: no f meets the burden cap
for a = 1:7
    f = fstd(a);
    d = design_fN(f, 500, aoqlcap);
    feas = 0;
    if afiN(d(1), f, p1, 500) <= afimax
        feas = 1;
    end
    row = [f d(1) d(3) d(2) ...
           afiN(d(1), f, p1, 500) ...
           afiN(d(1), f, 0.02, 500) feas];
    for j = 1:7, k = k + 1; V(k) = row(j); end
end

% ---------- (E) clearance sweep ----------
% fixed f = 0.1, N = 1000: what each
% step of clearance buys and costs
cls = [40 55 70 88 110 140];
for a = 1:6
    cl = cls(a);
    r = aoqlN(cl, 0.1, N0);
    row = [cl r(2) r(1) afiN(cl, 0.1, p1, N0) ...
           afiN(cl, 0.1, 0.02, N0) ...
           aoqN(cl, 0.1, 0.02, N0)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (F) run dynamics ----------
% Designed plan i = 117, f = 0.02,
% N = 1000, by the scalar delay
% recurrence.  row: [p afi aoq
% inspected escapes P(sampling at
% end) expected returns expected
% entries P(clearance never
% completes in the run)]
ps = [0.005 0.01 0.02 0.05];
for a = 1:4
    p = ps(a);
    r = dyn(117, 0.02, p, N0);
    row = [p r(1) p*(1 - r(1)) r(1)*N0 ...
           p*(1 - r(1))*N0 r(2) r(3) r(4) r(5)];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end

% ---------- (G) two-segment quality ----------
% Bad segment of length wN at p_bad,
% the rest at p_good = 0.002, placed
% at the end of the run against the
% start, and against homogeneous
% quality with the same mean mu.
% Designed plan i = 117, f = 0.02.
pbads = [0.03 0.05 0.10];
ws = [0.05 0.10 0.20];
for a = 1:3
    for b = 1:3
        pb = pbads(a); w = ws(b); pg = 0.002;
        nb = round(w*N0); ng = N0 - nb;
        mu = (ng*pg + nb*pb)/N0;
        re_ = afi_seg(117, 0.02, pg, ng, pb, nb);
        rs = afi_seg(117, 0.02, pb, nb, pg, ng);
        ah = afiN(117, 0.02, mu, N0);
        row = [pb w mu re_(1) re_(2) ...
               rs(1) rs(2) ah mu*(1 - ah)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (H) imperfect inspection ----------
% A defective under inspection is
% missed with probability e and then
% counts as good toward clearance and
% escapes.  Detected-defective
% probability pd = p(1-e): the
% inspection fraction is the
% perfect-inspection AFI_N at pd,
% and escapes are the undetected
% defectives plus the missed
% inspected ones,
% AOQ_N = p(1 - AFI_N(pd)(1-e)).
ps = [0.005 0.02];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        af = afiN(117, 0.02, p*(1 - e), N0);
        row = [p e af p*(1 - af*(1 - e))];
        for j = 1:4, k = k + 1; V(k) = row(j); end
    end
end
% restart penalty: 5000 units as one
% run against restarted runs, CSP-1
% numbers i = 110, f = 0.1
segs = [5000 1000 500 200];
for a = 1:2
    for b = 1:4
        p = ps(a); seg = segs(b);
        af = afiN(110, 0.1, p, seg);
        row = [p 5000/seg seg af p*(1 - af)];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function y = afiN(cl, f, p, N)
    % AFI over a run of N units from
    % screening, by the augmented
    % transition matrix power: states
    % are screening streaks 0..cl-1
    % and sampling, the last component
    % accumulates the inspected count.
    q = 1 - p; n = cl + 1;
    A = zeros(n, n);
    A(1, 1:cl) = p;
    A(2:n, 1:cl) = q*eye(cl);
    A(1, n) = f*p;
    A(n, n) = 1 - f*p;
    M = zeros(n + 1, n + 1);
    M(1:n, 1:n) = A;
    M(n + 1, 1:n) = 1;
    M(n + 1, n) = f;
    M(n + 1, n + 1) = 1;
    x = zeros(n + 1, 1); x(1) = 1;
    yv = (M^N)*x;
    y = yv(n + 1)/N;
end

function y = aoqN(cl, f, p, N)
    y = p*(1 - afiN(cl, f, p, N));
end

function r = aoqlN(cl, f, N)
    % AOQL_N by golden-section
    % maximisation of AOQ_N on p in
    % [0, 0.25]; r = [pstar aoql].
    % AOQ_N is unimodal (witness
    % checks on a grid and by scipy
    % optimisation of the recursion).
    a = 0; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    fc = aoqN(cl, f, c, N);
    fd = aoqN(cl, f, d, N);
    for t = 1:30
        if fc < fd
            a = c; c = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoqN(cl, f, d, N);
        else
            b = d; d = c; fd = fc;
            c = b - gr*(b - a);
            fc = aoqN(cl, f, c, N);
        end
    end
    pstar = (a + b)/2;
    r = [pstar aoqN(cl, f, pstar, N)];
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
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    fc = aoq1(cl, f, c);
    fd = aoq1(cl, f, d);
    for t = 1:60
        if fc < fd
            a = c; c = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoq1(cl, f, d);
        else
            b = d; d = c; fd = fc;
            c = b - gr*(b - a);
            fc = aoq1(cl, f, c);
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
    c = b - gr*(b - a);
    d = a + gr*(b - a);
    fc = aoqM(cl, f, c);
    fd = aoqM(cl, f, d);
    for t = 1:60
        if fc < fd
            a = c; c = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoqM(cl, f, d);
        else
            b = d; d = c; fd = fc;
            c = b - gr*(b - a);
            fc = aoqM(cl, f, c);
        end
    end
    pstar = (a + b)/2;
    r = [pstar aoqM(cl, f, pstar)];
end

function hi = design_steady(f, cap)
    % Smallest clearance meeting the
    % steady AOQL cap at f, by
    % bisection (AOQL decreases in i).
    lo = 1; hi = 900;
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoql1(mid, f);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
end

function r = design_fN(f, N, cap)
    % Smallest clearance meeting the
    % finite-run AOQL_N cap at f and
    % run length N, by bisection.
    % The steady design is feasible
    % for every finite N, since
    % AOQL_N <= steady AOQL, and the
    % witness checks that i - 1 fails
    % the cap, so the lower bracket
    % floor(hi/3) is only a speed
    % device.  r = [i pstar aoql].
    hi = design_steady(f, cap);
    lo = max(1, floor(hi/3));
    while lo < hi
        mid = floor((lo + hi)/2);
        rr = aoqlN(mid, f, N);
        if rr(2) <= cap
            hi = mid;
        else
            lo = mid + 1;
        end
    end
    rr = aoqlN(lo, f, N);
    r = [lo rr(1) rr(2)];
end

function r = dyn(cl, f, p, N)
    % Run dynamics by the scalar delay
    % recurrence: with s0(t) the
    % probability of screening streak
    % 0 at unit t, the streak-j mass
    % is q^j s0(t-j), so sampling
    % gains q^cl s0(t-cl+1) a unit.
    % r = [afi, P(sampling after N
    % units), expected returns to
    % screening during the run,
    % expected entries to sampling
    % effective inside the run,
    % P(no cl consecutive conforming
    % units in the run)].
    q = 1 - p; qi = q^cl; omf = 1 - f;
    hist = zeros(1, N + 1);
    hist(1) = 1;
    samp = 0; insp = 0; ret = 0; ent = 0;
    for t = 1:N
        insp = insp + 1 - omf*samp;
        ret = ret + f*p*samp;
        hist(t + 1) = p*(1 - omf*samp);
        add = 0;
        if t >= cl
            add = qi*hist(t - cl + 1);
        end
        if t < N
            ent = ent + add;
        end
        samp = samp*(1 - f*p) + add;
    end
    % g(t) = P(no cl-run in t units):
    % first completion at t > cl needs
    % a defective at t-cl, cl good
    % units after it, and no cl-run
    % before that defective.
    g = ones(1, N + 1);
    if N >= cl
        g(cl + 1) = 1 - qi;
    end
    for t = cl + 1:N
        g(t + 1) = g(t) - p*qi*g(t - cl);
    end
    r = [insp/N samp ret ent g(N + 1)];
end

function r = afi_seg(cl, f, pa, na, pb, nb)
    % AFI and AOQ over a two-segment
    % run: na units at quality pa,
    % then nb at pb, by augmented
    % matrix powers.  Escapes are
    % counted per segment: pa times
    % the uninspected units of the
    % first segment plus pb times
    % those of the second, so where
    % the inspection falls inside the
    % run matters, not only its mean.
    Ma = aug(cl, f, pa);
    Mb = aug(cl, f, pb);
    n = cl + 1;
    x = zeros(n + 1, 1); x(1) = 1;
    y1 = (Ma^na)*x;
    yv = (Mb^nb)*y1;
    insp1 = y1(n + 1);
    insp2 = yv(n + 1) - insp1;
    r = [yv(n + 1)/(na + nb) ...
         (pa*(na - insp1) ...
          + pb*(nb - insp2))/(na + nb)];
end

function M = aug(cl, f, p)
    q = 1 - p; n = cl + 1;
    A = zeros(n, n);
    A(1, 1:cl) = p;
    A(2:n, 1:cl) = q*eye(cl);
    A(1, n) = f*p;
    A(n, n) = 1 - f*p;
    M = zeros(n + 1, n + 1);
    M(1:n, 1:n) = A;
    M(n + 1, 1:n) = 1;
    M(n + 1, n) = f;
    M(n + 1, n + 1) = 1;
end
