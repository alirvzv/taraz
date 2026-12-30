% Exact empty container repositioning (step 1180):
% imports unload full and leave empties where they
% are not wanted, exports need empties where none
% arrive, so which empties sail empty to which
% port in which week, which are held in the yard,
% and where is leasing a box cheaper than moving
% one?  The course set holds vehicle routing,
% inventory rationing and fleet assignment but
% never this opening question of a container line.
% The defining lesson is prepositioning under a
% capped cheap lane: the cheap backhaul lane into
% the peak port carries only 5 boxes a week, so
% the optimum sails it full every week from the
% first week and holds boxes at the peak port
% weeks before the peak, while a planner who only
% balances next week's deficit discovers the peak
% when the cheap lane is already full and pays
% the expensive lane instead -- 7.4% more for the
% same leases.  The lease count itself is fixed
% by arithmetic: demand 137 against supply 114,
% every supplied box used, so 23 leases whatever
% the routing; the whole decision is routing cost.
%
% Model, all data synthetic and stated below.
% supply and demand are port-by-week whole boxes
% (empties becoming available, empties needed for
% export) for 4 ports over 5 weeks; laneCost and
% laneCap are port-by-port (cost of sailing one
% empty, vessel slots per week; diagonal ignored);
% params = [300 15 20 60] is lease, hold, salvage,
% dispose per box.  A box sent in week t arrives
% in week t+1.  Port 3 is the peak port: demand
% 2 3 5 8 38 and no supply at all.  Port 1 holds
% the early surplus, port 2 a late surplus in
% week 4, port 4 a steady trickle.  The cheap
% lane 1->3 costs 40 with cap 5 a week; 4->3
% costs 90 with cap 3; 2->3 costs 260, near the
% 300 lease rate.  Rates are modelling inputs,
% not measured claims.  Loaded routing, vessel
% scheduling, type substitution and demand
% uncertainty belong to later stages and are
% outside the model.
%
% Exact solver: emptyrepo (ext/misc/ext_ie1180.py),
% min-cost flow on the time-expanded port-week
% network.  The guard test certifies the optimum
% independently by a mixed-integer program
% (SciPy/HiGHS: integer lease, carry, move,
% dispose and terminal variables under one balance
% equation per port-week) and on seeded small
% instances, sharing no code with the flow solver.
%
% The optimum costs 13625 with 23 leased, 64 boxes
% sailed empty and none left over: lane 1->3 sails
% its full cap of 5 in each of the four sailing
% weeks (20 boxes prepositioned for the week-5
% peak of 38 at port 3), 4->3 sails 3 a week (12),
% and the expensive 2->3 only 5, because port 2's
% late surplus instead serves ports 1 and 4 in
% week 5 (6 and 5 boxes), freeing their boxes
% earlier.  Never repositioning costs 23050,
% 69.2% above: 69 leases while 46 boxes sit in
% the wrong yards.  Next-week greedy costs 14640,
% 7.4% above, leasing the same 23 but sailing
% 16 boxes on the 260 lane 2->3 in week 4, where
% the optimum sails 5: it saw the peak one week
% out, when the cheap lane had one sailing left.
%
% Scenarios, each re-solved exactly.  Lease rate
% cut to 180: 10350, 34 leased, 41 moved, 11 left
% over -- leasing beats the long routings.  Cheap
% lane cap cut to 3 a week: 14895, still 23
% leased, the missing 8 cheap boxes replaced on
% the expensive lane.  Peak demand surges to 48:
% 16625, 33 leased, same 64 moved -- every lane
% that paid already sails.  Holding rate up to
% 50: 17370, same plan shape, prepositioning
% still pays.  Lane 2->3 cheapened to 120:
% 12230, 47 moved -- the late surplus now sails
% straight to the peak and the early detours
% through ports 1 and 4 mostly vanish.
supply = [50 10 0 0 0; 0 0 0 30 0; ...
          0 0 0 0 0; 12 0 12 0 0];
demand = [6 6 6 6 6; 4 4 4 4 10; ...
          2 3 5 8 38; 5 5 5 5 5];
laneCost = [0 70 40 50; 80 0 260 100; ...
            90 110 0 70; 60 110 90 0];
laneCap = [0 8 5 8; 8 0 20 8; ...
           8 8 0 8; 8 8 3 0];
params = [300 15 20 60];

[cost, leased, moved, leftover, lease, moves] = ...
    emptyrepo(supply, demand, laneCost, laneCap, ...
              params);
fprintf('PARAM ports %d weeks %d supply %d demand %d\n', ...
        size(supply, 1), size(supply, 2), ...
        sum(sum(supply)), sum(sum(demand)));
fprintf('OPT cost %.0f leased %d moved %d leftover %d\n', ...
        cost, leased, moved, leftover);
for p = 1:size(supply, 1)
    fprintf('MOVES %d %s\n', p, ...
            sprintf('%d ', moves(p, :)));
    fprintf('LEASE %d %s\n', p, ...
            sprintf('%d ', lease(p, :)));
end

for mode = 1:2
    [c2, l2, m2, left2] = rule(supply, demand, ...
        laneCost, laneCap, params, mode);
    names = {'nomove', 'greedy'};
    fprintf('HEUR %s cost %.0f leased %d moved %d leftover %d\n', ...
            names{mode}, c2, l2, m2, left2);
end

[c2, l2, m2, left2] = emptyrepo(supply, demand, ...
    laneCost, laneCap, [180 15 20 60]);
fprintf('SCEN lease180 cost %.0f leased %d moved %d leftover %d\n', ...
        c2, l2, m2, left2);
cap2 = laneCap;
cap2(1, 3) = 3;
[c2, l2, m2, left2] = emptyrepo(supply, demand, ...
    laneCost, cap2, params);
fprintf('SCEN capAC3 cost %.0f leased %d moved %d leftover %d\n', ...
        c2, l2, m2, left2);
demand2 = demand;
demand2(3, 5) = 48;
[c2, l2, m2, left2] = emptyrepo(supply, demand2, ...
    laneCost, laneCap, params);
fprintf('SCEN surge48 cost %.0f leased %d moved %d leftover %d\n', ...
        c2, l2, m2, left2);
[c2, l2, m2, left2] = emptyrepo(supply, demand, ...
    laneCost, laneCap, [300 50 20 60]);
fprintf('SCEN hold50 cost %.0f leased %d moved %d leftover %d\n', ...
        c2, l2, m2, left2);
cost2 = laneCost;
cost2(2, 3) = 120;
[c2, l2, m2, left2] = emptyrepo(supply, demand, ...
    cost2, laneCap, params);
fprintf('SCEN laneBC120 cost %.0f leased %d moved %d leftover %d\n', ...
        c2, l2, m2, left2);

function [total, leased, moved, leftover] = rule( ...
        supply, demand, laneCost, laneCap, params, mode)
    % Planner rules from their stated definitions.
    % Mode 1: never reposition; lease every local
    % shortage.  Mode 2: next-week greedy -- after
    % meeting this week's demand, look only at
    % next week's deficit per port (demand minus
    % yard stock minus next supply) and fill it
    % from surplus ports cheapest lane first,
    % keeping a reserve for the sending port's own
    % next-week demand net of its next supply,
    % never sailing a lane that costs at least the
    % lease rate.
    ports = size(supply, 1);
    weeks = size(supply, 2);
    inv = zeros(1, ports);
    arrivals = zeros(weeks, ports);
    leased = 0;
    moved = 0;
    moveCost = 0;
    carryUnits = 0;
    lanes = [];
    for p = 1:ports
        for q = 1:ports
            if p ~= q
                lanes = [lanes; laneCost(p, q) p q];
            end
        end
    end
    lanes = sortrows(lanes, [1 2 3]);
    for t = 1:weeks
        for p = 1:ports
            inv(p) = inv(p) + supply(p, t) ...
                + arrivals(t, p);
            use = min(inv(p), demand(p, t));
            inv(p) = inv(p) - use;
            leased = leased + demand(p, t) - use;
        end
        if t < weeks
            if mode == 2
                deficit = zeros(1, ports);
                reserve = zeros(1, ports);
                for q = 1:ports
                    deficit(q) = max(0, ...
                        demand(q, t + 1) - inv(q) ...
                        - supply(q, t + 1));
                    reserve(q) = max(0, ...
                        demand(q, t + 1) ...
                        - supply(q, t + 1));
                end
                for i = 1:size(lanes, 1)
                    c = lanes(i, 1);
                    p = lanes(i, 2);
                    q = lanes(i, 3);
                    if c >= params(1)
                        continue;
                    end
                    x = min([laneCap(p, q) deficit(q) ...
                             max(0, inv(p) ...
                                 - reserve(p))]);
                    if x > 0
                        inv(p) = inv(p) - x;
                        arrivals(t + 1, q) = ...
                            arrivals(t + 1, q) + x;
                        deficit(q) = deficit(q) - x;
                        moved = moved + x;
                        moveCost = moveCost + x * c;
                    end
                end
            end
            carryUnits = carryUnits + sum(inv);
        end
    end
    leftover = sum(inv);
    total = leased * params(1) + moveCost ...
        + carryUnits * params(2) ...
        - leftover * params(3);
end
