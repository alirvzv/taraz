% Exact forest harvest scheduling with green-up
% adjacency (step 1200): nine timber stands in a
% 3-by-3 grid, four harvest periods, so which
% stand is cut in which period -- or left standing
% -- to maximise discounted net value, when two
% neighbouring stands may not be cut in the same
% period or in consecutive periods (the cut stand
% must green up before its neighbour is opened)
% and each period has an area cap the mill and the
% crews can absorb?  The course set holds stem
% bucking (which lengths to cut from one felled
% tree) but never this landscape question.  The
% defining lesson is that the neighbour, not the
% tree, is the constraint: the exact plan leaves
% a stand worth 110-plus standing in every period
% because its neighbours and the period cap leave
% it no slot, while both planner rules grab the
% richest stand-periods first, open holes that
% block every neighbour for two periods, and end
% with fewer stands cut for far less value.  A
% harvest schedule is a spacing decision in time,
% not a ranking of stands.
%
% Model, all data synthetic and stated below.
% V(i, t) is the discounted net value, in
% thousand currency units, of cutting stand i in
% period t: fast-growing stands gain by waiting
% (stand 9 rises 132 to 173, stand 2 rises 125 to
% 164), over-mature stands lose (stand 3 falls 66
% to 52, stand 5 falls 88 to 69), and growth and
% discounting are already folded into V, so no
% price or growth claim is made here.  area(i) is
% hectares; cap = 30 ha per period.  adj(i, j) is
% 1 when stands share a border in the grid (12
% borders).  greenup = 1 forbids adjacent cuts
% with period difference at most 1.  Each stand
% is cut at most once and may be left standing
% past the horizon.  Regeneration success, road
% building, habitat corridors beyond the green-up
% rule, and price uncertainty belong to later
% stages and are outside the model.
%
% There is no harvest-scheduling builtin in Taraz
% yet, so the exact solver below is written in
% the Taraz language itself from existing
% constructs (matrices, loops, sort, fprintf):
% branch and bound over stands ordered by their
% best period value, an explicit stack instead of
% recursion, and an upper bound that credits each
% undecided stand only with its best period still
% feasible against the decided neighbours and the
% remaining period area.  The guard test
% certifies the optimum independently by a
% mixed-integer program (SciPy/HiGHS) and by
% brute-force enumeration on seeded small
% instances run through this same script with the
% data block replaced, sharing no code with the
% branch and bound.
%
% The optimum totals 805 with 8 of 9 stands cut:
% periods [2 4 1 4 1 3 0 3 1] by stand, period
% areas 30 16 22 24 ha against the 30 cap.
% Stand 7, worth 113 down to 110 on 15 ha, is
% left standing: period 1 is exactly full with
% stands 3, 5 and 9, and 15 ha fits in no later
% period beside the neighbours spacing forces
% there.  Two planner rules lose.  Value-density
% greedy -- scan every stand-period by V/area
% descending, take what is still feasible --
% totals 696 with 6 stands, 13.5% below the
% optimum: it opens with stand 9 in period 4 and
% stand 2 in period 4, and the holes block stands
% 1, 6 and 8 out of every period that matters.
% Period-by-period greedy -- fill period 1 by
% density, then period 2, and so on -- totals 570
% with 6 stands, 29.2% below: filling early
% periods first spends the spacing the late,
% fast-growing stands needed, and stand 9 is cut
% in period 1 for 132 instead of period 4 for
% 173.
%
% Scenarios, each re-solved exactly.  Mill cap
% tightened to 24 ha: 764 with 7 stands.  Cap
% relaxed to 38 ha: 924 with all 9 stands -- the
% cap was hiding the ninth stand the spacing
% alone would have allowed at wider area.
% Green-up shortened to same-period only
% (greenup 0): 940 with 9 stands, so the
% consecutive-period part of the rule costs 135.
% Adjacency ignored entirely: 959 with 9 stands,
% so the whole spacing rule costs 154 against the
% cap alone.  Stand 9 protected (its row zeroed):
% 722 with 7 stands -- the plan rearranges and
% stand 7 enters in period 1, but no
% rearrangement recovers the richest stand.
% Discount shock, period values scaled by
% [1 0.9 0.8 0.7]: 687 with the same assignment
% as the base optimum -- heavier discounting
% reprices this plan without moving a single cut,
% a property of this instance, not a theorem.
%DATA-BEGIN
V = [115 119 124 129; ...
     125 137 150 164; ...
      66  61  56  52; ...
      90  93  97 101; ...
      88  81  75  69; ...
      65  62  59  56; ...
     113 112 111 110; ...
      63  69  76  83; ...
     132 145 158 173];
area = [16 14 11 10 10 12 15 10 9];
adj = [0 1 0 1 0 0 0 0 0; ...
       1 0 1 0 1 0 0 0 0; ...
       0 1 0 0 0 1 0 0 0; ...
       1 0 0 0 1 0 1 0 0; ...
       0 1 0 1 0 1 0 1 0; ...
       0 0 1 0 1 0 0 0 1; ...
       0 0 0 1 0 0 0 1 0; ...
       0 0 0 0 1 0 1 0 1; ...
       0 0 0 0 0 1 0 1 0];
cap = 30;
greenup = 1;
%DATA-END

[best, assign, nodes] = ...
    harvestExact(V, area, adj, cap, greenup);
fprintf('PARAM stands %d periods %d cap %d edges %d\n', ...
        size(V, 1), size(V, 2), cap, ...
        sum(sum(adj)) / 2);
fprintf('OPT total %.0f harvested %d nodes %d\n', ...
        best, sum(assign > 0), nodes);
fprintf('ASSIGN %s\n', sprintf('%d ', assign));
parea = zeros(1, size(V, 2));
for i = 1:size(V, 1)
    if assign(i) > 0
        parea(assign(i)) = parea(assign(i)) ...
            + area(i);
    end
end
fprintf('PERIODAREA %s\n', sprintf('%d ', parea));

[t2, a2] = greedyDensity(V, area, adj, cap, greenup);
fprintf('HEUR density total %.0f harvested %d\n', ...
        t2, sum(a2 > 0));
[t2, a2] = greedyPeriod(V, area, adj, cap, greenup);
fprintf('HEUR period total %.0f harvested %d\n', ...
        t2, sum(a2 > 0));

%SCENARIOS-BEGIN
[t2, a2] = harvestExact(V, area, adj, 24, greenup);
fprintf('SCEN cap24 total %.0f harvested %d\n', ...
        t2, sum(a2 > 0));
[t2, a2] = harvestExact(V, area, adj, 38, greenup);
fprintf('SCEN cap38 total %.0f harvested %d\n', ...
        t2, sum(a2 > 0));
[t2, a2] = harvestExact(V, area, adj, cap, 0);
fprintf('SCEN greenup0 total %.0f harvested %d\n', ...
        t2, sum(a2 > 0));
[t2, a2] = harvestExact(V, area, ...
    zeros(size(adj)), cap, greenup);
fprintf('SCEN noAdj total %.0f harvested %d\n', ...
        t2, sum(a2 > 0));
V2 = V;
V2(9, :) = 0;
[t2, a2] = harvestExact(V2, area, adj, cap, greenup);
fprintf('SCEN protect9 total %.0f harvested %d\n', ...
        t2, sum(a2 > 0));
V3 = round(V .* (ones(size(V, 1), 1) ...
    * [1 0.9 0.8 0.7]));
[t2, a2] = harvestExact(V3, area, adj, cap, greenup);
fprintf('SCEN discountShock total %.0f harvested %d\n', ...
        t2, sum(a2 > 0));
%SCENARIOS-END

function [best, assign, nodes] = harvestExact( ...
        V, area, adj, cap, greenup)
    % Exact branch and bound.  Stands are decided
    % in descending best-period-value order; the
    % stack holds partial assignments, their value
    % and their per-period area.  The upper bound
    % credits each undecided stand with its best
    % period that is still feasible against the
    % decided neighbours and the remaining period
    % area, ignoring conflicts among undecided
    % stands, so it never understates what a node
    % can still reach.  Children are pushed skip
    % first, then periods in ascending value, so
    % the richest feasible period is explored
    % first and the incumbent rises early.  A
    % 0.001 bonus per harvested stand rides on
    % every value, so among maximum-value plans
    % the one cutting more stands wins; values
    % are integers, so the bonus never trades
    % against a unit of value.
    n = size(V, 1);
    T = size(V, 2);
    rowbest = zeros(1, n);
    torder = zeros(n, T);
    for i = 1:n
        rowbest(i) = max([0 V(i, :)]);
        [~, torder(i, :)] = sort(V(i, :));
    end
    [~, order] = sort(rowbest, 'descend');
    maxDeg = max(sum(adj, 2));
    nbr = zeros(n, max(1, maxDeg));
    deg = zeros(1, n);
    for i = 1:n
        for j = 1:n
            if adj(i, j) > 0
                deg(i) = deg(i) + 1;
                nbr(i, deg(i)) = j;
            end
        end
    end
    maxStack = 4096;
    stAssign = zeros(maxStack, n);
    stArea = zeros(maxStack, T);
    stK = zeros(1, maxStack);
    stVal = zeros(1, maxStack);
    sp = 1;
    stK(1) = 1;
    best = -1;
    assign = zeros(1, n);
    nodes = 0;
    while sp > 0
        curAssign = stAssign(sp, :);
        curArea = stArea(sp, :);
        k = stK(sp);
        val = stVal(sp);
        sp = sp - 1;
        nodes = nodes + 1;
        bound = val;
        for kk = k:n
            i = order(kk);
            bv = 0;
            for t = 1:T
                if V(i, t) <= bv ...
                        || curArea(t) + area(i) > cap
                    continue;
                end
                ok = true;
                for q = 1:deg(i)
                    j = nbr(i, q);
                    if curAssign(j) > 0 ...
                            && abs(curAssign(j) - t) ...
                                <= greenup
                        ok = false;
                        break;
                    end
                end
                if ok
                    bv = V(i, t);
                end
            end
            if bv > 0
                bound = bound + bv + 0.001;
            else
                bound = bound + bv;
            end
        end
        if bound <= best
            continue;
        end
        if k > n
            best = val;
            assign = curAssign;
            continue;
        end
        i = order(k);
        % Push the leave-standing child first.
        sp = sp + 1;
        if sp > maxStack
            stAssign = [stAssign; zeros(maxStack, n)];
            stArea = [stArea; zeros(maxStack, T)];
            stK = [stK zeros(1, maxStack)];
            stVal = [stVal zeros(1, maxStack)];
            maxStack = maxStack * 2;
        end
        stAssign(sp, :) = curAssign;
        stArea(sp, :) = curArea;
        stK(sp) = k + 1;
        stVal(sp) = val;
        % Then feasible periods, ascending value.
        for q = 1:T
            t = torder(i, q);
            if V(i, t) <= 0 ...
                    || curArea(t) + area(i) > cap
                continue;
            end
            ok = true;
            for r = 1:deg(i)
                j = nbr(i, r);
                if curAssign(j) > 0 ...
                        && abs(curAssign(j) - t) ...
                            <= greenup
                    ok = false;
                    break;
                end
            end
            if ~ok
                continue;
            end
            child = curAssign;
            child(i) = t;
            childArea = curArea;
            childArea(t) = childArea(t) + area(i);
            sp = sp + 1;
            if sp > maxStack
                stAssign = [stAssign; ...
                    zeros(maxStack, n)];
                stArea = [stArea; ...
                    zeros(maxStack, T)];
                stK = [stK zeros(1, maxStack)];
                stVal = [stVal zeros(1, maxStack)];
                maxStack = maxStack * 2;
            end
            stAssign(sp, :) = child;
            stArea(sp, :) = childArea;
            stK(sp) = k + 1;
            stVal(sp) = val + V(i, t) + 0.001;
        end
    end
end

function [total, assign] = greedyDensity( ...
        V, area, adj, cap, greenup)
    % Planner rule from its stated definition:
    % scan every stand-period by value density
    % V/area descending (ties: smaller stand, then
    % smaller period), take each that is still
    % feasible, skip the rest.
    n = size(V, 1);
    T = size(V, 2);
    assign = zeros(1, n);
    parea = zeros(1, T);
    total = 0;
    taken = zeros(n, T);
    for step = 1:n * T
        bi = 0;
        bt = 0;
        bd = -1;
        for i = 1:n
            for t = 1:T
                if taken(i, t)
                    continue;
                end
                d = V(i, t) / area(i);
                if d > bd
                    bd = d;
                    bi = i;
                    bt = t;
                end
            end
        end
        taken(bi, bt) = 1;
        if assign(bi) > 0 || V(bi, bt) <= 0 ...
                || parea(bt) + area(bi) > cap
            continue;
        end
        ok = true;
        for j = 1:n
            if adj(bi, j) > 0 && assign(j) > 0 ...
                    && abs(assign(j) - bt) <= greenup
                ok = false;
                break;
            end
        end
        if ok
            assign(bi) = bt;
            parea(bt) = parea(bt) + area(bi);
            total = total + V(bi, bt);
        end
    end
end

function [total, assign] = greedyPeriod( ...
        V, area, adj, cap, greenup)
    % Planner rule from its stated definition:
    % fill period 1 first, then period 2, and so
    % on; inside a period take stands by value
    % density for that period descending (ties:
    % smaller stand), each if still feasible.
    n = size(V, 1);
    T = size(V, 2);
    assign = zeros(1, n);
    parea = zeros(1, T);
    total = 0;
    for t = 1:T
        done = zeros(1, n);
        for step = 1:n
            bi = 0;
            bd = -1;
            for i = 1:n
                if done(i)
                    continue;
                end
                d = V(i, t) / area(i);
                if d > bd
                    bd = d;
                    bi = i;
                end
            end
            done(bi) = 1;
            if assign(bi) > 0 || V(bi, t) <= 0 ...
                    || parea(t) + area(bi) > cap
                continue;
            end
            ok = true;
            for j = 1:n
                if adj(bi, j) > 0 && assign(j) > 0 ...
                        && abs(assign(j) - t) <= greenup
                    ok = false;
                    break;
                end
            end
            if ok
                assign(bi) = t;
                parea(t) = parea(t) + area(bi);
                total = total + V(bi, t);
            end
        end
    end
end
