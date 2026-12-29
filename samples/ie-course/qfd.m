% Quality Function Deployment: the House of
% Quality for a cordless impact-driver
% redesign -- ten customer requirements
% (WHATs) weighted by importance, improvement
% ratio and sales point, twelve technical
% characteristics (HOWs) scored through the
% 9-3-1-0 relationship matrix, roof
% correlations between the HOWs, competitive
% benchmarking, and an engineering-budget
% allocation that the house itself does not
% give you.  Battery capacity leads the HOWs
% at 14.99 percent, unit cost is second at
% 13.98 and total mass third at 11.50 -- and
% the leader conflicts in the roof with both
% runners-up.  Splitting the budget equally
% loses 11.09 percent of the achievable
% benefit, splitting it in proportion to the
% house priorities loses 10.10, and putting
% it all on the top HOW loses 67.54.
%
% The course set had AHP, TOPSIS and goal
% programming for ranking, but no QFD: no
% voice-of-the-customer weighting, no
% relationship matrix, no roof, no
% translation of customer weights into
% engineering priorities.  This is that
% workflow.
%
% References: Akao, Quality Function
% Deployment (1990); Hauser and Clausing,
% "The House of Quality", Harvard Business
% Review (1988) -- importance, current and
% planned satisfaction, improvement ratio,
% sales point, 9-3-1-0 relationships, roof
% correlations.  All survey scores,
% relationships, targets and costs below are
% synthetic round numbers chosen for this
% workflow, not a measured customer study.
%
% Model.  WHATs (importance, current,
% planned, sales point): runtime per charge
% (5,3,5,1.5), light weight (4,3,4,1.2),
% fast charging (3,2,4,1.2), high torque
% (5,4,5,1.5), low noise (3,2,4,1.0),
% drop-proof durability (4,3,4,1.2),
% comfortable grip (3,4,4,1.0), low price
% (4,3,4,1.5), compact size (3,3,4,1.0),
% battery indicator (2,2,4,1.0).
% Improvement ratio IR = planned/current;
% raw weight = importance * IR * sales point;
% relative weight is the raw weight over the
% total 66.875.  HOWs: battery capacity Wh,
% motor efficiency %, total mass kg, charger
% power W, max torque Nm, sound pressure dB,
% drop height m, grip circumference mm, unit
% manufacturing cost, body length mm,
% indicator features count, vibration
% m/s^2.  Absolute technical importance
% A_j = sum_i raw_i * R_ij over the 9-3-1-0
% matrix; relative importance is A_j over
% the total.  Roof entries are correlations
% of improvement directions (+1 synergy,
% -1 conflict); each HOW gets a weighted
% synergy and conflict score against the
% relative importances.  Benchmarking scores
% three competitors on every WHAT.
%
% The house.  Runtime is the load-bearing
% WHAT at 18.69 percent relative weight,
% then torque 14.02 and low price 11.96;
% grip comfort trails at 4.49 because it is
% already at plan (IR = 1) with no sales
% point.  Weighted satisfaction today is
% 2.93 against competitors at 3.76, 3.44 and
% 3.90; the plan reaches 4.33, still short
% of the 4.45 best-competitor-per-WHAT
% frontier -- the plan beats every rival
% overall and no rival everywhere.  The
% largest weighted gaps to the best rival
% are runtime, low price and fast charging.
% HOW ranking: battery capacity 14.99,
% unit cost 13.98, mass 11.50, torque 8.84,
% charger power 7.57, motor efficiency
% 7.57, vibration 7.20, body length 6.96,
% drop height 6.26, noise 5.59, grip 5.12,
% indicator features 4.41.
%
% The roof bites.  Unit cost conflicts with
% five other HOWs and carries the worst
% weighted conflict score, -0.408, with no
% synergy at all: every engineering gain is
% bought against it.  Battery capacity, the
% top HOW, conflicts with mass, body length
% and unit cost (net -0.249) and synergises
% only with charger power.  The top three
% HOWs cannot all be pushed at once; the
% house ranks them first, second, third and
% the roof says pick at most two.  Grip
% circumference is the only HOW with no
% conflict, and noise and vibration are the
% synergy hubs (three positive roof links
% each) despite ranking tenth and seventh:
% the roof promotes what the matrix demotes.
%
% Priorities are not an allocation.  Give
% each HOW a benefit curve a_j*(1-exp(-x/c_j))
% for budget x, with a_j from relative
% importance scaled by the capped target gap
% and c_j from cost-to-target and difficulty,
% and split a budget of 100 five ways.
% Greedy marginal allocation (0.5 steps)
% reaches benefit 0.38103, funding ten of
% twelve HOWs and giving motor efficiency
% and noise exactly zero -- mid-ranked in
% the house, dear and slow to improve, so
% the marginal unit never goes there.
% Equal split reaches 0.33879 (-11.09
% percent), priority-proportional 0.34255
% (-10.10), naive-importance-proportional
% 0.33367 (-12.43), all-in on battery
% capacity 0.1237 (-67.54).  The house
% ordering is a statement about value, not
% about marginal value per unit budget;
% spending in proportion to it overfunds
% unit cost (13.98 of budget against 3.0
% greedy) whose benefit curve is the
% flattest.  Scarcity punishes naivety:
% the equal split loses 34.73 percent at
% budget 25, 21.83 at 50, 11.09 at 100 and
% 6.10 at 200, because a thin budget spread
% evenly buys the flat tail of every curve
% and the steep head of none.
%
% Honest failures.  (1) Weighting WHATs by
% importance alone -- dropping improvement
% ratio and sales point, the two columns
% teams skip -- displaces HOW ranks by 20
% places in total, five at worst: charger
% power falls from 5th to 10th because fast
% charging's low current satisfaction (IR =
% 2) is exactly what importance-only cannot
% see, and grip rises from 11th to 7th
% although it is already at plan.  Money
% follows the error: allocating in
% proportion to the naive priorities loses
% 12.43 percent of achievable benefit, worse
% than splitting equally.  (2) Leave-one-out
% fragility: deleting any single WHAT but
% runtime leaves battery capacity on top;
% deleting runtime drops it from 1st to 4th
% (8.71 percent) and crowns unit cost.  The
% whole house rests on one survey row, and
% the house itself never says so.  (3) The
% 9-3-1-0 scale is ordinal theatre treated
% as cardinal arithmetic: a 9 is asserted
% to be nine 1s and three 3s with no
% measurement behind it, and the benefit
% curves bolted on here are a modelling
% choice, not part of classical QFD -- the
% allocation numbers are exactly as good as
% those curves, which is why the witness
% checks the greedy split by local exchange
% optimality rather than trusting the
% procedure.
%
% Printed, in order: 12 header numbers
% (WHATs, HOWs, budget, total raw weight,
% total absolute importance, weighted
% satisfaction current, planned, best-per-
% WHAT frontier, top HOW index, its relative
% percent, second HOW index, its relative
% percent).  Then ten WHAT rows, nine
% numbers each: index, importance, current,
% planned, sales point, improvement ratio,
% raw weight, relative percent, weighted gap
% to best competitor.  Then the 10-by-12
% relationship matrix row by row (120).
% Then twelve HOW rows, eleven numbers
% each: index, absolute importance, relative
% percent, rank, current value, target
% value, direction, difficulty, cost to
% target, benefit scale a, benefit rate c.
% Then twelve roof rows, six numbers each:
% index, synergy count, conflict count,
% weighted synergy, weighted conflict, net.
% Then ten benchmark rows, seven numbers
% each: index, our satisfaction, competitor
% A, B, C, best competitor, gap; then three
% competitor weighted satisfactions.  Then
% twelve naive-weighting rows, four numbers
% each: index, naive relative percent, naive
% rank, signed rank displacement; then two
% summary numbers, total and maximum absolute
% displacement.  Then five allocation
% policies (equal, priority-proportional,
% naive-proportional, all-in top, greedy),
% fourteen numbers each: twelve allocations,
% benefit, loss percent against greedy.
% Then five budget-sweep rows, five numbers
% each: budget, greedy benefit, equal
% benefit, equal loss percent, funded HOW
% count.  Then ten leave-one-out rows, six
% numbers each: removed WHAT, top HOW index,
% its relative percent, battery-capacity
% rank, its relative percent, unit-cost
% relative percent.  Finally ten boolean
% checks.

nw = 10; nh = 12; budget = 100;
imp  = [5, 4, 3, 5, 3, 4, 3, 4, 3, 2];
cur  = [3, 3, 2, 4, 2, 3, 4, 3, 3, 2];
plan = [5, 4, 4, 5, 4, 4, 4, 4, 4, 4];
sp   = [1.5, 1.2, 1.2, 1.5, 1.0, 1.2, 1.0, 1.5, 1.0, 1.0];
comp = [4, 3, 5; 4, 3, 3; 3, 4, 3; 4, 5, 4; 3, 2, 4; ...
        4, 4, 3; 3, 4, 3; 4, 3, 5; 4, 3, 4; 4, 3, 3];
R = [9,3,1,1,1,0,0,0,3,1,1,0; ...
     3,1,9,0,1,0,1,3,1,3,0,1; ...
     1,1,1,9,0,0,0,0,3,0,1,0; ...
     3,3,1,0,9,1,1,1,3,1,0,3; ...
     0,3,0,0,1,9,1,0,1,0,0,9; ...
     1,0,1,0,1,1,9,1,3,1,0,1; ...
     1,0,3,0,0,1,1,9,1,3,0,3; ...
     3,1,3,3,1,1,1,0,9,1,1,0; ...
     3,1,9,1,1,0,0,3,1,9,0,0; ...
     1,0,1,1,0,0,0,0,1,0,9,0];
howCur  = [54, 78, 1.6, 45, 180, 78, 1.5, 132, 62, ...
           178, 1, 12.5];
howTgt  = [72, 86, 1.35, 90, 220, 72, 2.5, 124, 55, ...
           160, 4, 8.0];
howDir  = [1, 1, -1, 1, 1, -1, 1, -1, -1, -1, 1, -1];
howDif  = [3, 4, 4, 2, 3, 4, 3, 2, 5, 3, 1, 4];
howCost = [18, 22, 20, 8, 16, 20, 12, 6, 26, 14, 4, 18];
roof = zeros(nh, nh);
pairs = [1,3,-1; 1,10,-1; 1,9,-1; 2,5,1; 2,6,1; ...
         2,12,1; 2,9,-1; 3,5,-1; 3,10,1; 3,8,1; ...
         4,1,1; 4,9,-1; 5,6,-1; 5,12,-1; 6,12,1; ...
         6,7,1; 7,3,-1; 7,9,-1; 8,12,1; 9,11,-1];
for p = 1:20
    roof(pairs(p,1), pairs(p,2)) = pairs(p,3);
    roof(pairs(p,2), pairs(p,1)) = pairs(p,3);
end

raw = zeros(1, nw); relw = zeros(1, nw);
totRaw = 0;
for i = 1:nw
    raw(i) = imp(i) * (plan(i) / cur(i)) * sp(i);
    totRaw = totRaw + raw(i);
end
for i = 1:nw
    relw(i) = 100 * raw(i) / totRaw;
end
absimp = zeros(1, nh); relh = zeros(1, nh);
totAbs = 0;
for j = 1:nh
    s = 0;
    for i = 1:nw
        s = s + raw(i) * R(i, j);
    end
    absimp(j) = s; totAbs = totAbs + s;
end
for j = 1:nh
    relh(j) = 100 * absimp(j) / totAbs;
end
wtdCur = 0; wtdPlan = 0; wtdBest = 0;
for i = 1:nw
    best = comp(i, 1);
    for k = 2:3
        if comp(i, k) > best
            best = comp(i, k);
        end
    end
    wtdCur = wtdCur + relw(i) * cur(i) / 100;
    wtdPlan = wtdPlan + relw(i) * plan(i) / 100;
    wtdBest = wtdBest + relw(i) * best / 100;
end
topJ = 1; secondJ = 2;
for j = 1:nh
    if relh(j) > relh(topJ)
        secondJ = topJ; topJ = j;
    elseif j ~= topJ && relh(j) > relh(secondJ)
        secondJ = j;
    end
end
pr([nw, nh, budget, totRaw, totAbs, wtdCur, wtdPlan, ...
    wtdBest, topJ, relh(topJ), secondJ, relh(secondJ)]);

for i = 1:nw
    best = comp(i, 1);
    for k = 2:3
        if comp(i, k) > best
            best = comp(i, k);
        end
    end
    pr([i, imp(i), cur(i), plan(i), sp(i), ...
        plan(i) / cur(i), raw(i), relw(i), ...
        relw(i) * (best - cur(i))]);
end

for i = 1:nw
    for j = 1:nh
        pr(R(i, j));
    end
end

aB = zeros(1, nh); cB = zeros(1, nh);
for j = 1:nh
    gapf = abs(howTgt(j) - howCur(j)) / abs(howCur(j));
    if gapf > 1
        gapf = 1;
    end
    aB(j) = relh(j) / 100 * (0.5 + gapf);
    cB(j) = howCost(j) * (0.6 + 0.2 * howDif(j));
    pr([j, absimp(j), relh(j), rankOf(relh, j), ...
        howCur(j), howTgt(j), howDir(j), howDif(j), ...
        howCost(j), aB(j), cB(j)]);
end

roofNet = zeros(1, nh); roofConf = zeros(1, nh);
for j = 1:nh
    nSyn = 0; nConf = 0; pos = 0; neg = 0;
    for k = 1:nh
        if roof(j, k) > 0
            nSyn = nSyn + 1;
            pos = pos + relh(k) / 100;
        elseif roof(j, k) < 0
            nConf = nConf + 1;
            neg = neg - relh(k) / 100;
        end
    end
    roofNet(j) = pos + neg; roofConf(j) = nConf;
    pr([j, nSyn, nConf, pos, neg, pos + neg]);
end

for i = 1:nw
    best = comp(i, 1);
    for k = 2:3
        if comp(i, k) > best
            best = comp(i, k);
        end
    end
    pr([i, cur(i), comp(i, 1), comp(i, 2), comp(i, 3), ...
        best, best - cur(i)]);
end
wtdComp = zeros(1, 3);
for k = 1:3
    s = 0;
    for i = 1:nw
        s = s + relw(i) * comp(i, k) / 100;
    end
    wtdComp(k) = s;
end
pr(wtdComp);

absNaive = zeros(1, nh); relNaive = zeros(1, nh);
totNaive = 0;
for j = 1:nh
    s = 0;
    for i = 1:nw
        s = s + imp(i) * R(i, j);
    end
    absNaive(j) = s; totNaive = totNaive + s;
end
for j = 1:nh
    relNaive(j) = 100 * absNaive(j) / totNaive;
end
dispTot = 0; dispMax = 0;
for j = 1:nh
    d = rankOf(relNaive, j) - rankOf(relh, j);
    dispTot = dispTot + abs(d);
    if abs(d) > dispMax
        dispMax = abs(d);
    end
    pr([j, relNaive(j), rankOf(relNaive, j), d]);
end
pr([dispTot, dispMax]);

xGreedy = greedyAlloc(budget, aB, cB);
benGreedy = ben(xGreedy, aB, cB);
benEqual = 0; benProp = 0; benNaive = 0; benTop = 0;
for p = 1:5
    x = zeros(1, nh);
    if p == 1
        for j = 1:nh
            x(j) = budget / nh;
        end
    elseif p == 2
        for j = 1:nh
            x(j) = budget * relh(j) / 100;
        end
    elseif p == 3
        for j = 1:nh
            x(j) = budget * relNaive(j) / 100;
        end
    elseif p == 4
        x(topJ) = budget;
    else
        x = xGreedy;
    end
    b = ben(x, aB, cB);
    if p == 1
        benEqual = b;
    elseif p == 2
        benProp = b;
    elseif p == 3
        benNaive = b;
    elseif p == 4
        benTop = b;
    end
    pr(x);
    pr([b, 100 * (1 - b / benGreedy)]);
end

sweepLoss25 = 0;
for B = [25, 50, 100, 150, 200]
    xg = greedyAlloc(B, aB, cB);
    bg = ben(xg, aB, cB);
    xe = zeros(1, nh);
    funded = 0;
    for j = 1:nh
        xe(j) = B / nh;
        if xg(j) > 0
            funded = funded + 1;
        end
    end
    be = ben(xe, aB, cB);
    if B == 25
        sweepLoss25 = 100 * (1 - be / bg);
    end
    pr([B, bg, be, 100 * (1 - be / bg), funded]);
end

looTop1 = 0; looRank1 = 0; looStable = 1;
for i = 1:nw
    absL = zeros(1, nh); totL = 0;
    for j = 1:nh
        s = 0;
        for k = 1:nw
            if k ~= i
                s = s + raw(k) * R(k, j);
            end
        end
        absL(j) = s; totL = totL + s;
    end
    relL = zeros(1, nh);
    for j = 1:nh
        relL(j) = 100 * absL(j) / totL;
    end
    tL = 1;
    for j = 1:nh
        if relL(j) > relL(tL)
            tL = j;
        end
    end
    if i == 1
        looTop1 = tL; looRank1 = rankOf(relL, 1);
    elseif tL ~= 1
        looStable = 0;
    end
    pr([i, tL, relL(tL), rankOf(relL, 1), relL(1), ...
        relL(9)]);
end

pr(topJ == 1 && secondJ == 9);
pr(roofConf(9) == 5 && roofNet(9) < -0.4);
pr(roof(1, 9) < 0 && roof(1, 3) < 0);
pr(benGreedy > benProp && benProp > benEqual);
pr(benEqual > benNaive && benNaive > benTop);
pr(100 * (1 - benTop / benGreedy) > 60);
pr(sweepLoss25 > 30);
pr(dispTot == 20 && dispMax == 5);
pr(looTop1 == 9 && looRank1 == 4 && looStable == 1);
pr(wtdPlan > wtdComp(3) && wtdPlan < wtdBest ...
    && wtdCur < wtdComp(2));

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function r = rankOf(v, j)
    % Competition rank; the 1e-9 tolerance keeps an
    % exact tie (battery capacity and vibration tie
    % at 8.7058 percent when runtime is removed)
    % from being broken by floating-point noise.
    r = 1;
    for k = 1:numel(v)
        if v(k) > v(j) + 1e-9
            r = r + 1;
        end
    end
end

function b = ben(x, a, c)
    b = 0;
    for j = 1:numel(x)
        b = b + a(j) * (1 - exp(-x(j) / c(j)));
    end
end

function x = greedyAlloc(B, a, c)
    nh = numel(a);
    x = zeros(1, nh);
    step = 0.5;
    nSteps = B / step;
    for s = 1:nSteps
        bestJ = 1; bestGain = -1;
        for j = 1:nh
            gain = a(j) * (exp(-x(j) / c(j)) ...
                - exp(-(x(j) + step) / c(j)));
            if gain > bestGain
                bestGain = gain; bestJ = j;
            end
        end
        x(bestJ) = x(bestJ) + step;
    end
end
