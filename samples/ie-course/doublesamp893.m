% Double-sampling acceptance plan
% (step 893): equal first and second samples,
% exact binomial design minimising ASN at the
% producer point, curtailed inspection,
% rectifying inspection, finite-lot and
% clustered-defective failure.
%
% The course set had single sampling by
% attributes (acceptsamp.m: n=110, c=3 for the
% risks below), sequential sampling (sprt.m)
% and sampling by variables (varsamp889.m),
% but not the classical middle ground: double
% sampling.  Montgomery, Introduction to
% Statistical Quality Control, ch. 15.
%
% Rule: sample n1; accept if d1 <= c1, reject
% if d1 >= r1, else sample n2 more and accept
% iff d1 + d2 <= c2.  With fraction defective
% p, exactly
%   Pa(p) = P(d1<=c1) + sum_{d1=c1+1}^{r1-1}
%           P(d1) P(d2 <= c2-d1),
%   ASN(p) = n1 + n2 P(c1 < d1 < r1).
% Design targets identical to acceptsamp.m and
% varsamp889.m so all plans compare head to
% head: producer p1=0.01, alpha=0.05; consumer
% p2=0.06, beta=0.10.  The design minimises
% ASN(p1) over equal samples n1=n2=n (the
% Dodge-Romig convention), ties broken by
% ASN(p2), then n, c1, r1, c2; the search is
% exhaustive over n=15..320, c1=0..9,
% r1=c1+2..c1+10, c2=r1-1..r1+8 with binomial
% pmf/cdf tables built by recurrence.
%
% Parts: (A) exact equal-n design.  (B) OC and
% ASN table, ASN maximum on a 0.0001 grid.
% (C) the single plan at the same risks and
% the ASN saving.  (D) the unequal-n optimum
% (n1=15..100, n2=15..130) and what its small
% ASN(p1) gain costs at p2 and at the ASN peak.
% (E) curtailed inspection: stop stage 1 at
% the r1-th defective or when acceptance is
% already forced (d1 + remaining <= c1); in
% stage 2 stop at the (c2-d1+1)-th defective
% or when acceptance is forced.  Exact mean
% by the tail sum E[T] = sum_t P(T>t).
% (F) rectifying inspection, lot N=2000,
% rejected lots screened 100% and defectives
% replaced: ATI counts N on rejection, n or
% 2n on acceptance; AOQ counts defectives at
% rate p in the uninspected part of accepted
% lots only.  AOQL on a 0.0001 grid, double
% against single.  (G) finite lot: exact
% hypergeometric Pa and ASN at D=pN against
% the binomial design values.  (H) honest
% failure, clustered defectives: lot quality
% P ~ Beta with mean p and intraclass
% correlation rho, so d1 is beta-binomial and
% d2 | d1 beta-binomial with updated
% parameters; exact Pa and ASN.  (I) design
% sensitivity in p2 and alpha.
%
% Output is numbers only, in the order the
% witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.01; alpha = 0.05; p2 = 0.06; beta = 0.10;
N = 2000;
hdr = [p1 alpha p2 beta N];
for i = 1:5, k = k + 1; V(k) = hdr(i); end

% ---------- (A) exact equal-n design ----------
[n, c1, r1, c2, asn1, asn2, pa1, pa2] = ...
    design_equal(p1, alpha, p2, beta);
pcont1 = bcdf(n, r1 - 1, p1) - bcdf(n, c1, p1);
pcont2 = bcdf(n, r1 - 1, p2) - bcdf(n, c1, p2);
row = [n c1 r1 c2 pa1 pa2 asn1 asn2 pcont1 pcont2];
for j = 1:10, k = k + 1; V(k) = row(j); end

% ---------- (B) OC / ASN table, ASN peak ----------
ps = [0.001 0.005 0.01 0.02 0.03 0.04 0.06 0.08 0.10 0.15];
for i = 1:10
    p = ps(i);
    row = [p plan_pa(n, c1, r1, c2, p) ...
           plan_asn(n, c1, r1, p) ...
           bcdf(n, r1 - 1, p) - bcdf(n, c1, p)];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end
asnmax = 0; pasnmax = 0;
for i = 1:3000
    p = i*0.0001;
    a = plan_asn(n, c1, r1, p);
    if a > asnmax, asnmax = a; pasnmax = p; end
end
row = [pasnmax asnmax];
for j = 1:2, k = k + 1; V(k) = row(j); end

% ---------- (C) single plan, same risks ----------
ns = 110; cs = 3;
row = [ns cs bcdf(ns, cs, p1) bcdf(ns, cs, p2) ...
       100*(1 - asn1/ns) 100*(1 - asn2/ns) ...
       100*(1 - asnmax/ns)];
for j = 1:7, k = k + 1; V(k) = row(j); end

% ---------- (D) unequal-n optimum ----------
[n1u, c1u, r1u, n2u, c2u, asn1u, asn2u, pa1u, pa2u] = ...
    design_unequal(p1, alpha, p2, beta);
asnmaxu = 0; pasnmaxu = 0;
for i = 1:3000
    p = i*0.0001;
    a = n1u + n2u*(bcdf(n1u, r1u - 1, p) - bcdf(n1u, c1u, p));
    if a > asnmaxu, asnmaxu = a; pasnmaxu = p; end
end
row = [n1u c1u r1u n2u c2u pa1u pa2u asn1u asn2u ...
       pasnmaxu asnmaxu];
for j = 1:11, k = k + 1; V(k) = row(j); end

% ---------- (E) curtailed inspection ----------
ps = [0.001 0.01 0.03 0.06 0.10];
for i = 1:5
    p = ps(i);
    e1 = exp_stage1(n, c1, r1, p);
    ec = e1;
    for d = (c1 + 1):(r1 - 1)
        ec = ec + bpdf(n, d, p)*exp_stage2(n, c2 - d, p);
    end
    a = plan_asn(n, c1, r1, p);
    row = [p a ec 100*(1 - ec/a) e1];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (F) rectifying inspection ----------
ps = [0.01 0.02 0.03 0.06];
for i = 1:4
    p = ps(i);
    [ati, aoq] = rect_double(n, c1, r1, c2, N, p);
    pas = bcdf(ns, cs, p);
    atis = ns + (1 - pas)*(N - ns);
    aoqs = p*pas*(N - ns)/N;
    row = [p ati aoq atis aoqs];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
aoqld = 0; paoqld = 0; aoqls = 0; paoqls = 0;
for i = 1:2000
    p = i*0.0001;
    [ati, aoq] = rect_double(n, c1, r1, c2, N, p);
    if aoq > aoqld, aoqld = aoq; paoqld = p; end
    aoqs = p*bcdf(ns, cs, p)*(N - ns)/N;
    if aoqs > aoqls, aoqls = aoqs; paoqls = p; end
end
row = [aoqld paoqld aoqls paoqls];
for j = 1:4, k = k + 1; V(k) = row(j); end

% ---------- (G) finite lot, hypergeometric ----------
ps = [p1 p2];
for i = 1:2
    p = ps(i); D = round(p*N);
    pah = hypcdf(N, D, n, c1);
    for d = (c1 + 1):(r1 - 1)
        pah = pah + hyppdf(N, D, n, d) ...
              *hypcdf(N - n, D - d, n, c2 - d);
    end
    asnh = n + n*(hypcdf(N, D, n, r1 - 1) ...
                  - hypcdf(N, D, n, c1));
    row = [p D pah asnh plan_pa(n, c1, r1, c2, p) ...
           plan_asn(n, c1, r1, p)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (H) clustered defectives ----------
rhos = [0.01 0.02 0.05 0.10];
for i = 1:4
    rho = rhos(i);
    [pab1, asnb1] = plan_bb(n, c1, r1, c2, p1, rho);
    [pab2, asnb2] = plan_bb(n, c1, r1, c2, p2, rho);
    row = [rho pab1 asnb1 pab2 asnb2];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (I) design sensitivity ----------
p2s = [0.03 0.04 0.06 0.08 0.10];
for i = 1:5
    [nn, cc1, rr1, cc2, aa1, aa2, pp1, pp2] = ...
        design_equal(p1, alpha, p2s(i), beta);
    row = [p2s(i) nn cc1 rr1 cc2 aa1 pp1 pp2];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end
alphas = [0.01 0.025 0.05 0.10];
for i = 1:4
    [nn, cc1, rr1, cc2, aa1, aa2, pp1, pp2] = ...
        design_equal(p1, alphas(i), p2, beta);
    row = [alphas(i) nn cc1 rr1 cc2 aa1 pp1 pp2];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

for i = 1:k, fprintf('%.10g\n', V(i)); end

% ================= helpers =================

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

function pa = plan_pa(n, c1, r1, c2, p)
    pa = bcdf(n, c1, p);
    for d = (c1 + 1):(r1 - 1)
        pa = pa + bpdf(n, d, p)*bcdf(n, c2 - d, p);
    end
end

function asn = plan_asn(n, c1, r1, p)
    asn = n + n*(bcdf(n, r1 - 1, p) - bcdf(n, c1, p));
end

function [PMF, CDF] = make_tables(p, nmax)
    % rows indexed by n, columns by d+1, d=0..30
    PMF = zeros(nmax, 31); CDF = zeros(nmax, 31);
    for nn = 1:nmax
        PMF(nn, 1) = (1 - p)^nn;
        for d = 1:30
            PMF(nn, d + 1) = PMF(nn, d) ...
                *((nn - d + 1)/d)*(p/(1 - p));
        end
        CDF(nn, 1) = PMF(nn, 1);
        for d = 1:30
            CDF(nn, d + 1) = CDF(nn, d) + PMF(nn, d + 1);
        end
    end
end

function [n, c1, r1, c2, asn1, asn2, pa1, pa2] = ...
        design_equal(p1, alpha, p2, beta)
    [PMF1, CDF1] = make_tables(p1, 320);
    [PMF2, CDF2] = make_tables(p2, 320);
    n = 0; c1 = 0; r1 = 0; c2 = 0;
    asn1 = 1e18; asn2 = 1e18; pa1 = 0; pa2 = 0;
    for nn = 15:320
        if nn >= asn1, break; end
        for cc1 = 0:9
            % Pa >= P(d1<=c1): consumer prune
            if CDF2(nn, cc1 + 1) > beta, continue; end
            for rr1 = (cc1 + 2):(cc1 + 10)
                % Pa <= P(d1<r1): producer prune
                if CDF1(nn, rr1) < 1 - alpha, continue; end
                a1 = nn + nn*(CDF1(nn, rr1) - CDF1(nn, cc1 + 1));
                if a1 > asn1 + 1e-12, continue; end
                a2 = nn + nn*(CDF2(nn, rr1) - CDF2(nn, cc1 + 1));
                for cc2 = (rr1 - 1):(rr1 + 8)
                    q1 = CDF1(nn, cc1 + 1);
                    q2 = CDF2(nn, cc1 + 1);
                    for d = (cc1 + 1):(rr1 - 1)
                        q1 = q1 + PMF1(nn, d + 1) ...
                             *CDF1(nn, cc2 - d + 1);
                        q2 = q2 + PMF2(nn, d + 1) ...
                             *CDF2(nn, cc2 - d + 1);
                    end
                    if q1 >= 1 - alpha && q2 <= beta
                        better = 0;
                        if a1 < asn1 - 1e-12
                            better = 1;
                        elseif a1 <= asn1 + 1e-12 ...
                                && a2 < asn2 - 1e-12
                            better = 1;
                        end
                        if better
                            n = nn; c1 = cc1; r1 = rr1;
                            c2 = cc2; asn1 = a1; asn2 = a2;
                            pa1 = q1; pa2 = q2;
                        end
                    end
                end
            end
        end
    end
end

function [n1, c1, r1, n2, c2, asn1, asn2, pa1, pa2] = ...
        design_unequal(p1, alpha, p2, beta)
    [PMF1, CDF1] = make_tables(p1, 130);
    [PMF2, CDF2] = make_tables(p2, 130);
    n1 = 0; c1 = 0; r1 = 0; n2 = 0; c2 = 0;
    asn1 = 1e18; asn2 = 1e18; pa1 = 0; pa2 = 0;
    for nn1 = 15:100
        if nn1 >= asn1, break; end
        for cc1 = 0:6
            if CDF2(nn1, cc1 + 1) > beta, continue; end
            for rr1 = (cc1 + 2):(cc1 + 7)
                if CDF1(nn1, rr1) < 1 - alpha, continue; end
                pc1 = CDF1(nn1, rr1) - CDF1(nn1, cc1 + 1);
                pc2 = CDF2(nn1, rr1) - CDF2(nn1, cc1 + 1);
                for nn2 = 15:130
                    a1 = nn1 + nn2*pc1;
                    if a1 > asn1 + 1e-12, break; end
                    a2 = nn1 + nn2*pc2;
                    for cc2 = (rr1 - 1):(rr1 + 5)
                        q1 = CDF1(nn1, cc1 + 1);
                        q2 = CDF2(nn1, cc1 + 1);
                        for d = (cc1 + 1):(rr1 - 1)
                            q1 = q1 + PMF1(nn1, d + 1) ...
                                 *CDF1(nn2, cc2 - d + 1);
                            q2 = q2 + PMF2(nn1, d + 1) ...
                                 *CDF2(nn2, cc2 - d + 1);
                        end
                        if q1 >= 1 - alpha && q2 <= beta
                            better = 0;
                            if a1 < asn1 - 1e-12
                                better = 1;
                            elseif a1 <= asn1 + 1e-12 ...
                                    && a2 < asn2 - 1e-12
                                better = 1;
                            end
                            if better
                                n1 = nn1; c1 = cc1; r1 = rr1;
                                n2 = nn2; c2 = cc2;
                                asn1 = a1; asn2 = a2;
                                pa1 = q1; pa2 = q2;
                            end
                        end
                    end
                end
            end
        end
    end
end

function e = exp_stage1(n, c1, r1, p)
    % tail sum: P(not stopped in first t) needs
    % c1-n+t+1 <= d_t <= r1-1
    e = 0;
    for t = 0:(n - 1)
        lo = max(0, c1 - n + t + 1);
        for d = lo:(r1 - 1)
            e = e + bpdf(t, d, p);
        end
    end
end

function e = exp_stage2(n, allow, p)
    % accept iff d2 <= allow; stop at allow+1
    % defectives or when acceptance is forced
    e = 0;
    for t = 0:(n - 1)
        lo = max(0, allow - n + t + 1);
        for d = lo:allow
            e = e + bpdf(t, d, p);
        end
    end
end

function [ati, aoq] = rect_double(n, c1, r1, c2, N, p)
    pa1 = bcdf(n, c1, p);
    pr1 = 1 - bcdf(n, r1 - 1, p);
    pcont = bcdf(n, r1 - 1, p) - pa1;
    pcontacc = 0;
    for d = (c1 + 1):(r1 - 1)
        pcontacc = pcontacc + bpdf(n, d, p)*bcdf(n, c2 - d, p);
    end
    ati = pa1*n + pr1*N + pcontacc*2*n ...
          + (pcont - pcontacc)*N;
    aoq = p*(pa1*(N - n) + pcontacc*(N - 2*n))/N;
end

function f = hyppdf(N, D, n, d)
    if d < 0 || d > D || d > n || (n - d) > (N - D)
        f = 0;
    else
        f = exp(gammaln(D + 1) - gammaln(d + 1) ...
                - gammaln(D - d + 1) ...
                + gammaln(N - D + 1) - gammaln(n - d + 1) ...
                - gammaln(N - D - n + d + 1) ...
                - gammaln(N + 1) + gammaln(n + 1) ...
                + gammaln(N - n + 1));
    end
end

function f = hypcdf(N, D, n, c)
    if c < 0
        f = 0;
    else
        f = 0;
        for d = 0:c, f = f + hyppdf(N, D, n, d); end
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

function f = bbcdf(n, c, a, b)
    if c < 0
        f = 0;
    elseif c >= n
        f = 1;
    else
        f = 0;
        for d = 0:c, f = f + bbpdf(n, d, a, b); end
    end
end

function [pa, asn] = plan_bb(n, c1, r1, c2, p, rho)
    s = (1 - rho)/rho;
    a = p*s; b = (1 - p)*s;
    pa = bbcdf(n, c1, a, b);
    for d = (c1 + 1):(r1 - 1)
        pa = pa + bbpdf(n, d, a, b) ...
             *bbcdf(n, c2 - d, a + d, b + n - d);
    end
    asn = n + n*(bbcdf(n, r1 - 1, a, b) - bbcdf(n, c1, a, b));
end
