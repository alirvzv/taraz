% Western Electric run rules on a standardised
% Shewhart chart: the four classic sensitising
% rules priced exactly -- per-point false-alarm
% probability in closed form, zero-state ARL by
% Markov chain, detection of an 80-subgroup
% synthetic series with a small then a large
% mean shift, shift and limit-width and
% subgroup-size sweeps, and a false-alarm
% versus delay cost choice among the rules.
%
% The course set had spc.m (X-bar/R limits and
% Cp/Cpk on one data set) and cusumewma.m
% (CUSUM/EWMA designed to ARL0 = 370), but no
% run rules: nothing on what the Western
% Electric rules buy and what they cost.  This
% is that workflow.  Observations are subgroup
% means standardised to z ~ N(delta, 1), known
% centre 0 and known sigma 1; delta is the
% mean shift in sigma units of the plotted
% statistic.  Zones: C is |z| <= 1, B is
% 1 < |z| <= 2, A is 2 < |z| <= 3, beyond is
% |z| > 3 (signed zone code +-1, +-2, +-3,
% +-4 in the printout).  The four rules, each
% judged at subgroup t on the window ending
% at t:
%   R1: |z(t)| > 3.
%   R2: 2 of the last 3 in zone A or beyond,
%       on the same side (z > 2 or z < -2).
%   R3: 4 of the last 5 in zone B or beyond,
%       on the same side (z > 1 or z < -1).
%   R4: 8 consecutive on the same side of 0.
% Reference: Western Electric, Statistical
% Quality Control Handbook, 1956, for the
% rules and zones; Montgomery, Introduction
% to Statistical Quality Control, for the
% warning that sensitising rules raise the
% false-alarm rate.  Every probability below
% is recomputed from the normal CDF; no table
% value is copied.
%
% Per-point false-alarm probability at delta
% = 0 (closed form) and zero-state ARL0
% (Markov chain for R2, R3, R4; geometric for
% R1) are DIFFERENT objects for run rules,
% because their signals cluster: R2 has a
% higher per-point alpha than R1 (0.003058
% against 0.002700) yet a LONGER ARL0 (510.7
% against 370.4), alpha*ARL0 = 1.562, not 1.
% R4 is the expensive one: alpha = 1/128 =
% 0.0078125 per point, ARL0 = 255.  The union
% bound on the combined per-point alpha is
% 0.019102, 7.07 times R1 alone; the exact
% combined value by enumeration of the last
% 8 zone categories (witness) is 0.018403,
% so the bound is tight to 3.8 percent and
% adding all four rules multiplies the
% per-point false-alarm rate by 6.82.
%
% The 80-subgroup series is SYNTHETIC, round
% scenario values in five labelled segments:
% 1-24 in control (mean 0.042), 25-44 a small
% shift (mean 0.745), 45-60 a large shift
% (mean 1.875), 61-72 back below centre
% (mean -0.617), 73-80 isolated spikes.  No
% rule fires in segment 1.  R4 fires first,
% at t = 37, thirteen subgroups into the
% small shift, and it is the ONLY rule that
% fires in segment 2.  R2 and R3 first fire
% at t = 48 and R1 not until t = 52, both
% inside the large shift: on this series the
% 3-sigma rule alone would have run 27
% subgroups of shifted production before
% signalling, R4 ran 12.  In segment 5 the
% single point 3.8 at t = 78 fires R1 and
% nothing else, which is exactly the division
% of labour the rules were designed for.
%
% Shift sweep (zero-state ARL): at delta =
% 0.5, R1 needs 155.2 subgroups on average,
% R4 58.6 and R3 61.4; at delta = 1, R1
% 43.9, R3 15.5, R4 18.8; at delta = 3 the
% order inverts and R1 (2.0) beats every run
% rule, R4 still needing 8.05 because eight
% same-side points cannot arrive sooner than
% the eighth subgroup.  Run rules are small-
% shift insurance paid for in false alarms;
% for large shifts they add nothing but alpha.
% Widening the R1 limit from 3 to 3.5 sigma
% cuts alpha 6.2-fold (ARL0 370 to 2149) and
% more than doubles ARL at delta = 1 (43.9
% to 96.4).  Subgroup size is the cheaper
% lever for a 0.5-sigma process shift: n = 9
% makes it a 1.5-sigma shift of the plotted
% mean and cuts R1 ARL from 155.2 to 15.0 at
% unchanged alpha, where no run rule at n = 1
% gets below 58.6.
%
% Cost choice among single rules, synthetic
% prices stated plainly: 400 per false alarm
% investigation, 60 per subgroup of undetected
% delta = 1 shift, 2 such shifts per 10000
% subgroups.  Expected cost per 10000: R1
% 16066, R2 11178, R3 15589, R4 17943 -- R2
% wins at these prices despite the slowest
% small-shift detection of the run rules,
% because its ARL0 is the longest.  At a
% false-alarm price of 100 the winner is R3;
% at 1600 it is R2 by a wider margin.  These
% are single-rule prices; the combined chart
% is not priced here because its exact ARL
% needs the joint chain, and the union bound
% above is the honest combined-alpha number.

z = [0.4 -0.7 1.2 -0.3 0.9 -1.4 0.2 0.6 ...
     -0.9 1.5 -0.5 0.1 -1.1 0.8 -0.2 1.0 ...
     -0.6 0.3 -1.6 0.7 -0.4 1.3 -0.8 0.5 ...
     0.6 1.1 0.3 0.9 -0.2 1.4 0.7 0.5 ...
     1.2 0.8 0.4 1.6 0.9 0.6 -0.3 1.0 ...
     0.7 1.3 0.5 0.9 ...
     1.8 2.3 1.2 2.6 1.5 0.9 2.1 3.4 ...
     1.7 2.4 1.1 2.8 1.9 1.3 2.2 0.8 ...
     -0.4 -1.2 0.3 -0.8 -1.5 -0.6 0.2 -1.0 ...
     -0.3 -1.8 -0.7 0.4 ...
     0.9 1.4 -2.9 0.6 -0.5 3.8 0.2 -0.9];
N = 80;
segA = [1 25 45 61 73];
segB = [24 44 60 72 80];

% Header: sizes and one-sided zone probabilities.
pr(N); pr(24); pr(44); pr(60); pr(72);
pr(normcdf(1) - normcdf(0));
pr(normcdf(2) - normcdf(1));
pr(normcdf(3) - normcdf(2));
pr(1 - normcdf(3));
pr(1 - normcdf(1));
pr(1 - normcdf(2));
pr(1 - normcdf(3));

% Per rule at delta = 0: alpha, ARL0, rates.
alpha = zeros(1, 4);
arl0 = zeros(1, 4);
for k = 1:4
    alpha(k) = pointAlpha(k, 0);
    arl0(k) = ruleArl(k, 0);
    pr(k); pr(alpha(k)); pr(arl0(k));
    pr(1000 / arl0(k)); pr(1000 * alpha(k));
    pr(alpha(k) * arl0(k));
end
unionA = sum(alpha);
pr(unionA); pr(unionA / alpha(1)); pr(1 / unionA);

% Series: zone and the four rule flags.
flags = zeros(N, 4);
for t = 1:N
    az = abs(z(t));
    zone = sign(z(t)) * (1 + (az > 1) + (az > 2) ...
                         + (az > 3));
    flags(t, 1) = az > 3;
    if t >= 3
        w = z(t-2:t);
        flags(t, 2) = (sum(w > 2) >= 2) ...
                      || (sum(w < -2) >= 2);
    end
    if t >= 5
        w = z(t-4:t);
        flags(t, 3) = (sum(w > 1) >= 4) ...
                      || (sum(w < -1) >= 4);
    end
    if t >= 8
        w = z(t-7:t);
        flags(t, 4) = all(w > 0) || all(w < 0);
    end
    pr(t); pr(z(t)); pr(zone);
    pr(flags(t, 1)); pr(flags(t, 2));
    pr(flags(t, 3)); pr(flags(t, 4));
    pr(max(flags(t, :)));
end

% First signals, counts, segment table.
first = zeros(1, 5);
counts = zeros(1, 5);
for k = 1:4
    hit = find(flags(:, k) > 0);
    first(k) = hit(1);
    counts(k) = length(hit);
    pr(first(k));
end
anyFlag = max(flags, [], 2);
hitAny = find(anyFlag > 0);
first(5) = hitAny(1);
counts(5) = length(hitAny);
pr(first(5));
for k = 1:5
    pr(counts(k));
end
for s = 1:5
    a = segA(s); b = segB(s);
    pr(a); pr(b); pr(mean(z(a:b)));
    for k = 1:4
        pr(sum(flags(a:b, k)));
    end
    pr(sum(anyFlag(a:b)));
end

% Shift sweep: per-point alpha and ARL per rule.
for d = 0:0.25:3
    pr(d);
    u = 0;
    for k = 1:4
        a = pointAlpha(k, d);
        u = u + a;
        pr(a);
    end
    pr(u);
    for k = 1:4
        pr(ruleArl(k, d));
    end
end

% Limit-width sweep for R1 alone.
for kk = 2:0.25:3.5
    a = 2 * (1 - normcdf(kk));
    p1 = (1 - normcdf(kk - 1)) + normcdf(-kk - 1);
    p05 = (1 - normcdf(kk - 0.5)) ...
          + normcdf(-kk - 0.5);
    pr(kk); pr(a); pr(1 / a); pr(p1);
    pr(1 / p1); pr(p05);
end

% Subgroup size for a 0.5-sigma process shift.
for n = [1 2 4 5 9 16 25]
    eff = 0.5 * sqrt(n);
    pr(n); pr(eff);
    pr(pointAlpha(1, eff)); pr(ruleArl(1, eff));
    pr(pointAlpha(4, eff)); pr(ruleArl(4, eff));
end

% Single-rule cost choice and price sensitivity.
arl1 = zeros(1, 4);
for k = 1:4
    arl1(k) = ruleArl(k, 1);
end
tot = zeros(1, 4);
for k = 1:4
    tot(k) = 400 * 10000 / arl0(k) + 2 * 60 * arl1(k);
end
for k = 1:4
    pr(k); pr(400 * 10000 / arl0(k));
    pr(2 * 60 * arl1(k)); pr(tot(k));
    pr(1 + sum(tot < tot(k)));
end
[bestTot, bestK] = min(tot);
pr(bestK); pr(bestTot);
for cf = [100 400 1600]
    row = zeros(1, 4);
    for k = 1:4
        row(k) = cf * 10000 / arl0(k) ...
                 + 2 * 60 * arl1(k);
        pr(row(k));
    end
    [mrow, krow] = min(row);
    pr(cf); pr(krow); pr(mrow);
end

% Headline booleans.
pr(first(4) == 37 && first(1) == 52);
pr(first(2) == 48 && first(3) == 48);
pr(sum(sum(flags(1:24, :))) == 0);
pr(sum(flags(25:44, 4)) == 2 ...
   && sum(sum(flags(25:44, 1:3))) == 0);
pr(alpha(2) > alpha(1) && arl0(2) > arl0(1));
pr(abs(arl0(4) - 255) < 1e-9);
pr(ruleArl(4, 3) > 8 && ruleArl(1, 3) < 2.01);
pr(ruleArl(3, 1) < ruleArl(4, 1) ...
   && ruleArl(4, 1) < ruleArl(2, 1) ...
   && ruleArl(2, 1) < ruleArl(1, 1));
pr(bestK == 2);
pr(flags(78, 1) == 1 && sum(flags(78, :)) == 1);

function pr(v)
    fprintf('%.10g\n', v);
end

function a = pointAlpha(k, d)
% Per-point signal probability at shift d,
% judged on a full window ending now.
    if k == 1
        a = (1 - normcdf(3 - d)) + normcdf(-3 - d);
    elseif k == 2
        pp = 1 - normcdf(2 - d);
        pn = normcdf(-2 - d);
        a = 3 * pp^2 * (1 - pp) + pp^3 ...
            + 3 * pn^2 * (1 - pn) + pn^3;
    elseif k == 3
        pp = 1 - normcdf(1 - d);
        pn = normcdf(-1 - d);
        a = 5 * pp^4 * (1 - pp) + pp^5 ...
            + 5 * pn^4 * (1 - pn) + pn^5;
    else
        q = normcdf(d);
        a = q^8 + (1 - q)^8;
    end
end

function e = ruleArl(k, d)
% Zero-state ARL at shift d.
    if k == 1
        e = 1 / pointAlpha(1, d);
    elseif k == 2
        e = arlWin(3, 2, 1 - normcdf(2 - d), ...
                   normcdf(-2 - d));
    elseif k == 3
        e = arlWin(5, 4, 1 - normcdf(1 - d), ...
                   normcdf(-1 - d));
    else
        e = arlRun(8, normcdf(d));
    end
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
