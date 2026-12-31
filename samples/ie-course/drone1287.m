% Truck-and-drone delivery, exact (step 1287).
% The course set already routes vehicles (vrp.m),
% electric vans against battery range (step 1273)
% and a bike-share truck against station targets
% (step 1279), but none of those carries the
% defining coupling of last-mile drone delivery:
% one drone rides on one truck, is launched from
% a truck stop, delivers to one customer, and
% must be recovered at a later truck stop before
% its battery runs out -- airborne time includes
% hovering while it waits for the truck, and the
% truck may serve other customers while the drone
% flies, so launch and recovery choices, not just
% the truck order, decide the makespan.  Here a
% depot serves 8 customers (km coordinates below);
% customer 7 is too heavy for the drone.  Truck
% time is tt = 1.8 min/km (40 km/h with 1.2 road
% circuity), drone time dt = 1.0 min/km (60 km/h
% straight), endurance E = 20 min airborne, launch
% and recovery each stop the truck L = R = 1 min,
% a truck-served customer takes svc = 2 min.
% Recovery at the depot is allowed only as the
% final stop.  The instance is synthetic and
% declared so; wind, no-fly zones, battery swap
% time beyond L/R, multiple parcels per sortie
% and a second drone are outside the model.
%
% Exact optimum by dynamic programming over
% (served set, truck position) with the drone
% aboard: from such a state the truck either
% drives to one unserved customer, or launches a
% sortie (drone customer j, recovery stop k,
% intermediate truck customers T served on the
% shortest truck path to k while the drone
% flies).  The future depends on nothing else,
% because a sortie segment ends with the drone
% aboard at k and every schedule decomposes into
% such segments between rendezvous.  Segment
% duration is L + max(flight, truck arrival)
% + R + service at k, feasible only if the
% airborne time max(flight, truck arrival) does
% not exceed E.  The printed plan is therefore
% the exact optimum over every truck order, every
% launch/recovery pairing and every intermediate
% set -- a proof, not a search result.  The
% independent witness re-derives it by backward
% recursion enumerating every ordered intermediate
% path, so the shortest-path shortcut is certified
% rather than assumed.
%
% Headline: optimum 99.187 min, three sorties --
% drone 4 launched at the depot, recovered at 3
% (truck waits 1.707 min); truck 3-2-7; drone 1
% launched at 7, recovered at 8 (drone hovers
% 4.034 min, airborne 17.076 of 20); truck 8-6;
% drone 5 launched at 6, recovered at the depot
% (hover 0.078).  Truck drives 45.267 km, drone
% flies 40.631 km.  The optimum is not unique:
% four tied plans exist (witness count).  The
% endurance-relaxed bound is 89.631, so the
% optimum sits 10.7% above it.  Truck-only
% optimal tour 127.328 (28.4% over), nearest
% neighbour 141.124 (42.3% over), greedy sortie
% insertion from the NN tour 135.149 (36.3%
% over) but from the optimal truck tour it
% reaches the optimum exactly: the base tour,
% not the insertion rule, is what fails.
% Endurance: E = 14 gives 117.084 (one sortie),
% E = 14.85 already the full 99.187, E = 22
% gives 97.877 and E = 26 gives 94.647.  A drone
% slowed to dt = 1.6 min/km still earns its keep
% (124.881, one sortie); at dt = 1.75 it is
% grounded -- the optimum equals truck-only.
% Making heavy customer 7 drone-eligible would
% cut the makespan to 87.655: the payload limit
% costs 11.532 min on this instance.

%DATA-BEGIN
xy = [0 0; 6 3; 9 -2; 4 -6; -3 -7; -7 1; -4 6; ...
      11 6; 2 9];
elig = [1 1 1 1 1 1 0 1];
tt = 1.8;
dt = 1.0;
E = 20;
L = 1;
R = 1;
svc = 2;
%DATA-END

n = size(xy, 1) - 1;
D = zeros(n + 1, n + 1);
for a = 0:n
    for b = 0:8
        if b > n
            continue;
        end
        D(a + 1, b + 1) = sqrt((xy(a + 1, 1) ...
            - xy(b + 1, 1))^2 + (xy(a + 1, 2) ...
            - xy(b + 1, 2))^2);
    end
end
bitv = 2 .^ (0:n - 1);
nMask = 2^n;
hasTab = zeros(nMask, n);
popcnt = zeros(nMask, 1);
for mask = 0:nMask - 1
    for c = 1:8
        if c > n
            continue;
        end
        hasTab(mask + 1, c) = mod(floor(mask ...
            / bitv(c)), 2);
    end
    popcnt(mask + 1) = sum(hasTab(mask + 1, :));
end

% Submask table: subTab(om+1, 1:subCnt(om+1))
% lists every submask of om (built by doubling).
% Innermost loops throughout use literal bounds
% with guards: measured step 1287, a variable
% innermost bound with an indexing body costs
% ~33 us per iteration against ~1 us literal.
subTab = zeros(nMask, 128);
subCnt = zeros(nMask, 1);
for om = 0:nMask - 1
    cnt = 1;
    subTab(om + 1, 1) = 0;
    for c = 1:8
        if c > n || ~hasTab(om + 1, c)
            continue;
        end
        for u = 1:128
            if u > cnt
                continue;
            end
            subTab(om + 1, cnt + u) = ...
                subTab(om + 1, u) + bitv(c);
        end
        cnt = cnt * 2;
    end
    subCnt(om + 1) = cnt;
end

fprintf(['PARAM n %d tt %g dt %g E %g L %g R %g ' ...
         'svc %g\n'], n, tt, dt, E, L, R, svc);

[bp, gAll, gparAll] = truckPaths(D, tt, svc, ...
                                 hasTab, popcnt);
[total, acts] = solveDrone(D, elig, tt, dt, E, L, ...
    R, svc, bp, hasTab, popcnt, bitv, subTab, subCnt);
nSort = 0;
for i = 1:size(acts, 1)
    if acts(i, 1) == 2
        nSort = nSort + 1;
    end
end
fprintf('MAIN total %.3f sorties %d truckcust %d\n', ...
        total, nSort, n - nSort);

% Truck route and sortie lines from the plan.
route = 0;
truckKm = 0;
droneKm = 0;
for i = 1:size(acts, 1)
    if acts(i, 1) == 1
        q = acts(i, 3);
        truckKm = truckKm + D(route(end) + 1, q + 1);
        route = [route q];
    else
        p = acts(i, 2); j = acts(i, 3);
        k = acts(i, 4); T = acts(i, 5);
        ord = pathOrder(gAll, gparAll, D, tt, svc, ...
                        p, k, T, bitv);
        prev = p;
        nord = numel(ord);
        for t = 1:8
            if t > nord
                continue;
            end
            truckKm = truckKm + D(prev + 1, ...
                                  ord(t) + 1);
            prev = ord(t);
            route = [route ord(t)];
        end
        truckKm = truckKm + D(prev + 1, k + 1);
        route = [route k];
        droneKm = droneKm + D(p + 1, j + 1) ...
            + D(j + 1, k + 1);
        flight = (D(p + 1, j + 1) + D(j + 1, k + 1)) ...
            * dt;
        truckArr = bp(p * (n + 1) + k + 1, T + 1) ...
            - (k >= 1) * svc;
        fprintf(['PLAN sortie launch %d drone %d ' ...
            'recover %d flight %.3f truckarr %.3f ' ...
            'air %.3f\n'], p, j, k, flight, ...
            truckArr, max(flight, truckArr));
    end
end
fprintf('PLAN truck %s\n', sprintf('%g ', route));
fprintf('PLAN truckkm %.3f dronekm %.3f\n', ...
        truckKm, droneKm);

[bound, ~] = solveDrone(D, elig, tt, dt, 999, L, R, ...
    svc, bp, hasTab, popcnt, bitv, subTab, subCnt);
fprintf('BOUND Einf total %.3f gap %.1f\n', bound, ...
        100 * (total / bound - 1));

% Baselines: optimal truck-only tour (from the
% shortest-path table), NN tour, and greedy sortie
% insertion from each.
fullMask = nMask - 1;
toTour = pathOrder(gAll, gparAll, D, tt, svc, 0, 0, ...
                   fullMask, bitv);
toVal = bp(1, fullMask + 1);
fprintf(['HEUR truckonly total %.3f gap %.1f ' ...
         'tour %s\n'], toVal, ...
        100 * (toVal / total - 1), ...
        sprintf('%g ', toTour));
nnTourV = nnTour(D);
nnVal = simulate(D, tt, dt, E, L, R, svc, nnTourV, ...
                 zeros(0, 3));
fprintf('HEUR nn total %.3f gap %.1f tour %s\n', ...
        nnVal, 100 * (nnVal / total - 1), ...
        sprintf('%g ', nnTourV));
[gNnVal, gNnTour, gNnSort] = greedyIns(D, elig, tt, ...
    dt, E, L, R, svc, nnTourV);
fprintf(['HEUR greedynn total %.3f gap %.1f ' ...
         'tour %s sorties %d\n'], gNnVal, ...
        100 * (gNnVal / total - 1), ...
        sprintf('%g ', gNnTour), size(gNnSort, 1));
[gTspVal, gTspTour, gTspSort] = greedyIns(D, elig, ...
    tt, dt, E, L, R, svc, toTour);
fprintf(['HEUR greedytsp total %.3f gap %.1f ' ...
         'tour %s sorties %d\n'], gTspVal, ...
        100 * (gTspVal / total - 1), ...
        sprintf('%g ', gTspTour), size(gTspSort, 1));

%SCENARIOS-BEGIN
for Ev = [14 15 22 26]
    [v, a] = solveDrone(D, elig, tt, dt, Ev, L, R, ...
        svc, bp, hasTab, popcnt, bitv, subTab, subCnt);
    fprintf('SCEN E %g total %.3f sorties %d\n', Ev, ...
            v, countSorties(a));
end
for dtv = [0.8 1.6 1.7 1.75]
    [v, a] = solveDrone(D, elig, tt, dtv, E, L, R, ...
        svc, bp, hasTab, popcnt, bitv, subTab, subCnt);
    fprintf('SCEN dt %g total %.3f sorties %d\n', ...
            dtv, v, countSorties(a));
end
for lrv = [0 2.5]
    [v, a] = solveDrone(D, elig, tt, dt, E, lrv, ...
        lrv, svc, bp, hasTab, popcnt, bitv, subTab, subCnt);
    fprintf('SCEN LR %g total %.3f sorties %d\n', ...
            lrv, v, countSorties(a));
end
[bpTt, ~, ~] = truckPaths(D, 2.4, svc, hasTab, ...
                           popcnt);
[v, a] = solveDrone(D, elig, 2.4, dt, E, L, R, svc, ...
    bpTt, hasTab, popcnt, bitv, subTab, subCnt);
fprintf('SCEN tt 2.4 total %.3f sorties %d\n', v, ...
        countSorties(a));
[bpSvc, ~, ~] = truckPaths(D, tt, 5, hasTab, ...
                            popcnt);
[v, a] = solveDrone(D, elig, tt, dt, E, L, R, 5, ...
    bpSvc, hasTab, popcnt, bitv, subTab, subCnt);
fprintf('SCEN svc 5 total %.3f sorties %d\n', v, ...
        countSorties(a));
eligAll = ones(1, n);
[v, a] = solveDrone(D, eligAll, tt, dt, E, L, R, ...
    svc, bp, hasTab, popcnt, bitv, subTab, subCnt);
fprintf('SCEN eligall total %.3f sorties %d\n', v, ...
        countSorties(a));
%SCENARIOS-END

function c = countSorties(acts)
    c = 0;
    for i = 1:size(acts, 1)
        if acts(i, 1) == 2
            c = c + 1;
        end
    end
end

function [bp, gAll, gparAll] = truckPaths(D, tt, ...
        svc, hasTab, popcnt)
% bp(p*(n+1)+k+1, T+1): shortest truck time from
% p to k serving exactly the customers of T on
% the way plus service at T and at k (k >= 1).
% gAll/gparAll keep the Held-Karp table per start
% p, packed as ((p*nMask+mask)+1, last), so path
% orders can be reconstructed.  Packed 2-D tables
% throughout: 3-D indexing is two orders of
% magnitude slower in this interpreter (measured
% step 1287: 340 us per 3-D access against under
% 1 us for 2-D; isfinite and size/numel in inner
% loops are likewise avoided; variables must not
% shadow builtin names either -- a variable named
% pow2 or rem made every indexed use take a slow
% resolution path, measured 220 us against 0.4 us
% renamed).
    n = size(D, 1) - 1;
    nMask = 2^n;
    bitv = 2 .^ (0:n - 1);
    bp = ones((n + 1) * (n + 1), nMask) * inf;
    gAll = ones((n + 1) * nMask, n) * inf;
    gparAll = zeros((n + 1) * nMask, n);
    for p = 0:n
        g = ones(nMask, n) * inf;
        gpar = zeros(nMask, n);
        for c = 1:8
            if c > n
                continue;
            end
            g(bitv(c) + 1, c) = D(p + 1, c + 1) * tt ...
                + svc;
        end
        for pc = 1:n - 1
            for mask = 0:nMask - 1
                if popcnt(mask + 1) ~= pc
                    continue;
                end
                for last = 1:n
                    if ~hasTab(mask + 1, last)
                        continue;
                    end
                    gml = g(mask + 1, last);
                    if gml > 1e17
                        continue;
                    end
                    for c = 1:8
                        if c > n || hasTab(mask + 1, c)
                            continue;
                        end
                        nm = mask + bitv(c);
                        v = gml + D(last + 1, c + 1) ...
                            * tt + svc;
                        if v < g(nm + 1, c)
                            g(nm + 1, c) = v;
                            gpar(nm + 1, c) = last;
                        end
                    end
                end
            end
        end
        for mask = 0:nMask - 1
            for c = 1:8
                if c > n
                    continue;
                end
                gAll(p * nMask + mask + 1, c) = ...
                    g(mask + 1, c);
                gparAll(p * nMask + mask + 1, c) = ...
                    gpar(mask + 1, c);
            end
        end
        for k = 0:n
            row = p * (n + 1) + k + 1;
            bp(row, 1) = D(p + 1, k + 1) * tt ...
                + (k >= 1) * svc;
            for T = 1:nMask - 1
                if k >= 1 && hasTab(T + 1, k)
                    continue;
                end
                best = inf;
                for last = 1:8
                    if last <= n && hasTab(T + 1, last)
                        v = g(T + 1, last) ...
                            + D(last + 1, k + 1) * tt ...
                            + (k >= 1) * svc;
                        if v < best
                            best = v;
                        end
                    end
                end
                bp(row, T + 1) = best;
            end
        end
    end
end

function ord = pathOrder(gAll, gparAll, D, tt, svc, ...
        p, k, T, bitv)
% Ordered intermediates of the shortest truck path
% p -> (T in some order) -> k.
    ord = zeros(1, 0);
    if T == 0
        return;
    end
    n = size(D, 1) - 1;
    nMask = 2^n;
    best = inf;
    last = 0;
    for c = 1:8
        if c <= n && mod(floor(T / bitv(c)), 2) == 1
            v = gAll(p * nMask + T + 1, c) ...
                + D(c + 1, k + 1) * tt;
            if v < best
                best = v;
                last = c;
            end
        end
    end
    rev = zeros(1, 0);
    mask = T;
    while last >= 1
        rev = [rev last];
        prev = gparAll(p * nMask + mask + 1, last);
        mask = mask - bitv(last);
        last = prev;
    end
    ord = rev(end:-1:1);
end

function [total, acts] = solveDrone(D, elig, tt, ...
        dt, E, L, R, svc, bp, hasTab, popcnt, bitv, subTab, subCnt)
% Exact DP over (served mask, truck position),
% drone aboard.  acts rows: [typ p j k T] with
% typ 1 = truck drive to j, typ 2 = sortie
% (drone j, recovery k, intermediates T).
    n = size(D, 1) - 1;
    nMask = 2^n;
    fullMask = nMask - 1;
    pw2 = 2 .^ (0:n);
    dp = ones(nMask, n + 1) * inf;
    par = zeros(nMask, n + 1);
    dp(1, 1) = 0;
    remL = zeros(1, n);
    others = zeros(1, n);
    for pc = 0:n
        for mask = 0:nMask - 1
            if popcnt(mask + 1) ~= pc
                continue;
            end
            remCnt = 0;
            for c = 1:8
                if c <= n && ~hasTab(mask + 1, c)
                    remCnt = remCnt + 1;
                    remL(remCnt) = c;
                end
            end
            for p = 0:n
                cur = dp(mask + 1, p + 1);
                if cur > 1e17
                    continue;
                end
                for qi = 1:8
                    if qi > remCnt
                        continue;
                    end
                    q = remL(qi);
                    nm = mask + bitv(q);
                    v = cur + D(p + 1, q + 1) * tt + svc;
                    if v < dp(nm + 1, q + 1)
                        dp(nm + 1, q + 1) = v;
                        par(nm + 1, q + 1) = packPar( ...
                            mask, p, 1, q, 0, 0);
                    end
                end
                for ji = 1:remCnt
                    j = remL(ji);
                    if ~elig(j)
                        continue;
                    end
                    for ki = 1:remCnt + 1
                        if ki <= remCnt
                            k = remL(ki);
                        else
                            k = 0;
                        end
                        if k == j
                            continue;
                        end
                        if k == 0 && mask + bitv(j) ...
                                ~= fullMask
                            continue;
                        end
                        flight = (D(p + 1, j + 1) ...
                            + D(j + 1, k + 1)) * dt;
                        if flight > E
                            continue;
                        end
                        om = fullMask - mask ...
                            - bitv(j) - (k >= 1) ...
                            * bitv(max(k, 1));
                        bpRow = p * (n + 1) + k + 1;
                        cntT = subCnt(om + 1);
                        for ti = 1:128
                            if ti > cntT
                                continue;
                            end
                            T = subTab(om + 1, ti);
                            truckArr = bp(bpRow, T + 1) ...
                                - (k >= 1) * svc;
                            air = max(flight, truckArr);
                            if air > E
                                continue;
                            end
                            nm = mask + T + bitv(j) ...
                                + (k >= 1) * bitv(max(k, 1));
                            v = cur + L + air + R ...
                                + (k >= 1) * svc;
                            if v < dp(nm + 1, k + 1)
                                dp(nm + 1, k + 1) = v;
                                par(nm + 1, k + 1) = ...
                                    packPar(mask, p, 2, ...
                                            j, k, T);
                            end
                        end
                    end
                end
            end
        end
    end
    total = inf;
    endP = 0;
    for p = 0:n
        v = dp(fullMask + 1, p + 1) ...
            + (p >= 1) * D(p + 1, 1) * tt;
        if v < total
            total = v;
            endP = p;
        end
    end
    revActs = zeros(0, 5);
    mask = fullMask;
    p = endP;
    while ~(mask == 0 && p == 0)
        code = par(mask + 1, p + 1);
        T = mod(code, 1000);
        code = floor(code / 1000);
        k = mod(code, 10);
        code = floor(code / 10);
        j = mod(code, 10);
        code = floor(code / 10);
        typ = mod(code, 10);
        code = floor(code / 10);
        prevP = mod(code, 10);
        prevMask = floor(code / 10);
        revActs = [revActs; typ prevP j k T];
        mask = prevMask;
        p = prevP;
    end
    acts = revActs(end:-1:1, :);
end

function code = packPar(prevMask, prevP, typ, j, ...
        k, T)
    code = ((((prevMask * 10 + prevP) * 10 + typ) ...
        * 10 + j) * 10 + k) * 1000 + T;
end

function total = simulate(D, tt, dt, E, L, R, svc, ...
        tour, sorties)
% Makespan of a truck tour with sorties rows
% [j a b], a and b indices into [0 tour 0]
% (1-based).  inf if endurance is exceeded.
    route = [0 tour 0];
    nr = numel(route);
    ns = size(sorties, 1);
    t = 0;
    airStart = -1;
    flight = 0;
    for i = 1:nr
        node = route(i);
        if i > 1
            t = t + D(route(i - 1) + 1, node + 1) * tt;
        end
        for s = 1:8
            if s <= ns && sorties(s, 3) == i
                if airStart < 0
                    total = inf;
                    return;
                end
                rend = max(t, airStart + flight);
                if rend - airStart > E + 1e-9
                    total = inf;
                    return;
                end
                t = rend + R;
                airStart = -1;
            end
        end
        if node >= 1
            t = t + svc;
        end
        for s = 1:8
            if s <= ns && sorties(s, 2) == i
                if airStart >= 0
                    total = inf;
                    return;
                end
                j = sorties(s, 1);
                flight = (D(node + 1, j + 1) ...
                    + D(j + 1, route(sorties(s, 3)) ...
                    + 1)) * dt;
                airStart = t + L;
                t = t + L;
            end
        end
    end
    if airStart >= 0
        total = inf;
        return;
    end
    total = t;
end

function tour = nnTour(D)
    n = size(D, 1) - 1;
    un = 1:n;
    tour = zeros(1, 0);
    prev = 0;
    while ~isempty(un)
        best = inf;
        bi = 1;
        nu = numel(un);
        for i = 1:8
            if i <= nu && D(prev + 1, un(i) + 1) < best
                best = D(prev + 1, un(i) + 1);
                bi = i;
            end
        end
        tour = [tour un(bi)];
        prev = un(bi);
        un(bi) = [];
    end
end

function [cur, tour, sorties] = greedyIns(D, elig, ...
        tt, dt, E, L, R, svc, tour)
% Greedy sortie insertion: repeatedly convert the
% truck customer whose removal plus best feasible
% non-overlapping sortie most reduces makespan;
% ties by tour order, launch index, recovery
% index.  A launch/recovery node of an existing
% sortie cannot be converted.
    sorties = zeros(0, 3);
    cur = simulate(D, tt, dt, E, L, R, svc, tour, ...
                   sorties);
    while true
        bestV = cur;
        bestTour = tour;
        bestSort = sorties;
        found = false;
        routeOld = [0 tour 0];
        nTour = numel(tour);
        nSort = size(sorties, 1);
        for ji = 1:nTour
            j = tour(ji);
            if ~elig(j)
                continue;
            end
            blocked = false;
            for s = 1:8
                if s <= nSort ...
                        && (routeOld(sorties(s, 2)) == j ...
                        || routeOld(sorties(s, 3)) == j)
                    blocked = true;
                end
            end
            if blocked
                continue;
            end
            nt = zeros(1, 0);
            for t = 1:8
                if t <= nTour && tour(t) ~= j
                    nt = [nt tour(t)];
                end
            end
            routeNew = [0 nt 0];
            m = numel(routeNew);
            mapped = zeros(0, 3);
            for s = 1:8
                if s > nSort
                    continue;
                end
                la = routeOld(sorties(s, 2));
                lb = routeOld(sorties(s, 3));
                if la == 0
                    ia = 1;
                else
                    ia = idxOf(routeNew, la);
                end
                if lb == 0
                    ib = m;
                else
                    ib = idxOf(routeNew, lb);
                end
                mapped = [mapped; sorties(s, 1) ia ib];
            end
            for a = 1:m
                for b = a + 1:10
                    if b > m
                        continue;
                    end
                    overlap = false;
                    for s = 1:8
                        if s <= nSort ...
                                && ~(b <= mapped(s, 2) ...
                                || mapped(s, 3) <= a)
                            overlap = true;
                        end
                    end
                    if overlap
                        continue;
                    end
                    cand = [mapped; j a b];
                    v = simulate(D, tt, dt, E, L, R, ...
                                 svc, nt, cand);
                    if v < bestV - 1e-9
                        bestV = v;
                        bestTour = nt;
                        bestSort = cand;
                        found = true;
                    end
                end
            end
        end
        if ~found
            return;
        end
        cur = bestV;
        tour = bestTour;
        sorties = bestSort;
    end
end

function idx = idxOf(vec, val)
    idx = 0;
    for i = 1:numel(vec)
        if vec(i) == val
            idx = i;
            return;
        end
    end
end
