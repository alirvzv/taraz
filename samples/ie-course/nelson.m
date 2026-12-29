% Nelson's eight run rules on a standardised
% Shewhart chart: every rule priced exactly --
% per-point false-alarm probability in closed
% or combinatorial form, zero-state ARL by
% Markov chain or by integral-equation
% collocation, detection on a 96-subgroup
% synthetic series built so each rule fires
% in its own segment, a shift sweep, and two
% exact cost choices (best single rule, best
% same-side run length).
%
% The course set had spc.m (X-bar/R limits,
% Cp/Cpk), cusumewma.m (CUSUM/EWMA to
% ARL0 = 370) and werules.m (the four Western
% Electric rules), but not Nelson's eight:
% nothing on the trend, alternating,
% stratification and mixture rules, which are
% the ones that do NOT look for a mean shift.
% This is that workflow.  Observations are
% subgroup means standardised to z ~ N(delta,
% 1), known centre 0, known sigma 1; delta is
% the shift in sigma units of the plotted
% statistic.  Zones: C is |z| <= 1, B is
% 1 < |z| <= 2, A is 2 < |z| <= 3, beyond is
% |z| > 3.  The eight rules, each judged at
% subgroup t on the window ending at t:
%   N1: |z(t)| > 3.
%   N2: 9 consecutive on the same side of 0.
%   N3: 6 consecutive steadily increasing or
%       steadily decreasing.
%   N4: 14 consecutive alternating up and down.
%   N5: 2 of the last 3 in zone A or beyond,
%       on the same side.
%   N6: 4 of the last 5 in zone B or beyond,
%       on the same side.
%   N7: 15 consecutive in zone C.
%   N8: 8 consecutive outside zone C.
% Reference: Nelson, "The Shewhart Control
% Chart -- Tests for Special Causes", Journal
% of Quality Technology 16(4), 1984, for the
% rules; Montgomery, Introduction to
% Statistical Quality Control, for the warning
% that sensitising rules raise the false-alarm
% rate.  Every probability below is recomputed
% from the normal CDF or from counting; no
% table value is copied.
%
% Per-point alpha at delta = 0, exact: N1
% 0.002700, N2 1/256 = 0.003906, N3 2/6! =
% 0.002778 (all 720 orderings of six iid
% points equally likely, two of them
% monotone), N4 2*E14/14! = 0.004574 with
% E14 = 199360981 the Euler zigzag number
% (alternating permutations of 14, counted
% here by the convolution recurrence and in
% the witness by Entringer numbers), N5
% 0.003058, N6 0.005532, N7 pC^15 = 0.003261
% with pC = 0.682689, N8 (1-pC)^8 = 0.000103.
% The union bound on the combined per-point
% alpha is 0.025911, 9.60 times N1 alone:
% switching on all eight rules multiplies the
% per-point false-alarm rate by up to 9.6.
%
% Zero-state ARL0 is a different object from
% 1/alpha because signals cluster (alpha*ARL0
% in the printout): N1 370.4, N2 511.0
% (alpha*ARL0 = 2.00), N3 421.5, N4 601.0
% (2.75), N5 510.7, N6 291.3, N7 963.3
% (3.14), N8 14251.4.  N6 has both the
% largest alpha and the shortest ARL0; N8 is
% nearly free in false alarms and nearly
% useless alone.  N3 and N4 have no finite
% Markov state on signs or zones -- the
% chance the next point continues a trend or
% an alternation depends on where the last
% point sits, not only on the pattern -- so
% their ARL0 is computed by collocation of
% the exact integral equation for the
% expected remaining run given the current
% run length and u = F(last point), on a
% 200-point midpoint grid (the witness solves
% the same equation on Gauss-Legendre nodes
% and cross-checks by simulation).  N3 and N4
% are exactly shift-blind: iid points of any
% mean or scale have the same order
% distribution, so their alpha and ARL do not
% move with delta at all.  They police
% dependence and stratification, not level.
% N7 is worse than blind under a shift: at
% delta = 1 its ARL is 126041, because
% shifted points leave zone C and the
% 15-in-C run never completes.
%
% The 96-subgroup series is SYNTHETIC, round
% scenario values in six labelled segments:
% 1-20 in control (mean 0.040), 21-40 a small
% shift (mean 0.745), 41-48 a steady climb,
% 49-64 a zigzag outside zone C (mean
% 0.038), 65-82 stratification inside zone C
% (mean 0.039), 83-96 a large shift with one
% spike (mean 2.000).  No rule fires in
% segment 1.  N2 fires first, at t = 34, and
% is the only rule that fires in segment 2.
% N3 fires at t = 46 on the climb.  In the
% zigzag N8 fires at t = 54, six subgroups
% before N4 at t = 60: the mixture rule sees
% "nothing near the centre" sooner than the
% alternating rule completes its 14.  N7
% fires at t = 79 in the stratified segment.
% In the large shift N5 and N6 fire at t = 86
% and the 3-sigma rule N1 not until the spike
% at t = 88.  Each rule earns its keep in
% exactly one segment and is silent or late
% in the others.
%
% Shift sweep (zero-state ARL): at delta =
% 0.5, N1 needs 155.2 subgroups, N2 86.3, N6
% 61.4, N3 still 421.5 and N4 still 601.0;
% at delta = 1, N6 15.5, N2 23.5, N1 43.9,
% N8 373.7, N7 126041.  For level shifts the
% ranking is N6, N2, N5, N1, and the four
% pattern rules N3, N4, N7, N8 contribute
% false alarms without detection.
%
% Cost choice among single rules, synthetic
% prices stated plainly: 400 per false-alarm
% investigation, 60 per subgroup of
% undetected delta = 1 shift, 2 such shifts
% per 10000 subgroups.  Expected cost per
% 10000: N2 10652 wins, then N5 11178, N6
% 15589, N1 16066; N3 and N4 cost over 50000
% because their ARL at delta = 1 equals
% their ARL0, and N7 is off the scale.  N2
% also wins at false-alarm prices 100 and
% 1600.  Exact run-length optimisation of
% the same-side family at the same prices:
% r = 12 costs 6233 per 10000 against
% Nelson's r = 9 at 10652, and the optimum
% moves with the false-alarm price (r = 10
% at 100, r = 13 at 1600) -- the classic 9
% is a convention, not an optimum, at these
% prices.  These are single-rule prices; the
% combined chart is not priced here because
% its exact ARL needs the joint state, and
% the union bound above is the honest
% combined-alpha number.

z = [0.4 0.9 -0.6 -0.2 1.2 0.5 -1.1 -0.4 ...
     0.7 1.3 -0.8 -0.3 0.6 0.1 -1.4 -0.9 ...
     0.8 0.3 -0.5 0.2 ...
     0.6 1.1 0.3 0.9 -0.2 1.4 0.7 0.5 ...
     1.2 0.8 0.4 1.6 0.9 0.6 -0.3 1.0 ...
     0.7 1.3 0.5 0.9 ...
     -1.2 -0.8 -0.4 0.1 0.5 0.9 1.3 1.7 ...
     -1.4 1.5 -1.2 1.4 -1.5 1.3 -1.4 1.6 ...
     -1.3 1.5 -1.2 1.4 -1.5 1.3 -1.4 1.5 ...
     0.3 0.6 -0.2 -0.5 0.4 0.7 -0.3 -0.6 ...
     0.2 0.5 -0.4 -0.7 0.3 0.6 -0.2 -0.5 ...
     0.4 0.1 ...
     1.8 2.4 1.2 2.7 1.5 3.6 2.2 1.4 ...
     2.5 1.9 2.3 1.1 2.6 0.8];
N = 96;
segA = [1 21 41 49 65 83];
segB = [20 40 48 64 82 96];

% ARL0 of the two order rules, once: they do
% not depend on delta.
arl3 = arlOrder(3, 6);
arl4 = arlOrder(4, 14);

% Header: sizes, zone probabilities, counts.
pr(N); pr(20); pr(40); pr(48); pr(64); pr(82);
pr(normcdf(1) - normcdf(-1));
pr(1 - (normcdf(1) - normcdf(-1)));
pr(1 - normcdf(2));
pr(1 - normcdf(3));
pr(eulerZigzag(14));
pr(factorial(14));

% Per rule at delta = 0: alpha, ARL0, rates.
alpha = zeros(1, 8);
arl0 = zeros(1, 8);
for k = 1:8
    alpha(k) = pointAlpha(k, 0);
    arl0(k) = ruleArl(k, 0, arl3, arl4);
    pr(k); pr(alpha(k)); pr(1 / alpha(k));
    pr(arl0(k)); pr(alpha(k) * arl0(k));
    pr(1000 / arl0(k));
end
unionA = sum(alpha);
pr(unionA); pr(unionA / alpha(1)); pr(1 / unionA);

% Series: the eight rule flags per subgroup.
flags = zeros(N, 8);
for t = 1:N
    flags(t, 1) = abs(z(t)) > 3;
    if t >= 9
        w = z(t-8:t);
        flags(t, 2) = all(w > 0) || all(w < 0);
    end
    if t >= 6
        d = diff(z(t-5:t));
        flags(t, 3) = all(d > 0) || all(d < 0);
    end
    if t >= 14
        d = diff(z(t-13:t));
        flags(t, 4) = (all(d(1:2:13) > 0) ...
                       && all(d(2:2:13) < 0)) ...
                      || (all(d(1:2:13) < 0) ...
                          && all(d(2:2:13) > 0));
    end
    if t >= 3
        w = z(t-2:t);
        flags(t, 5) = (sum(w > 2) >= 2) ...
                      || (sum(w < -2) >= 2);
    end
    if t >= 5
        w = z(t-4:t);
        flags(t, 6) = (sum(w > 1) >= 4) ...
                      || (sum(w < -1) >= 4);
    end
    if t >= 15
        flags(t, 7) = all(abs(z(t-14:t)) <= 1);
    end
    if t >= 8
        flags(t, 8) = all(abs(z(t-7:t)) > 1);
    end
    pr(t); pr(z(t));
    for k = 1:8
        pr(flags(t, k));
    end
    pr(max(flags(t, :)));
end

% First signals, counts, segment table.
first = zeros(1, 9);
counts = zeros(1, 9);
for k = 1:8
    hit = find(flags(:, k) > 0);
    first(k) = hit(1);
    counts(k) = length(hit);
    pr(first(k));
end
anyFlag = max(flags, [], 2);
hitAny = find(anyFlag > 0);
first(9) = hitAny(1);
counts(9) = length(hitAny);
pr(first(9));
for k = 1:9
    pr(counts(k));
end
for s = 1:6
    a = segA(s); b = segB(s);
    pr(a); pr(b); pr(mean(z(a:b)));
    for k = 1:8
        pr(sum(flags(a:b, k)));
    end
    pr(sum(anyFlag(a:b)));
end

% Shift sweep: per-point alpha and ARL.
for d = 0:0.25:2
    pr(d);
    for k = 1:8
        pr(pointAlpha(k, d));
    end
    for k = 1:8
        pr(ruleArl(k, d, arl3, arl4));
    end
end

% Single-rule cost choice and sensitivity.
arl1 = zeros(1, 8);
for k = 1:8
    arl1(k) = ruleArl(k, 1, arl3, arl4);
end
tot = zeros(1, 8);
for k = 1:8
    tot(k) = 400 * 10000 / arl0(k) + 2 * 60 * arl1(k);
end
for k = 1:8
    pr(k); pr(400 * 10000 / arl0(k));
    pr(2 * 60 * arl1(k)); pr(tot(k));
    pr(1 + sum(tot < tot(k)));
end
[bestTot, bestK] = min(tot);
pr(bestK); pr(bestTot);
for cf = [100 400 1600]
    row = zeros(1, 8);
    for k = 1:8
        row(k) = cf * 10000 / arl0(k) ...
                 + 2 * 60 * arl1(k);
        pr(row(k));
    end
    [mrow, krow] = min(row);
    pr(cf); pr(krow); pr(mrow);
end

% Exact same-side run-length optimisation.
q1 = normcdf(1);
rcost = zeros(1, 10);
for ri = 1:10
    r = ri + 4;
    a0 = arlRun(r, 0.5);
    a1 = arlRun(r, q1);
    rcost(ri) = 400 * 10000 / a0 + 2 * 60 * a1;
    pr(r); pr(a0); pr(a1); pr(rcost(ri));
end
[bestRC, bestRi] = min(rcost);
pr(bestRi + 4); pr(bestRC);
for cf = [100 1600]
    row = zeros(1, 10);
    for ri = 1:10
        r = ri + 4;
        row(ri) = cf * 10000 / arlRun(r, 0.5) ...
                  + 2 * 60 * arlRun(r, q1);
        pr(row(ri));
    end
    [mrow, krow] = min(row);
    pr(cf); pr(krow + 4); pr(mrow);
end

% Headline booleans.
pr(first(2) == 34 && first(3) == 46);
pr(first(8) == 54 && first(4) == 60);
pr(first(7) == 79 && first(5) == 86 ...
   && first(6) == 86 && first(1) == 88);
pr(sum(sum(flags(1:20, :))) == 0);
pr(sum(flags(21:40, 2)) == 1 ...
   && sum(sum(flags(21:40, :))) == 1);
pr(pointAlpha(3, 2) == pointAlpha(3, 0) ...
   && pointAlpha(4, 2) == pointAlpha(4, 0));
pr(ruleArl(7, 1, arl3, arl4) > 1e5);
pr(unionA / alpha(1) > 9.5);
pr(alpha(8) == min(alpha) ...
   && arl0(8) == max(arl0));
pr(alpha(6) == max(alpha) ...
   && arl0(6) == min(arl0));
pr(bestK == 2 && bestRi + 4 == 12);

function pr(v)
    fprintf('%.10g\n', v);
end

function e = eulerZigzag(n)
% Euler zigzag numbers E0..En by the
% convolution recurrence
% 2*E(m+1) = sum_k C(m,k) E(k) E(m-k).
    E = zeros(1, n + 1);
    E(1) = 1;
    E(2) = 1;
    for m = 1:n-1
        s = 0;
        for k = 0:m
            s = s + nchoosek(m, k) ...
                * E(k + 1) * E(m - k + 1);
        end
        E(m + 2) = s / 2;
    end
    e = E(n + 1);
end

function a = pointAlpha(k, d)
% Per-point signal probability at shift d,
% judged on a full window ending now.
    if k == 1
        a = (1 - normcdf(3 - d)) + normcdf(-3 - d);
    elseif k == 2
        q = normcdf(d);
        a = q^9 + (1 - q)^9;
    elseif k == 3
        a = 2 / factorial(6);
    elseif k == 4
        a = 2 * eulerZigzag(14) / factorial(14);
    elseif k == 5
        pp = 1 - normcdf(2 - d);
        pn = normcdf(-2 - d);
        a = 3 * pp^2 * (1 - pp) + pp^3 ...
            + 3 * pn^2 * (1 - pn) + pn^3;
    elseif k == 6
        pp = 1 - normcdf(1 - d);
        pn = normcdf(-1 - d);
        a = 5 * pp^4 * (1 - pp) + pp^5 ...
            + 5 * pn^4 * (1 - pn) + pn^5;
    elseif k == 7
        a = (normcdf(1 - d) - normcdf(-1 - d))^15;
    else
        a = (1 - (normcdf(1 - d) ...
                  - normcdf(-1 - d)))^8;
    end
end

function e = ruleArl(k, d, arl3, arl4)
% Zero-state ARL at shift d.
    if k == 1
        e = 1 / pointAlpha(1, d);
    elseif k == 2
        e = arlRun(9, normcdf(d));
    elseif k == 3
        e = arl3;
    elseif k == 4
        e = arl4;
    elseif k == 5
        e = arlWin(3, 2, 1 - normcdf(2 - d), ...
                   normcdf(-2 - d));
    elseif k == 6
        e = arlWin(5, 4, 1 - normcdf(1 - d), ...
                   normcdf(-1 - d));
    elseif k == 7
        e = arlZoneRun(15, normcdf(1 - d) ...
                       - normcdf(-1 - d));
    else
        e = arlZoneRun(8, 1 - (normcdf(1 - d) ...
                       - normcdf(-1 - d)));
    end
end

function e = arlZoneRun(r, p)
% ARL of r consecutive successes, prob p each.
    e = (1 - p^r) / ((1 - p) * p^r);
end

function e = arlWin(win, need, pp, pn)
% ARL of "need of last win on same side",
% state = categories of the last win-1 points
% (digit 0 = negative side, 1 = neither,
% 2 = positive side, base 3).  Pre-start
% points count as neither: zero state.
    m = win - 1;
    ns = 3^m;
    P = zeros(ns, ns);
    for s = 0:ns-1
        dig = zeros(1, m);
        x = s;
        for j = 1:m
            dig(j) = mod(x, 3);
            x = floor(x / 3);
        end
        for c = 0:2
            if c == 2
                pc = pp;
            elseif c == 0
                pc = pn;
            else
                pc = 1 - pp - pn;
            end
            w = [dig c];
            if sum(w == 2) >= need ...
                    || sum(w == 0) >= need
                continue;
            end
            ns2 = 0;
            for j = 2:m+1
                ns2 = ns2 + w(j) * 3^(j - 2);
            end
            P(s + 1, ns2 + 1) = P(s + 1, ns2 + 1) + pc;
        end
    end
    E = (eye(ns) - P) \ ones(ns, 1);
    start = 0;
    for j = 1:m
        start = start + 3^(j - 1);
    end
    e = E(start + 1);
end

function e = arlRun(r, q)
% ARL of r consecutive same-side points,
% P(positive) = q; state (side, run length).
    ns = 2 * (r - 1);
    P = zeros(ns, ns);
    for side = 0:1
        for len = 1:r-1
            i = side * (r - 1) + len;
            for c = 0:1
                if c == 1
                    pc = q;
                else
                    pc = 1 - q;
                end
                if c == side
                    if len + 1 >= r
                        continue;
                    end
                    j = side * (r - 1) + len + 1;
                else
                    j = c * (r - 1) + 1;
                end
                P(i, j) = P(i, j) + pc;
            end
        end
    end
    E = (eye(ns) - P) \ ones(ns, 1);
    e = 1 + q * E((r - 1) + 1) + (1 - q) * E(1);
end

function e = arlOrder(kind, need)
% Zero-state ARL of an order rule: kind 3 is
% a monotone run of `need` points, kind 4 an
% alternating run of `need` points.  State is
% (run length k = 2..need-1, u = F(last
% point)) with the last step up; the expected
% remaining points G_k(u) satisfies an exact
% integral equation because the next point's
% u' is uniform on (0,1) independent of the
% past.  Collocation on a 200-point midpoint
% grid: A(i,j) = w_j if u_j > u_i, B(i,j) =
% w_j if u_j < u_i, diagonal split half and
% half, R the reversal u -> 1-u for the
% mirror state.  Trend continues upward
% (A into G_{k+1}) and breaks downward (B*R
% into G_2); alternating continues downward
% (B*R into G_{k+1}) and breaks upward (A
% into G_2).  Continuing at k = need-1 is the
% signal and contributes no remaining points.
    Ng = 200;
    u = ((1:Ng) - 0.5) / Ng;
    w = ones(1, Ng) / Ng;
    A = (u(:) < u) .* repmat(w, Ng, 1) ...
        + diag(0.5 * w);
    B = (u(:) > u) .* repmat(w, Ng, 1) ...
        + diag(0.5 * w);
    R = eye(Ng);
    R = R(Ng:-1:1, :);
    BR = B * R;
    K = need - 2;
    dim = K * Ng;
    P = zeros(dim, dim);
    for ki = 1:K
        rows = (ki - 1) * Ng + 1:ki * Ng;
        if kind == 3
            P(rows, 1:Ng) = BR;
            if ki < K
                P(rows, ki * Ng + 1:(ki + 1) * Ng) = A;
            end
        else
            P(rows, 1:Ng) = A;
            if ki < K
                P(rows, ki * Ng + 1:(ki + 1) * Ng) = BR;
            end
        end
    end
    G = (eye(dim) - P) \ ones(dim, 1);
    G2 = G(1:Ng);
    % First two points u, v iid uniform: v > u
    % leaves state G_2(v), v < u leaves the
    % mirror G_2(1-v); the run length so far
    % is 2 either way.
    uc = u(:);
    e = 2 + sum(w(:) .* (uc .* G2 ...
                          + (1 - uc) .* G2(Ng:-1:1)));
end
