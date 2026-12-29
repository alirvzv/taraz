% Skip-lot acceptance sampling, SkSP-1
% (step 901): clearance number i, inspected
% fraction f, steady-state OC/AOQ/ATI, design
% under a detection-delay cap, process-shift
% detection, entry/sojourn transients, lot-to-lot
% heterogeneity and a strict return trigger.
%
% The course set had single (acceptsamp.m),
% double (doublesamp893.m), multiple
% (multisamp897.m), sequential (sprt.m) and
% variables (varsamp889.m) plans, but not
% skip-lot sampling: the plan for a stream of
% lots from a supplier with a proven record.
% Montgomery, Introduction to Statistical
% Quality Control, ch. 15 (skip-lot plans,
% ANSI/ASQ Z1.4 family): inspect every lot with
% the reference single plan (n=110, c=3, the
% acceptsamp plan: p1=0.01, alpha=0.05,
% p2=0.06, beta=0.10, lot size N=2000) until
% i consecutive lots are accepted; then enter
% the skipping state, where only a fraction f
% of lots (chosen at random) is inspected and
% the rest are accepted uninspected; any
% rejected inspected lot returns the stream to
% normal inspection with the clearance count
% reset.  This is SkSP-1 with parameters (i, f).
%
% Exact steady state: with P = Pa(p) the
% reference acceptance probability and q = 1-P,
% normal states j=0..i-1 (j consecutive accepts)
% carry pi_j = pi_0 P^j and flow balance at the
% skipping state, pi_S f q = pi_0 P^i, closes
% the chain.  Fraction of lots inspected
% F = (1-pi_S) + f pi_S, overall acceptance
% Pa_skip = (1-pi_S) P + pi_S (1 - f q),
% ASN per lot = n F.  Rectifying inspection as
% in acceptsamp: a rejected inspected lot is
% screened 100% and its defectives replaced, so
% AOQ = p [F P (N-n) + pi_S (1-f) N] / N and
% ATI = n F + (N-n) F q; f=1 reduces both to the
% acceptsamp formulas exactly.
%
% Parts: (A) ladder over i and f at p1, p2 and
% p=0.03.  (B) OC/AOQ/ATI of i=4, f=1/4 and
% AOQL of five plans on p=0.0001..0.2.
% (C) design: minimise F(p1) over i=1..15,
% f=0.01..1 by 0.01 subject to Pa_skip(p1)>=0.95
% and Pa_skip(p2)<=0.10, first with no further
% constraint, then with a cap on the expected
% detection delay after a shift to p2.
% (D) shift scenario: the process jumps while
% the stream is skipping; expected lots to
% detection, accepted lots before detection,
% expected shipped defectives and the chance of
% still skipping after 10/20 lots.  (E) entry
% time, skipping sojourn and the cycle identity
% pi_S = sojourn/(entry+sojourn).  (F) lot-to-lot
% heterogeneity: lot quality Beta with mean mu
% and intraclass correlation rho, drawn iid per
% lot, integrated by Simpson on a log-p grid
% (the Beta density is singular at p=0 for
% aa<1, so a direct p grid loses mass there).
% (G) strict trigger variant: during skipping,
% any defective in an inspected lot (not only a
% rejection) returns the stream to normal.
% (H) design sensitivity in the consumer point
% p2 at detection cap 10; i=0 marks infeasible.
%
% Output is numbers only, in the order the
% witness consumes them.

V = zeros(1, 3000);
k = 0;

n = 110; c = 3; N = 2000;
p1 = 0.01; alpha = 0.05; p2 = 0.06; beta = 0.10;
hdr = [n c N p1 alpha p2 beta bcdf(n, c, p1) ...
       bcdf(n, c, p2)];
for i = 1:9, k = k + 1; V(k) = hdr(i); end

% ---------- (A) ladder ----------
is = [2 3 4 5 10];
fs = [0.1 0.25 0.5];
for a = 1:5
    for b = 1:3
        i = is(a); f = fs(b);
        R1 = skipstats(p1, i, f, 0, n, c, N);
        R2 = skipstats(p2, i, f, 0, n, c, N);
        R3 = skipstats(0.03, i, f, 0, n, c, N);
        row = [i f R1(2) R1(3) R1(4) n*R1(3) ...
               R2(2) R2(3) R2(4) R3(2) R3(3) R3(4)];
        for j = 1:12, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (B) OC of i=4, f=1/4; AOQL ----------
ps = [0.001 0.005 0.01 0.02 0.03 0.04 0.06 ...
      0.08 0.10 0.15];
for a = 1:10
    p = ps(a);
    R = skipstats(p, 4, 0.25, 0, n, c, N);
    row = [p R(1) R(4) R(3) R(5) R(6)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
plans = [4 0.25; 4 0.1; 2 0.1; 10 0.25; 4 1];
Pgrid = zeros(1, 2000);
for t = 1:2000, Pgrid(t) = bcdf(n, c, t*0.0001); end
for a = 1:5
    i = plans(a, 1); f = plans(a, 2);
    best = -1; pstar = 0;
    for t = 1:2000
        p = t*0.0001; P = Pgrid(t); q = 1 - P;
        pi0 = 1/((1 - P^i)/q + P^i/(f*q));
        piS = pi0*P^i/(f*q);
        F = 1 - piS + f*piS;
        AOQ = p*(F*P*(N - n) + piS*(1 - f)*N)/N;
        if AOQ > best, best = AOQ; pstar = p; end
    end
    row = [i f pstar best];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end

% ---------- (C) design under detection cap ----------
caps = [0 20 10 5 3];
F1g = zeros(15, 100); Pa1g = zeros(15, 100);
Pa2g = zeros(15, 100); Det2g = zeros(15, 100);
for i = 1:15
    for fi = 1:100
        f = fi*0.01;
        R1 = skipstats(p1, i, f, 0, n, c, N);
        R2 = skipstats(p2, i, f, 0, n, c, N);
        F1g(i, fi) = R1(3); Pa1g(i, fi) = R1(4);
        Pa2g(i, fi) = R2(4); Det2g(i, fi) = R2(7);
    end
end
for a = 1:5
    cap = caps(a);
    bestF = 1e18; bi = 0; bf = 0;
    for i = 1:15
        for fi = 1:100
            if Pa1g(i, fi) >= 1 - alpha ...
                    && Pa2g(i, fi) <= beta
                if cap == 0 || Det2g(i, fi) <= cap
                    if F1g(i, fi) < bestF - 1e-12
                        bestF = F1g(i, fi);
                        bi = i; bf = fi*0.01;
                    end
                end
            end
        end
    end
    R1 = skipstats(p1, bi, bf, 0, n, c, N);
    R2 = skipstats(p2, bi, bf, 0, n, c, N);
    row = [cap bi bf R1(3) n*R1(3) R1(4) R2(4) R2(7)];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

% ---------- (D) shift while skipping ----------
fs = [0.05 0.1 0.25 0.5 1];
ps = [0.03 0.06 0.10];
for a = 1:5
    for b = 1:3
        f = fs(a); p = ps(b);
        P = bcdf(n, c, p); q = 1 - P;
        det = 1/(f*q);
        accb = (1 - f*q)/(f*q);
        ship = det*((1 - f)*N*p + f*P*(N - n)*p);
        row = [f p det accb ship (1 - f*q)^10 ...
               (1 - f*q)^20];
        for j = 1:7, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (E) entry, sojourn, cycle ----------
is = [2 3 4 5 10];
ps = [p1 0.03];
for a = 1:5
    for b = 1:2
        i = is(a); p = ps(b);
        R = skipstats(p, i, 0.25, 0, n, c, N);
        row = [i p R(8) R(9) R(9)/(R(8) + R(9)) R(2)];
        for j = 1:6, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (F) lot-to-lot heterogeneity ----------
mus = [0.01 0.03 0.06];
rhos = [0.02 0.05 0.10];
% Simpson on t = log p, t = -200..0 by 0.05:
% pdf(p) dp = exp(aa*t + (bb-1)*log(1-p)
% - betaln(aa,bb)) dt.  Pa(p) = 1 to machine
% precision for p < 1e-4, so bcdf is only
% evaluated above that.
nt = 4001;
pgrid = zeros(1, nt);
Pagrid = ones(1, nt);
for t = 1:nt
    tt = -200 + (t - 1)*0.05;
    pgrid(t) = exp(tt);
    if pgrid(t) >= 0.0001
        Pagrid(t) = bcdf(n, c, pgrid(t));
    end
end
for a = 1:3
    for b = 1:3
        mu = mus(a); rho = rhos(b);
        ss = (1 - rho)/rho;
        aa = mu*ss; bb = (1 - mu)*ss;
        Pb = 0; EpPa = 0;
        for t = 1:nt - 1
            tt = -200 + (t - 1)*0.05;
            p = pgrid(t);
            if t == 1
                w = 1;
            else
                w = 2 + 2*mod(t, 2);
            end
            dens = exp(aa*tt + (bb - 1)*log(1 - p) ...
                   - betaln(aa, bb));
            Pb = Pb + w*dens*Pagrid(t);
            EpPa = EpPa + w*dens*p*Pagrid(t);
        end
        Pb = Pb*0.05/3;
        EpPa = EpPa*0.05/3;
        R = skip_from_P(Pb, mu, EpPa, 4, 0.25, n, N);
        row = [mu rho Pb bcdf(n, c, mu) R(1) R(2) ...
               R(3) R(4) R(5)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (G) strict return trigger ----------
plans = [4 0.25; 4 0.1; 3 0.25];
ps = [0.01 0.03 0.06];
for a = 1:3
    for b = 1:3
        i = plans(a, 1); f = plans(a, 2); p = ps(b);
        Rs = skipstats(p, i, f, 1, n, c, N);
        R0 = skipstats(p, i, f, 0, n, c, N);
        row = [i f p Rs(3) Rs(4) Rs(7) R0(3) R0(4) ...
               R0(7)];
        for j = 1:9, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (H) sensitivity in p2, cap 10 ----------
p2s = [0.04 0.05 0.06 0.08 0.10];
for a = 1:5
    pp2 = p2s(a);
    bestF = 1e18; bi = 0; bf = 0;
    for i = 1:15
        for fi = 1:100
            f = fi*0.01;
            R2 = skipstats(pp2, i, f, 0, n, c, N);
            if Pa1g(i, fi) >= 1 - alpha ...
                    && R2(4) <= beta && R2(7) <= 10
                if F1g(i, fi) < bestF - 1e-12
                    bestF = F1g(i, fi);
                    bi = i; bf = f;
                end
            end
        end
    end
    if bi == 0
        row = [pp2 0 0 0 0 0];
    else
        R1 = skipstats(p1, bi, bf, 0, n, c, N);
        R2 = skipstats(pp2, bi, bf, 0, n, c, N);
        row = [pp2 bi bf R1(3) R2(4) R2(7)];
    end
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

for i = 1:k, fprintf('%.10g\n', V(i)); end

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

function R = skipstats(p, i, f, strict, n, c, N)
    % R = [P piS F Pa_skip AOQ ATI det entry soj]
    % det = expected lots to return to normal
    % starting in the skipping state at this p
    % (1/exit prob per skipping lot); entry =
    % expected lots to enter skipping from a fresh
    % normal state; soj = det.
    P = bcdf(n, c, p);
    q = 1 - P;
    if strict == 1
        e = f*(1 - (1 - p)^n);
    else
        e = f*q;
    end
    pi0 = 1/((1 - P^i)/q + P^i/e);
    piS = pi0*P^i/e;
    norm = 1 - piS;
    F = norm + f*piS;
    Pa = norm*P + piS*(1 - f*q);
    AOQ = p*(F*P*(N - n) + piS*(1 - f)*N)/N;
    ATI = n*F + (N - n)*F*q;
    entry = (1 - P^i)/(q*P^i);
    R = [P piS F Pa AOQ ATI 1/e entry 1/e];
end

function R = skip_from_P(Pb, mu, EpPa, i, f, n, N)
    % Heterogeneous lots: acceptance events are
    % iid with Pbar = E[Pa(p_lot)] (state depends
    % only on past lots), but shipped defectives
    % need E[p Pa(p)] for inspected accepted lots
    % and mu for skipped lots.
    % R = [piS F Pa_skip AOQ ATI]
    q = 1 - Pb;
    e = f*q;
    pi0 = 1/((1 - Pb^i)/q + Pb^i/e);
    piS = pi0*Pb^i/e;
    norm = 1 - piS;
    F = norm + f*piS;
    Pa = norm*Pb + piS*(1 - f*q);
    AOQ = (F*(N - n)*EpPa + piS*(1 - f)*N*mu)/N;
    ATI = n*F + (N - n)*F*q;
    R = [piS F Pa AOQ ATI];
end
