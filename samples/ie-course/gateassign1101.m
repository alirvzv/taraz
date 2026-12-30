% Airport gate assignment (step 1101): which gate does
% each of tomorrow morning's fourteen flights park at?
% The course set holds fleet assignment, berth allocation
% and runway scheduling, but no gate-assignment workflow.
% Its defining lesson is that the cheapest gate for the
% flight in front of you is not a plan: a narrow flight
% that takes the close wide-body gate because it is cheap
% for its own passengers forces the wide flight behind it
% onto the apron, where every passenger pays the bus.
% Gate assignment is a classic OR model (Babic, Teodorovic
% & Tosic 1984; Mangoubi & Mathaisel 1985) -- binary
% flight-gate variables, one stand per flight, a conflict
% constraint for every pair that cannot share a gate.
%
% Model, all data synthetic and stated below.  Fourteen
% flights between 06:00 and 14:10, four gates: gate 1
% wide-body and close (walk 2 per passenger), gates 2 and
% 3 narrow-only (walk 5 and 9), gate 4 wide-body but far
% (walk 14).  The apron is always available at 35 per
% passenger plus 600 fixed for the buses.  Two flights
% may share a gate only when one departs at least 20
% minutes before the other arrives.  Five flights are on
% the ground together twice in the morning, so with four
% gates somebody pays the apron; the question is who.
%
% Exact solver: gateassign (ext/misc/ext_ie1101.py), a
% conflict-graph MILP by HiGHS with the LP relaxation as
% lower bound.  The LP bound is weak here (11815 against
% an optimum of 21545): pairwise conflict constraints let
% a flight split fractionally across gates, so the bound
% does not certify.  The witness certifies instead, by
% subset DP over flight masks, gate by gate -- no MILP
% anywhere in the witness optimum.
%
% The optimum costs 21545: gates [2 1 4 3 2 1 5 3 2 4 5
% 3 1 2], where 5 is the apron.  Exactly two flights pay
% the bus, the two smallest narrow ones that collide with
% a bank (flights 7 and 11, 95 and 85 passengers), and
% every wide flight gets a wide gate.  The planners'
% arrival rule -- flights in arrival order, each to its
% cheapest free gate -- costs 23735, 2190 (10.2%) over
% the optimum: flight 5, a 130-passenger narrow, takes
% gate 1 because it is cheapest for flight 5, and flight
% 6, a 240-passenger wide arriving 15 minutes later, is
% left with no wide gate and pays the apron.  Wide-first
% (wide flights placed before narrow ones) is worse,
% 26870 (+24.7%): it parks narrow flights on the apron
% three times.  Largest-first by passengers costs 23690
% (+10.0%).  No ordering rule sees the bank; the optimum
% is a property of the whole morning, not of any flight.
%
% Scenarios, each re-solved exactly.  A 10-minute buffer
% instead of 20 costs 17865 with one apron flight; a
% 30-minute buffer costs 25780 with three.  Closing gate
% 4 for maintenance costs 32745 with four apron flights
% and 680 apron passengers -- the far wide gate is worth
% 11200 a morning.  A fifth, narrow gate at walk 7 costs
% 14620 and empties the apron: it is worth 6925.  Doubling
% the apron price leaves the plan untouched at 29045 --
% the same two small flights still pay, because there is
% nobody cheaper to send.  Flight 10 arriving 40 minutes
% late costs 20190, cheaper than on time: the delay
% dissolves the second bank, and the apron flights become
% 4 and 11 (80 and 85 passengers).

flights = [360 455 1 90;
           375 470 1 115;
           390 500 2 255;
           410 505 1 80;
           480 575 1 130;
           495 605 2 240;
           515 610 1 95;
           545 640 1 150;
           600 695 1 105;
           620 730 2 275;
           645 740 1 85;
           700 795 1 140;
           725 835 2 230;
           755 850 1 100];
gatecap = [2 1 1 2];
walk = [2 5 9 14];
apronRate = 35;
apronFixed = 600;
buffer = 20;
n = size(flights, 1);
G = length(gatecap);

cost = buildCost(flights, walk, apronRate, apronFixed);

fprintf('PARAM flights %d gates %d wide %d pax %d\n', ...
        n, G, sum(flights(:, 3) == 2), sum(flights(:, 4)));
for i = 1:n
    fprintf('FLIGHT %d %d %d %d %d\n', i, flights(i, 1), ...
            flights(i, 2), flights(i, 3), flights(i, 4));
end
fprintf('GATECAP %s\n', sprintf('%d ', gatecap));
fprintf('WALK %s\n', sprintf('%d ', walk));

[assign, total, bound, info] = gateassign( ...
    flights, gatecap, cost, buffer);
fprintf('OPT total %.2f bound %.2f apron %d apronpax %d gatecost %.2f aproncost %.2f\n', ...
        total, bound, info(1), info(2), info(3), info(4));
fprintf('ASSIGN %s\n', sprintf('%d ', assign'));

% Planner rules: place flights in some order, each to its
% cheapest gate that is free for it (apron last resort).
[~, ordArr] = sort(flights(:, 1));
[~, ordWide] = sort(-flights(:, 3) * 10000 + flights(:, 1));
[~, ordPax] = sort(-flights(:, 4));
orders = {ordArr, ordWide, ordPax};
names = {'arrival', 'widefirst', 'paxfirst'};
for r = 1:3
    ga = greedyAssign(orders{r}, flights, gatecap, cost, ...
                      buffer);
    gt = planCost(ga, cost);
    gap = 100 * (gt - total) / total;
    fprintf('HEUR %s total %.2f gap %.1f apron %d\n', ...
            names{r}, gt, gap, sum(ga == G + 1));
    fprintf('HEURASSIGN %s %s\n', names{r}, ...
            sprintf('%d ', ga'));
end

[as, ts, bs, is] = gateassign(flights, gatecap, cost, 10);
fprintf('SCEN buffer10 total %.2f bound %.2f apron %d assign %s\n', ...
        ts, bs, is(1), sprintf('%d ', as'));
[as, ts, bs, is] = gateassign(flights, gatecap, cost, 30);
fprintf('SCEN buffer30 total %.2f bound %.2f apron %d assign %s\n', ...
        ts, bs, is(1), sprintf('%d ', as'));

cost3 = buildCost(flights, walk(1:3), apronRate, apronFixed);
[as, ts, bs, is] = gateassign(flights, gatecap(1:3), ...
                              cost3, buffer);
fprintf('SCEN gate4closed total %.2f bound %.2f apron %d apronpax %d assign %s\n', ...
        ts, bs, is(1), is(2), sprintf('%d ', as'));

cost5 = buildCost(flights, [walk 7], apronRate, apronFixed);
[as, ts, bs, is] = gateassign(flights, [gatecap 1], ...
                              cost5, buffer);
fprintf('SCEN gate5narrow total %.2f bound %.2f apron %d assign %s\n', ...
        ts, bs, is(1), sprintf('%d ', as'));

costA2 = buildCost(flights, walk, 2 * apronRate, ...
                   2 * apronFixed);
[as, ts, bs, is] = gateassign(flights, gatecap, costA2, ...
                              buffer);
fprintf('SCEN apronx2 total %.2f bound %.2f apron %d assign %s\n', ...
        ts, bs, is(1), sprintf('%d ', as'));

flightsLate = flights;
flightsLate(10, 1) = flightsLate(10, 1) + 40;
flightsLate(10, 2) = flightsLate(10, 2) + 40;
[as, ts, bs, is] = gateassign(flightsLate, gatecap, cost, ...
                              buffer);
fprintf('SCEN flight10late40 total %.2f bound %.2f apron %d assign %s\n', ...
        ts, bs, is(1), sprintf('%d ', as'));

function cost = buildCost(flights, walk, apronRate, ...
                          apronFixed)
    n = size(flights, 1);
    G = length(walk);
    cost = zeros(n, G + 1);
    for i = 1:n
        for g = 1:G
            cost(i, g) = flights(i, 4) * walk(g);
        end
        cost(i, G + 1) = flights(i, 4) * apronRate ...
            + apronFixed;
    end
end

function assign = greedyAssign(order, flights, gatecap, ...
                               cost, buffer)
    n = size(flights, 1);
    G = length(gatecap);
    assign = zeros(n, 1);
    for k = 1:n
        i = order(k);
        best = inf;
        bg = G + 1;
        for g = 1:G + 1
            if g <= G && flights(i, 3) > gatecap(g)
                continue;
            end
            free = true;
            if g <= G
                for j = 1:n
                    if assign(j) == g && ~separated( ...
                            flights, buffer, i, j)
                        free = false;
                    end
                end
            end
            if free && cost(i, g) < best
                best = cost(i, g);
                bg = g;
            end
        end
        assign(i) = bg;
    end
end

function ok = separated(flights, buffer, i, j)
    ok = flights(i, 2) + buffer <= flights(j, 1) ...
        || flights(j, 2) + buffer <= flights(i, 1);
end

function total = planCost(assign, cost)
    total = 0;
    for i = 1:size(cost, 1)
        total = total + cost(i, assign(i));
    end
end
