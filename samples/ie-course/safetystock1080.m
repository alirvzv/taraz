% Safety-stock placement in a serial supply chain
% (step 1080): six stages from raw material to the
% customer-facing DC, and the question is not how much
% safety stock the chain holds but WHERE it holds it.
% The course set already holds the stochastic-service
% answer for a serial chain -- clarkscarf.m optimises
% echelon base stocks under backordering -- and single
% -stage safety stock inside ssinv.m and ration.m, but
% none of them has the guaranteed-service mechanism of
% Graves and Willems (2000): every stage quotes an
% outbound service time to the next stage, and stock
% sits only where the quote is shorter than the time
% needed to replenish.  Taraz has no builtin for this
% (no net-replenishment / Graves-Willems solver in
% mr.py or ext/), so the exact solver below is written
% in this script itself, as local functions.
%
% Model, all data synthetic and stated below.  Stage i
% (1 = raw-material warehouse, 6 = customer-facing DC)
% has deterministic lead time T(i) days and holding
% cost h(i) per unit per day, rising downstream as
% value is added.  End demand is bounded in the
% Graves-Willems sense: demand over tau days is at
% most mu*tau + z*sigma*sqrt(tau), with mu = 100,
% sigma = 30 per day and safety factor z = 1.65.
% Stage i quotes outbound service time S(i) days to
% stage i+1; the external supplier quotes S0 = 0 and
% the customer must be quoted S(6) = Smax = 2.  The
% net replenishment time of stage i is
%   NRT(i) = S(i-1) + T(i) - S(i) >= 0,
% the window of demand variability stage i must cover
% from its own stock, so its safety stock is
% z*sigma*sqrt(NRT(i)) and its base stock is
% mu*NRT(i) + z*sigma*sqrt(NRT(i)).  Service times are
% whole days.  The objective is safety-stock holding
% cost per day, sum_i h(i)*z*sigma*sqrt(NRT(i));
% pipeline stock mu*T(i) is the same under every quote
% vector and is excluded, as in Graves-Willems.
%
% Exact solver: gwExact below, dynamic programming
% over (stage, outbound service time).  The cost a
% stage adds depends only on its inbound quote, its
% own quote and its lead time, so the cheapest way to
% reach each (stage, quote) state is all the future
% needs; the state ending at the customer quote Smax
% is the exact optimum, ties broken toward the
% smallest inbound quote.  The witness re-derives
% every optimum by exhaustive enumeration of feasible
% quote vectors, a different method.
%
% Data: T = [4 6 3 5 2 2] (22 days end to end),
% h = [1 2 4 7 11 16].  The optimum costs 2034.93 per
% day with quotes S = [4 0 3 8 0 2] and net
% replenishment times NRT = [0 10 0 0 10 0]: safety
% stock sits at exactly two decoupling points, stage
% 2 (component fab, 156.5 units) and stage 5 (regional
% DC, 156.5 units), and nowhere else.  Four stages
% hold no safety stock at all and simply pass their
% inbound quote plus lead time downstream.  This
% concentration is structural, not a quirk of the
% numbers: sqrt is concave, so splitting a replenish-
% ment window across two stages pays the steep early
% part of the sqrt twice, and the optimum opens as
% few stocking points as the quote constraints allow.
%
% Thumb rules priced on the same numbers:
%   1 zero-quote decentralised: every upstream stage
%     quotes 0, so NRT = [4 6 3 5 2 0] and every stage
%     but the last holds its own stock: 2229.28, 9.6%
%     over the optimum;
%   2 all-at-final make-to-stock: upstream stages hold
%     nothing and quote cumulatively, NRT = [0 0 0 0 0
%     20] at the most expensive stage: 3541.93, 74.1%
%     over;
%   3 greedy one-day shift descent from rule 1 and
%     from rule 2: move one day of quote at one stage
%     (one day of NRT between neighbours) whenever it
%     cuts cost.  Both starts are already local optima
%     -- no single-day shift improves either -- so the
%     descent stops where it starts, 9.6% and 74.1%
%     over.  Concavity is why: opening a new stocking
%     point costs a full first day of sqrt before it
%     can repay, so local search cannot cross to the
%     concentrated optimum one day at a time.
%
% What the customer quote buys, each re-solved
% exactly: Smax 0 -> 2877.12, 1 -> 2664.90, 2 ->
% 2034.93, 3 -> 1837.62, 4 -> 1293.12, 5 -> 1229.82,
% 6 -> 1161.81, 7 -> 1087.86, 8 -> 1002.51, 9 ->
% 656.01, 10 -> 593.08, 11 -> 511.07, 12 -> 313.07.
% The savings are lumpy: relaxing the quote from 1 to
% 2 days saves 629.97 and from 3 to 4 saves 544.50
% (a stocking point closes), while 4 to 5 saves only
% 63.30.  A service promise must be priced at its
% breakpoints, not per day.
%
% Cutting one day of lead time, stage by stage:
% stage 1 or 2 saves 16.07, stage 3 or 4 saves 88.36,
% stage 5 or 6 saves 197.31.  Stages inside one
% segment between decoupling points are perfect
% substitutes -- only the segment total matters -- and
% a day cut downstream, where the stock it feeds is
% expensive, is worth twelve days cut at the raw
% -material end.  Forcing a decoupling point (quote 0)
% at stage 2 or 5 is free, since the optimum already
% decouples there; forcing one at stage 3 costs
% 61.70, at stage 1 costs 28.43 and at stage 4 costs
% 28.23.
%
% Variants, each re-solved exactly.  A supplier who
% quotes 3 days instead of 0 costs 2078.81 (the extra
% window lands on stage 2, NRT 10 -> 13).  Flattening
% holding costs to h = [4 5 6 7 8 9] concentrates all
% 20 days at stage 5 alone (1770.97); steepening them
% to h = [1 2 4 8 16 32] spreads stock upstream to
% NRT = [0 10 0 8 2 0] (2553.18).  Doubling the fab
% lead time T(2) 6 -> 12 costs only 2117.86, because
% the added window sits at cheap stage 2.  Doubling
% sigma or raising z to 2.05 scales the optimum cost
% exactly (4069.85 and 2528.24) and moves no stock:
% placement depends on holding-cost ratios, lead
% times and quotes, never on the demand scale.

T = [4 6 3 5 2 2];
h = [1 2 4 7 11 16];
mu = 100;
sigma = 30;
z = 1.65;
S0 = 0;
Smax = 2;
n = length(T);
zsig = z * sigma;

fprintf('PARAM n %d mu %g sigma %g z %g S0 %g Smax %g\n', ...
        n, mu, sigma, z, S0, Smax);
for i = 1:n
    fprintf('STAGE %d %g %g\n', i, T(i), h(i));
end

[opt, Sopt, NRTopt] = gwExact(T, h, zsig, S0, Smax, 0);
fprintf('OPT %.10g\n', opt);
fprintf('OPTS %s\n', sprintf('%g ', Sopt));
fprintf('OPTNRT %s\n', sprintf('%g ', NRTopt));
SS = zsig * sqrt(NRTopt);
fprintf('OPTSS %.10g %s\n', sum(SS), sprintf('%.10g ', SS));
fprintf('OPTBASE %s\n', sprintf('%.10g ', mu * NRTopt + SS));
fprintf('OPTCOSTBY %s\n', sprintf('%.10g ', h .* SS));

% Rule 1: zero-quote decentralised.
[c1, NRT1] = policyEval(T, h, zsig, S0, Smax, zeros(1, n - 1));
fprintf('RULE zeroquote %.10g %.10g\n', c1, (c1 / opt - 1) * 100);
fprintf('RULENRT zeroquote %s\n', sprintf('%g ', NRT1));
% Rule 2: all-at-final make-to-stock.
Sall = cumsum(T(1:n - 1));
[c2, NRT2] = policyEval(T, h, zsig, S0, Smax, Sall);
fprintf('RULE allfinal %.10g %.10g\n', c2, (c2 / opt - 1) * 100);
fprintf('RULENRT allfinal %s\n', sprintf('%g ', NRT2));
% Rule 3: one-day shift descent from each rule.
[c3, NRT3, steps3] = shiftDescent(T, h, zsig, S0, Smax, ...
                                  zeros(1, n - 1));
fprintf('RULE descentzero %.10g %.10g %d\n', ...
        c3, (c3 / opt - 1) * 100, steps3);
fprintf('RULENRT descentzero %s\n', sprintf('%g ', NRT3));
[c4, NRT4, steps4] = shiftDescent(T, h, zsig, S0, Smax, Sall);
fprintf('RULE descentfinal %.10g %.10g %d\n', ...
        c4, (c4 / opt - 1) * 100, steps4);
fprintf('RULENRT descentfinal %s\n', sprintf('%g ', NRT4));

for sm = 0:12
    [cs, ~, NRTs] = gwExact(T, h, zsig, S0, sm, 0);
    fprintf('SWEEP %d %.10g\n', sm, cs);
    fprintf('SWEEPNRT %d %s\n', sm, sprintf('%g ', NRTs));
end

for i = 1:n
    Tl = T;
    Tl(i) = Tl(i) - 1;
    [cl, ~, NRTl] = gwExact(Tl, h, zsig, S0, Smax, 0);
    fprintf('LEAD %d %.10g\n', i, cl);
    fprintf('LEADNRT %d %s\n', i, sprintf('%g ', NRTl));
end

for k = 1:n - 1
    [cf, ~, NRTf] = gwExact(T, h, zsig, S0, Smax, k);
    fprintf('FORCE %d %.10g\n', k, cf);
    fprintf('FORCENRT %d %s\n', k, sprintf('%g ', NRTf));
end

[cv, ~, NRTv] = gwExact(T, h, zsig, 3, Smax, 0);
fprintf('VARIANT supplier3 %.10g\n', cv);
fprintf('VARIANTNRT supplier3 %s\n', sprintf('%g ', NRTv));
[cv, ~, NRTv] = gwExact(T, [4 5 6 7 8 9], zsig, S0, Smax, 0);
fprintf('VARIANT flath %.10g\n', cv);
fprintf('VARIANTNRT flath %s\n', sprintf('%g ', NRTv));
[cv, ~, NRTv] = gwExact(T, [1 2 4 8 16 32], zsig, S0, Smax, 0);
fprintf('VARIANT steeph %.10g\n', cv);
fprintf('VARIANTNRT steeph %s\n', sprintf('%g ', NRTv));
Tlong = T;
Tlong(2) = 12;
[cv, ~, NRTv] = gwExact(Tlong, h, zsig, S0, Smax, 0);
fprintf('VARIANT longfab %.10g\n', cv);
fprintf('VARIANTNRT longfab %s\n', sprintf('%g ', NRTv));
[cv, ~, NRTv] = gwExact(T, h, z * 60, S0, Smax, 0);
fprintf('VARIANT sigma60 %.10g\n', cv);
fprintf('VARIANTNRT sigma60 %s\n', sprintf('%g ', NRTv));
[cv, ~, NRTv] = gwExact(T, h, 2.05 * sigma, S0, Smax, 0);
fprintf('VARIANT z205 %.10g\n', cv);
fprintf('VARIANTNRT z205 %s\n', sprintf('%g ', NRTv));

function [cost, S, NRT] = gwExact(T, h, zsig, S0, Smax, force)
    % Exact Graves-Willems placement by DP over
    % (stage, outbound service time).  force = 0 means
    % no constraint; force = k pins S(k) = 0 (a forced
    % decoupling point, k < n).  Ties keep the smallest
    % inbound quote (strict improvement, p ascending).
    % An infeasible customer quote or forced decoupling
    % (quote longer than the lead time downstream of
    % it) returns cost inf.
    n = length(T);
    maxS = S0 + sum(T);
    dp = ones(n, maxS + 1) * inf;   % inf(n, m) absent
    par = zeros(n, maxS + 1);
    sq = sqrt(0:maxS);   % NRT is a whole number of days
    cum = S0;            % largest quote stage i can make
    for i = 1:n
        cumPrev = cum;
        cum = cum + T(i);
        hz = h(i) * zsig;
        for s = 0:cum
            if force == i && s ~= 0
                continue;
            end
            if i == 1
                plo = S0;
                phi = S0;
            else
                plo = max(0, s - T(i));
                phi = cumPrev;
            end
            for p = plo:phi
                if i > 1 && isinf(dp(i - 1, p + 1))
                    continue;
                end
                nrt = p + T(i) - s;
                prev = 0;
                if i > 1
                    prev = dp(i - 1, p + 1);
                end
                val = prev + hz * sq(nrt + 1);
                if val < dp(i, s + 1)
                    dp(i, s + 1) = val;
                    par(i, s + 1) = p;
                end
            end
        end
    end
    cost = dp(n, Smax + 1);
    S = zeros(1, n);
    s = Smax;
    for i = n:-1:1
        S(i) = s;
        s = par(i, s + 1);
    end
    NRT = zeros(1, n);
    prev = S0;
    for i = 1:n
        NRT(i) = prev + T(i) - S(i);
        prev = S(i);
    end
end

function [cost, NRT] = policyEval(T, h, zsig, S0, Smax, S)
    % Price a quote vector S(1..n-1); infeasible quotes
    % (negative quote or negative NRT) cost inf.
    n = length(T);
    NRT = zeros(1, n);
    prev = S0;
    for i = 1:n - 1
        NRT(i) = prev + T(i) - S(i);
        prev = S(i);
    end
    NRT(n) = prev + T(n) - Smax;
    if min(NRT) < 0 || min(S) < 0
        cost = inf;
    else
        cost = sum(h .* zsig .* sqrt(NRT));
    end
end

function [cost, NRT, steps] = shiftDescent(T, h, zsig, ...
                                           S0, Smax, S)
    % Greedy one-day shift descent: repeatedly take the
    % single quote change S(i) +/- 1 with the lowest
    % resulting cost (ties: lowest i, +1 before -1),
    % until no single-day shift improves.
    n = length(T);
    [cost, NRT] = policyEval(T, h, zsig, S0, Smax, S);
    steps = 0;
    while true
        bestCost = cost;
        bestS = S;
        for i = 1:n - 1
            for d = [1 -1]
                S2 = S;
                S2(i) = S2(i) + d;
                [c2, ~] = policyEval(T, h, zsig, S0, Smax, S2);
                if c2 < bestCost - 1e-12
                    bestCost = c2;
                    bestS = S2;
                end
            end
        end
        if bestCost >= cost - 1e-12
            break;
        end
        S = bestS;
        cost = bestCost;
        steps = steps + 1;
    end
    [cost, NRT] = policyEval(T, h, zsig, S0, Smax, S);
end
