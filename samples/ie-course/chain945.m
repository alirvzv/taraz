% Repetitive group sampling (RGS)
% acceptance plan (step 945): the
% repeat-until-decided mechanism of
% the acceptance-sampling thread.
% The thread already holds single
% sampling (acceptsamp.m, n = 110,
% c = 3), Wald sequential sampling
% one unit at a time (sprt.m),
% variables sampling (varsamp889.m),
% double sampling (doublesamp893.m),
% multiple sampling at group
% boundaries of the SPRT lines
% (multisamp897.m), skip-lot
% (skiplot901.m) and the continuous
% sampling chain (steps 909-941).
% A second SPRT step would repeat
% sprt.m, so this step closes the
% mechanism none of them has:
% repetitive group sampling
% (Sherman 1965; Montgomery,
% Introduction to Statistical
% Quality Control, ch. 15).  A
% group of n units is drawn; the
% lot is accepted if the group
% holds d <= c1 defectives,
% rejected if d >= c2 + 1, and a
% fresh group is drawn from the
% same lot while c1 < d <= c2.
% The group count is geometric, so
% with A = P(d <= c1) and
% R = P(d >= c2 + 1) at fraction
% defective p, exactly
%   Pa(p)  = A / (A + R),
%   ASN(p) = n / (A + R),
%   P(repeat) = 1 - A - R =: q,
%   P(T >= t) = q^(t-1).
% The number of groups is
% independent of the accept/reject
% outcome, since P(T = t, accept)
% = q^(t-1) A, which the
% rectifying formulas use.
%
% Design targets identical to
% acceptsamp.m, sprt.m,
% doublesamp893.m and
% multisamp897.m so every plan
% compares head to head: producer
% p1 = 0.01, alpha = 0.05;
% consumer p2 = 0.06, beta = 0.10.
% The main design minimises
% ASN(p1) over n = 5..160,
% c1 = 0..7, c2 = c1+1..9 under
% the exact binomial, ties broken
% by ASN(p2), then n, c1, c2.
% Part (A) also designs for
% ASN(p2), for the ASN peak, and
% under c1 >= 1, and redoes the
% main design at four other
% (alpha, beta) pairs.  The
% witness repeats every search on
% a wider domain (n to 400) and
% re-derives Pa and ASN by
% explicit geometric summation
% over groups and by Monte Carlo,
% not from the closed forms.
%
% Parts: (B) OC and ASN curves
% against the single plan
% (n = 110, c = 3) and the double
% plan of step 893 (n1 = n2 = 67,
% c1 = 1, r1 = 3, c2 = 3), with
% the group-count tail.  (C) the
% three chosen plans head to
% head, ASN peak by golden
% section.  (D) forced truncation
% at G groups: a lot still in the
% repeat zone at group G is
% accepted (rule 1, d <= c2 there)
% or rejected (rule 2); the
% truncation probability q^(G-1)
% is printed, not hidden.
% (E) rectifying inspection at
% lot size N = 2000: rejected
% lots screened 100%, defectives
% replaced, AOQ = p Pa (N-ASN)/N
% and ATI = ASN + (1-Pa)(N-ASN),
% AOQL by golden section.
% (F) lot economics: inspection
% ci = 2 per unit, shipped
% defective cd, cost per lot
% ci*ATI + cd*N*AOQ.  (G)
% clustered defectives inside a
% group: d beta-binomial with
% mean mu and intraclass rho,
% groups independent.  (H) lot
% heterogeneity: the lot's own p
% is mu-d or mu+d with equal
% weight and every group of the
% lot shares it, so repetition
% cannot escape a bad lot.
% (I) imperfect inspection: a
% defective under inspection is
% missed with probability e; the
% decision sees p(1-e) and missed
% defectives in inspected units
% ship.  (J) finite lot: groups
% drawn without replacement from
% N units with D = pN defectives,
% exact dynamic program over the
% remaining defectives.  (K)
% ablations in n and in c2.
%
% Taraz has no binomcdf, so the
% binomial tail is the pmf
% recurrence summed to c, as in
% acceptsamp.m and sprt.m; that
% absence is the only interpreter
% gap of this step.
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
% row: [mode n c1 c2 Pa(p1) Pa(p2)
%       ASN(p1) ASN(p2) q(p1) q(p2)]
% mode 1 min ASN(p1), mode 2 min
% ASN(p2), mode 3 min ASN peak,
% mode 4 min ASN(p1) with c1 >= 1
des = zeros(4, 10);
for mode = 1:4
    d = designRGS(p1, alpha, p2, beta, mode);
    s1 = rgs(d(1), d(2), d(3), p1);
    s2 = rgs(d(1), d(2), d(3), p2);
    row = [mode d(1) d(2) d(3) s1(1) s2(1) ...
           s1(2) s2(2) s1(3) s2(3)];
    des(mode, :) = row;
    for j = 1:10, k = k + 1; V(k) = row(j); end
end
% chosen design, read off mode 1
n = des(1, 2); c1 = des(1, 3); c2 = des(1, 4);
% sensitivity: main design at other
% risk pairs
% row: [alpha beta n c1 c2 Pa(p1)
%       Pa(p2) ASN(p1) ASN(p2) peak]
pairs = [0.01 0.10; 0.05 0.05; ...
         0.10 0.10; 0.05 0.20];
for a = 1:4
    d = designRGS(p1, pairs(a, 1), p2, ...
                  pairs(a, 2), 1);
    s1 = rgs(d(1), d(2), d(3), p1);
    s2 = rgs(d(1), d(2), d(3), p2);
    pk = peakASN(3, d(1), d(2), d(3));
    row = [pairs(a, 1) pairs(a, 2) d(1) ...
           d(2) d(3) s1(1) s2(1) s1(2) ...
           s2(2) pk(1)];
    for j = 1:10, k = k + 1; V(k) = row(j); end
end

% ---------- (B) curves ----------
% row: [p Pa ASN q q^2 q^4 q^9
%       PaSingle PaDouble ASNDouble]
ps = [0.001 0.002 0.005 0.01 0.015 ...
      0.02 0.03 0.04 0.06 0.08 0.10 0.15];
for a = 1:12
    p = ps(a);
    s = rgs(n, c1, c2, p);
    row = [p s(1) s(2) s(3) s(3)^2 s(3)^4 ...
           s(3)^9 paS(p) paD(p) asnD(p)];
    for j = 1:10, k = k + 1; V(k) = row(j); end
end

% ---------- (C) chosen plans ----------
% kind 1 single (110, 3), kind 2
% double of step 893, kind 3 RGS
% row: [kind Pa(p1) Pa(p2) ASN(p1)
%       ASN(p2) peak ppeak Pa(0.02)
%       Pa(0.03) ASN(0.03) AOQL]
for kind = 1:3
    pk = peakASN(kind, n, c1, c2);
    aq = aoqlK(kind, n, c1, c2, N);
    row = [kind paK(kind, n, c1, c2, p1) ...
           paK(kind, n, c1, c2, p2) ...
           asnK(kind, n, c1, c2, p1) ...
           asnK(kind, n, c1, c2, p2) ...
           pk(1) pk(2) ...
           paK(kind, n, c1, c2, 0.02) ...
           paK(kind, n, c1, c2, 0.03) ...
           asnK(kind, n, c1, c2, 0.03) aq(2)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (D) truncation ----------
% row: [G Pa(p1)acc Pa(p2)acc
%       ASN(p1) ASN(p2) Pa(0.03)acc
%       ASN(0.03) truncprob(0.03)
%       Pa(p1)rej Pa(p2)rej]
for G = 1:8
    t1 = truncRGS(n, c1, c2, p1, G, 1);
    t2 = truncRGS(n, c1, c2, p2, G, 1);
    t3 = truncRGS(n, c1, c2, 0.03, G, 1);
    r1 = truncRGS(n, c1, c2, p1, G, 2);
    r2 = truncRGS(n, c1, c2, p2, G, 2);
    row = [G t1(1) t2(1) t1(2) t2(2) ...
           t3(1) t3(2) t3(3) r1(1) r2(1)];
    for j = 1:10, k = k + 1; V(k) = row(j); end
end

% ---------- (E) rectifying ----------
% row: [p AOQ ATI AOQsingle
%       ATIsingle AOQdouble ATIdouble]
ps = [0.005 0.01 0.015 0.02 0.03 ...
      0.04 0.06 0.10];
for a = 1:8
    p = ps(a);
    row = [p aoqK(3, n, c1, c2, p, N) ...
           atiK(3, n, c1, c2, p, N) ...
           aoqK(1, n, c1, c2, p, N) ...
           atiK(1, n, c1, c2, p, N) ...
           aoqK(2, n, c1, c2, p, N) ...
           atiK(2, n, c1, c2, p, N)];
    for j = 1:7, k = k + 1; V(k) = row(j); end
end
% row: [kind AOQL pstar ATI(pstar)]
for kind = 1:3
    aq = aoqlK(kind, n, c1, c2, N);
    row = [kind aq(2) aq(1) ...
           atiK(kind, n, c1, c2, aq(1), N)];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end

% ---------- (F) economics ----------
% row: [p0 cd costRGS costSingle
%       costDouble]
ps = [0.005 0.01 0.02 0.03 0.06];
cds = [10 50 200];
for a = 1:5
    for b = 1:3
        p = ps(a);
        row = [p cds(b) ...
            ci*atiK(3, n, c1, c2, p, N) ...
            + cds(b)*N*aoqK(3, n, c1, c2, p, N) ...
            ci*atiK(1, n, c1, c2, p, N) ...
            + cds(b)*N*aoqK(1, n, c1, c2, p, N) ...
            ci*atiK(2, n, c1, c2, p, N) ...
            + cds(b)*N*aoqK(2, n, c1, c2, p, N)];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (G) clustered groups ----------
% beta-binomial group, groups
% independent
% row: [mu rho Pa ASN PaBinom
%       ASNBinom]
mus = [0.01 0.03 0.06];
rhos = [0 0.02 0.05 0.10 0.20];
for a = 1:3
    for b = 1:5
        mu = mus(a); rho = rhos(b);
        s = rgsBB(n, c1, c2, mu, rho);
        sb = rgs(n, c1, c2, mu);
        row = [mu rho s(1) s(2) sb(1) sb(2)];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (H) lot heterogeneity ----------
% lot p is mu-d or mu+d, shared by
% every group of the lot
% row: [mu d PaMix ASNMix PaHom
%       ASNHom]
mus = [0.01 0.03];
ds = [0 0.005 0.01 0.02];
for a = 1:2
    for b = 1:4
        mu = mus(a); d = ds(b);
        if mu - d < 0.001
            d = mu - 0.001;
        end
        sl = rgs(n, c1, c2, mu - d);
        sh = rgs(n, c1, c2, mu + d);
        sm = rgs(n, c1, c2, mu);
        row = [mu d (sl(1) + sh(1))/2 ...
               (sl(2) + sh(2))/2 sm(1) sm(2)];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (I) imperfect inspection ----------
% row: [p e Pa ASN AOQship]
ps = [0.01 0.06];
es = [0 0.02 0.05 0.10];
for a = 1:2
    for b = 1:4
        p = ps(a); e = es(b);
        s = rgs(n, c1, c2, p*(1 - e));
        aoq = s(1)*(p*(N - s(2)) ...
              + e*p*s(2))/N;
        row = [p e s(1) s(2) aoq];
        for j = 1:5, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (J) finite lot ----------
% groups without replacement, exact
% DP over remaining defectives
% row: [N p D Pa ASN Egroups
%       residual PaBinom ASNBinom]
Ns = [2000 500];
ps = [0.01 0.03 0.06];
for a = 1:2
    for b = 1:3
        NN = Ns(a); p = ps(b);
        D = round(p*NN);
        s = rgsHyp(NN, D, n, c1, c2);
        sb = rgs(n, c1, c2, p);
        row = [NN p D s(1) s(2) s(3) s(4) ...
               sb(1) sb(2)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (K) ablations ----------
% n ladder at c1 = 0, c2 = 2
% row: [n Pa(p1) Pa(p2) ASN(p1)
%       ASN(p2) peak]
ns = [30 38 46 55 67 80];
for a = 1:6
    s1 = rgs(ns(a), 0, 2, p1);
    s2 = rgs(ns(a), 0, 2, p2);
    pk = peakASN(3, ns(a), 0, 2);
    row = [ns(a) s1(1) s2(1) s1(2) ...
           s2(2) pk(1)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% c2 ladder at n = 46, c1 = 0
% row: [c2 Pa(p1) Pa(p2) ASN(p1)
%       ASN(p2)]
for cc = 1:5
    s1 = rgs(46, 0, cc, p1);
    s2 = rgs(46, 0, cc, p2);
    row = [cc s1(1) s2(1) s1(2) s2(2)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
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

function s = rgs(n, c1, c2, p)
    % s = [Pa ASN q A R]
    A = bcdf(c1, n, p);
    R = 1 - bcdf(c2, n, p);
    s = [A/(A + R) n/(A + R) 1 - A - R A R];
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

function y = paK(kind, n, c1, c2, p)
    if kind == 1
        y = paS(p);
    elseif kind == 2
        y = paD(p);
    else
        s = rgs(n, c1, c2, p);
        y = s(1);
    end
end

function y = asnK(kind, n, c1, c2, p)
    if kind == 1
        y = 110;
    elseif kind == 2
        y = asnD(p);
    else
        s = rgs(n, c1, c2, p);
        y = s(2);
    end
end

function r = peakASN(kind, n, c1, c2)
    % ASN peak on p in [0.001, 0.2] by
    % golden section; r = [peak ppeak].
    % Single plan ASN is constant.
    if kind == 1
        r = [110 0];
    else
        a = 0.001; b = 0.2;
        gr = (sqrt(5) - 1)/2;
        cc = b - gr*(b - a);
        d = a + gr*(b - a);
        fc = asnK(kind, n, c1, c2, cc);
        fd = asnK(kind, n, c1, c2, d);
        for t = 1:40
            if fc < fd
                a = cc; cc = d; fc = fd;
                d = a + gr*(b - a);
                fd = asnK(kind, n, c1, c2, d);
            else
                b = d; d = cc; fd = fc;
                cc = b - gr*(b - a);
                fc = asnK(kind, n, c1, c2, cc);
            end
        end
        pp = (a + b)/2;
        r = [asnK(kind, n, c1, c2, pp) pp];
    end
end

function y = aoqK(kind, n, c1, c2, p, N)
    y = p*paK(kind, n, c1, c2, p) ...
        *(N - asnK(kind, n, c1, c2, p))/N;
end

function y = atiK(kind, n, c1, c2, p, N)
    asn = asnK(kind, n, c1, c2, p);
    y = asn + (1 - paK(kind, n, c1, c2, p)) ...
        *(N - asn);
end

function r = aoqlK(kind, n, c1, c2, N)
    % AOQL by golden section on
    % p in [0.0001, 0.25];
    % r = [pstar aoql]
    a = 0.0001; b = 0.25;
    gr = (sqrt(5) - 1)/2;
    cc = b - gr*(b - a);
    d = a + gr*(b - a);
    fc = aoqK(kind, n, c1, c2, cc, N);
    fd = aoqK(kind, n, c1, c2, d, N);
    for t = 1:40
        if fc < fd
            a = cc; cc = d; fc = fd;
            d = a + gr*(b - a);
            fd = aoqK(kind, n, c1, c2, d, N);
        else
            b = d; d = cc; fd = fc;
            cc = b - gr*(b - a);
            fc = aoqK(kind, n, c1, c2, cc, N);
        end
    end
    pp = (a + b)/2;
    r = [pp aoqK(kind, n, c1, c2, pp, N)];
end

function d = designRGS(p1, alpha, p2, beta, mode)
    % Exhaustive design on n = 5..160,
    % c1 = 0..7, c2 = c1+1..9.
    % mode 1 min ASN(p1), mode 2 min
    % ASN(p2), mode 3 min ASN peak,
    % mode 4 min ASN(p1) with c1 >= 1;
    % ties by the other ASN, n, c1, c2.
    % d = [n c1 c2]
    best = [0 0 0];
    bobj = 1e18; bsec = 1e18;
    for n = 5:160
        % cdf tables at both design
        % points, c = 0..9, shared by
        % every (c1, c2) pair at this n
        cdf1 = zeros(1, 10);
        cdf2 = zeros(1, 10);
        for c = 0:9
            cdf1(c + 1) = bcdf(c, n, p1);
            cdf2(c + 1) = bcdf(c, n, p2);
        end
        for c1 = 0:7
            if mode == 4 && c1 < 1
                continue;
            end
            A1 = cdf1(c1 + 1);
            A2 = cdf2(c1 + 1);
            for c2 = c1+1:9
                R1 = 1 - cdf1(c2 + 1);
                if A1/(A1 + R1) < 1 - alpha
                    continue;
                end
                R2 = 1 - cdf2(c2 + 1);
                if A2/(A2 + R2) > beta
                    continue;
                end
                asn1 = n/(A1 + R1);
                asn2 = n/(A2 + R2);
                if mode == 2
                    obj = asn2; sec = asn1;
                elseif mode == 3
                    % peak >= ASN at either
                    % design point: prune
                    if max(asn1, asn2) >= bobj
                        continue;
                    end
                    pk = peakASN(3, n, c1, c2);
                    obj = pk(1); sec = asn1;
                else
                    obj = asn1; sec = asn2;
                end
                take = 0;
                if obj < bobj - 1e-12
                    take = 1;
                elseif obj < bobj + 1e-12 ...
                        && sec < bsec - 1e-12
                    take = 1;
                end
                if take == 1
                    bobj = obj; bsec = sec;
                    best = [n c1 c2];
                end
            end
        end
    end
    d = best;
end

function t = truncRGS(n, c1, c2, p, G, rule)
    % Truncation at G groups.  Rule 1:
    % repeat zone at group G accepts;
    % rule 2: it rejects.
    % t = [Pa ASN truncprob], where
    % truncprob = P(reach group G)
    % = q^(G-1) and ASN counts the
    % capped group count.
    s = rgs(n, c1, c2, p);
    A = s(4); R = s(5); q = s(3);
    geom = 0;
    for g = 0:G-1
        geom = geom + q^g;
    end
    pa = A*geom;
    if rule == 1
        pa = pa + q^(G-1)*q;
    end
    t = [pa n*geom q^(G-1)];
end

function s = rgsBB(n, c1, c2, mu, rho)
    % Beta-binomial group: mean mu,
    % intraclass rho; pmf by the
    % P(0) product and d recurrence.
    % s = [Pa ASN]
    if rho == 0
        sb = rgs(n, c1, c2, mu);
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
        R = 1 - cdf2;
        s = [A/(A + R) n/(A + R)];
    end
end

function s = rgsHyp(N, D, n, c1, c2)
    % Finite lot, groups without
    % replacement.  Distribution over
    % remaining defectives; a group
    % accepts at d <= c1, rejects at
    % d >= c2 + 1, else repeats with
    % the defectives found removed.
    % s = [Pa ASN Egroups residual]
    dist = zeros(1, D + 1);
    dist(D + 1) = 1;
    pa = 0; egr = 0; drawn = 0;
    g = 0;
    alive = 1;
    while alive > 1e-15 && g < 60 ...
            && N - drawn >= n
        g = g + 1;
        egr = egr + alive;
        nd = zeros(1, D + 1);
        Nrem = N - drawn;
        for rem = 0:D
            w = dist(rem + 1);
            if w == 0
                continue;
            end
            % hypergeometric pmf at
            % d = 0..c2 by product and
            % ratio; tail beyond c2 is
            % the reject mass
            pm = 1;
            for j = 0:n-1
                pm = pm*(Nrem - rem - j) ...
                     /(Nrem - j);
            end
            cdfc = pm;
            if c1 >= 0
                pa = pa + w*pm;
            end
            for d = 0:c2-1
                pm = pm*(rem - d)/(d + 1) ...
                    *(n - d) ...
                    /(Nrem - rem - n + d + 1);
                cdfc = cdfc + pm;
                if d + 1 <= c1
                    pa = pa + w*pm;
                elseif rem - d >= 1
                    nd(rem - d) = nd(rem - d) ...
                        + w*pm;
                end
            end
        end
        dist = nd;
        drawn = drawn + n;
        alive = sum(dist);
    end
    s = [pa n*egr egr alive];
end
