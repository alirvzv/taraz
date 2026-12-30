% Discrete berth allocation (step 1149): eight vessels
% arrive over a day at a terminal with three berths --
% a fast deep berth, a medium berth and a slow shallow
% berth -- and every vessel pays its weight for every
% hour from arrival to departure.  Which vessel takes
% which berth, in what order?  The course set holds
% berth capacity as a queueing question, but never this
% allocation question inside a terminal that already has
% its berths.  Its defining lesson is that a berth plan
% is a reservation decision, not a dispatch decision:
% the optimum deliberately sends the first vessel of the
% day to the slowest berth and keeps the fast berth's
% early hours for the heavy vessels that have not
% arrived yet, while the dispatch rules commit the fast
% berth to whoever is in front of them.
%
% Model, all data synthetic and stated below.  Per
% vessel: arrival hour and delay weight (cost per hour
% in port); handling(i, j) is the hours berth j needs
% for vessel i.  A vessel starts no earlier than its
% arrival and its berth freeing, and pays
% weight * (finish - arrival).
%   vessel  arrival  weight   handling berth 1 2 3
%   1       0        4        6  9  14
%   2       0        2        4  6  9
%   3       1        9        8  11 20
%   4       2        3        5  7  10
%   5       3        12       7  10 18
%   6       4        2        3  5  7
%   7       6        6        6  8  13
%   8       8        3        4  6  8
% Tides, crane interference between adjacent berths and
% yard capacity are outside the model: they do not rank
% berth assignments in the discrete problem.
%
% Exact solver: berthalloc (ext/misc/ext_ie1149.py),
% subset dynamic programming with a Pareto frontier of
% (finish, cost) per berth subset.  The guard test
% certifies the optimum independently by a time-indexed
% MILP (SciPy/HiGHS) for this instance and its
% scenarios, and by exhaustive assignment-and-permutation
% enumeration on seeded small instances.
%
% The optimum costs 449 with assignment 3 1 2 1 1 3 1 2:
% vessel 1, first in at hour 0, is sent to the slow
% berth 3 for a 14-hour handling, berth 1 runs the
% small vessel 2 first and is free at hour 4 for the
% heaviest vessel 5, and vessel 3 takes berth 2 at its
% arrival.  Both dispatch rules lose.  First come first
% served onto the earliest-finishing berth costs 503
% (12.0% above the optimum): vessel 1 grabs berth 1 at
% hour 0, vessel 5 queues onto berth 2, and the fast
% berth's morning is spent on light vessels.  WSPT
% priority (weight over fastest handling) onto the
% earliest-finishing berth costs 497 (10.7% above): it
% protects vessel 5 but still commits berths vessel by
% vessel, so vessel 2 ends on the slow berth behind
% vessel 3 and vessel 7 queues on berth 1.
%
% Scenarios, each re-solved exactly.  Berth 3 closed for
% dredging: 504 with 1 1 2 2 1 1 1 2 -- the slow berth
% was carrying the overflow the reservation relied on.
% All weights equal (minimise total turnaround): 81
% hours with 1 2 1 3 2 1 2 1, a different plan that
% spreads vessels evenly instead of protecting the
% heavy ones.  Vessel 5's weight doubles to 24: 545
% with the same assignment -- the plan already protects
% it, so only the bill changes.  A crane upgrade cuts
% every berth-1 handling by 2 hours: 337 with
% 1 1 2 3 1 1 1 1 -- six of eight vessels crowd onto
% the upgraded berth and reservation stops mattering.
vessels = [0 4; 0 2; 1 9; 2 3; 3 12; 4 2; 6 6; 8 3];
handling = [6 9 14; 4 6 9; 8 11 20; 5 7 10; ...
            7 10 18; 3 5 7; 6 8 13; 4 6 8];

fprintf('PARAM vessels %d berths %d\n', ...
        size(vessels, 1), size(handling, 2));
[assign, cost, sched] = berthalloc(vessels, handling);
fprintf('OPT cost %.2f assign %s\n', cost, ...
        sprintf('%d ', assign));
fprintf('OPT makespan %.2f\n', max(sched(:, 4)));

[~, fcfsorder] = sort(vessels(:, 1));
[fassign, fcost] = dispatch(vessels, handling, ...
                            fcfsorder');
fprintf('HEUR fcfs cost %.2f assign %s\n', fcost, ...
        sprintf('%d ', fassign));
priority = vessels(:, 2) ./ min(handling, [], 2);
[~, wsptorder] = sort(priority, 'descend');
[wassign, wcost] = dispatch(vessels, handling, ...
                            wsptorder');
fprintf('HEUR wspt cost %.2f assign %s\n', wcost, ...
        sprintf('%d ', wassign));

[a2, c2] = berthalloc(vessels, handling(:, 1:2));
fprintf('SCEN twoberth cost %.2f assign %s\n', c2, ...
        sprintf('%d ', a2));
equalw = vessels;
equalw(:, 2) = 1;
[a2, c2] = berthalloc(equalw, handling);
fprintf('SCEN equalw cost %.2f assign %s\n', c2, ...
        sprintf('%d ', a2));
heavy = vessels;
heavy(5, 2) = 24;
[a2, c2] = berthalloc(heavy, handling);
fprintf('SCEN heavy5 cost %.2f assign %s\n', c2, ...
        sprintf('%d ', a2));
upgraded = handling;
upgraded(:, 1) = upgraded(:, 1) - 2;
[a2, c2] = berthalloc(vessels, upgraded);
fprintf('SCEN craneupgrade cost %.2f assign %s\n', c2, ...
        sprintf('%d ', a2));

function [assign, cost] = dispatch(vessels, handling, order)
    % Commit vessels in the given order, each to the
    % berth that finishes it earliest; ties to the
    % lower berth.  Cost from the model definition.
    n = size(vessels, 1);
    m = size(handling, 2);
    free = zeros(1, m);
    assign = zeros(1, n);
    cost = 0;
    for k = 1:n
        i = order(k);
        bestfinish = Inf;
        pick = 1;
        for j = 1:m
            finish = max(free(j), vessels(i, 1)) ...
                     + handling(i, j);
            if finish < bestfinish - 1e-9
                bestfinish = finish;
                pick = j;
            end
        end
        assign(i) = pick;
        free(pick) = bestfinish;
        cost = cost + vessels(i, 2) ...
               * (bestfinish - vessels(i, 1));
    end
end
