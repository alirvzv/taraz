% Orienteering / selective routing (step 1075): a field
% engineer has twelve candidate client sites and one
% 120-minute shift from the depot and back.  The shift is
% too short for all twelve, so which sites should she
% visit at all, and in what order, to collect the most
% contract value?
%
% The course set already holds routing that must serve
% everyone -- tsp.m, vrp.m, vrptw.m, arc routing in
% ruralpost1059.m, paired stops in dialaride1064.m, the
% truck-drone tandem of step 1069 -- but none of them has
% the defining feature of orienteering (Tsiligirides
% 1984): skipping is allowed and the budget, not the
% customer list, decides the route.  A rich far cluster in
% the east competes with poor near sites in the west, and
% a rule that never looks past the next stop strands the
% shift in the wrong district.
%
% Model, all data synthetic and stated below.  Site i is
% row i of C, [x y profit service] on a city grid; travel
% time is Manhattan distance in minutes, service is the
% minutes spent on site, profit the contract value
% collected only if the site is visited.  The engineer
% starts and ends at the depot within T = 120 minutes,
% each site at most once.  Total profit on the sheet is
% 248 and the fastest tour of ALL twelve sites takes 201
% minutes, so at most about three fifths of the sheet
% fits one shift.
%
% Exact solver: orienteer (ext/misc/ext_ie1075.py) --
% Held-Karp DP over (visited mask, last site) holding the
% fastest elapsed time for that mask and ending; profit
% depends on the mask alone, so a slower route to the
% same (mask, last) can never belong to an optimum, and
% the best mask whose fastest route plus the drive home
% fits the budget is the exact optimum, ties broken by
% earliest finish.  The witness re-derives every optimum
% by exhaustive enumeration of ordered subsets, a
% different method.
%
% The optimum collects 170 of the 248 in exactly 120
% minutes: 0 -> 8 -> 9 -> 7 -> 6 -> 12 -> 5 -> 0, six
% sites, all eastern; the west is abandoned whole.  Thumb
% rules priced on the same numbers (ties to the lowest
% index, feasibility always including the drive home):
%   1 profit-per-minute greedy: append the feasible site
%     with the best profit / (drive + service) ratio;
%   2 nearest feasible site, profit ignored;
%   3 richest first: walk the sheet in profit order,
%     appending each site if it still fits.
% Rule 1 collects 146, 14.1% under the optimum: it takes
% site 7 first, then 9, and by the time it threads 8, 6
% and 5 the budget has no room for site 12, whose detour
% only pays when planned from the start.  Rule 3 collects
% 130 and rule 2 only 112, touring the poor west because
% it is close.  No append-only rule can insert a site
% into the middle of the route it has already driven,
% which is exactly where the optimum earns its margin.
%
% What the budget buys, each re-solved exactly: 60 -> 50,
% 70 -> 72, 80 -> 88, 90 -> 108, 100 -> 118, 110 -> 146,
% 120 -> 170, then a plateau: 130 still 170 (the next
% site needs more than 10 extra minutes), 140 -> 185,
% 150 -> 199, 160 -> 208.  The plateau is the lesson: ten
% minutes of overtime at 120 buys nothing, twenty buys
% 15 -- budget advice must be priced at the breakpoints,
% not per minute.  Congestion (every drive x1.25, budget
% kept) drops the optimum to 130; moving the depot east
% to (10, 0) raises it to 184, because the rich cluster
% is suddenly near.  Dropping one site from the sheet:
% western sites 1-4, 10 and 11 cost nothing (the optimum
% never went), site 5 costs 2, site 12 costs 9, site 8
% costs 14, site 6 costs 25, site 9 costs 23 and site 7
% costs 34 -- the anchor of the eastern loop, not the
% richest site 9, is the one the shift cannot lose.

C = [-6 2 10 4; -9 -3 12 4; -4 -7 9 3; 3 9 14 5; ...
     8 6 16 5; 14 10 30 6; 18 4 34 6; 16 -6 28 5; ...
     22 -2 38 8; 6 -11 15 4; -12 8 18 5; 11 14 24 6];
depot = [0 0];
T = 120;
n = size(C, 1);

fprintf('PARAM sites %d budget %g depot %g %g\n', ...
        n, T, depot(1), depot(2));
for i = 1:n
    fprintf('SITE %d %g %g %g %g\n', i, C(i, 1), ...
            C(i, 2), C(i, 3), C(i, 4));
end

[p, r, t] = orienteer(C, depot, T);
fprintf('OPT profit %g time %g stops %d\n', ...
        p, t, length(r) - 2);
fprintf('ROUTE %s\n', sprintf('%g ', r));

[pr, tr, rr] = greedyAppend(C, depot, T, 1);
fprintf('RULE ratio %g %g %s\n', pr, tr, sprintf('%g ', rr));
[pr, tr, rr] = greedyAppend(C, depot, T, 2);
fprintf('RULE nearest %g %g %s\n', pr, tr, ...
        sprintf('%g ', rr));
[pr, tr, rr] = richestFirst(C, depot, T);
fprintf('RULE profitfirst %g %g %s\n', pr, tr, ...
        sprintf('%g ', rr));

for Tb = 60:10:160
    [pb, ~, tb] = orienteer(C, depot, Tb);
    fprintf('SWEEP %g %g %g\n', Tb, pb, tb);
end

[pf, ~, tf] = orienteer(C, depot, 10000);
fprintf('FULL %g %g\n', pf, tf);

Cc = C;
Cc(:, 1:2) = C(:, 1:2) * 1.25;
[pc, ~, tc] = orienteer(Cc, depot, T);
fprintf('CONGESTION %g %g\n', pc, tc);

[pd, ~, td] = orienteer(C, [10 0], T);
fprintf('DEPOT10 %g %g\n', pd, td);

for i = 1:n
    keep = [1:i-1, i+1:n];
    [pi, ~, ti] = orienteer(C(keep, :), depot, T);
    fprintf('DROP %d %g %g\n', i, pi, ti);
end

function [prof, total, route] = greedyAppend(C, depot, T, mode)
    % Append-only greedy.  mode 1: best profit per minute
    % of (drive + service); mode 2: nearest feasible.
    % Feasibility always reserves the drive home; ties go
    % to the lowest index (strict comparison, sheet order).
    n = size(C, 1);
    pts = [depot; C(:, 1:2)];
    left = ones(1, n);
    node = 1;          % row of pts; row 1 is the depot
    t = 0;
    prof = 0;
    route = 0;
    while true
        bestJ = 0;
        bestScore = -inf;
        for j = 1:n
            if left(j) == 0
                continue;
            end
            drive = abs(pts(j + 1, 1) - pts(node, 1)) ...
                  + abs(pts(j + 1, 2) - pts(node, 2));
            home = abs(pts(j + 1, 1) - depot(1)) ...
                 + abs(pts(j + 1, 2) - depot(2));
            if t + drive + C(j, 4) + home > T
                continue;
            end
            if mode == 1
                score = C(j, 3) / max(1, drive + C(j, 4));
            else
                score = -drive;
            end
            if score > bestScore
                bestScore = score;
                bestJ = j;
                bestDrive = drive;
            end
        end
        if bestJ == 0
            break;
        end
        t = t + bestDrive + C(bestJ, 4);
        prof = prof + C(bestJ, 3);
        node = bestJ + 1;
        left(bestJ) = 0;
        route = [route, bestJ];
    end
    total = t + abs(pts(node, 1) - depot(1)) ...
              + abs(pts(node, 2) - depot(2));
    route = [route, 0];
end

function [prof, total, route] = richestFirst(C, depot, T)
    % Walk the sheet in decreasing profit (ties to the
    % lowest index), appending each site at the end of
    % the route if it still fits with the drive home.
    n = size(C, 1);
    [~, order] = sortrows([-C(:, 3), (1:n)']);
    pts = [depot; C(:, 1:2)];
    node = 1;
    t = 0;
    prof = 0;
    route = 0;
    for k = 1:n
        j = order(k);
        drive = abs(pts(j + 1, 1) - pts(node, 1)) ...
              + abs(pts(j + 1, 2) - pts(node, 2));
        home = abs(pts(j + 1, 1) - depot(1)) ...
             + abs(pts(j + 1, 2) - depot(2));
        if t + drive + C(j, 4) + home <= T
            t = t + drive + C(j, 4);
            prof = prof + C(j, 3);
            node = j + 1;
            route = [route, j];
        end
    end
    total = t + abs(pts(node, 1) - depot(1)) ...
              + abs(pts(node, 2) - depot(2));
    route = [route, 0];
end
