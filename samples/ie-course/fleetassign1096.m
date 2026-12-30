% Fleet assignment (step 1096): which aircraft type flies
% each of tomorrow's twelve legs?  The course set holds
% line balancing, QAP layout and queueing networks, but no
% fleet-assignment workflow.  Its defining lesson is that
% the cheapest type leg by leg is not a plan: aircraft are
% conserved, so a type that flies into a station must fly
% out again, and the overnight fleet bounds how many
% departures a type can open before arrivals replenish it.
% Exact fleet assignment is a classic MILP (Abara 1989;
% Hane et al. 1995) -- binary leg-type variables, flow
% balance per station and type, overnight cover, operating
% cost plus spill cost for demand above capacity.
%
% Model, all data synthetic and stated below.  Four
% stations, twelve legs in a daily cycle (departures equal
% arrivals at every station), three types of 70, 120 and
% 180 seats, two aircraft of each type overnight somewhere
% in the network, 45 minutes minimum turnaround, spill
% cost 220 per passenger turned away.  Operating cost of a
% leg is fixed_t + rate_t * block hours with fixed =
% [1800 2600 3800] and rate = [2600 3400 4600].
%
% Exact solver: fleetassign (ext/misc/ext_ie1096.py), a
% time-space MILP by HiGHS with the LP relaxation as lower
% bound.  The witness re-derives every optimum by
% exhaustive enumeration of all 3^12 = 531441 assignments,
% checking balance and overnight cover from first
% principles -- no MILP anywhere in the witness optimum.
%
% The optimum costs 117100 (operating 111600, spill 5500):
% types [3 2 2 2 3 3 2 3 1 1 1 1], all six aircraft used
% overnight, and 25 passengers deliberately spilled on the
% B->C cross leg, which the small type flies at 70 seats
% against demand 95.  The LP bound equals the optimum
% here, so the relaxation already certifies it.  The
% cheapest type leg by leg costs only 104600 but is not a
% plan at all: it breaks flow balance at six station-type
% pairs and needs overnight [3 3 2] against a fleet of
% [2 2 2].  The planners' rotation rule -- one type per
% out-and-back pair, cheapest for the pair -- is feasible
% and spills nobody, but costs 121600, 4500 (3.8%) over
% the optimum: it refuses the 25-passenger spill that
% frees the medium type from the cross pair.
%
% Scenarios, each re-solved exactly.  Losing one big
% aircraft (fleet [2 2 1]) costs 125700, so the second big
% aircraft is worth 8600 a day; a third big aircraft
% ([2 2 3]) is worth nothing, the optimum already stands.
% Grounding one small aircraft ([1 2 2]) costs 121600 --
% exactly the rotation rule's plan.  Demand up 20% costs
% 146680 with 114 spilled.  Doubling the spill cost to 440
% flips the plan to zero spill at 121600 (LP bound 121300,
% so the bound no longer certifies).  Upgauging the small
% type to 100 seats removes the cross-leg spill and costs
% 111600: the spill was a capacity problem, not a network
% problem.

legs = [1 2 360 450 165;
        2 1 495 585 60;
        1 3 375 495 110;
        3 1 540 660 115;
        1 4 390 540 65;
        4 1 585 735 170;
        1 2 630 720 118;
        2 1 765 855 172;
        1 3 705 825 62;
        3 1 870 990 66;
        2 3 600 690 95;
        3 2 735 825 58];
cap = [70 120 180];
fixed = [1800 2600 3800];
rate = [2600 3400 4600];
fleet = [2 2 2];
spill = 220;
turn = 45;
n = size(legs, 1);
T = length(cap);
pairs = [1 2; 3 4; 5 6; 7 8; 9 10; 11 12];

opcost = zeros(n, T);
for l = 1:n
    for t = 1:T
        opcost(l, t) = fixed(t) + rate(t) * ...
            (legs(l, 4) - legs(l, 3)) / 60;
    end
end

fprintf('PARAM legs %d stations %d types %d demand %d\n', ...
        n, max(max(legs(:, 1:2))), T, sum(legs(:, 5)));
for l = 1:n
    fprintf('LEG %d %d %d %d %d %d\n', l, legs(l, 1), ...
            legs(l, 2), legs(l, 3), legs(l, 4), legs(l, 5));
end
fprintf('CAP %s\n', sprintf('%d ', cap));
fprintf('FLEET %s\n', sprintf('%d ', fleet));

[assign, total, bound, info] = fleetassign( ...
    legs, cap, opcost, fleet, spill, turn);
fprintf('OPT total %.2f bound %.2f op %.2f spillcost %.2f spilled %d\n', ...
        total, bound, info(1), info(2), info(3));
fprintf('ASSIGN %s\n', sprintf('%d ', assign'));
fprintf('OVERNIGHT %s\n', sprintf('%d ', info(4:end)));

% Cheapest type leg by leg, ignoring conservation.
cheap = zeros(n, 1);
for l = 1:n
    best = inf;
    for t = 1:T
        c = opcost(l, t) + spill * max(0, legs(l, 5) - cap(t));
        if c < best
            best = c;
            cheap(l) = t;
        end
    end
end
[ctot, cop, csp, cspilled] = planCost(cheap, legs, cap, ...
                                      opcost, spill);
[cviol, cneed] = diagPlan(cheap, legs, turn, T);
fprintf('HEUR cheap total %.2f viol %d overnight %s\n', ...
        ctot, cviol, sprintf('%d ', cneed));
fprintf('CHEAPASSIGN %s\n', sprintf('%d ', cheap'));

% Rotation rule: one type per out-and-back pair, the
% cheapest type for the pair combined.
pair = zeros(n, 1);
for p = 1:size(pairs, 1)
    a = pairs(p, 1);
    b = pairs(p, 2);
    best = inf;
    bt = 1;
    for t = 1:T
        c = opcost(a, t) + opcost(b, t) ...
            + spill * (max(0, legs(a, 5) - cap(t)) ...
                       + max(0, legs(b, 5) - cap(t)));
        if c < best
            best = c;
            bt = t;
        end
    end
    pair(a) = bt;
    pair(b) = bt;
end
[ptot, pop, psp, pspilled] = planCost(pair, legs, cap, ...
                                      opcost, spill);
[pviol, pneed] = diagPlan(pair, legs, turn, T);
fprintf('HEUR pairing total %.2f viol %d overnight %s spilled %d\n', ...
        ptot, pviol, sprintf('%d ', pneed), pspilled);
fprintf('PAIRASSIGN %s\n', sprintf('%d ', pair'));

scenFleet = {[2 2 1], [2 2 3], [1 2 2]};
scenName = {'bigminus1', 'bigplus1', 'smallgrounded'};
for s = 1:3
    [as, ts, bs, is] = fleetassign(legs, cap, opcost, ...
                                   scenFleet{s}, spill, turn);
    fprintf('SCEN %s total %.2f bound %.2f spilled %d assign %s\n', ...
            scenName{s}, ts, bs, is(3), sprintf('%d ', as'));
end

legs20 = legs;
legs20(:, 5) = ceil(1.2 * legs(:, 5));
[as, ts, bs, is] = fleetassign(legs20, cap, opcost, ...
                               fleet, spill, turn);
fprintf('SCEN demand20 total %.2f bound %.2f spilled %d assign %s\n', ...
        ts, bs, is(3), sprintf('%d ', as'));

[as, ts, bs, is] = fleetassign(legs, cap, opcost, ...
                               fleet, 2 * spill, turn);
fprintf('SCEN spill440 total %.2f bound %.2f spilled %d assign %s\n', ...
        ts, bs, is(3), sprintf('%d ', as'));

[as, ts, bs, is] = fleetassign(legs, [100 120 180], ...
                               opcost, fleet, spill, turn);
fprintf('SCEN upgauge1 total %.2f bound %.2f spilled %d assign %s\n', ...
        ts, bs, is(3), sprintf('%d ', as'));

function [total, op, spcost, spilled] = planCost( ...
        assign, legs, cap, opcost, spill)
    op = 0;
    spilled = 0;
    for l = 1:size(legs, 1)
        op = op + opcost(l, assign(l));
        spilled = spilled + max(0, legs(l, 5) - cap(assign(l)));
    end
    spcost = spill * spilled;
    total = op + spcost;
end

function [viol, need] = diagPlan(assign, legs, turn, T)
    % Balance violations (station-type pairs where
    % departures differ from arrivals) and overnight
    % aircraft needed per type (max prefix deficit summed
    % over stations).
    S = max(max(legs(:, 1:2)));
    viol = 0;
    need = zeros(1, T);
    for s = 1:S
        for t = 1:T
            dep = 0;
            arr = 0;
            for l = 1:size(legs, 1)
                if assign(l) == t && legs(l, 1) == s
                    dep = dep + 1;
                end
                if assign(l) == t && legs(l, 2) == s
                    arr = arr + 1;
                end
            end
            if dep ~= arr
                viol = viol + 1;
            end
            ns = 0;
            for l = 1:size(legs, 1)
                if legs(l, 1) == s
                    tau = legs(l, 3);
                    d = 0;
                    a = 0;
                    for k = 1:size(legs, 1)
                        if assign(k) == t ...
                                && legs(k, 1) == s ...
                                && legs(k, 3) <= tau
                            d = d + 1;
                        end
                        if assign(k) == t ...
                                && legs(k, 2) == s ...
                                && legs(k, 4) + turn <= tau
                            a = a + 1;
                        end
                    end
                    if d - a > ns
                        ns = d - a;
                    end
                end
            end
            need(t) = need(t) + ns;
        end
    end
end
