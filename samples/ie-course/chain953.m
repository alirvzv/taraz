% Retrial queue (step 953): the
% hang-up-and-redial mechanism none
% of the queueing samples has.  The
% thread already holds M/M/1 and
% Erlang C (queue.m, erlangc.m),
% Erlang A/C staffing, M/G/1
% (mg1.m, kingman.m), vacations
% (mg1vac.m), priorities (cobham.m,
% priority.m, srpt.m, pshare.m),
% polling, finite capacity
% (mmck.m), Naor admission, machine
% repair, Jackson networks and MVA;
% in every one of them a customer
% who cannot be served either waits
% in line or is lost.  Here the
% customer who finds the single
% agent busy hangs up, joins an
% invisible orbit, and redials after
% an exponential time of rate theta
% per orbiting customer (linear
% retrial, Falin and Templeton).
% A redial that finds the agent idle
% enters service; a redial that
% finds the agent busy fails and the
% customer stays in orbit.  Arrivals
% are Poisson at rate lam, service
% is exponential at rate mu, and the
% system is stable exactly when
% rho = lam/mu < 1, as in M/M/1 --
% but the orbit is not the M/M/1
% queue: the agent can sit idle
% while customers wait in orbit,
% because nobody is on the line.
%
% Exact steady state.  With p0n and
% p1n the probabilities of agent
% idle/busy with n in orbit, balance
% gives (lam + n theta) p0n = mu p1n
% and the idle-orbit generating
% function is
%   P0(z) = (1-rho) ((mu-lam)/
%           (mu-lam z))^(lam/theta),
% so conditional on idle the orbit
% is negative binomial and
%   p00 = (1-rho)^(1+lam/theta),
%   p0,n+1 = p0n rho (n+a)/(n+1),
%   a = lam/theta.
% The mean orbit size is exactly
%   E[N] = rho^2/(1-rho)
%          + lam^2/(theta (mu-lam)),
% the M/M/1 mean queue plus a
% retrial penalty that decays only
% as 1/theta.  The agent is still
% idle a fraction 1-rho of the time,
% but part of that idle time is
% wasted with a nonempty orbit.
% Attempts run at rate theta E[N],
% of which lam rho succeed.
%
% Design problem, synthetic data
% stated plainly: a one-agent desk
% with lam = 24 calls per hour.
% The agent speed tier mu is chosen
% from a menu {26,28,30,32,34} at
% hourly price 170 + 15.25(mu-26)
% + 0.875(mu-26)^2 (tooling and
% overtime), and the redial prompt
% rate theta from a menu
% {2,3,4,6,8,12,16,24,32,48} per
% hour.  Orbit waiting costs
% h = 20 per customer-hour and each
% redial attempt costs ca = 0.5
% (telecom and annoyance); a lost
% customer costs 60.  Part (A)
% minimises price + h E[N] +
% ca theta E[N] over the menus,
% also under a redial-etiquette cap
% theta <= 6, a fixed tier mu = 30,
% a service target E[N] <= 4 and an
% attempt budget theta E[N] <= 100,
% and redoes the design at four
% other (h, ca) pairs.  The witness
% repeats the search, checks the
% continuous optimum nearby, and
% re-derives every number from
% scipy distributions, sparse
% Markov-chain solves and seeded
% discrete-event simulation.
%
% Parts: (B) load curves at the
% chosen design.  (C) rivals head
% to head: the M/M/1 hold queue,
% the M/M/1/1 loss system, the
% chosen retrial design, slow
% redial theta = 6, and a constant-
% rate callback scheduler.  (D)
% transients by matrix exponential
% of the truncated generator: cold
% starts, a load shift 24 to 29 and
% recovery.  (E) the price of
% redial speed: cost against theta
% and the closed-form optimum
% theta* = sqrt(h B/(ca A)) with
% A = rho^2/(1-rho), B =
% lam^2/(mu-lam).  (F) constant
% retrial rate theta0 in total
% (one callback scheduler polls the
% whole orbit): stability then needs
% theta0 > lam^2/(mu-lam), a second
% stability wall M/M/1 does not
% have; solved by truncated chain.
% (G) finite orbit capacity K,
% arrivals who find the agent busy
% and the orbit full are lost.
% (H) abandonment from orbit at rate
% gamma per customer.  (I) design
% robustness: actual load, redial
% rate or agent speed differ from
% design, regret against redesign.
% (J) the orbit distribution,
% percentiles and conditional means.
% (K) ablations in mu and h.
% (L) identities: theta to infinity
% recovers the M/M/1 queue, idle
% fraction, attempt balance.
%
% Taraz has nbincdf, but no joint
% idle/busy-by-orbit distribution,
% so the orbit law is the p0n
% recurrence above with
% p1n = (lam + n theta)/mu p0n;
% that absence is the only
% interpreter gap of this step.
%
% Output is numbers only, in the
% order the witness consumes them.

V = zeros(1, 3000);
k = 0;

lam = 24; h = 20; ca = 0.5; lost = 60;
hdr = [lam h ca lost 6 4];
for j = 1:6, k = k + 1; V(k) = hdr(j); end

% ---------- (A) designs ----------
% row: [mode mu theta price EN
%       attempts cost waitMin rho
%       PidleOrbit P(N>=10)]
% mode 1 joint, 2 theta <= 6,
% mode 3 mu = 30, mode 4 EN <= 4,
% mode 5 attempts <= 100
des = zeros(5, 11);
for mode = 1:5
    d = designRet(lam, h, ca, mode);
    mu = d(1); th = d(2);
    s = distStats(lam, mu, th);
    row = [mode mu th priceMu(mu) s(1) ...
           th*s(1) costRet(lam, mu, th, h, ca) ...
           60*s(1)/lam lam/mu s(4) s(7)];
    des(mode, :) = row;
    for j = 1:11, k = k + 1; V(k) = row(j); end
end
% chosen design, read off mode 1
mu = des(1, 2); th = des(1, 3);
% sensitivity: joint design at other
% (h, ca) pairs
% row: [h ca mu theta EN cost attempts]
pairs = [10 0.5; 40 0.5; 20 0.1; 20 2];
for a = 1:4
    d = designRet(lam, pairs(a, 1), ...
                  pairs(a, 2), 1);
    e = enRet(lam, d(1), d(2));
    row = [pairs(a, 1) pairs(a, 2) d(1) ...
           d(2) e costRet(lam, d(1), d(2), ...
           pairs(a, 1), pairs(a, 2)) d(2)*e];
    for j = 1:7, k = k + 1; V(k) = row(j); end
end

% ---------- (B) load curves ----------
% row: [lam rho EN var PidleOrbit
%       ENidle ENbusy P(N>=10)
%       P(N>=20) attempts waitMin
%       sojournMin]
lams = [12 16 20 22 24 26 28 29 30 31];
for a = 1:10
    la = lams(a);
    s = distStats(la, mu, th);
    row = [la la/mu s(1) s(2) s(4) s(5) ...
           s(6) s(7) s(8) th*s(1) ...
           60*s(1)/la 60*(s(1)/la + 1/mu)];
    for j = 1:12, k = k + 1; V(k) = row(j); end
end

% ---------- (C) rivals ----------
% kind 1 M/M/1 hold queue at mu,
% kind 2 M/M/1/1 loss, kind 3 chosen
% retrial, kind 4 retrial theta = 6,
% kind 5 constant-rate scheduler
% theta0 = 144 (the chosen design's
% attempt rate, spent as one poll)
% row: [kind ENorBlock waitMin
%       attempts lostRate served cost
%       pricePart waitPart otherPart]
rho = lam/mu;
Aq = rho^2/(1 - rho);
for kind = 1:5
    if kind == 1
        row = [1 Aq 60*Aq/lam 0 0 lam ...
               priceMu(mu) + h*Aq ...
               priceMu(mu) h*Aq 0];
    elseif kind == 2
        bl = rho/(1 + rho);
        row = [2 bl 0 0 lam*bl lam*(1 - bl) ...
               priceMu(mu) + lost*lam*bl ...
               priceMu(mu) 0 lost*lam*bl];
    elseif kind == 3
        e = enRet(lam, mu, th);
        row = [3 e 60*e/lam th*e 0 lam ...
               costRet(lam, mu, th, h, ca) ...
               priceMu(mu) h*e ca*th*e];
    elseif kind == 4
        e = enRet(lam, mu, 6);
        row = [4 e 60*e/lam 6*e 0 lam ...
               costRet(lam, mu, 6, h, ca) ...
               priceMu(mu) h*e ca*6*e];
    else
        cs = chainSolve(lam, mu, 144, 2, 0, 340);
        row = [5 cs(1) 60*cs(1)/lam cs(4) 0 lam ...
               priceMu(mu) + h*cs(1) + ca*cs(4) ...
               priceMu(mu) h*cs(1) ca*cs(4)];
    end
    for j = 1:10, k = k + 1; V(k) = row(j); end
end

% ---------- (D) transients ----------
% scenario 1 cold start at lam,
% 2 shift 24 to 29 from the lam
% steady state, 3 recovery 29 to 24
% from the 29 steady state,
% 4 cold start at 29
% row: [scenario t EN Pbusy
%       PidleOrbit steadyEN]
NN = 200;
ts = [0 0.25 0.5 1 1.5 2 3 4 6 8];
for sc = 1:4
    if sc == 1
        la = lam; v0 = zeros(1, 2*NN + 2);
        v0(1) = 1;
    elseif sc == 2
        la = 29; v0 = steadyVec(lam, mu, th, NN);
    elseif sc == 3
        la = lam; v0 = steadyVec(29, mu, th, NN);
    else
        la = 29; v0 = zeros(1, 2*NN + 2);
        v0(1) = 1;
    end
    Q = buildQ(la, mu, th, NN);
    ste = enRet(la, mu, th);
    for a = 1:10
        v = v0*expm(Q*ts(a));
        en = 0; pb = 0; pio = 0;
        for n = 0:NN
            en = en + n*(v(n + 1) + v(NN + 2 + n));
            pb = pb + v(NN + 2 + n);
            if n > 0
                pio = pio + v(n + 1);
            end
        end
        row = [sc ts(a) en pb pio ste];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (E) price of redial ----------
% theta ladder at the chosen mu
% row: [theta EN attempts waitCost
%       attemptCost totalCost]
ths = [2 3 4 6 8 12 16 24 32 48 96];
for a = 1:11
    e = enRet(lam, mu, ths(a));
    row = [ths(a) e ths(a)*e h*e ca*ths(a)*e ...
           costRet(lam, mu, ths(a), h, ca)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% closed-form optimum at the chosen mu
% row: [thetaStar EN cost]
Bq = lam^2/(mu - lam);
tstar = sqrt(h*Bq/(ca*Aq));
row = [tstar enRet(lam, mu, tstar) ...
       costRet(lam, mu, tstar, h, ca)];
for j = 1:3, k = k + 1; V(k) = row(j); end

% ---------- (F) constant retrial ----------
% one scheduler polls the whole
% orbit at total rate theta0;
% stability wall theta0 > 72
% row: [theta0 EN attempts Pidle
%       cost theta0/wall]
th0s = [90 110 144 200 288 576];
wall = lam^2/(mu - lam);
for a = 1:6
    cs = chainSolve(lam, mu, th0s(a), 2, 0, 340);
    row = [th0s(a) cs(1) cs(4) cs(2) ...
           priceMu(mu) + h*cs(1) + ca*cs(4) ...
           th0s(a)/wall];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (G) finite orbit ----------
% row: [K EN blockProb lostRate
%       served Pidle cost]
Ks = [3 5 8 12 20 30];
for a = 1:6
    cs = chainSolve(lam, mu, th, 3, 0, Ks(a));
    row = [Ks(a) cs(1) cs(5) cs(3) ...
           lam - cs(3) cs(2) ...
           priceMu(mu) + h*cs(1) ...
           + ca*th*cs(1) + lost*cs(3)];
    for j = 1:7, k = k + 1; V(k) = row(j); end
end

% ---------- (H) abandonment ----------
% row: [gamma EN lostRate served
%       Pidle cost]
gams = [0 0.25 0.5 1 2 4];
for a = 1:6
    cs = chainSolve(lam, mu, th, 4, gams(a), 170);
    row = [gams(a) cs(1) cs(3) lam - cs(3) ...
           cs(2) priceMu(mu) + h*cs(1) ...
           + ca*th*cs(1) + lost*cs(3)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (I) robustness ----------
% actual (lam, theta, mu) against
% the chosen design; regret is
% against a full menu redesign at
% the actual load
% row: [case lamA thetaA muA EN
%       costActual costRedesign regret]
cases = [24 32 32; 20 32 32; 28 32 32; ...
         24 16 32; 24 64 32; 24 32 30; ...
         28 16 32];
for a = 1:7
    la = cases(a, 1); ta = cases(a, 2);
    ma = cases(a, 3);
    e = enRet(la, ma, ta);
    cact = priceMu(mu) + h*e + ca*ta*e;
    d = designRet(la, h, ca, 1);
    cred = costRet(la, d(1), d(2), h, ca);
    row = [a la ta ma e cact cred cact - cred];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

% ---------- (J) distribution ----------
% row: [n P(N=n) P(N<=n) P(N>=n)]
pm = orbitPmf(lam, mu, th, 200);
cdf = 0;
for n = 0:25
    cdf = cdf + pm(n + 1);
    tail = 0;
    for j = n:200
        tail = tail + pm(j + 1);
    end
    row = [n pm(n + 1) cdf tail];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end
% row: [p50 p90 p95 p99 Fano ENidle
%       ENbusy]
s = distStats(lam, mu, th);
qs = [0.5 0.9 0.95 0.99];
pct = zeros(1, 4);
for a = 1:4
    cdf = 0; pn = 0;
    for n = 0:200
        cdf = cdf + pm(n + 1);
        if cdf >= qs(a)
            pn = n;
            break;
        end
    end
    pct(a) = pn;
end
row = [pct(1) pct(2) pct(3) pct(4) ...
       s(2)/s(1) s(5) s(6)];
for j = 1:7, k = k + 1; V(k) = row(j); end

% ---------- (K) ablations ----------
% mu ladder at the chosen theta
% row: [mu EN cost attempts]
mus = [26 28 30 32 34];
for a = 1:5
    e = enRet(lam, mus(a), th);
    row = [mus(a) e ...
           costRet(lam, mus(a), th, h, ca) th*e];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end
% h ladder, closed-form theta* at mu
% row: [h thetaStar EN costAtStar]
hs = [5 10 20 40 80];
for a = 1:5
    ts2 = sqrt(hs(a)*Bq/(ca*Aq));
    row = [hs(a) ts2 enRet(lam, mu, ts2) ...
           costRet(lam, mu, ts2, hs(a), ca)];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end

% ---------- (L) identities ----------
% theta to infinity against M/M/1
% row: [theta EN Aq diff]
ths2 = [32 320 3200 32000];
for a = 1:4
    e = enRet(lam, mu, ths2(a));
    row = [ths2(a) e Aq e - Aq];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end
% row: [Pidle 1-rho theta*ENidleMass
%       lam*rho served lam p00
%       (1-rho)^(1+lam/theta)]
row = [s(3) 1 - rho th*s(11) lam*rho ...
       mu*s(10) lam s(9) ...
       (1 - rho)^(1 + lam/th)];
for j = 1:8, k = k + 1; V(k) = row(j); end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function y = priceMu(mu)
    y = 170 + 15.25*(mu - 26) ...
        + 0.875*(mu - 26)^2;
end

function y = enRet(lam, mu, th)
    rho = lam/mu;
    y = rho^2/(1 - rho) ...
        + lam^2/(th*(mu - lam));
end

function y = costRet(lam, mu, th, h, ca)
    e = enRet(lam, mu, th);
    y = priceMu(mu) + h*e + ca*th*e;
end

function s = distStats(lam, mu, th)
    % s = [EN var Pidle PidleOrbit
    %      ENidle ENbusy P(N>=10)
    %      P(N>=20) p00 Pbusy ENidleMass]
    % p0n recurrence, p1n from balance.
    rho = lam/mu;
    a = lam/th;
    p0 = (1 - rho)^(1 + a);
    EN = 0; EN2 = 0; pidle = 0; pio = 0;
    en0 = 0; en1 = 0; p10 = 0; p20 = 0;
    p00 = p0;
    for n = 0:1500
        p1 = (lam + n*th)/mu*p0;
        pm = p0 + p1;
        EN = EN + n*pm;
        EN2 = EN2 + n*n*pm;
        pidle = pidle + p0;
        en0 = en0 + n*p0;
        en1 = en1 + n*p1;
        if n > 0
            pio = pio + p0;
        end
        if n >= 10
            p10 = p10 + pm;
        end
        if n >= 20
            p20 = p20 + pm;
        end
        if n > 60 && pm < 1e-16
            break;
        end
        p0 = p0*rho*(n + a)/(n + 1);
    end
    s = [EN EN2 - EN^2 pidle pio ...
         en0/pidle en1/(1 - pidle) ...
         p10 p20 p00 1 - pidle en0];
end

function pm = orbitPmf(lam, mu, th, NN)
    rho = lam/mu;
    a = lam/th;
    p0 = (1 - rho)^(1 + a);
    pm = zeros(1, NN + 1);
    for n = 0:NN
        pm(n + 1) = p0 + (lam + n*th)/mu*p0;
        p0 = p0*rho*(n + a)/(n + 1);
    end
end

function v = steadyVec(lam, mu, th, NN)
    rho = lam/mu;
    a = lam/th;
    p0 = (1 - rho)^(1 + a);
    v = zeros(1, 2*NN + 2);
    for n = 0:NN
        v(n + 1) = p0;
        v(NN + 2 + n) = (lam + n*th)/mu*p0;
        p0 = p0*rho*(n + a)/(n + 1);
    end
    v = v/sum(v);
end

function d = designRet(lam, h, ca, mode)
    % Menu design: mu tiers and theta
    % schedules; first minimum in menu
    % order wins ties.  d = [mu theta]
    mus = [26 28 30 32 34];
    ths = [2 3 4 6 8 12 16 24 32 48];
    best = 1e18; d = [0 0];
    for i = 1:5
        for j = 1:10
            mu = mus(i); th = ths(j);
            if mu <= lam
                continue;
            end
            if mode == 2 && th > 6
                continue;
            end
            if mode == 3 && mu ~= 30
                continue;
            end
            e = enRet(lam, mu, th);
            if mode == 4 && e > 4
                continue;
            end
            if mode == 5 && th*e > 100
                continue;
            end
            c = costRet(lam, mu, th, h, ca);
            if c < best
                best = c; d = [mu th];
            end
        end
    end
end

function Q = buildQ(lam, mu, th, NN)
    % Truncated linear-retrial
    % generator, states idle n then
    % busy n, n = 0..NN.
    M = 2*NN + 2;
    Q = zeros(M, M);
    for n = 0:NN
        ai = n + 1; bi = NN + 2 + n;
        Q(ai, bi) = Q(ai, bi) + lam;
        if n > 0
            Q(ai, bi - 1) = Q(ai, bi - 1) + n*th;
        end
        Q(bi, ai) = Q(bi, ai) + mu;
        if n < NN
            Q(bi, bi + 1) = Q(bi, bi + 1) + lam;
        end
    end
    for i = 1:M
        Q(i, i) = -sum(Q(i, :));
    end
end

function cs = chainSolve(lam, mu, th, mode, gam, NN)
    % Truncated-chain steady state by
    % dense linear solve.  Mode 2:
    % constant total retrial rate th.
    % Mode 3: finite orbit, NN = K,
    % arrivals finding busy and full
    % are lost.  Mode 4: abandonment
    % gam per orbiting customer.
    % cs = [EN Pidle lostRate attempts
    %       blockProb]
    M = 2*NN + 2;
    Q = zeros(M, M);
    for n = 0:NN
        ai = n + 1; bi = NN + 2 + n;
        Q(ai, bi) = Q(ai, bi) + lam;
        if n > 0
            if mode == 2
                r = th;
            else
                r = n*th;
            end
            Q(ai, bi - 1) = Q(ai, bi - 1) + r;
            if mode == 4
                Q(ai, ai - 1) = Q(ai, ai - 1) ...
                    + n*gam;
            end
        end
        Q(bi, ai) = Q(bi, ai) + mu;
        if n < NN
            Q(bi, bi + 1) = Q(bi, bi + 1) + lam;
        end
        if n > 0 && mode == 4
            Q(bi, bi - 1) = Q(bi, bi - 1) ...
                + n*gam;
        end
    end
    for i = 1:M
        Q(i, i) = -sum(Q(i, :));
    end
    A = Q';
    A(M, :) = ones(1, M);
    rhs = zeros(M, 1);
    rhs(M) = 1;
    pi = A\rhs;
    EN = 0; pidle = 0;
    for n = 0:NN
        EN = EN + n*(pi(n + 1) + pi(NN + 2 + n));
        pidle = pidle + pi(n + 1);
    end
    lostRate = 0; blockProb = 0;
    if mode == 3
        blockProb = pi(M);
        lostRate = lam*blockProb;
    end
    if mode == 4
        lostRate = gam*EN;
    end
    if mode == 2
        attempts = th*(1 - pi(1));
    else
        attempts = th*EN;
    end
    cs = [EN pidle lostRate attempts blockProb];
end
