% Dodge chain sampling, ChSP-1 (step 905):
% sample size n, chain length i, OC curve,
% design at two characteristic points,
% comparison with the equivalent single plan,
% stream dynamics, lot-to-lot heterogeneity
% and the finite-lot (hypergeometric) form.
%
% The course set had single (acceptsamp.m),
% double (doublesamp893.m), multiple
% (multisamp897.m), sequential (sprt.m),
% variables (varsamp889.m) and skip-lot
% (skiplot901.m) plans, but not chain
% sampling: Dodge's plan for a stream of lots
% where the sample is small (destructive or
% costly testing) and a c = 0 rule would
% reject good lots too often.  Montgomery,
% Introduction to Statistical Quality Control,
% ch. 15 (chain sampling plans): draw n from
% every lot; accept on d = 0 defectives;
% accept on d = 1 only if the samples from
% the previous i lots were all defect-free;
% reject on d >= 2, or on d = 1 without the
% clean chain behind it.  Parameters (n, i).
%
% With P0 = P(d = 0) = (1-p)^n and
% P1 = P(d = 1) = n p (1-p)^(n-1) under the
% binomial model, and lots independent,
%   Pa(p) = P0 + P1 * P0^i.
% The rescue term P1*P0^i is the whole point:
% Pa sits strictly between the c = 0 plan
% (P0) and the c = 1 plan (P0 + P1) at the
% same n, and the chain history is what
% separates the two.  ASN is n for every lot
% (no curtailment), so the saving against a
% single plan is a smaller n at the same two
% risks, not a smaller ASN at the same n.
% Rectifying inspection as in acceptsamp: a
% rejected lot of size N is screened 100% and
% its defectives replaced, so
% AOQ = p Pa (N-n)/N, ATI = n + (1-Pa)(N-n).
%
% Characteristic points: producer p1 = 0.01
% with alpha = 0.05, consumer p2 = 0.15 with
% beta = 0.10, lot size N = 1000.  The wide
% ratio p2/p1 = 15 is forced, not chosen for
% comfort: part (D) shows no (n, i) meets
% both risks at p2 = 0.08 or 0.10, because a
% chain plan discriminates only a little
% better than c = 0.  That is the known price
% of small samples; the plan belongs where
% testing destroys or costs, and the stream
% history is the extra information.
%
% Parts: (A) ladder over n and i at p1,
% p = 0.03, 0.06 and p2, with the rescue
% probability P0^i at p = 0.03.  (B) OC/AOQ/
% ATI of the designed chain plan against the
% equivalent single plan and c = 0 at the
% same n.  (C) design: smallest n over
% i = 1..8 meeting both risks, per-i minima,
% single-plan minima over c = 0..4, and the
% head-to-head comparison.  (D) sensitivity
% of the design in p2 and in beta (zeros mark
% infeasible).  (E) AOQL of five plans on
% p = 0.0001..0.3.  (F) stream dynamics of
% the designed plan: rescue share of accepts,
% mean lots between rejections, rejection
% probability of the next lot given d = 1 or
% d = 0 now.  (G) lot-to-lot heterogeneity:
% lot quality Beta with mean mu and intraclass
% correlation rho, drawn iid per lot, so
% Pa = E0 + E1 * E0^i with E0 = E[(1-p)^n],
% E1 = E[n p (1-p)^(n-1)] in closed beta form.
% (H) finite lots: hypergeometric P0, P1 for
% N = 1000 and N = 100 against the binomial.
%
% Output is numbers only, in the order the
% witness consumes them.

V = zeros(1, 3000);
k = 0;

p1 = 0.01; alpha = 0.05; p2 = 0.15; beta = 0.10;
N = 1000;
hdr = [p1 alpha p2 beta N];
for i = 1:5, k = k + 1; V(k) = hdr(i); end

% ---------- (A) ladder ----------
ns = [10 15 20 25 30];
is = [1 2 3 5];
for a = 1:5
    for b = 1:4
        n = ns(a); i = is(b);
        row = [n i pachain(n, i, p1) ...
               pachain(n, i, 0.03) ...
               pachain(n, i, 0.06) ...
               pachain(n, i, p2) ...
               (1 - 0.03)^(n*i) ...
               bcdf(n, 1, p2)];
        for j = 1:8, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) OC of designed plans ----------
% Designed in (C): chain n=15, i=2; single
% n=25, c=1; c=0 at n=15 for reference.
ps = [0.001 0.005 0.01 0.02 0.03 0.05 0.06 ...
      0.08 0.10 0.12 0.15 0.20];
for a = 1:12
    p = ps(a);
    pac = pachain(15, 2, p);
    pas = bcdf(25, 1, p);
    row = [p pac pas (1 - p)^15 ...
           p*pac*(N - 15)/N 15 + (1 - pac)*(N - 15) ...
           p*pas*(N - 25)/N 25 + (1 - pas)*(N - 25)];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design ----------
for i = 1:8
    row = [i design_i(i, p1, alpha, p2, beta)];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end
for c = 0:4
    row = [c design_single(c, p1, alpha, p2, beta)];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end
dc = design_chain(p1, alpha, p2, beta);
ds = design_single(1, p1, alpha, p2, beta);
pac1 = pachain(dc(1), dc(2), p1);
pas1 = bcdf(ds(1), 1, p1);
row = [dc(1) dc(2) dc(3) dc(4) ds(1) 1 ds(2) ds(3) ...
       dc(1)/ds(1) ...
       dc(1) + (1 - pac1)*(N - dc(1)) ...
       ds(1) + (1 - pas1)*(N - ds(1))];
for j = 1:11, k = k + 1; V(k) = row(j); end

% ---------- (D) sensitivity ----------
p2s = [0.08 0.10 0.12 0.15 0.20];
for a = 1:5
    row = [p2s(a) design_chain(p1, alpha, p2s(a), beta)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
betas = [0.02 0.05 0.10 0.20];
for a = 1:4
    row = [betas(a) design_chain(p1, alpha, p2, betas(a))];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (E) AOQL ----------
% plan rows: [type n par], type 1 = chain
% (par = i), 2 = single (par = c), 3 = c = 0.
plans = [1 15 2; 1 16 1; 2 25 1; 3 15 0; 1 15 5];
for a = 1:5
    typ = plans(a, 1); n = plans(a, 2); par = plans(a, 3);
    best = -1; pstar = 0;
    for t = 1:3000
        p = t*0.0001;
        if typ == 1
            pa = pachain(n, par, p);
        elseif typ == 2
            pa = bcdf(n, par, p);
        else
            pa = (1 - p)^n;
        end
        aoq = p*pa*(N - n)/N;
        if aoq > best, best = aoq; pstar = p; end
    end
    row = [typ n par pstar best];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (F) stream dynamics, n=15, i=2 ----------
ps = [0.01 0.03 0.06 0.15];
for a = 1:4
    p = ps(a); n = 15; i = 2;
    P0 = (1 - p)^n;
    P1 = n*p*(1 - p)^(n - 1);
    pa = P0 + P1*P0^i;
    row = [p P0 P1 pa P0^i P1*P0^i/pa 1/(1 - pa) ...
           1 - P0 ...
           1 - P0 - P1 + P1*(1 - P0)];
    for j = 1:9, k = k + 1; V(k) = row(j); end
end

% ---------- (G) heterogeneity ----------
mus = [0.01 0.03 0.06];
rhos = [0.02 0.05 0.10];
for a = 1:3
    for b = 1:3
        mu = mus(a); rho = rhos(b);
        ss = (1 - rho)/rho;
        aa = mu*ss; bb = (1 - mu)*ss;
        n = 15; i = 2;
        E0 = exp(betaln(aa, bb + n) - betaln(aa, bb));
        E1 = n*exp(betaln(aa + 1, bb + n - 1) ...
             - betaln(aa, bb));
        row = [mu rho E0 E1 E0 + E1*E0^i ...
               pachain(n, i, mu)];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (H) finite lots ----------
Ns = [1000 100];
ps = [0.01 0.03 0.06 0.15];
for a = 1:2
    NN = Ns(a);
    for b = 1:4
        p = ps(b); D = round(p*NN); n = 15; i = 2;
        P0h = 1;
        for t = 0:n - 1
            P0h = P0h*(NN - D - t)/(NN - t);
        end
        P1h = P0h*D*n/(NN - D - n + 1);
        pah = P0h + P1h*P0h^i;
        pab = pachain(n, i, p);
        row = [NN p D P0h P1h pah pab pah - pab];
        for j = 1:8, k = k + 1; V(k) = row(j); end
    end
end

for i = 1:k, fprintf('%.10g\n', V(i)); end

function pa = pachain(n, i, p)
    P0 = (1 - p)^n;
    P1 = n*p*(1 - p)^(n - 1);
    pa = P0 + P1*P0^i;
end

function y = bcdf(n, c, p)
    % P(X <= c), X ~ Bin(n, p), by pmf recurrence
    % from P(X=0) = (1-p)^n.
    if p <= 0
        y = 1;
    elseif p >= 1
        y = 0;
    else
        term = (1 - p)^n;
        y = term;
        for x = 1:c
            term = term*(n - x + 1)/x*p/(1 - p);
            y = y + term;
        end
    end
end

function r = design_chain(p1, alpha, p2, beta)
    % Smallest n (then smallest i) over
    % n = 2..200, i = 1..8 meeting both risks;
    % r = [n i Pa(p1) Pa(p2)], zeros if none.
    r = [0 0 0 0];
    for n = 2:200
        for i = 1:8
            if pachain(n, i, p1) >= 1 - alpha ...
                    && pachain(n, i, p2) <= beta
                r = [n i pachain(n, i, p1) ...
                     pachain(n, i, p2)];
                return;
            end
        end
    end
end

function r = design_i(i, p1, alpha, p2, beta)
    % Smallest n at fixed i; r = [n Pa(p1) Pa(p2)].
    r = [0 0 0];
    for n = 2:200
        if pachain(n, i, p1) >= 1 - alpha ...
                && pachain(n, i, p2) <= beta
            r = [n pachain(n, i, p1) pachain(n, i, p2)];
            return;
        end
    end
end

function r = design_single(c, p1, alpha, p2, beta)
    % Smallest n at fixed c; r = [n Pa(p1) Pa(p2)].
    r = [0 0 0];
    for n = 2:300
        if bcdf(n, c, p1) >= 1 - alpha ...
                && bcdf(n, c, p2) <= beta
            r = [n bcdf(n, c, p1) bcdf(n, c, p2)];
            return;
        end
    end
end
