% Minimum latency / traveling repairman (step 1122):
% one technician, ten stopped lines, and every minute
% of waiting billed at the customer's own downtime
% rate -- so which round is cheap?
% The course set holds the traveling salesman tour,
% vehicle routing, dial-a-ride and orienteering, but
% never the objective field service actually pays.
% Its defining lesson is that the cheapest route can
% be the longest drive that finishes last: the
% shortest tour and the nearest-neighbour round clear
% the cheap workshops near the depot first while the
% expensive plant across town bleeds, and they finish
% earliest precisely because they made the costly
% customers wait longest.  Minimum latency is the
% classic weighted-waiting objective (Sahni and
% Gonzalez 1976; Blum et al. 1994).
%
% Model, all data synthetic and stated below.  Depot
% at the origin, speed 1 km/min (60 km/h).  Customers
% 1-4 are the east industrial estate with heavy
% downtime rates, 5-8 light workshops west and north,
% 9-10 medium plants south-east and north-east:
%   cust  at       downtime/min  service min
%   1     (34,10)  20            30
%   2     (38,4)   14            25
%   3     (30,14)  10            20
%   4     (36,-4)  6             20
%   5     (-6,4)   1             15
%   6     (-5,-6)  1             15
%   7     (4,9)    1.5           10
%   8     (-10,-1) 0.8           10
%   9     (16,-10) 3             20
%   10    (20,12)  2.5           15
% The technician starts at time zero, serves everyone
% once, and customer i pays downtime rate times its
% arrival minute; service at earlier stops delays
% everyone still waiting.  The return leg is excluded:
% nobody is waiting on it, so it cannot rank routes.
%
% Exact solver: minlatency (ext/misc/ext_ie1122.py),
% subset dynamic programming that charges each leg to
% the customers still waiting, so the clock is never
% stored.  The guard test certifies the optimum with
% an independent branch-and-bound enumeration that
% carries the explicit clock, and with brute-force
% permutation enumeration on seeded small instances.
%
% The optimum is 5829.71: route 3 1 2 4 9 10 7 5 8 6,
% straight to the east estate in downtime order, the
% light workshops last.  It drives 138.39 km and
% finishes at minute 318.39 -- the longest drive and
% the latest finish of the three rounds below.  Both
% operator rules lose.  The exact shortest closed
% tour (119.80 km, Held-Karp below, traversed in
% whichever direction waits cheaper) costs 7124.38,
% 22.2% over: tour geometry enters the estate from
% the south-east road, so the 20-per-minute plant is
% reached fourth instead of second.  Nearest
% neighbour costs 9706.87, 66.5% over, on only
% 106.65 km with the earliest finish, 286.65: it
% clears all four light workshops first because they
% are close, while the east estate waits an hour and
% a half.  Minimising kilometres or makespan is
% minimising the wrong bill.
%
% Scenarios, each re-solved exactly.  The light
% workshops' downtime rates rise eightfold (a shared
% contract penalty): 10369.16 and the route flips
% west first, 6 8 5 7 before the estate.  Customer
% 1's rate falls from 20 to 2 (its line partly
% restarted): 4419.59 and customer 1 is served last
% of all, because its 30-minute repair would delay
% everyone else.  East rates halved: 3908.15, and
% customer 10 is now worth stopping at on the way
% out.  Speed doubled (motorway): 4288.10, same
% route -- faster travel shrinks the bill but does
% not reorder it here.
coords = [0 0; 34 10; 38 4; 30 14; 36 -4; -6 4; ...
          -5 -6; 4 9; -10 -1; 16 -10; 20 12];
weights = [20 14 10 6 1 1 1.5 0.8 3 2.5];
service = [30 25 20 20 15 15 10 10 20 15];
params = [1];

fprintf('PARAM customers %d speed %d\n', ...
        length(weights), params(1));
[route, arrivals, total, info] = minlatency( ...
    coords, weights, service, params);
fprintf(['OPT total %.2f travel %.2f finish %.2f ' ...
         'route %s\n'], total, info(2), info(3), ...
        sprintf('%d ', route));
fprintf('ARR %s\n', sprintf('%.1f ', arrivals));

tsp = tspRoute(coords);
[tt, ttr, tfin] = evalRoute(tsp, coords, weights, ...
                            service, params);
[rt, rtr, rfin] = evalRoute(fliplr(tsp), coords, ...
                            weights, service, params);
if rt < tt
    tsp = fliplr(tsp);
    tt = rt;
    ttr = rtr;
    tfin = rfin;
end
closed = ttr + sqrt(sum(coords(tsp(end) + 1, :) .^ 2));
fprintf(['HEUR tsp total %.2f gap %.1f closed %.2f ' ...
         'finish %.2f route %s\n'], tt, ...
        100 * (tt - total) / total, closed, tfin, ...
        sprintf('%d ', tsp));

nn = nnRoute(coords);
[nt, ntr, nfin] = evalRoute(nn, coords, weights, ...
                            service, params);
fprintf(['HEUR nn total %.2f gap %.1f travel %.2f ' ...
         'finish %.2f route %s\n'], nt, ...
        100 * (nt - total) / total, ntr, nfin, ...
        sprintf('%d ', nn));

w2 = weights;
w2(5:8) = w2(5:8) * 8;
[ro, ar, tt2, inf2] = minlatency(coords, w2, service, ...
                                 params);
fprintf('SCEN lights8 total %.2f route %s\n', tt2, ...
        sprintf('%d ', ro));
w2 = weights;
w2(1) = 2;
[ro, ar, tt2, inf2] = minlatency(coords, w2, service, ...
                                 params);
fprintf('SCEN cust1drop total %.2f route %s\n', tt2, ...
        sprintf('%d ', ro));
w2 = weights;
w2(1:4) = w2(1:4) / 2;
[ro, ar, tt2, inf2] = minlatency(coords, w2, service, ...
                                 params);
fprintf('SCEN easthalf total %.2f route %s\n', tt2, ...
        sprintf('%d ', ro));
[ro, ar, tt2, inf2] = minlatency(coords, weights, ...
                                 service, [2]);
fprintf('SCEN speed2 total %.2f route %s\n', tt2, ...
        sprintf('%d ', ro));

function [total, travel, finish] = evalRoute( ...
        route, coords, weights, service, params)
    speed = params(1);
    clock = 0;
    prev = 1;
    total = 0;
    travel = 0;
    for k = 1:length(route)
        j = route(k);
        leg = sqrt(sum((coords(prev, :) ...
                        - coords(j + 1, :)) .^ 2));
        travel = travel + leg;
        clock = clock + leg / speed;
        total = total + weights(j) * clock;
        clock = clock + service(j);
        prev = j + 1;
    end
    finish = clock;
end

function route = nnRoute(coords)
    n = size(coords, 1) - 1;
    left = ones(1, n);
    route = zeros(1, n);
    prev = 1;
    for k = 1:n
        best = inf;
        bj = 0;
        for j = 1:n
            if left(j) == 1
                d = sqrt(sum((coords(prev, :) ...
                              - coords(j + 1, :)) ...
                             .^ 2));
                if d < best
                    best = d;
                    bj = j;
                end
            end
        end
        route(k) = bj;
        left(bj) = 0;
        prev = bj + 1;
    end
end

function route = tspRoute(coords)
    % Exact shortest closed tour, Held-Karp over
    % subsets; route is the customer order.
    n = size(coords, 1) - 1;
    nmask = 2 ^ n;
    D = zeros(n + 1, n + 1);
    for i = 1:n + 1
        for j = 1:n + 1
            D(i, j) = sqrt(sum((coords(i, :) ...
                                - coords(j, :)) .^ 2));
        end
    end
    inmask = zeros(nmask, n);
    for mask = 0:nmask - 1
        for j = 1:n
            inmask(mask + 1, j) = bitget(mask, j);
        end
    end
    dp = ones(nmask, n) * inf;
    par = zeros(nmask, n);
    for j = 1:n
        dp(2 ^ (j - 1) + 1, j) = D(1, j + 1);
    end
    for mask = 1:nmask - 1
        for last = 1:n
            if inmask(mask + 1, last) == 0
                continue;
            end
            base = dp(mask + 1, last);
            if isinf(base)
                continue;
            end
            for j = 1:n
                if inmask(mask + 1, j) == 1
                    continue;
                end
                nm = mask + 2 ^ (j - 1);
                cand = base + D(last + 1, j + 1);
                if cand < dp(nm + 1, j)
                    dp(nm + 1, j) = cand;
                    par(nm + 1, j) = last;
                end
            end
        end
    end
    full = nmask - 1;
    best = inf;
    last = 0;
    for j = 1:n
        cand = dp(full + 1, j) + D(j + 1, 1);
        if cand < best
            best = cand;
            last = j;
        end
    end
    route = zeros(1, n);
    mask = full;
    for k = n:-1:1
        route(k) = last;
        prev = par(mask + 1, last);
        mask = mask - 2 ^ (last - 1);
        last = prev;
    end
end
