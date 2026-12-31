% Dynamic facility layout (step 1265).
% Six departments -- 1 machining, 2 welding,
% 3 painting, 4 assembly, 5 electronics,
% 6 packaging -- stand one to a bay in a 2x3
% hall.  layout1233.m placed departments once,
% under one flow matrix; a plant whose product
% mix drifts faces the dynamic problem
% (Rosenblatt, 1986): the flow matrix changes
% every period, and the layout may change with
% it, but moving a department costs money, so
% the question is not only where each department
% stands but when the plant pays to rearrange.
% Here the horizon is six periods.  The early
% product runs 1 -> 2 -> 3 -> 4 (machining,
% welding, painting, assembly); the late product
% runs 2 -> 5 -> 1 -> 4 -> 6 (welding,
% electronics, machining, assembly, packaging)
% with painting nearly idle.  Period flows
% interpolate linearly between the early matrix
% Fe and the late matrix Fl, rounded to whole
% trips per day.  Handling in a period costs
% flow times Manhattan bay distance, as in
% layout1233.  Rearranging costs move(i) per bay
% of distance department i travels -- assembly
% (16) is the heaviest to shift, electronics
% and packaging (8) the lightest -- charged
% whenever the layout changes, including the
% first change away from the legacy layout
% init = [3 6 2 5 1 4] the plant starts in.
% The instance is synthetic and declared so;
% equal department areas, aisle geometry and
% discounting are outside the model.
%
% Exact optimum by dynamic programming over
% layouts.  A layout is a permutation of the
% six bays, 720 of them; every layout is priced
% under every period's flows (a 6x720 handling
% matrix) and every pair of layouts under the
% rearrangement tariff (a 720x720 matrix), both
% vectorised over the perms matrix.  The DP
% state is the layout held in a period; the
% transition adds rearrangement plus the next
% period's handling, so the printed path is the
% exact optimum over all 720^6 layout paths,
% a proof, not a search result.  Ties in the
% heuristics are broken to the lexicographically
% smallest assignment, so their totals do not
% depend on the order perms happens to list.
%
% Headline: optimum 891 -- handling 801 plus
% rearrangement 90 -- in two layouts.  Periods
% 1-3 hold [2 3 6 5 1 4], periods 4-6 hold
% [1 3 6 4 2 5]; the plant rearranges once
% mid-horizon, before period 4, for 42, after
% paying 48 to leave the legacy layout.  The
% first layout is deliberately not the period-1
% optimum: it concedes 132 against 113 in
% period 1 and 137 against 135 in period 2,
% because it is exactly optimal in period 3 and
% one cheap rearrangement away from the late
% layout, which is optimal in periods 4, 5 and
% 6 alike.  The planners' shortcuts are priced
% against it.  The best static layout -- one
% layout for all six periods, itself
% [2 3 6 5 1 4] -- costs 915, 2.7% over: the
% whole dynamic gain is the single period-4
% rearrangement.  Greedy one-step choice, each
% period minimising handling plus rearrangement
% from wherever the plant currently stands,
% costs 941, 5.6% over: it slips into a layout
% that is cheap to reach from the legacy plant
% and then cannot afford to leave until period
% 5.  Myopic re-optimisation, each period's own
% optimum with rearrangement paid but never
% weighed, costs 1074, 20.5% over.  Doing
% nothing in the legacy layout costs 1245,
% 39.7% over.  The rearrangement-free lower
% bound, the sum of the six per-period optima
% 113+135+140+145+130+117, is 780, 12.5% below
% the optimum: that gap is the price of moving
% at all, and no plan can beat it.
%
% Scenarios, each re-solved exactly.  Scaling
% the rearrangement tariff: free rearrangement
% costs 780 in three layouts and 18 department
% moves on the printed path; at a quarter tariff 816.5, at half
% 843, at the stated tariff 891, at double 963
% and at quadruple 1059, the last two already
% static.  The dynamic plan dies just past 1.55x
% the stated tariff -- still two layouts at 1.55x,
% one layout at 1.60x on a 0.05 scan: beyond it
% the best plan is
% the static layout and the flow drift is
% simply endured.  Electronics (5) breaks down
% for period 4, its flows zero: the replan
% delays the rearrangement to period 5 and
% costs 824 against 840 for keeping the printed
% path.  The late product arrives early (the
% flow interpolation runs two periods ahead):
% the rearrangement is pulled forward to period
% 3, 843 against 865 for keeping the path.  No
% shutdown window before period 1, so period 1
% must run in the legacy layout: 926, 35 over,
% and the same two layouts follow.  A fixed
% shutdown charge of 25 per rearrangement event
% on top of the distance tariff kills the
% mid-horizon move outright -- the static layout
% at 940 beats the printed path's 941 under that
% tariff by a single unit.  Extending the
% horizon by two late periods changes nothing
% early: 1125 with the rearrangement still
% before period 4.

%DATA-BEGIN
Fe = [0 30 0 0 0 3; 30 0 28 0 4 0; ...
      0 28 0 26 0 0; 0 0 26 0 12 0; ...
      0 4 0 12 0 10; 3 0 0 0 10 0];
Fl = [0 0 0 26 28 4; 0 0 3 0 30 0; ...
      0 3 0 0 0 10; 26 0 0 0 0 12; ...
      28 30 0 0 0 0; 4 0 10 12 0 0];
w = [0 0.2 0.4 0.6 0.8 1];
loc = [0 0; 0 1; 0 2; 1 0; 1 1; 1 2];
move = [10 14 12 16 8 8];
init = [3 6 2 5 1 4];
%DATA-END

n = size(Fe, 1);
T = numel(w);
D = zeros(n, n);
for a = 1:n
    for b = 1:n
        D(a, b) = abs(loc(a, 1) - loc(b, 1)) ...
            + abs(loc(a, 2) - loc(b, 2));
    end
end

P = perms(1:n);
nP = size(P, 1);
initIdx = findLayout(P, init);
Fs = flowsFrom(Fe, Fl, w);
Cmat = costsAll(P, Fs, D);
R = rearrMatrix(P, D, move);

fprintf(['PARAM depts %d locs %d periods %d ' ...
    'perms %d init %s move %s\n'], n, n, T, nP, ...
    num2str(init), num2str(move));

[total, path] = solveDP(Cmat, R, initIdx, 0);
handling = 0;
for t = 1:T
    handling = handling + Cmat(t, path(t));
end
fprintf(['MAIN total %g handling %g rearr %g ' ...
    'layouts %d deptmoves %d changeperiods %s\n'], ...
    total, handling, total - handling, ...
    countLayouts(path), deptMoves(P, path, initIdx), ...
    num2str(changePeriods(P, path, initIdx)));
for t = 1:T
    if t == 1
        rc = R(initIdx, path(1));
    else
        rc = R(path(t - 1), path(t));
    end
    fprintf(['PERIOD %d assign %s handling %g ' ...
        'rearr %g\n'], t, num2str(P(path(t), :)), ...
        Cmat(t, path(t)), rc);
end

peropt = zeros(1, T);
for t = 1:T
    peropt(t) = min(Cmat(t, :));
end
lb = sum(peropt);
fprintf('BOUND lb %g below %.1f peropt %s\n', ...
    lb, 100 * (1 - lb / total), num2str(peropt));

staticVals = sum(Cmat, 1) + R(initIdx, :);
sk = lexPick(P, staticVals);
fprintf('HEUR static total %g gap %.1f assign %s\n', ...
    staticVals(sk), 100 * (staticVals(sk) / total - 1), ...
    num2str(P(sk, :)));

gpath = zeros(1, T);
prev = initIdx;
for t = 1:T
    gpath(t) = lexPick(P, Cmat(t, :) + R(prev, :));
    prev = gpath(t);
end
gtot = pricePath(gpath, Cmat, R, initIdx);
fprintf('HEUR greedy total %g gap %.1f layouts %d\n', ...
    gtot, 100 * (gtot / total - 1), ...
    countLayouts(gpath));

mpath = zeros(1, T);
for t = 1:T
    mpath(t) = lexPick(P, Cmat(t, :));
end
mtot = pricePath(mpath, Cmat, R, initIdx);
fprintf('HEUR myopic total %g gap %.1f layouts %d\n', ...
    mtot, 100 * (mtot / total - 1), ...
    countLayouts(mpath));

dtot = sum(Cmat(:, initIdx));
fprintf('HEUR donothing total %g gap %.1f\n', ...
    dtot, 100 * (dtot / total - 1));

%SCENARIOS-BEGIN
for mult = [0 0.25 0.5 1 2 4]
    [mt, mp] = solveDP(Cmat, mult * R, initIdx, 0);
    fprintf(['SCEN mult %g total %g layouts %d ' ...
        'deptmoves %d\n'], mult, mt, ...
        countLayouts(mp), deptMoves(P, mp, initIdx));
end
thr = 0;
for mult = 1.05:0.05:2
    [~, mp] = solveDP(Cmat, mult * R, initIdx, 0);
    if countLayouts(mp) == 1
        thr = mult;
        break;
    end
end
fprintf('SCEN threshold mult %.2f\n', thr);

% Breakdown: electronics (5) down in period 4.
FsB = Fs;
F4 = Fs{4};
F4(5, :) = 0;
F4(:, 5) = 0;
FsB{4} = F4;
CmatB = costsAll(P, FsB, D);
[bt, bp] = solveDP(CmatB, R, initIdx, 0);
bkeep = pricePath(path, CmatB, R, initIdx);
fprintf(['SCEN breakdown dept 5 period 4 ' ...
    'replan %g keep %g saving %g ' ...
    'changeperiods %s\n'], bt, bkeep, bkeep - bt, ...
    num2str(changePeriods(P, bp, initIdx)));

% Surge: the late product arrives two periods
% early, interpolation two steps ahead.
FsS = flowsFrom(Fe, Fl, [0 0.4 0.8 1 1 1]);
CmatS = costsAll(P, FsS, D);
[st2, sp] = solveDP(CmatS, R, initIdx, 0);
skeep = pricePath(path, CmatS, R, initIdx);
fprintf(['SCEN surge replan %g keep %g ' ...
    'saving %g changeperiods %s\n'], st2, skeep, ...
    skeep - st2, ...
    num2str(changePeriods(P, sp, initIdx)));

% No shutdown window before period 1.
[nt, np2] = solveDP(Cmat, R, initIdx, initIdx);
fprintf(['SCEN nowindow total %g delta %g ' ...
    'changeperiods %s\n'], nt, nt - total, ...
    num2str(changePeriods(P, np2, initIdx)));

% Fixed shutdown charge per rearrangement event.
Rf = R + 25 * (ones(nP, nP) - eye(nP));
[ft, fp] = solveDP(Cmat, Rf, initIdx, 0);
fmain = pricePath(path, Cmat, Rf, initIdx);
fprintf(['SCEN fixedcharge 25 total %g ' ...
    'layouts %d mainpath %g\n'], ft, ...
    countLayouts(fp), fmain);

% Horizon extended by two late periods.
FsH = flowsFrom(Fe, Fl, [w 1 1]);
CmatH = costsAll(P, FsH, D);
[ht, hp] = solveDP(CmatH, R, initIdx, 0);
fprintf(['SCEN horizon 8 total %g ' ...
    'changeperiods %s\n'], ht, ...
    num2str(changePeriods(P, hp, initIdx)));
%SCENARIOS-END

function Fs = flowsFrom(Fe, Fl, w)
    Fs = cell(1, numel(w));
    for t = 1:numel(w)
        Fs{t} = round((1 - w(t)) * Fe + w(t) * Fl);
    end
end

function Cmat = costsAll(P, Fs, D)
    Cmat = zeros(numel(Fs), size(P, 1));
    for t = 1:numel(Fs)
        Cmat(t, :) = costVector(P, Fs{t}, D)';
    end
end

function costs = costVector(P, F, D)
    % Price every assignment row of P at once:
    % assign(i) is P(row, i), cost sums F(i,j) *
    % D(assign(i), assign(j)) over i < j, gathered
    % by linear index into D.
    n = size(F, 1);
    costs = zeros(size(P, 1), 1);
    for i = 1:n
        for j = i + 1:n
            idx = P(:, i) + (P(:, j) - 1) * n;
            costs = costs + F(i, j) * D(idx);
        end
    end
end

function R = rearrMatrix(P, D, move)
    % R(a, b): tariff for changing from layout a
    % to layout b, sum over departments of move(i)
    % times the bay distance department i travels,
    % gathered by linear index into D.
    n = size(P, 2);
    R = zeros(size(P, 1), size(P, 1));
    for i = 1:n
        idx = P(:, i) + (P(:, i)' - 1) * n;
        R = R + move(i) * D(idx);
    end
end

function [total, path] = solveDP(Cmat, Rm, ...
        initIdx, forcedFirst)
    % Exact dynamic program over layouts.  Rm is
    % the full rearrangement tariff matrix (already
    % scaled, fixed charges included); entering
    % period 1 from the legacy layout is charged
    % Rm(initIdx, :) unless forcedFirst pins the
    % period-1 layout, in which case period 1
    % runs there and no rearrangement is charged
    % for it.
    T = size(Cmat, 1);
    nP = size(Cmat, 2);
    if forcedFirst > 0
        V = ones(1, nP) * 1e18;  % inf(1,nP) unsupported
        V(forcedFirst) = Cmat(1, forcedFirst);
    else
        V = Rm(initIdx, :) + Cmat(1, :);
    end
    parents = zeros(T, nP);
    for t = 2:T
        M = V' + Rm;
        [best, par] = min(M, [], 1);
        parents(t, :) = par;
        V = best + Cmat(t, :);
    end
    [total, k] = min(V);
    path = zeros(1, T);
    path(T) = k;
    for t = T:-1:2
        k = parents(t, k);
        path(t - 1) = k;
    end
end

function total = pricePath(path, Cmat, Rm, initIdx)
    total = Rm(initIdx, path(1));
    for t = 1:numel(path)
        total = total + Cmat(t, path(t));
        if t > 1
            total = total + Rm(path(t - 1), path(t));
        end
    end
end

function k = lexPick(P, vals)
    % Index of the minimum of vals, ties broken to
    % the lexicographically smallest assignment
    % row of P, so heuristic totals never depend
    % on the order perms lists layouts in.
    m = min(vals);
    cand = find(vals == m);
    k = cand(1);
    for c = 2:numel(cand)
        a = P(cand(c), :);
        b = P(k, :);
        for i = 1:numel(a)
            if a(i) < b(i)
                k = cand(c);
                break;
            elseif a(i) > b(i)
                break;
            end
        end
    end
end

function idx = findLayout(P, assign)
    idx = 0;
    for r = 1:size(P, 1)
        if sum(abs(P(r, :) - assign)) == 0
            idx = r;
            break;
        end
    end
end

function c = countLayouts(path)
    c = 0;
    for t = 1:numel(path)
        seen = 0;
        for s = 1:t - 1
            if path(s) == path(t)
                seen = 1;
            end
        end
        if seen == 0
            c = c + 1;
        end
    end
end

function dm = deptMoves(P, path, initIdx)
    dm = sum(P(path(1), :) ~= P(initIdx, :));
    for t = 2:numel(path)
        dm = dm + sum(P(path(t), :) ...
            ~= P(path(t - 1), :));
    end
end

function cp = changePeriods(P, path, initIdx)
    cp = [];
    if sum(abs(P(path(1), :) - P(initIdx, :))) > 0
        cp = [cp 1];
    end
    for t = 2:numel(path)
        if sum(abs(P(path(t), :) ...
                - P(path(t - 1), :))) > 0
            cp = [cp t];
        end
    end
end
