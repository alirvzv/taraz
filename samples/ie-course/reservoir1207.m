% Exact reservoir operation by dynamic programming
% (step 1207): one reservoir, eight periods, so how
% much water should be released in each period when
% inflow arrives early, demand outruns supply, and
% a unit delivered in the peak period earns sixteen
% times a unit delivered in the first?  The course
% set holds battery arbitrage and load shifting,
% but never the reservoir itself -- the textbook
% dynamic-programming state, storage carried from
% period to period, where this period's release is
% next period's starting level.  The defining
% lesson is that meeting demand in order is not
% serving it: the exact plan deliberately shorts
% the two cheapest periods, releasing nothing at
% all in period 1 against demand 14, so that the
% peak periods 5 to 7 are met in full; the
% demand-first rule delivers exactly the same
% total volume with exactly the same total
% shortage and still earns far less, because it
% spends the water before the price arrives.
% Storage is a timing decision, not a volume one.
%
% Model, all data synthetic and stated below.
% Units are million cubic metres; money is
% thousand currency units.  cap = 50 is storage
% capacity, s0 = 15 the starting storage, and
% rmax = 18 the turbine release cap per period.
% inflow(t) is known inflow, demand(t) the demand
% for released water, and price(t) the revenue
% per unit delivered up to demand: inflows
% [18 22 12 4 2 2 3 6] arrive early, demand
% [14 14 12 12 14 16 14 10] totals 106 against
% supply s0 + sum(inflow) = 84, and price
% [1 1 3 6 10 16 13 4] peaks in period 6.
% qpen = 4 is the shortage penalty per unit of
% unmet demand and vterm = 3 the value per unit
% left stored after period 8.  Release above
% demand earns nothing; water that fits neither
% release nor storage spills and is lost.
% Evaporation, head-dependent turbine efficiency,
% environmental minimum flow, and inflow
% uncertainty belong to later stages and are
% outside the model; inflows are taken as known,
% so this is the deterministic skeleton a
% stochastic policy would be built around.
%
% There is no reservoir builtin in Taraz yet, so
% the exact solver below is written in the Taraz
% language itself from existing constructs
% (matrices, loops, min, max, fprintf): backward
% dynamic programming over integer storage levels
% 0..cap, choosing the integer release each
% period, with ties broken toward the smaller
% release.  All data are integers, so the integer
% grid is the problem itself, not a discretisation
% of it.  The guard test certifies the optimum
% independently by a mixed-integer program
% (SciPy/HiGHS) and by brute-force enumeration on
% seeded small instances run through this same
% script with the data block replaced, sharing no
% code with the dynamic program.
%
% The optimum totals 644: releases
% [0 6 12 12 14 16 14 10], storage path
% 15 33 49 49 41 29 15 4 0, no spill, shortage 22
% all of it in periods 1 and 2 (14 and 8), and
% the reservoir ends empty because a stored unit
% is worth 3 against 4 for the last unit of
% period-8 demand plus its avoided penalty.
% Demand-first -- release min(demand, available)
% every period -- totals 395, 38.7% below, with
% the same 84 delivered and the same shortage 22:
% it meets periods 1 to 5 in full and then has
% 9, 3 and 6 left for demands 16, 14 and 10.
% Max-release -- turbines flat out whenever water
% exists -- totals 87, 86.5% below: it delivers
% only 65 of its 84 released units against demand
% and reaches the peak with an empty reservoir.
%
% Scenarios, each re-solved exactly.  Capacity
% tightened to 35: 574, and the plan must release
% early (6 and 14 in periods 1 and 2) because the
% water cannot be carried past the smaller cap.
% Capacity relaxed to 70: 644, unchanged -- peak
% storage in the base plan is 49, so capacity
% beyond that buys nothing on this instance.
% Drought, inflows halved (floored): 374, with
% nothing released until period 4.  Terminal
% value raised to 8: 647, ending with 11 stored
% -- water is now worth more kept than delivered
% late.  Turbine cap tightened to 12: 542; the
% peak demand 16 can no longer be served in its
% own period, so release is spread and storage
% carries over.  Peak shifted early, price
% [16 13 10 6 3 1 1 4]: 600, and the plan flips
% to meeting early demand and shorting period 6.
%DATA-BEGIN
inflow = [18 22 12 4 2 2 3 6];
demand = [14 14 12 12 14 16 14 10];
price = [1 1 3 6 10 16 13 4];
cap = 50;
s0 = 15;
rmax = 18;
qpen = 4;
vterm = 3;
%DATA-END

[best, rel, stor, spill] = reservoirExact( ...
    inflow, demand, price, cap, s0, rmax, ...
    qpen, vterm);
fprintf('PARAM periods %d cap %d s0 %d rmax %d supply %d demand %d\n', ...
        numel(inflow), cap, s0, rmax, ...
        s0 + sum(inflow), sum(demand));
fprintf('OPT total %.0f shortage %d delivered %d spill %d\n', ...
        best, sum(max(0, demand - rel)), ...
        sum(min(rel, demand)), sum(spill));
fprintf('RELEASE %s\n', sprintf('%d ', rel));
fprintf('STORAGE %s\n', sprintf('%d ', stor));

[t2, r2] = greedySim(inflow, demand, price, ...
    cap, s0, rmax, qpen, vterm, 1);
fprintf('HEUR demand total %.0f shortage %d delivered %d\n', ...
        t2, sum(max(0, demand - r2)), ...
        sum(min(r2, demand)));
[t2, r2] = greedySim(inflow, demand, price, ...
    cap, s0, rmax, qpen, vterm, 2);
fprintf('HEUR max total %.0f shortage %d delivered %d\n', ...
        t2, sum(max(0, demand - r2)), ...
        sum(min(r2, demand)));

%SCENARIOS-BEGIN
[t2, r2] = reservoirExact(inflow, demand, price, ...
    35, s0, rmax, qpen, vterm);
fprintf('SCEN cap35 total %.0f\n', t2);
[t2, r2] = reservoirExact(inflow, demand, price, ...
    70, s0, rmax, qpen, vterm);
fprintf('SCEN cap70 total %.0f\n', t2);
[t2, r2] = reservoirExact(floor(inflow / 2), ...
    demand, price, cap, s0, rmax, qpen, vterm);
fprintf('SCEN drought total %.0f\n', t2);
[t2, r2, st2] = reservoirExact(inflow, demand, ...
    price, cap, s0, rmax, qpen, 8);
fprintf('SCEN vterm8 total %.0f endstorage %d\n', ...
        t2, st2(end));
[t2, r2] = reservoirExact(inflow, demand, price, ...
    cap, s0, 12, qpen, vterm);
fprintf('SCEN rmax12 total %.0f\n', t2);
[t2, r2] = reservoirExact(inflow, demand, ...
    [16 13 10 6 3 1 1 4], cap, s0, rmax, ...
    qpen, vterm);
fprintf('SCEN peakEarly total %.0f\n', t2);
%SCENARIOS-END

function [best, rel, stor, spill] = reservoirExact( ...
        inflow, demand, price, cap, s0, rmax, ...
        qpen, vterm)
    periods = numel(inflow);
    vnext = vterm * (0:cap);
    choice = zeros(periods, cap + 1);
    for t = periods:-1:1
        vcur = zeros(1, cap + 1);
        for s = 0:cap
            avail = s + inflow(t);
            rlim = min(rmax, avail);
            bval = -inf;
            brel = 0;
            for r = 0:rlim
                sn = min(cap, avail - r);
                val = price(t) * min(r, demand(t)) ...
                    - qpen * max(0, demand(t) - r) ...
                    + vnext(sn + 1);
                if val > bval
                    bval = val;
                    brel = r;
                end
            end
            vcur(s + 1) = bval;
            choice(t, s + 1) = brel;
        end
        vnext = vcur;
    end
    best = vnext(s0 + 1);
    rel = zeros(1, periods);
    stor = zeros(1, periods + 1);
    spill = zeros(1, periods);
    stor(1) = s0;
    s = s0;
    for t = 1:periods
        r = choice(t, s + 1);
        rel(t) = r;
        spill(t) = max(0, s + inflow(t) - r - cap);
        s = min(cap, s + inflow(t) - r);
        stor(t + 1) = s;
    end
end

function [total, rel] = greedySim(inflow, demand, ...
        price, cap, s0, rmax, qpen, vterm, mode)
    periods = numel(inflow);
    rel = zeros(1, periods);
    total = 0;
    s = s0;
    for t = 1:periods
        avail = s + inflow(t);
        if mode == 1
            r = min(demand(t), min(rmax, avail));
        else
            r = min(rmax, avail);
        end
        rel(t) = r;
        total = total ...
            + price(t) * min(r, demand(t)) ...
            - qpen * max(0, demand(t) - r);
        s = min(cap, avail - r);
    end
    total = total + vterm * s;
end
