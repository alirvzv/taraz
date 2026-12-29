% Acceptance sampling by variables, k-method
% (step 889): one-sided upper specification,
% unknown sigma, exact noncentral-t design.
%
% The course set had single-sampling by
% ATTRIBUTES (acceptsamp.m: n=110, c=3 for the
% risks below) and Gage R&R, Taguchi, Hotelling
% T2, but no sampling by variables -- the plan
% that measures the characteristic instead of
% counting defectives and buys the same risks
% with a far smaller sample, at the price of a
% normality assumption the attributes plan does
% not make.  Montgomery, Introduction to
% Statistical Quality Control, ch. 15.
%
% Rule: sample n, compute xbar and s, accept
% the lot iff Q = (USL - xbar)/s >= k.  With
% fraction nonconforming p and
% z_p = norminv(1-p) = (USL-mu)/sigma,
%   T = sqrt(n)*(USL-xbar)/s
% is noncentral t on n-1 df with noncentrality
% sqrt(n)*z_p, so exactly
%   Pa(p) = 1 - nctcdf(k*sqrt(n), n-1,
%                      sqrt(n)*z_p).
% Design targets, identical to acceptsamp.m so
% the two plans are comparable head to head:
% producer p1=0.01, alpha=0.05; consumer
% p2=0.06, beta=0.10.  For each n the feasible
% k interval is [kmin, kmax] with Pa(p2)=beta
% at kmin and Pa(p1)=1-alpha at kmax (nctinv);
% the design is the smallest feasible n with k
% the interval midpoint.
%
% Parts: (A) exact unknown-sigma design, the
% infeasible n-1 interval, OC table.  (B) the
% known-sigma design (closed form) and what
% happens when the assumed sigma is wrong by a
% factor r at fixed p -- the unknown-sigma
% plan is scale-free, the known-sigma plan is
% not.  (C) the naive design: size the plan
% with the known-sigma z formulas but run it
% with s in place of sigma; exact risks by
% noncentral t.  (D) the attributes plan for
% the same risks, searched exactly (binomial
% recurrence), and the sample-size saving.
% (E) honest failure, non-normality in its
% extreme bimodal limit: good units sit at
% USL-a, bad at USL+b, so Q is a deterministic
% function of the defective count D~Bin(n,p)
% and Pa is an exact binomial tail; geometry
% (a,b) decides which risk explodes.  (F) the
% one-sided k applied to BOTH sides of a
% two-sided spec (double-k), exact by Simpson
% quadrature over s (xbar and s independent
% under normality): centred lots and lots
% shifted against the upper limit.  (G) three
% worked lots: deterministic quantile samples
% (labelled synthetic) from N(mu, 0.03^2),
% USL=25.10, decision, naive p-hat=1-Phi(Q)
% against the exact 95% upper confidence limit
% for p by noncentral-t inversion (bisection).
% (H) design sensitivity in p2 and alpha.
%
% Output is numbers only, in the order the
% witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.01; alpha = 0.05; p2 = 0.06; beta = 0.10;
z1 = norminv(1 - p1); z2 = norminv(1 - p2);
hdr = [p1 alpha p2 beta z1 z2];
for i = 1:6, k = k + 1; V(k) = hdr(i); end

% ---------- (A) exact unknown-sigma design ----------
ndes = 0; kmin = 0; kmax = 0;
for n = 3:400
    if ndes == 0
        lo = nctinv(1 - beta, n - 1, sqrt(n)*z2)/sqrt(n);
        hi = nctinv(alpha, n - 1, sqrt(n)*z1)/sqrt(n);
        if lo <= hi
            ndes = n; kmin = lo; kmax = hi;
        end
    end
end
kdes = (kmin + kmax)/2;
pa1 = 1 - nctcdf(kdes*sqrt(ndes), ndes - 1, sqrt(ndes)*z1);
pa2 = 1 - nctcdf(kdes*sqrt(ndes), ndes - 1, sqrt(ndes)*z2);
row = [ndes kmin kmax kdes pa1 pa2];
for j = 1:6, k = k + 1; V(k) = row(j); end
% the n-1 interval, empty: minimality witness
np = ndes - 1;
lo = nctinv(1 - beta, np - 1, sqrt(np)*z2)/sqrt(np);
hi = nctinv(alpha, np - 1, sqrt(np)*z1)/sqrt(np);
row = [np lo hi];
for j = 1:3, k = k + 1; V(k) = row(j); end
% OC table
ps = [0.001 0.005 0.01 0.02 0.03 0.04 0.06 0.08 0.10 0.15];
for i = 1:10
    pa = 1 - nctcdf(kdes*sqrt(ndes), ndes - 1, ...
                    sqrt(ndes)*norminv(1 - ps(i)));
    row = [ps(i) pa];
    for j = 1:2, k = k + 1; V(k) = row(j); end
end

% ---------- (B) known sigma + misspecification ----------
nreal = ((norminv(1 - alpha) + norminv(1 - beta))/(z1 - z2))^2;
nk = 0; kkmin = 0; kkmax = 0;
for n = 3:400
    if nk == 0
        lo = z2 + norminv(1 - beta)/sqrt(n);
        hi = z1 - norminv(1 - alpha)/sqrt(n);
        if lo <= hi
            nk = n; kkmin = lo; kkmax = hi;
        end
    end
end
kk = (kkmin + kkmax)/2;
row = [nreal nk kkmin kkmax kk ...
       normcdf(sqrt(nk)*(z1 - kk)) ...
       normcdf(sqrt(nk)*(z2 - kk))];
for j = 1:7, k = k + 1; V(k) = row(j); end
% true sigma = r * assumed sigma, p held fixed
rs = [0.75 1 1.25 1.5 2];
for i = 1:5
    r = rs(i);
    row = [r normcdf(sqrt(nk)*(z1 - kk/r)) ...
             normcdf(sqrt(nk)*(z2 - kk/r))];
    for j = 1:3, k = k + 1; V(k) = row(j); end
end

% ---------- (C) naive z design run with s ----------
% n and k from the known-sigma formulas (part B
% plan), but the acceptance rule divides by the
% sample s: promised risks are the normal ones,
% exact risks are noncentral t at that (n,k).
row = [nk kk normcdf(sqrt(nk)*(z1 - kk)) ...
       normcdf(sqrt(nk)*(z2 - kk)) ...
       1 - nctcdf(kk*sqrt(nk), nk - 1, sqrt(nk)*z1) ...
       1 - nctcdf(kk*sqrt(nk), nk - 1, sqrt(nk)*z2)];
for j = 1:6, k = k + 1; V(k) = row(j); end

% ---------- (D) attributes plan, same risks ----------
nattr = 0; cattr = 0; pa1a = 0; pa2a = 0;
for n = 1:300
    if nattr == 0
        pmf1 = (1 - p1)^n; cdf1 = pmf1;
        pmf2 = (1 - p2)^n; cdf2 = pmf2;
        for c = 0:20
            if c > 0
                pmf1 = pmf1 * ((n - c + 1)/c) * (p1/(1 - p1));
                cdf1 = cdf1 + pmf1;
                pmf2 = pmf2 * ((n - c + 1)/c) * (p2/(1 - p2));
                cdf2 = cdf2 + pmf2;
            end
            if nattr == 0 && cdf1 >= 1 - alpha && cdf2 <= beta
                nattr = n; cattr = c; pa1a = cdf1; pa2a = cdf2;
            end
        end
    end
end
row = [nattr cattr pa1a pa2a ndes/nattr ...
       100*(1 - ndes/nattr)];
for j = 1:6, k = k + 1; V(k) = row(j); end

% ---------- (E) bimodal two-point failure ----------
% good at USL-a, bad at USL+b; Q(d) for d bad in
% the sample from the two-point mean and s.
geoms = [1 1; 3 0.5; 0.5 3; 2 1; 1 2];
for g = 1:5
    a = geoms(g, 1); b = geoms(g, 2);
    dmax = -1;
    for d = 0:ndes
        m = ((ndes - d)*(-a) + d*b)/ndes;
        ev2 = ((ndes - d)*a^2 + d*b^2)/ndes;
        varpop = ev2 - m^2;
        if varpop <= 0
            if m < 0, q = 1e9; else, q = -1e9; end
        else
            s = sqrt(ndes/(ndes - 1) * varpop);
            q = -m/s;
        end
        if q >= kdes, dmax = d; end
    end
    % Pa = P(D <= dmax), D ~ Bin(ndes, p), recurrence
    pas = zeros(1, 2);
    pp = [p1 p2];
    for rep = 1:2
        p = pp(rep);
        if dmax < 0
            pas(rep) = 0;
        else
            pmf = (1 - p)^ndes; cdfv = pmf;
            for d = 1:dmax
                pmf = pmf * ((ndes - d + 1)/d) * (p/(1 - p));
                cdfv = cdfv + pmf;
            end
            pas(rep) = cdfv;
        end
    end
    row = [a b dmax pas(1) pas(2)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (F) double-k on a two-sided spec ----------
% Accept iff Q_U >= k and Q_L >= k.  With spec
% half-width h*sigma, centre offset delta*sigma
% and sh = s/sigma: Pa = E_sh[ Phi(sqrt(n)*
% (h-k*sh-delta)) - Phi(sqrt(n)*(-h+k*sh-delta)) ]
% over sh in [0, h/k], density of sh from
% (n-1)*sh^2 ~ chi2(n-1).  Simpson, 2000 panels.
ptots = [0.01 0.02 0.06 0.12];
for i = 1:4
    h = norminv(1 - ptots(i)/2);
    delta = 0;
    upper = h/kdes; nseg = 2000; step = upper/nseg;
    tot = 0;
    for j = 0:nseg
        sh = j*step;
        dens = 2*(ndes - 1)*sh*chi2pdf((ndes - 1)*sh^2, ndes - 1);
        term = normcdf(sqrt(ndes)*(h - kdes*sh - delta)) ...
             - normcdf(sqrt(ndes)*(-h + kdes*sh - delta));
        if term < 0, term = 0; end
        w = 2;
        if mod(j, 2) == 1, w = 4; end
        if j == 0 || j == nseg, w = 1; end
        tot = tot + w*dens*term;
    end
    row = [ptots(i) h tot*step/3];
    for j = 1:3, k = k + 1; V(k) = row(j); end
end
% spec fixed at centred ptot=0.01, lot shifted
% up so the upper tail alone is p
h = norminv(0.995);
pp = [p1 p2];
for i = 1:2
    delta = h - norminv(1 - pp(i));
    upper = h/kdes; nseg = 2000; step = upper/nseg;
    tot = 0;
    for j = 0:nseg
        sh = j*step;
        dens = 2*(ndes - 1)*sh*chi2pdf((ndes - 1)*sh^2, ndes - 1);
        term = normcdf(sqrt(ndes)*(h - kdes*sh - delta)) ...
             - normcdf(sqrt(ndes)*(-h + kdes*sh - delta));
        if term < 0, term = 0; end
        w = 2;
        if mod(j, 2) == 1, w = 4; end
        if j == 0 || j == nseg, w = 1; end
        tot = tot + w*dens*term;
    end
    paone = 1 - nctcdf(kdes*sqrt(ndes), ndes - 1, ...
                       sqrt(ndes)*norminv(1 - pp(i)));
    row = [pp(i) delta tot*step/3 paone];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end

% ---------- (G) three worked lots ----------
usl = 25.10; sig = 0.03;
mus = [25.02 25.04 25.055];
for i = 1:3
    mu = mus(i);
    x = zeros(1, ndes);
    for j = 1:ndes
        x(j) = mu + sig*norminv((j - 0.5)/ndes);
    end
    xbar = mean(x); s = std(x);
    q = (usl - xbar)/s;
    acc = 0; if q >= kdes, acc = 1; end
    phat = 1 - normcdf(q);
    % exact 95% UCL for p: solve
    % 1-nctcdf(q*sqrt(n),n-1,sqrt(n)*z) = 0.05
    zlo = -2; zhi = 6;
    for it = 1:80
        zmid = (zlo + zhi)/2;
        f = 1 - nctcdf(q*sqrt(ndes), ndes - 1, ...
                       sqrt(ndes)*zmid) - 0.05;
        if f > 0, zhi = zmid; else, zlo = zmid; end
    end
    pucl = 1 - normcdf((zlo + zhi)/2);
    truep = 1 - normcdf((usl - mu)/sig);
    row = [mu xbar s q acc phat pucl truep];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

% ---------- (H) design sensitivity ----------
p2s = [0.03 0.04 0.06 0.08 0.10];
for i = 1:5
    zz2 = norminv(1 - p2s(i));
    nn = 0; lo = 0; hi = 0;
    for n = 3:400
        if nn == 0
            l2 = nctinv(1 - beta, n - 1, sqrt(n)*zz2)/sqrt(n);
            h2 = nctinv(alpha, n - 1, sqrt(n)*z1)/sqrt(n);
            if l2 <= h2, nn = n; lo = l2; hi = h2; end
        end
    end
    kk2 = (lo + hi)/2;
    row = [p2s(i) nn kk2 ...
           1 - nctcdf(kk2*sqrt(nn), nn - 1, sqrt(nn)*z1) ...
           1 - nctcdf(kk2*sqrt(nn), nn - 1, sqrt(nn)*zz2)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
alphas = [0.01 0.025 0.05 0.10];
for i = 1:4
    nn = 0; lo = 0; hi = 0;
    for n = 3:400
        if nn == 0
            l2 = nctinv(1 - beta, n - 1, sqrt(n)*z2)/sqrt(n);
            h2 = nctinv(alphas(i), n - 1, sqrt(n)*z1)/sqrt(n);
            if l2 <= h2, nn = n; lo = l2; hi = h2; end
        end
    end
    kk2 = (lo + hi)/2;
    row = [alphas(i) nn kk2 ...
           1 - nctcdf(kk2*sqrt(nn), nn - 1, sqrt(nn)*z1) ...
           1 - nctcdf(kk2*sqrt(nn), nn - 1, sqrt(nn)*z2)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

for i = 1:k, fprintf('%.10g\n', V(i)); end
