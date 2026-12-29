% Multiple-sampling (group-sequential) acceptance
% plan (step 897): Wald SPRT boundaries checked
% only every m units, exact DP, stage-cost
% optimisation, truncation and recalibration,
% stopping-time tail, curtailed inspection and
% clustered-defective failure.
%
% The course set had single sampling
% (acceptsamp.m: n=110, c=3), double sampling
% (doublesamp893.m), sequential sampling one
% unit at a time (sprt.m) and variables
% (varsamp889.m), but not the classical middle
% ground actually used on a shop floor: multiple
% sampling, where the lot is visited in groups
% of m units and a decision is taken only at a
% group boundary.  Montgomery, Introduction to
% Statistical Quality Control, ch. 15; the plan
% here is the SPRT of sprt.m read at group
% boundaries: after cumulative n units with d
% defectives, accept if d <= floor(hB + s*n),
% reject if d >= ceil(hA + s*n), else take the
% next group.  Risks identical to the rival
% plans: producer p1=0.01, alpha=0.05; consumer
% p2=0.06, beta=0.10; s is the indifference
% fraction and hA, hB the Wald intercepts.
% The plan is truncated at cap units (default
% 300): a lot still undecided there is accepted
% iff d < s*cap (LLR < 0), and the truncation
% probability is reported, not hidden.  Exact
% Pa, ASN, expected number of stages and the
% stopping-time distribution come from DP over
% the alive defective counts, group by group,
% with binomial group increments by recurrence.
%
% Parts: (A) grouping ladder m = 1..55 (m=1 is
% the SPRT itself).  (B) OC/ASN of m=10 against
% the single plan and the ASN peak of m=10 on
% p = 0.005..0.060 by 0.001.  (C) stage-cost optimisation:
% unit cost 2, fixed cost cs per stage visit,
% lot mix 70% at p1 and 30% at p2, exhaustive over
% m in 1..20 and even m to 110, subject to both risk constraints.
% (D) truncation caps for m=10.  (E) boundary
% recalibration under a tight cap: shifts
% (da, db) on a 0.1 grid minimising ASN(p1)
% subject to both risks.  (F) stopping-time
% tail of m=10.  (G) curtailed inspection:
% inside a group, stop as soon as the group-end
% decision is already forced.  (H) clustered
% defectives, beta-binomial group increments
% with updated parameters.  (I) sensitivity in
% the consumer point p2.
%
% Output is numbers only, in the order the
% witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.01; alpha = 0.05; p2 = 0.06; beta = 0.10;
cap = 300;
[s, hA, hB] = wald_lines(p1, alpha, p2, beta);
hdr = [p1 alpha p2 beta cap s hA hB];
for i = 1:8, k = k + 1; V(k) = hdr(i); end

% ---------- (A) grouping ladder ----------
ms = [1 2 5 10 15 20 30 55];
for i = 1:8
    m = ms(i);
    R1 = plan(p1, m, cap, hA, hB, s, 0);
    R2 = plan(p2, m, cap, hA, hB, s, 0);
    R3 = plan(0.03, m, cap, hA, hB, s, 0);
    row = [m R1(1) R1(2) R1(3) R2(1) R2(2) R2(3) ...
           R3(2) R3(4)];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end

% ---------- (B) OC of m=10, ASN peaks ----------
ps = [0.001 0.005 0.01 0.02 0.03 0.04 0.06 0.08 0.10 0.15];
for i = 1:10
    p = ps(i);
    R = plan(p, 10, cap, hA, hB, s, 0);
    row = [p R(1) R(2) bcdf(110, 3, p)];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end
asnmax = 0; pasnmax = 0;
for i = 5:60
    p = i*0.001;
    R = plan(p, 10, cap, hA, hB, s, 0);
    if R(2) > asnmax, asnmax = R(2); pasnmax = p; end
end
row = [pasnmax asnmax];
for j = 1:2, k = k + 1; V(k) = row(j); end

% ---------- (C) stage-cost optimisation ----------
% Precompute every group size once.
PA1 = zeros(1, 110); ASN1 = zeros(1, 110); ST1 = zeros(1, 110);
PA2 = zeros(1, 110); ASN2 = zeros(1, 110); ST2 = zeros(1, 110);
mlist = [1:20 22:2:110];
for ii = 1:length(mlist)
    m = mlist(ii);
    R1 = plan(p1, m, cap, hA, hB, s, 0);
    R2 = plan(p2, m, cap, hA, hB, s, 0);
    PA1(m) = R1(1); ASN1(m) = R1(2); ST1(m) = R1(3);
    PA2(m) = R2(1); ASN2(m) = R2(2); ST2(m) = R2(3);
end
css = [0 2 5 10 25 50 100 200];
for i = 1:8
    cs = css(i);
    bestm = 0; bestcost = 1e18;
    for ii = 1:length(mlist)
        m = mlist(ii);
        if PA1(m) >= 1 - alpha && PA2(m) <= beta
            cost = 2*(0.7*ASN1(m) + 0.3*ASN2(m)) ...
                   + cs*(0.7*ST1(m) + 0.3*ST2(m));
            if cost < bestcost - 1e-12
                bestcost = cost; bestm = m;
            end
        end
    end
    asnmix = 0.7*ASN1(bestm) + 0.3*ASN2(bestm);
    stmix = 0.7*ST1(bestm) + 0.3*ST2(bestm);
    cost10 = 2*(0.7*ASN1(10) + 0.3*ASN2(10)) ...
             + cs*(0.7*ST1(10) + 0.3*ST2(10));
    cost1 = 2*(0.7*ASN1(1) + 0.3*ASN2(1)) ...
            + cs*(0.7*ST1(1) + 0.3*ST2(1));
    row = [cs bestm bestcost asnmix stmix ...
           PA1(bestm) PA2(bestm) cost10 cost1];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end

% ---------- (D) truncation caps, m=10 ----------
caps = [60 80 110 150 200 300];
for i = 1:6
    cp = caps(i);
    R1 = plan(p1, 10, cp, hA, hB, s, 0);
    R3 = plan(0.03, 10, cp, hA, hB, s, 0);
    R2 = plan(p2, 10, cp, hA, hB, s, 0);
    row = [cp R1(1) R1(2) R1(4) R3(1) R3(2) R3(4) ...
           R2(1) R2(2) R2(4)];
    for j = 1:10, k = k + 1; V(k) = row(j); end
end

% ---------- (E) recalibration under a tight cap ----------
cases = [10 110; 10 150; 20 150];
for i = 1:3
    m = cases(i, 1); cp = cases(i, 2);
    B1 = plan(p1, m, cp, hA, hB, s, 0);
    B2 = plan(p2, m, cp, hA, hB, s, 0);
    bestasn = 1e18; bestasn2 = 1e18;
    bestda = 0; bestdb = 0; bestpa1 = 0; bestpa2 = 0;
    for ia = -8:0
        da = ia*0.1;
        for ib = -4:2
            db = ib*0.1;
            R1 = plan(p1, m, cp, hA + da, hB + db, s, 0);
            if R1(1) < 1 - alpha, continue; end
            R2 = plan(p2, m, cp, hA + da, hB + db, s, 0);
            if R2(1) > beta, continue; end
            better = 0;
            if R1(2) < bestasn - 1e-12
                better = 1;
            elseif R1(2) <= bestasn + 1e-12 ...
                    && R2(2) < bestasn2 - 1e-12
                better = 1;
            end
            if better
                bestasn = R1(2); bestasn2 = R2(2);
                bestda = da; bestdb = db;
                bestpa1 = R1(1); bestpa2 = R2(1);
            end
        end
    end
    row = [m cp B1(1) B1(2) B2(1) B2(2) ...
           bestda bestdb bestpa1 bestasn bestpa2 bestasn2];
    for j = 1:12, k = k + 1; V(k) = row(j); end
end

% ---------- (F) stopping-time tail, m=10 ----------
ps = [0.01 0.03 0.06];
for i = 1:3
    p = ps(i);
    R = plan(p, 10, cap, hA, hB, s, 1);
    row = [p R(2) R(5) R(6) R(7) R(8) R(9) R(10) R(11)];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end

% ---------- (G) curtailed inspection ----------
ms = [10 20 30 55];
ps = [0.01 0.03 0.06];
for i = 1:4
    for j = 1:3
        m = ms(i); p = ps(j);
        [pac, asnc] = curtailed(p, m, cap, hA, hB, s);
        R = plan(p, m, cap, hA, hB, s, 0);
        row = [m p pac asnc R(2) 100*(1 - asnc/R(2))];
        for jj = 1:6, k = k + 1; V(k) = row(jj); end
    end
end

% ---------- (H) clustered defectives, m=10 ----------
rhos = [0.01 0.02 0.05];
for i = 1:3
    rho = rhos(i);
    [pa1b, asn1b] = plan_bb(p1, 10, cap, hA, hB, s, rho);
    [pa2b, asn2b] = plan_bb(p2, 10, cap, hA, hB, s, rho);
    row = [rho pa1b asn1b pa2b asn2b];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (I) sensitivity in p2, m=10 ----------
p2s = [0.04 0.06 0.08];
for i = 1:3
    q2 = p2s(i);
    [ss, hhA, hhB] = wald_lines(p1, alpha, q2, beta);
    R1 = plan(p1, 10, cap, hhA, hhB, ss, 0);
    R2 = plan(q2, 10, cap, hhA, hhB, ss, 0);
    row = [q2 ss R1(1) R1(2) R2(1) R2(2)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

for i = 1:k, fprintf('%.10g\n', V(i)); end

% ================= helpers =================

function [s, hA, hB] = wald_lines(p1, alpha, p2, beta)
    L1 = log(p2/p1);
    L0 = log((1 - p2)/(1 - p1));
    s = -L0/(L1 - L0);
    hA = log((1 - beta)/alpha)/(L1 - L0);
    hB = log(beta/(1 - alpha))/(L1 - L0);
end

function f = bpdf(n, d, p)
    if d < 0 || d > n
        f = 0;
    else
        f = exp(gammaln(n + 1) - gammaln(d + 1) ...
                - gammaln(n - d + 1) ...
                + d*log(p) + (n - d)*log(1 - p));
    end
end

function f = bcdf(n, c, p)
    if c < 0
        f = 0;
    elseif c >= n
        f = 1;
    else
        f = 0;
        for d = 0:c, f = f + bpdf(n, d, p); end
    end
end

function R = plan(p, m, cap, hA, hB, s, full)
    % R = [Pa ASN stages trunc sd q50 q90 q95 q99
    %      P(N>110) P(N>200)]
    % dist(d+1): alive probability with d defectives.
    % An alive d lies strictly between the two
    % lines, so the alive window is only a few
    % counts wide; group increments are aggregated
    % by the binomial CDF: accept mass below the
    % acceptance number, reject mass above the
    % rejection number, and only the few counts
    % between them stay alive.
    dmax = ceil(hA + s*cap) + m + 2;
    dist = zeros(1, dmax + 2);
    dist(1) = 1;
    stopdist = zeros(1, cap + 1);
    dlo = 0; dhi = 0;
    pa = 0; asn = 0; stages = 0; trunc = 0; en2 = 0;
    n = 0; stage = 0;
    % binomial pmf and CDF of a full group increment,
    % computed once; only a final partial group
    % recomputes them
    pmf = zeros(1, m + 1);
    pmf(1) = (1 - p)^m;
    for x = 1:m
        pmf(x + 1) = pmf(x)*((m - x + 1)/x)*(p/(1 - p));
    end
    cdf = zeros(1, m + 1);
    cdf(1) = pmf(1);
    for x = 1:m
        cdf(x + 1) = cdf(x) + pmf(x + 1);
    end
    while n < cap
        step = min(m, cap - n);
        n = n + step;
        stage = stage + 1;
        ac = floor(hB + s*n);
        re = ceil(hA + s*n);
        if step < m
            pmf = zeros(1, step + 1);
            pmf(1) = (1 - p)^step;
            for x = 1:step
                pmf(x + 1) = pmf(x)*((step - x + 1)/x)*(p/(1 - p));
            end
            cdf = zeros(1, step + 1);
            cdf(1) = pmf(1);
            for x = 1:step
                cdf(x + 1) = cdf(x) + pmf(x + 1);
            end
        end
        ndist = zeros(1, dmax + 2);
        alive = 0;
        for d = dlo:dhi
            prob = dist(d + 1);
            if prob > 0
                % accept: x <= ac - d
                xa = ac - d;
                if xa >= step
                    qacc = prob;
                elseif xa >= 0
                    qacc = prob*cdf(xa + 1);
                else
                    qacc = 0;
                end
                % reject: x >= re - d
                xr = re - d;
                if xr <= 0
                    qrej = prob;
                elseif xr <= step
                    qrej = prob*(1 - cdf(xr));
                else
                    qrej = 0;
                end
                qmid = prob - qacc - qrej;
                if n >= cap
                    pa = pa + qacc;
                    trunc = trunc + qmid;
                    % forced call on the undecided mass:
                    % accept iff d + x < s*n
                    for x = max(xa + 1, 0):min(xr - 1, step)
                        if d + x < s*n
                            pa = pa + prob*pmf(x + 1);
                        end
                    end
                    asn = asn + prob*n;
                    en2 = en2 + prob*n*n;
                    stages = stages + prob*stage;
                    stopdist(n + 1) = stopdist(n + 1) + prob;
                else
                    pa = pa + qacc;
                    qstop = qacc + qrej;
                    asn = asn + qstop*n;
                    en2 = en2 + qstop*n*n;
                    stages = stages + qstop*stage;
                    stopdist(n + 1) = stopdist(n + 1) + qstop;
                    for x = max(xa + 1, 0):min(xr - 1, step)
                        dd = d + x;
                        q = prob*pmf(x + 1);
                        ndist(dd + 1) = ndist(dd + 1) + q;
                        alive = alive + q;
                    end
                end
            end
        end
        dist = ndist;
        if alive <= 0, break; end
        dlo = max(0, ac + 1);
        dhi = re - 1;
    end
    sd = sqrt(max(en2 - asn*asn, 0));
    qv = zeros(1, 4);
    p110 = 0; p200 = 0;
    if full > 0
        qs = [0.5 0.9 0.95 0.99];
        cum = 0; qi = 1;
        for nn = 0:cap
            cum = cum + stopdist(nn + 1);
            while qi <= 4 && cum >= qs(qi)
                qv(qi) = nn;
                qi = qi + 1;
            end
            if nn > 110, p110 = p110 + stopdist(nn + 1); end
            if nn > 200, p200 = p200 + stopdist(nn + 1); end
        end
    end
    R = [pa asn stages trunc sd qv(1) qv(2) qv(3) qv(4) ...
         p110 p200];
end

function [pa, asn] = curtailed(p, m, cap, hA, hB, s)
    % Unit-by-unit DP; inside a group ending at
    % `gend` with acceptance number ac and
    % rejection number re, stop early when
    % d >= re (rejection forced) or
    % d + remaining <= ac (acceptance forced).
    % Decisions are identical to the group plan,
    % so Pa must match it exactly.
    dmax = ceil(hA + s*cap) + m + 2;
    dist = zeros(1, dmax + 2);
    dist(1) = 1;
    pa = 0; asn = 0;
    gend = 0;
    dlo = 0;
    for t = 1:cap
        if t > gend
            gend = min(gend + m, cap);
        end
        ac = floor(hB + s*gend);
        re = ceil(hA + s*gend);
        ndist = zeros(1, dmax + 2);
        alive = 0;
        for d = dlo:(re - 1)
            prob = dist(d + 1);
            if prob > 0
                for branch = 0:1
                    dd = d + branch;
                    if branch == 1
                        q = prob*p;
                    else
                        q = prob*(1 - p);
                    end
                    if t >= cap
                        if dd <= ac || (dd < re && dd < s*t)
                            pa = pa + q;
                        end
                        asn = asn + q*t;
                    elseif dd >= re
                        asn = asn + q*t;
                    elseif dd + (gend - t) <= ac
                        pa = pa + q;
                        asn = asn + q*t;
                    else
                        ndist(dd + 1) = ndist(dd + 1) + q;
                        alive = alive + q;
                    end
                end
            end
        end
        dist = ndist;
        if alive <= 0, break; end
        if t == gend, dlo = max(0, ac + 1); end
    end
end

function f = bbpdf(n, d, a, b)
    if d < 0 || d > n
        f = 0;
    else
        f = exp(gammaln(n + 1) - gammaln(d + 1) ...
                - gammaln(n - d + 1) ...
                + betaln(d + a, n - d + b) - betaln(a, b));
    end
end

function [pa, asn] = plan_bb(p, m, cap, hA, hB, s, rho)
    % Lot quality P ~ Beta with mean p and
    % intraclass correlation rho; the group
    % increment given d defectives in n0 units is
    % beta-binomial with updated parameters.
    ss = (1 - rho)/rho;
    a = p*ss; b = (1 - p)*ss;
    dmax = ceil(hA + s*cap) + m + 2;
    dist = zeros(1, dmax + 2);
    dist(1) = 1;
    pa = 0; asn = 0;
    n = 0;
    dlo = 0; dhi = 0;
    while n < cap
        step = min(m, cap - n);
        n0 = n;
        n = n + step;
        ac = floor(hB + s*n);
        re = ceil(hA + s*n);
        ndist = zeros(1, dmax + 2);
        alive = 0;
        for d = dlo:dhi
            prob = dist(d + 1);
            if prob > 0
                for x = 0:step
                    q = prob*bbpdf(step, x, a + d, b + n0 - d);
                    dd = d + x;
                    if n >= cap
                        if dd <= ac || (dd < re && dd < s*n)
                            pa = pa + q;
                        end
                        asn = asn + q*n;
                    elseif dd <= ac
                        pa = pa + q;
                        asn = asn + q*n;
                    elseif dd >= re
                        asn = asn + q*n;
                    else
                        ndist(dd + 1) = ndist(dd + 1) + q;
                        alive = alive + q;
                    end
                end
            end
        end
        dist = ndist;
        if alive <= 0, break; end
        dlo = max(0, ac + 1);
        dhi = re - 1;
    end
end
