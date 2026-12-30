% Container block relocation (step 1107): where should
% the crane park the boxes that stand on top of the box
% a truck is waiting for?  The course set holds berth
% allocation, cross-docking and warehouse picking, but
% no yard-stacking workflow.  Its defining lesson is
% that where a blocking container is parked today
% decides how many times the crane lifts it again
% tomorrow: the nearest stack with room is not a plan,
% because a box parked on top of an earlier appointment
% must be lifted again when that appointment arrives.
% Block relocation is the classic yard model (Kim &
% Hong 2006; Caserta, Schwarze & Voss 2012): containers
% are retrieved in a fixed order, only from the top of
% a stack, and every box above the target must first be
% relocated to another stack that is not full.
%
% Model, all data synthetic and stated below.  One bay,
% five stacks, height limit four, sixteen containers
% whose labels are tomorrow's truck appointments in
% order.  Stacks bottom to top: [7 9 2 15], [1 8 6 11],
% [3 12 13], [10 5 4], [14 16].  A retrieval takes
% 8 crane-minutes and a reshuffle 12, so the sixteen
% retrievals cost a fixed 128 minutes and every
% reshuffle is pure waste on top.
%
% Exact solver: blockreloc (ext/misc/ext_ie1107.py), A*
% over yard states with the admissible bound that every
% box with a smaller label below it in its stack must
% be relocated at least once.  That bound is 8 here and
% does not certify, because one box must move twice;
% the guard test certifies instead by plain uninformed
% enumeration of the state space, no heuristic at all.
%
% The optimum is 9 reshuffles, 236 crane-minutes.  The
% crane parks 11 and 6 on stack 5, on top of 14 and 16,
% whose appointments come after theirs, so neither is
% lifted again; only box 8 moves twice.  The operator
% rules all lose.  Nearest stack with room, first stack
% with room and emptiest stack each cost 13 reshuffles,
% 44.4% over the optimum (284 crane-minutes, 20.3%
% over): nearest parks 11 on stack 3, above appointment
% 3, and 6 on stack 4, above appointments 4 and 5, so
% both are lifted again, and box 13 is lifted three
% times in all.  Even the safe-stack rule -- park only
% on a stack whose boxes all leave after the blocker,
% emptiest such stack first -- costs 11, 22.2% over.
% No local rule sees the whole appointment list; the
% optimum is a property of tomorrow, not of the lift
% in front of the crane.
%
% Scenarios, each re-solved exactly.  A sixth, empty
% stack saves exactly one reshuffle: 8, and there the
% bound certifies.  Raising the height limit to five
% saves nothing: still 9, because height was never the
% binding constraint.  Had the bay been stacked in
% appointment order within every stack, reshuffles
% would be 0 -- stacking discipline is worth all 9.
% Swapping the first and last appointments (truck 1
% late, truck 16 early) costs 6.  One more late box,
% 17, parked on stack 5 costs 11.  Closing stack 5 for
% repair, its two boxes moved onto stacks 3 and 4 and
% the height limit raised to five to fit them, costs
% 16 reshuffles: the bay nearly doubles its waste, so
% the fifth stack is worth 7 lifts a day.

yard = [7 1 3 10 14;
        9 8 12 5 16;
        2 6 13 4 0;
        15 11 0 0 0];
cap = 4;
retrMin = 8;
reshMin = 12;
nstack = size(yard, 2);
stacks = {};
for j = 1:nstack
    s = [];
    for i = 1:size(yard, 1)
        if yard(i, j) > 0
            s(end + 1) = yard(i, j);
        end
    end
    stacks{j} = s;
end
nbox = sum(sum(yard > 0));

fprintf('PARAM containers %d stacks %d cap %d\n', ...
        nbox, nstack, cap);
for j = 1:nstack
    fprintf('STACK %d %s\n', j, sprintf('%d ', stacks{j}));
end

[moves, total, bound, info] = blockreloc(yard, cap);
crane = nbox * retrMin + total * reshMin;
fprintf(['OPT total %d bound %d moves %d ' ...
         'crane %d\n'], total, bound, info(3), crane);
for k = 1:size(moves, 1)
    fprintf('MOVE %d %d %d\n', moves(k, 1), ...
            moves(k, 2), moves(k, 3));
end

names = {'nearest', 'first', 'emptiest', 'safe'};
for r = 1:4
    gt = greedyReloc(stacks, cap, names{r});
    gap = 100 * (gt - total) / total;
    gcrane = nbox * retrMin + gt * reshMin;
    fprintf('HEUR %s total %d gap %.1f crane %d\n', ...
            names{r}, gt, gap, gcrane);
end

[mv, ts, bs, is] = blockreloc([yard zeros(4, 1)], cap);
fprintf('SCEN extrastack total %d bound %d\n', ts, bs);
[mv, ts, bs, is] = blockreloc(yard, 5);
fprintf('SCEN cap5 total %d bound %d\n', ts, bs);
yardSorted = [15 11 13 10 16;
              9 8 12 5 14;
              7 6 3 4 0;
              2 1 0 0 0];
[mv, ts, bs, is] = blockreloc(yardSorted, cap);
fprintf('SCEN sorted total %d bound %d\n', ts, bs);
yardSwap = yard;
yardSwap(yard == 1) = 16;
yardSwap(yard == 16) = 1;
[mv, ts, bs, is] = blockreloc(yardSwap, cap);
fprintf('SCEN swap116 total %d bound %d\n', ts, bs);
yardAdd = yard;
yardAdd(3, 5) = 17;
[mv, ts, bs, is] = blockreloc(yardAdd, cap);
fprintf('SCEN add17 total %d bound %d\n', ts, bs);
yardClosed = [7 1 3 10;
              9 8 12 5;
              2 6 13 4;
              15 11 14 16];
[mv, ts, bs, is] = blockreloc(yardClosed, 5);
fprintf('SCEN stack5closed total %d bound %d\n', ts, bs);

function total = greedyReloc(stacks, cap, rule)
    st = stacks;
    S = length(st);
    total = 0;
    while true
        target = inf;
        for j = 1:S
            if ~isempty(st{j})
                target = min(target, min(st{j}));
            end
        end
        if isinf(target)
            break;
        end
        src = 0;
        for j = 1:S
            if any(st{j} == target)
                src = j;
            end
        end
        if st{src}(end) == target
            s = st{src};
            s(end) = [];
            st{src} = s;
            continue;
        end
        blocker = st{src}(end);
        dst = 0;
        bestKey = inf;
        for j = 1:S
            if j == src || length(st{j}) >= cap
                continue;
            end
            if strcmp(rule, 'nearest')
                key = abs(j - src) * 100 + j;
            elseif strcmp(rule, 'first')
                key = j;
            elseif strcmp(rule, 'emptiest')
                key = length(st{j}) * 100 + j;
            else
                safe = all(st{j} > blocker);
                key = length(st{j}) * 100 + j;
                if ~safe
                    key = key + 10000;
                end
            end
            if key < bestKey
                bestKey = key;
                dst = j;
            end
        end
        s = st{src};
        s(end) = [];
        st{src} = s;
        s = st{dst};
        s(end + 1) = blocker;
        st{dst} = s;
        total = total + 1;
    end
end
