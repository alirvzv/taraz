% Inventory routing (step 1117): the supplier owns the
% tank level and the truck route at once, so when should
% the truck roll, and whom should it top up on the way?
% The course set holds vehicle routing and safety stock
% as separate workflows, but never the joint decision.
% Its defining lesson is that a visit is cheap exactly
% when the truck is already passing: a neighbour topped
% up early, while its tank is still half full, costs a
% few kilometres of detour, while the same customer
% visited alone two days later costs a whole dispatch.
% Inventory routing is the classic vendor-managed model
% (Bell et al. 1983; Campbell et al. 1998): deterministic
% daily demand, a tank at each customer, one vehicle,
% and the supplier decides both timing and routing.
%
% Model, all data synthetic and stated below.  One depot
% and six customers, three east, two west, one north.
% Demand, tank and starting inventory per customer:
%   cust 1 east  (30,0)   d 20  tank 60  start 25
%   cust 2 east  (34,6)   d 12  tank 60  start 40
%   cust 3 east  (28,-7)  d  8  tank 48  start 30
%   cust 4 west  (-18,10) d 15  tank 45  start 20
%   cust 5 west  (-22,-4) d 10  tank 50  start 35
%   cust 6 north (6,26)   d  6  tank 36  start 18
% One week, vehicle capacity 90, dispatch charge 40,
% 1.2 per kilometre, holding 0.15 per unit per day on
% end-of-day inventory, salvage credit 1.5 per unit
% left at the week end so the last days are not drained
% for free.  A visited customer is filled to the brim,
% the day's demand is then consumed, no tank may end a
% day negative, and the truck makes at most one route a
% day.  Product cost is excluded: total demand is fixed
% and cannot rank plans.
%
% Exact solver: invroute (ext/misc/ext_ie1117.py),
% dynamic programming over the joint morning-inventory
% vector with Held-Karp tours for every subset.  The
% guard test certifies the optimum with an independent
% Dijkstra search over the state graph (tours by
% permutation, no day layering) and with brute-force
% enumeration of every visit sequence on seeded small
% instances.
%
% The optimum is 686.83 for the week: transport 700.93
% plus holding 135.90 minus salvage 150.00, six
% dispatches and eleven visits.  Customer 2 is visited
% once all week (day 3, paired with northern customer 6
% on one loop) and customer 6 once; the east pair 1+3
% rolls on days 2 and 5, the west pair 4+5 on days 4
% and 7 with the day-4 load exactly at capacity 90, and
% day 6 the truck stays parked.  Both operator rules
% lose, and both are given optimal routing for whatever
% they choose to visit, so only their timing is naive.
% Fixed cluster rounds -- east on odd days, west+north
% on even days -- cost 889.88, 29.6% over: seven
% dispatches and twenty-one visits, filling tanks that
% are still half full because the calendar says so.
% The reactive reorder-point rule -- visit whoever holds
% under 2.5 days of cover, most urgent first within
% capacity -- costs 1060.56, 54.4% over: waiting makes
% everyone urgent on the same mornings, so the truck
% zigzags east-west-north on all seven days.  The
% calendar rule wastes visits, the reactive rule wastes
% geography; the optimum is a property of the whole
% week, not of any single morning.
%
% Scenarios, each re-solved exactly.  Fuel and dispatch
% up 50% (F 60, 1.8/km): 1015.25 with five dispatches,
% whole-cluster rounds on days 1 and 3 and a parked
% weekend -- dearer kilometres buy consolidation.  A
% smaller truck, capacity 70: 837.24, the west pair can
% no longer share a full load and the week fragments
% into single-customer east trips.  Demand up 25%
% everywhere: 868.28 and the truck rolls all seven
% days.  Holding tripled to 0.45 (dearer capital):
% 954.86, customer 3 drops off the day-5 east route and
% is left to drain, because carrying its stock costs
% more than the detour saves.
coords = [0 0; 30 0; 34 6; 28 -7; -18 10; -22 -4; 6 26];
demand = [20 12 8 15 10 6];
tank = [60 60 48 45 50 36];
init = [25 40 30 20 35 18];
params = [7 90 40 1.2 0.15 1.5];

fprintf('PARAM customers %d days %d Q %d\n', ...
        length(demand), params(1), params(2));
[plan, routes, total, split, info] = invroute( ...
    coords, demand, tank, init, params);
fprintf(['OPT total %.2f transport %.2f holding %.2f ' ...
         'salvage %.2f dispatches %d visits %d\n'], ...
        total, split(1), split(2), split(3), ...
        info(3), info(4));
for t = 1:size(routes, 1)
    row = routes(t, :);
    last = find(row ~= 0, 1, 'last');
    if isempty(last)
        fprintf('DAY %d route parked\n', t);
    else
        fprintf('DAY %d route %s\n', t, ...
                sprintf('%d ', row(1:last + 1)));
    end
end

names = {'cluster', 'reorder'};
for r = 1:2
    p = rulePlan(names{r}, demand, tank, init, params);
    [rt, rtr, rho, rsa] = evalPlan(p, coords, demand, ...
                                   tank, init, params);
    fprintf(['HEUR %s total %.2f gap %.1f transport ' ...
             '%.2f holding %.2f salvage %.2f\n'], ...
            names{r}, rt, 100 * (rt - total) / total, ...
            rtr, rho, rsa);
end

[pl, ro, tt, sp, inf] = invroute(coords, demand, tank, ...
    init, [7 90 60 1.8 0.15 1.5]);
fprintf('SCEN fuel total %.2f dispatches %d\n', tt, inf(3));
[pl, ro, tt, sp, inf] = invroute(coords, demand, tank, ...
    init, [7 70 40 1.2 0.15 1.5]);
fprintf('SCEN truck70 total %.2f dispatches %d\n', ...
        tt, inf(3));
[pl, ro, tt, sp, inf] = invroute(coords, demand * 1.25, ...
    tank, init, params);
fprintf('SCEN demand125 total %.2f dispatches %d\n', ...
        tt, inf(3));
[pl, ro, tt, sp, inf] = invroute(coords, demand, tank, ...
    init, [7 90 40 1.2 0.45 1.5]);
fprintf('SCEN hold3x total %.2f dispatches %d\n', ...
        tt, inf(3));

function plan = rulePlan(rule, demand, tank, init, params)
    T = params(1);
    Q = params(2);
    n = length(demand);
    plan = zeros(T, n);
    inv = init;
    for t = 1:T
        if strcmp(rule, 'cluster')
            if mod(t, 2) == 1
                mask = [1 1 1 0 0 0];
            else
                mask = [0 0 0 1 1 1];
            end
        else
            urg = [];
            for i = 1:n
                if inv(i) < 2.5 * demand(i)
                    urg(end + 1) = i;
                end
            end
            % most urgent first: must-visit today (under
            % one day of cover) before the rest, then by
            % days of cover, then by customer number
            for a = 1:length(urg)
                for b = a + 1:length(urg)
                    ia = urg(a);
                    ib = urg(b);
                    ka = [inv(ia) >= demand(ia), ...
                          inv(ia) / demand(ia), ia];
                    kb = [inv(ib) >= demand(ib), ...
                          inv(ib) / demand(ib), ib];
                    swap = false;
                    for k = 1:3
                        if kb(k) < ka(k)
                            swap = true;
                            break;
                        elseif kb(k) > ka(k)
                            break;
                        end
                    end
                    if swap
                        urg(a) = ib;
                        urg(b) = ia;
                    end
                end
            end
            mask = zeros(1, n);
            load = 0;
            for k = 1:length(urg)
                i = urg(k);
                fill = tank(i) - inv(i);
                if load + fill <= Q
                    mask(i) = 1;
                    load = load + fill;
                end
            end
        end
        plan(t, :) = mask;
        for i = 1:n
            if mask(i) == 1
                inv(i) = tank(i);
            end
            inv(i) = inv(i) - demand(i);
        end
    end
end

function [total, transport, holding, salvage] = ...
        evalPlan(plan, coords, demand, tank, init, params)
    Q = params(2);
    F = params(3);
    perkm = params(4);
    hold = params(5);
    salvRate = params(6);
    n = length(demand);
    inv = init;
    transport = 0;
    holding = 0;
    for t = 1:size(plan, 1)
        mask = plan(t, :);
        fill = 0;
        for i = 1:n
            if mask(i) == 1
                fill = fill + tank(i) - inv(i);
            end
        end
        if fill > Q
            error('rule plan over vehicle capacity');
        end
        if any(mask == 1)
            transport = transport + F + ...
                perkm * tourLen(mask, coords);
        end
        for i = 1:n
            if mask(i) == 1
                inv(i) = tank(i);
            end
            inv(i) = inv(i) - demand(i);
        end
        if any(inv < 0)
            error('rule plan lets a tank run dry');
        end
        holding = holding + hold * sum(inv);
    end
    salvage = salvRate * sum(inv);
    total = transport + holding - salvage;
end

function len = tourLen(mask, coords)
    nodes = find(mask == 1);
    P = perms(nodes);
    len = inf;
    for r = 1:size(P, 1)
        seq = [0, P(r, :), 0];
        d = 0;
        for k = 1:length(seq) - 1
            a = coords(seq(k) + 1, :);
            b = coords(seq(k + 1) + 1, :);
            d = d + sqrt(sum((a - b) .^ 2));
        end
        len = min(len, d);
    end
end
