% Multiple deferred state sampling
% (MDS, step 949): the stream-history
% mechanism of the acceptance thread.
% The thread already holds single
% sampling (acceptsamp.m, n = 110,
% c = 3), Wald sequential sampling
% (sprt.m), variables sampling
% (varsamp889.m), double sampling
% (doublesamp893.m), multiple sampling
% (multisamp897.m), skip-lot
% (skiplot901.m), Dodge chain sampling
% ChSP-1 (chain905.m), the continuous
% sampling chain CSP-1/2/3/T, MLP,
% CSP-V/F/R and the screening
% suspension limit (steps 909-941),
% and repetitive group sampling
% (chain945.m).  Curtailed inspection
% already appears inside the double
% and multiple plans, and ChSP-1 is
% built, so this step closes the
% mechanism none of them has: multiple
% deferred state sampling (Wortham
% and Baker 1976).  From every lot of
% a stream a sample of n is drawn
% with d defectives; the lot is
% accepted outright if d <= c1,
% rejected outright if d > c2, and
% in the deferred zone c1 < d <= c2
% it is accepted only if the previous
% m lots were all accepted.  The
% sample size is n for every lot; the
% saving is bought with the stream's
% own history, not with more units
% from the lot at hand.
%
% With A = P(d <= c1), B = P(c1 < d
% <= c2), R = 1 - A - B at fraction
% defective p, the state before a lot
% is s = the number of immediately
% preceding consecutive accepted
% lots, capped at m.  A lot in state
% s < m is accepted with probability
% A, in state m (armed) with A + B.
% The stationary state probabilities
% are pi_j = pi_0 A^j for j < m and
% pi_m = pi_0 A^m / R, with pi_0 the
% rejection probability, so exactly
%   Pa(p) = A + B pi_m,   ASN = n.
% At m = 1 this Pa is identically the
% RGS Pa of step 945 at the same
% (n, c1, c2), A/(A + R): the history
% of one lot replaces the repeated
% groups inside one lot, at ASN = n
% instead of n/(A + R).  Part (L)
% prints the identity; the witness
% asserts it and re-derives every Pa
% from the Markov transition matrix
% by linear solve, not from the
% closed form above.
%
% Design targets identical to
% acceptsamp.m, sprt.m,
% doublesamp893.m, multisamp897.m
% and chain945.m so every plan
% compares head to head: producer
% p1 = 0.01, alpha = 0.05; consumer
% p2 = 0.06, beta = 0.10.  The main
% design minimises n over n = 5..160,
% c1 = 0..7, c2 = c1+1..9, m = 1..6
% under the exact binomial, ties
% broken by m, then c2, then c1, so
% degenerate wide deferred zones do
% not win on a tie.  Part (A) also
% designs with c1 >= 1, with m <= 2
% and with m = 1, and redoes the main
% design at four other (alpha, beta)
% pairs.  The witness repeats every
% search on a wider domain (n to 400,
% c1 to 10, c2 to 12, m to 8) and
% asserts the optimum unchanged.
%
% Parts: (B) OC curve with the armed
% fraction pi_m, the unarmed and
% armed acceptance probabilities, the
% rescue share of acceptances, the
% lag-1 correlation of decisions, and
% Pa of the single, double and RGS
% plans.  (C) the four chosen plans
% head to head, ASN peak and AOQL by
% golden section.  (D) the price of
% history: cold start from state 0
% and process shift from the p1
% steady state to p2 and to 0.03,
% lot by lot, with cumulative mean
% acceptance.  (E) rectifying
% inspection at lot size N = 2000:
% rejected lots screened 100%,
% defectives replaced, AOQ =
% p Pa (N-n)/N and ATI = n +
% (1-Pa)(N-n) for MDS, with the same
% formulas at each rival's ASN.
% (F) lot economics: inspection
% ci = 2 per unit, shipped defective
% cd, cost per lot ci*ATI + cd*N*AOQ.
% (G) clustered defectives inside a
% sample: d beta-binomial with mean
% mu and intraclass rho, lots
% independent.  (H) lot heterogeneity
% two ways: the lot's own p is mu-d
% or mu+d drawn afresh for every lot,
% or one regime value shared by the
% whole stream.  (I) imperfect
% inspection: a defective under
% inspection is missed with
% probability e; the decision sees
% p(1-e) and missed defectives in
% inspected units ship.  (J) finite
% lot: each lot's sample drawn
% without replacement from N units
% with D = pN defectives, lots fresh.
% (K) ablations in m, n and c2.
% (L) the m = 1 identity against RGS.
%
% Taraz has no binomcdf, so the
% binomial tail is the pmf recurrence
% summed to c, as in acceptsamp.m and
% chain945.m; that absence is the
% only interpreter gap of this step.
%
% Output is numbers only, in the
% order the witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.01; alpha = 0.05;
p2 = 0.06; beta = 0.10;
N = 2000; ci = 2; cd = 50;
hdr = [p1 alpha p2 beta N ci cd];
for j = 1:7, k = k + 1; V(k) = hdr(j); end

% ---------- (A) designs ----------
% row: [mode n c1 c2 m Pa(p1) Pa(p2)
%       pim(p1) pim(p2) rescuefrac(p1)
%       ASN]
% mode 1 min n, mode 2 min n with
% c1 >= 1, mode 3 min n with m <= 2,
% mode 4 min n with m = 1
des = zeros(4, 11);
for mode = 1:4
    d = designMDS(p1, alpha, p2, beta, mode);
    s1 = mds(d(1), d(2), d(3), d(4), p1);
    s2 = mds(d(1), d(2), d(3), d(4), p2);
    row = [mode d(1) d(2) d(3) d(4) s1(1) ...
           s2(1) s1(2) s2(2) ...
           s1(4)*s1(2)/s1(1) d(1)];
    des(mode, :) = row;
    for j = 1:11, k = k + 1; V(k) = row(j); end
end
% chosen design, read off mode 1
n = des(1, 2); c1 = des(1, 3);
c2 = des(1, 4); m = des(1, 5);
% sensitivity: main design at other
% risk pairs
% row: [alpha beta n c1 c2 m Pa(p1)
%       Pa(p2) pim(p1) pim(p2) ASN]
pairs = [0.01 0.10; 0.05 0.05; ...
         0.10 0.10; 0.05 0.20];
for a = 1:4
    d = designMDS(p1, pairs(a, 1), p2, ...
                  pairs(a, 2), 1);
    s1 = mds(d(1), d(2), d(3), d(4), p1);
    s2 = mds(d(1), d(2), d(3), d(4), p2);
    row = [pairs(a, 1) pairs(a, 2) d(1) ...
           d(2) d(3) d(4) s1(1) s2(1) ...
           s1(2) s2(2) d(1)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (B) curves ----------
% row: [p Pa pim A A+B rescuefrac
%       PaSingle PaDouble PaRGS
%       ASNDouble lag1corr]
ps = [0.001 0.002 0.005 0.01 0.015 ...
      0.02 0.03 0.04 0.06 0.08 0.10 0.15];
for a = 1:12
    p = ps(a);
    s = mds(n, c1, c2, m, p);
    pa = s(1);
    both = pa - (1 - pa)*s(3);
    corr = (both - pa*pa)/(pa*(1 - pa));
    row = [p pa s(2) s(3) s(3) + s(4) ...
           s(4)*s(2)/pa paS(p) paD(p) ...
           paR(p) asnD(p) corr];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (C) chosen plans ----------
% kind 1 single (110, 3), kind 2
% double of step 893, kind 3 RGS of
% step 945 (46, 0, 2), kind 4 MDS
% row: [kind Pa(p1) Pa(p2) ASN(p1)
%       ASN(p2) peak ppeak Pa(0.02)
%       Pa(0.03) ASN(0.03) AOQL]
for kind = 1:4
    pk = peakASN(kind, n, c1, c2, m);
    aq = aoqlK(kind, n, c1, c2, m, N);
    row = [kind paK(kind, n, c1, c2, m, p1) ...
           paK(kind, n, c1, c2, m, p2) ...
           asnK(kind, n, c1, c2, m, p1) ...
           asnK(kind, n, c1, c2, m, p2) ...
           pk(1) pk(2) ...
           paK(kind, n, c1, c2, m, 0.02) ...
           paK(kind, n, c1, c2, m, 0.03) ...
           asnK(kind, n, c1, c2, m, 0.03) aq(2)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (D) transient ----------
% scenario 1 cold start at p1,
% 2 cold start at p2, 3 shift from
% the p1 steady state to p2,
% 4 shift from p1 steady to 0.03
% row: [scenario t Pa(t) cummean
%       steadyPa]
scenp = [p1 p2 p2 0.03];
for sc = 1:4
    p = scenp(sc);
    s = mds(n, c1, c2, m, p);
    dist = zeros(1, m + 1);
    if sc <= 2
        dist(1) = 1;
    else
        dist = steadyDist(n, c1, c2, m, p1);
    end
    cum = 0;
    for t = 1:12
        pat = 0;
        for st = 0:m
            if st == m
                pat = pat + dist(st + 1) ...
                      *(s(3) + s(4));
            else
                pat = pat + dist(st + 1)*s(3);
            end
        end
        cum = cum + pat;
        row = [sc t pat cum/t s(1)];
        for j = 1:5, k = k + 1; V(k) = row(j); end
        nd = zeros(1, m + 1);
        for st = 0:m
            if st == m
                acc = s(3) + s(4);
            else
                acc = s(3);
            end
            ns = st + 1;
            if ns > m, ns = m; end
            nd(ns + 1) = nd(ns + 1) ...
                + dist(st + 1)*acc;
            nd(1) = nd(1) ...
                + dist(st + 1)*(1 - acc);
        end
        dist = nd;
    end
end

% ---------- (E) rectifying ----------
% row: [p AOQ ATI AOQsingle
%       ATIsingle AOQdouble ATIdouble
%       AOQrgs ATIrgs]
ps = [0.005 0.01 0.015 0.02 0.03 ...
      0.04 0.06 0.10];
for a = 1:8
    p = ps(a);
    row = [p aoqK(4, n, c1, c2, m, p, N) ...
           atiK(4, n, c1, c2, m, p, N) ...
           aoqK(1, n, c1, c2, m, p, N) ...
           atiK(1, n, c1, c2, m, p, N) ...
           aoqK(2, n, c1, c2, m, p, N) ...
           atiK(2, n, c1, c2, m, p, N) ...
           aoqK(3, n, c1, c2, m, p, N) ...
           atiK(3, n, c1, c2, m, p, N)];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end
% row: [kind AOQL pstar ATI(pstar)]
for kind = 1:4
    aq = aoqlK(kind, n, c1, c2, m, N);
    row = [kind aq(2) aq(1) ...
           atiK(kind, n, c1, c2, m, aq(1), N)];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end

% ---------- (F) economics ----------
% row: [p0 cd costMDS costSingle
%       costDouble costRGS]
ps = [0.005 0.01 0.02 0.03 0.06];
cds = [10 50 200];
for a = 1:5
    for b = 1:3
        p = ps(a);
        row = [p cds(b) ...
            ci*atiK(4, n, c1, c2, m, p, N) ...
            + cds(b)*N*aoqK(4, n, c1, c2, m, p, N) ...
            ci*atiK(1, n, c1, c2, m, p, N) ...
            + cds(b)*N*aoqK(1, n, c1, c2, m, p, N) ...
            ci*atiK(2, n, c1, c2, m, p, N) ...
            + cds(b)*N*aoqK(2, n, c1, c2, m, p, N) ...
            ci*atiK(3, n, c1, c2, m, p, N) ...
            + cds(b)*N*aoqK(3, n, c1, c2, m, p, N)];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (G) clustered samples ----------
% beta-binomial sample, lots
% independent
% row: [mu rho Pa pim PaBinom pimBinom]
mus = [0.01 0.03 0.06];
rhos = [0 0.02 0.05 0.10 0.20];
for a = 1:3
    for b = 1:5
        mu = mus(a); rho = rhos(b);
        s = mdsBB(n, c1, c2, m, mu, rho);
        sb = mds(n, c1, c2, m, mu);
        row = [mu rho s(1) s(2) sb(1) sb(2)];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (H) lot heterogeneity ----------
% lot p is mu-d or mu+d: drawn afresh
% per lot (iid) or one regime value
% for the whole stream (persistent)
% row: [mu d PaIid pimIid PaPersist
%       PaHom pimHom]
mus = [0.01 0.03];
ds = [0 0.005 0.01 0.02];
for a = 1:2
    for b = 1:4
        mu = mus(a); d = ds(b);
        if mu - d < 0.001
            d = mu - 0.001;
        end
        sl = mds(n, c1, c2, m, mu - d);
        sh = mds(n, c1, c2, m, mu + d);
        sm = mds(n, c1, c2, m, mu);
        ab = mdsAB((sl(3) + sh(3))/2, ...
                   (sl(4) + sh(4))/2, m);
        row = [mu d ab(1) ab(2) ...
               (sl(1) + sh(1))/2 sm(1) sm(2)];
        for j = 1:7, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (I) imperfect inspection ----------
% row: [p e Pa pim AOQship]
ps = [0.01 0.06];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        s = mds(n, c1, c2, m, p*(1 - e));
        aoq = s(1)*(p*(N - n) + e*p*n)/N;
        row = [p e s(1) s(2) aoq];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (J) finite lot ----------
% sample without replacement from
% each fresh lot, exact hypergeometric
% A and B
% row: [N p D Pa pim PaBinom pimBinom
%       Ahyp]
Ns = [2000 500];
ps = [0.01 0.03 0.06];
for a = 1:2
    for b = 1:3
        NN = Ns(a); p = ps(b);
        D = round(p*NN);
        s = mdsHyp(NN, D, n, c1, c2, m);
        sb = mds(n, c1, c2, m, p);
        row = [NN p D s(1) s(2) sb(1) sb(2) ...
               s(3)];
        for j = 1:8, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (K) ablations ----------
% m ladder at the chosen n, c1, c2
% row: [m Pa(p1) Pa(p2) pim(p1)
%       pim(p2)]
for mm = 1:6
    s1 = mds(n, c1, c2, mm, p1);
    s2 = mds(n, c1, c2, mm, p2);
    row = [mm s1(1) s2(1) s1(2) s2(2)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% n ladder at the chosen c1, c2, m
% row: [n Pa(p1) Pa(p2) pim(p1)]
ns = [30 34 38 42 46 55];
for a = 1:6
    s1 = mds(ns(a), c1, c2, m, p1);
    s2 = mds(ns(a), c1, c2, m, p2);
    row = [ns(a) s1(1) s2(1) s1(2)];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end
% c2 ladder at the chosen n, c1, m
% row: [c2 Pa(p1) Pa(p2) pim(p1)
%       pim(p2)]
for cc = 1:5
    s1 = mds(n, c1, cc, m, p1);
    s2 = mds(n, c1, cc, m, p2);
    row = [cc s1(1) s2(1) s1(2) s2(2)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (L) m = 1 identity ----------
% MDS at m = 1 against RGS at the
% same (46, 0, 2) of step 945
% row: [p PaMDSm1 PaRGS diff ASNmds
%       ASNrgs]
ps = [0.005 0.01 0.02 0.03 0.06 0.10];
for a = 1:6
    p = ps(a);
    s = mds(46, 0, 2, 1, p);
    row = [p s(1) paR(p) s(1) - paR(p) ...
           46 asnR(p)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function y = bcdf(c, n, p)
    % P(X <= c), X ~ Bin(n, p), pmf
    % recurrence from d = 0.
    if c < 0
        y = 0;
    elseif c >= n
        y = 1;
    else
        q = 1 - p;
        pm = q^n;
        y = pm;
        for d = 0:c-1
            pm = pm*(n - d)/(d + 1)*p/q;
            y = y + pm;
        end
    end
end

function y = bpmf(d, n, p)
    q = 1 - p;
    y = q^n;
    for j = 0:d-1
        y = y*(n - j)/(j + 1)*p/q;
    end
end

function s = mdsAB(A, B, m)
    % Steady state from A and B alone.
    % s = [Pa pim pi0]
    R = 1 - A - B;
    if R <= 1e-15
        s = [1 1 0];
    else
        geom = 0;
        for j = 0:m-1
            geom = geom + A^j;
        end
        pi0 = 1/(geom + A^m/R);
        pim = pi0*A^m/R;
        s = [A + B*pim pim pi0];
    end
end

function s = mds(n, c1, c2, m, p)
    % s = [Pa pim A B R]
    A = bcdf(c1, n, p);
    B = bcdf(c2, n, p) - A;
    ab = mdsAB(A, B, m);
    s = [ab(1) ab(2) A B 1 - A - B];
end

function dist = steadyDist(n, c1, c2, m, p)
    s = mds(n, c1, c2, m, p);
    ab = mdsAB(s(3), s(4), m);
    dist = zeros(1, m + 1);
    for j = 0:m-1
        dist(j + 1) = ab(3)*s(3)^j;
    end
    dist(m + 1) = ab(2);
end

function y = paS(p)
    y = bcdf(3, 110, p);
end

function y = paD(p)
    % double plan of step 893:
    % n1 = n2 = 67, c1 = 1, r1 = 3,
    % c2 = 3; only d1 = 2 continues
    y = bcdf(1, 67, p) ...
        + bpmf(2, 67, p)*bcdf(1, 67, p);
end

function y = asnD(p)
    y = 67 + 67*bpmf(2, 67, p);
end

function y = paR(p)
    % RGS plan of step 945: n = 46,
    % c1 = 0, c2 = 2
    A = bcdf(0, 46, p);
    R = 1 - bcdf(2, 46, p);
    y = A/(A + R);
end

function y = asnR(p)
    A = bcdf(0, 46, p);
    R = 1 - bcdf(2, 46, p);
    y = 46/(A + R);
end

function y = paK(kind, n, c1, c2, m, p)
    if kind == 1
        y = paS(p);
    elseif kind == 2
        y = paD(p);
    elseif kind == 3
        y = paR(p);
    else
        s = mds(n, c1, c2, m, p);
        y = s(1);
    end
end

function y = asnK(kind, n, c1, c2, m, p)
    if kind == 1
        y = 110;
    elseif kind == 2
        y = asnD(p);
    elseif kind == 3
        y = asnR(p);
    else
        y = n;
    end
end

function r = peakASN(kind, n, c1, c2, m)
    % ASN peak on p in [0.001, 0.2] by
    % golden section; r = [peak ppeak].
    % Single and MDS ASN are constant.
    if kind == 1
        r = [110 0];
    elseif kind == 4
        r = [n 0];
    else
        a = 0.001; b = 0.2;
        gr = (sqrt(5) - 1)/2;
        cc = b - gr*(b - a);
        d = a + gr*(b - a);
        fc = asnK(kind, n, c1, c2, m, cc);
        fd = asnK(kind, n, c1, c2, m, d);
        for t = 1:40
            if fc < fd
                a = cc; cc = d; fc = fd;
                d = a + gr*(b - a);
                fd = asnK(kind, n, c1, c2, m, d);
            else
                b = d; d = cc; fd = fc;
                cc = b - gr*(b - a);
                fc = asnK(kind, n, c1, c2, m, cc);
            end
        end
        pp = (a + b)/2;
        r = [asnK(kind, n, c1, c2, m, pp) pp];
    end
end

function y = aoqK(kind, n, c1, c2, m, p, N)
    y = p*paK(kind, n, c1, c2, m, p) ...
        *(N - asnK(kind, n, c1, c2, m, p))/N;
end

function y = atiK(kind, n, c1, c2, m, p, N)
    asn = asnK(kind, n, c1, c2, m, p);
    y = asn + (1 - paK(kind, n, c1, c2, m, p)) ...
        *(N - asn);
end

function r = aoqlK(kind, n, c1, c2, m, N)
    % AOQL by golden section on
    % p in [0.0001, 0.25];
    % r = [pstar aoql]
    a = 0.0001; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    cc = b - gr*(b - a);
    d = a + gr*(b - a);
    fc = aoqK(kind, n, c1, c2, m, cc, N);
    fd = aoqK(kind, n, c1, c2, m, d, N);
    for t = 1:40
        if fc < fd
            a = cc; cc = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoqK(kind, n, c1, c2, m, d, N);
        else
            b = d; d = cc; fd = fc;
            cc = b - gr*(b - a);
            fc = aoqK(kind, n, c1, c2, m, cc, N);
        end
    end
    pp = (a + b)/2;
    r = [pp aoqK(kind, n, c1, c2, m, pp, N)];
end

function d = designMDS(p1, alpha, p2, beta, mode)
    % Lexicographic design: smallest
    % n = 5..160, then smallest m,
    % then c2, then c1, subject to both
    % risks; c1 = 0..7, c2 = c1+1..9,
    % m = 1..6.  Mode 2 forces
    % c1 >= 1, mode 3 m <= 2, mode 4
    % m = 1.  Loops run in tie-break
    % order, so the first feasible
    % plan is the optimum.
    % d = [n c1 c2 m]
    d = [0 0 0 0];
    mmax = 6;
    if mode == 3, mmax = 2; end
    if mode == 4, mmax = 1; end
    for n = 5:160
        % cdf tables at both design
        % points, c = 0..9, shared by
        % every (c1, c2, m) at this n
        cdf1 = zeros(1, 10);
        cdf2 = zeros(1, 10);
        for c = 0:9
            cdf1(c + 1) = bcdf(c, n, p1);
            cdf2(c + 1) = bcdf(c, n, p2);
        end
        for m = 1:mmax
            for c2 = 1:9
                for c1 = 0:c2-1
                    if c1 > 7
                        continue;
                    end
                    if mode == 2 && c1 < 1
                        continue;
                    end
                    A1 = cdf1(c1 + 1);
                    B1 = cdf1(c2 + 1) - A1;
                    ab1 = mdsAB(A1, B1, m);
                    if ab1(1) < 1 - alpha
                        continue;
                    end
                    A2 = cdf2(c1 + 1);
                    B2 = cdf2(c2 + 1) - A2;
                    ab2 = mdsAB(A2, B2, m);
                    if ab2(1) > beta
                        continue;
                    end
                    d = [n c1 c2 m];
                    return;
                end
            end
        end
    end
end

function s = mdsBB(n, c1, c2, m, mu, rho)
    % Beta-binomial sample: mean mu,
    % intraclass rho; pmf by the P(0)
    % product and d recurrence.
    % s = [Pa pim]
    if rho == 0
        sb = mds(n, c1, c2, m, mu);
        s = [sb(1) sb(2)];
    else
        ab = 1/rho - 1;
        aa = mu*ab;
        bb = (1 - mu)*ab;
        pm = 1;
        for j = 0:n-1
            pm = pm*(bb + j)/(aa + bb + j);
        end
        A = pm;
        cdf2 = pm;
        for d = 0:c2-1
            pm = pm*(n - d)/(d + 1) ...
                 *(aa + d)/(bb + n - d - 1);
            cdf2 = cdf2 + pm;
            if d + 1 <= c1
                A = A + pm;
            end
        end
        ab2 = mdsAB(A, cdf2 - A, m);
        s = [ab2(1) ab2(2)];
    end
end

function s = mdsHyp(N, D, n, c1, c2, m)
    % Finite lot, sample without
    % replacement; hypergeometric pmf
    % at d = 0..c2 by product and
    % ratio.  s = [Pa pim A]
    pm = 1;
    for j = 0:n-1
        pm = pm*(N - D - j)/(N - j);
    end
    A = pm;
    cdf2 = pm;
    for d = 0:c2-1
        pm = pm*(D - d)/(d + 1)*(n - d) ...
             /(N - D - n + d + 1);
        cdf2 = cdf2 + pm;
        if d + 1 <= c1
            A = A + pm;
        end
    end
    ab = mdsAB(A, cdf2 - A, m);
    s = [ab(1) ab(2) A];
end
