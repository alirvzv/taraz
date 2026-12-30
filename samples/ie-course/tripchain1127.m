% Transit vehicle scheduling (step 1127): twelve
% morning trips are promised by the timetable; how few
% buses can work them all, and which trip follows which?
% The course set holds vehicle routing, fleet assignment
% and gate assignment, but never this depot question.
% Its defining lesson is that fleet size is a matching,
% not a dispatch order: every link chaining one trip to
% the next deletes one vehicle, so the minimum fleet is
% the trips minus the largest set of feasible links --
% while the dispatcher rules, first free bus and nearest
% free bus, strand buses at the wrong terminal and pay
% for a whole extra vehicle and driver all morning to
% save a few deadhead minutes.
%
% Model, all data synthetic and stated below.  Minutes
% from 06:00, terminals in km: A centre (0,0), B east
% (6,0), C west (-6,0), D north (0,6), E south (0,-6),
% F north-east (6,6), G south-west (-6,-6), H south-east
% (6,-6).  Deadhead speed 0.5 km/min (30 km/h), layover
% buffer 5 min: a bus finishing trip i may work trip j
% next when it can deadhead from i's end terminal to
% j's start terminal and still keep the buffer.  Every
% trip is worked once; pull-out and pull-in are excluded
% because they cannot rank chainings of equal fleet.
%   trip  start  end   from -> to
%   1     0      40    A -> F
%   2     50     80    F -> G
%   3     70     110   A -> B
%   4     80     120   C -> G
%   5     95     125   B -> A
%   6     95     135   D -> A
%   7     130    165   G -> A
%   8     135    180   C -> E
%   9     145    185   A -> G
%   10    145    185   H -> D
%   11    160    190   B -> G
%   12    170    205   A -> G
%
% Exact solver: tripchain (ext/misc/ext_ie1127.py),
% minimum path cover as a minimum-cost maximum-
% cardinality bipartite matching, lexicographic in
% fleet then deadhead.  The guard test certifies the
% optimum with an independent Hungarian assignment and
% with brute-force matching enumeration on seeded
% small instances.
%
% The optimum is 5 buses and 36.00 deadhead minutes:
% chains 1-2-8, 3-10, 4-7-12, 5-9, 6-11.  Five is also
% the concurrency bound -- five trips are on the road
% together at the peak -- so no chaining can do better,
% and this one attains it.  Both dispatcher rules lose.
% First free bus, in timetable order, needs 7 buses and
% 38.83 deadhead minutes: it spends the bus off trip 2
% on trip 7, which the bus off trip 4 could have worked
% from the same terminal, and trips 8 and 10 then each
% demand a bus of their own.  Nearest free bus needs 6
% buses on only 24.00 deadhead minutes: it saves twelve
% deadhead minutes and pays a sixth vehicle and driver
% for the whole peak.  Deadhead is the tie-break, never
% the objective.
%
% Scenarios, each re-solved exactly.  Layover buffer
% doubled to 10 min (recovery time): 6 buses, 12.00
% deadhead -- the buffer breaks the tight 7-12 turn and
% reliability is bought with a vehicle.  Deadhead speed
% halved to 0.25 (congestion): still 5 buses, but 72.00
% deadhead minutes and trips 9 and 11 swap buses.
% An extra peak trip 13, 100-140 A -> H, is promised:
% 6 buses, 12.00 deadhead, the new trip chaining into
% trip 10.  Deadhead speed doubled to 1.0: 5 buses and
% 14.49 deadhead minutes, and now even the dispatcher
% rules attain five -- the matching only bites when
% terminals are far enough apart to strand a bus.
trips = [0 40 0 0 6 6; 50 80 6 6 -6 -6; ...
         70 110 0 0 6 0; 80 120 -6 0 -6 -6; ...
         95 125 6 0 0 0; 95 135 0 6 0 0; ...
         130 165 -6 -6 0 0; 135 180 -6 0 0 -6; ...
         145 185 0 0 -6 -6; 145 185 6 -6 0 6; ...
         160 190 6 0 -6 -6; 170 205 0 0 -6 -6];
params = [0.5 5];

fprintf('PARAM trips %d speed %.2f buffer %d\n', ...
        size(trips, 1), params(1), params(2));
[succ, fleet, dh, info] = tripchain(trips, params);
fprintf('OPT fleet %d deadhead %.2f links %d\n', ...
        fleet, dh, info(2));
fprintf('SUCC %s\n', sprintf('%d ', succ));
pred = zeros(1, size(trips, 1));
for i = 1:size(trips, 1)
    if succ(i) > 0
        pred(succ(i)) = i;
    end
end
for i = 1:size(trips, 1)
    if pred(i) == 0
        chain = i;
        k = i;
        while succ(k) > 0
            k = succ(k);
            chain = [chain k];
        end
        fprintf('CHAIN %s\n', sprintf('%d ', chain));
    end
end

[ff, fd] = dispatch(trips, params, 1);
fprintf('HEUR first fleet %d deadhead %.2f\n', ff, fd);
[nf, nd] = dispatch(trips, params, 2);
fprintf('HEUR nearest fleet %d deadhead %.2f\n', nf, nd);

[s2, f2, d2] = tripchain(trips, [0.5 10]);
fprintf('SCEN buffer10 fleet %d deadhead %.2f succ %s\n', ...
        f2, d2, sprintf('%d ', s2));
[s2, f2, d2] = tripchain(trips, [0.25 5]);
fprintf('SCEN slow fleet %d deadhead %.2f succ %s\n', ...
        f2, d2, sprintf('%d ', s2));
trips13 = [trips; 100 140 0 0 6 -6];
[s2, f2, d2] = tripchain(trips13, params);
fprintf('SCEN extra fleet %d deadhead %.2f succ %s\n', ...
        f2, d2, sprintf('%d ', s2));
[s2, f2, d2] = tripchain(trips, [1 5]);
fprintf('SCEN fast fleet %d deadhead %.2f succ %s\n', ...
        f2, d2, sprintf('%d ', s2));

function [fleet, deadhead] = dispatch(trips, params, mode)
    % Dispatcher rules in timetable order (start, then
    % trip number): mode 1 sends the first free bus that
    % can reach the trip, mode 2 the nearest such bus.
    n = size(trips, 1);
    speed = params(1);
    buffer = params(2);
    order = 1:n;
    for a = 1:n
        for b = a + 1:n
            if trips(order(b), 1) < trips(order(a), 1)
                tmp = order(a);
                order(a) = order(b);
                order(b) = tmp;
            end
        end
    end
    last = zeros(1, n);
    fleet = 0;
    deadhead = 0;
    for k = 1:n
        i = order(k);
        best = 0;
        bestDh = inf;
        for v = 1:fleet
            j = last(v);
            d = sqrt((trips(j, 5) - trips(i, 3)) ^ 2 ...
                     + (trips(j, 6) - trips(i, 4)) ^ 2) ...
                / speed;
            if trips(j, 2) + d + buffer <= trips(i, 1)
                if mode == 1 && best == 0
                    best = v;
                    bestDh = d;
                elseif mode == 2 && d < bestDh
                    best = v;
                    bestDh = d;
                end
            end
        end
        if best == 0
            fleet = fleet + 1;
            last(fleet) = i;
        else
            deadhead = deadhead + bestDh;
            last(best) = i;
        end
    end
end
