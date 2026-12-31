% Electric vehicle routing with battery-swap
% stations (step 1273).  The course set already
% routes conventional vehicles (vrp.m), vehicles
% against time windows (vrptw.m) and a truck
% with a flying sidekick drone (step 1069), but
% none of those carries the defining constraint
% of the electric fleet: the vehicle itself runs
% out of energy, so a route is feasible only
% segment by segment between charges, and where
% the vehicle recharges is part of the route,
% not an afterthought.  Here eight customers
% east and west of a depot are served by at most
% two electric vans of capacity 14 (total demand
% 27, so capacity binds), range 34 km on a full
% battery, speed 0.5 km/min, five minutes of
% service per customer, and three battery-swap
% stations -- east (6,0), west (-6,0) and south
% (0,-7) -- where a swap takes 6 minutes and
% restores a full battery.  A swap may be taken
% on any leg, including out of and back into
% the depot; the objective is total route time
% summed over the vans.  The instance is
% synthetic and declared so; partial charging,
% time windows, traffic and battery degradation
% inside a route are outside the model, and
% degradation enters only as a scenario.
%
% Exact optimum by label-setting dynamic
% programming.  A label at (served set, last
% customer) carries elapsed time and battery
% remaining; the future depends on nothing
% else, so a label no slower and with no less
% battery dominates another at the same state.
% Transitions drive direct to an unserved
% customer or via one swap station, which
% resets the battery; labels are inserted
% Pareto-filtered and never removed, so parent
% pointers stay valid for reconstruction.  The
% same labels price every capacity-feasible
% subset as a single route (return direct or
% via a station), and a set-partition DP over
% subsets then chooses at most K routes: the
% printed plan is the exact optimum over every
% partition, ordering and swap placement, a
% proof, not a search result.
%
% Headline: optimum 248.758 minutes in two
% routes of one swap each -- east [4 1 2 3]
% swapping after 1 at the east station, 118.992
% minutes, and west [7 6 8 5] swapping after 7
% at the west station, 129.766 -- makespan
% 129.766.  The south station is never used.
% The diesel bound, the same fleet with
% unlimited range, is 212.754, so electrifying
% this territory at 34 km range costs 16.9%
% more route time even optimally routed.
% Nearest-neighbour dispatch, always driving to
% the cheapest reachable next customer (swap
% included when needed), costs 286.410, 15.1%
% over; Clarke-Wright savings built blind to
% the battery and then repaired with optimal
% swap insertion costs 251.259, only 1.0% over.
% Without swap stations the territory is not
% merely slower: two, three and four vans are
% all infeasible at this range and five vans
% cost 314.667, so the stations save three
% vehicles, not just minutes.
%
% Scenarios, each re-solved exactly.  Range:
% 28 km costs 257.886 with three swaps, 38 km
% 240.062 still with three swaps (a longer
% range buys shorter detours, not fewer stops),
% 42 km 229.046 with two, and from 44.5 km the
% swaps vanish and the plan is the diesel plan
% at 212.754.  Swap time: free swaps cost
% 234.306 and 24-minute swaps 284.758 with two
% vans, but a third van overtakes the two-van
% plan once a swap reaches 23 minutes (at 22
% the two plans tie, at 23 the third van wins),
% because three shorter routes swap less.
% Closing the east station costs 273.606 and
% the west 272.551; closing the south station
% costs nothing in the base case, yet in
% winter, consumption up a quarter (effective
% range 27.2 km, optimum 263.653), the optimal
% west route swaps at the south station: the
% redundant station is insurance, not waste.
% Battery degradation to 85% of range costs
% 257.886.  Demand up one unit per customer
% makes two vans capacity-infeasible and three
% vans cost 272.665.  Dropping customer 4, the
% largest demand, costs 206.639; traffic at
% 0.4 km/min costs 297.948; a third van in the
% base case changes nothing, 248.758.

%DATA-BEGIN
cust = [8 2; 12 -2; 8 -7; 11 8; ...
        -11 7; -14 -3; -6 -9; -12 2];
dem = [3 4 2 5 4 3 2 4];
st = [6 0; -6 0; 0 -7];
Q = 14;
K = 2;
B = 34;
tau = 6;
speed = 0.5;
serv = 5;
%DATA-END

n = size(cust, 1);
ns = size(st, 1);
fprintf(['PARAM cust %d stations %d Q %g K %g ' ...
    'B %g tau %g speed %g serv %g dem %s\n'], ...
    n, ns, Q, K, B, tau, speed, serv, num2str(dem));

[total, seqs, swaps, times] = solveEV(cust, dem, ...
    st, Q, K, B, tau, speed, serv);
% Print routes in lexicographic sequence order.
ord = routeOrder(seqs);
seqs = seqs(ord);
swaps = swaps(ord);
times = times(ord);
nsw = 0;
for r = 1:numel(seqs)
    nsw = nsw + size(swaps{r}, 1);
end
fprintf(['MAIN total %.3f swaps %d makespan %.3f ' ...
    'routes %d\n'], total, nsw, max(times), ...
    numel(seqs));
for r = 1:numel(seqs)
    load = sum(dem(seqs{r}));
    sw = swaps{r};
    if size(sw, 1) == 0
        fprintf(['ROUTE %d seq %s load %g ' ...
            'time %.3f swaps 0\n'], r, ...
            num2str(seqs{r}), load, times(r));
    else
        fprintf(['ROUTE %d seq %s load %g ' ...
            'time %.3f swaps %d swapafter %s ' ...
            'station %s\n'], r, num2str(seqs{r}), ...
            load, times(r), size(sw, 1), ...
            num2str(sw(:, 1)'), ...
            num2str(sw(:, 2)'));
    end
end

[diesel, ~, ~, ~] = solveEV(cust, dem, st, Q, K, ...
    1e9, tau, speed, serv);
fprintf('BOUND diesel %.3f penalty %.1f\n', ...
    diesel, 100 * (total / diesel - 1));

[nnTot, nnRoutes, nnSwaps] = nnGreedy(cust, dem, ...
    st, Q, B, tau, speed, serv);
fprintf(['HEUR nn total %.3f gap %.1f routes %d ' ...
    'swaps %d\n'], nnTot, ...
    100 * (nnTot / total - 1), nnRoutes, nnSwaps);
[cwTot, cwRoutes] = cwSavings(cust, dem, st, Q, ...
    B, tau, speed, serv);
fprintf('HEUR cw total %.3f gap %.1f routes %d\n', ...
    cwTot, 100 * (cwTot / total - 1), cwRoutes);

%SCENARIOS-BEGIN
for Bv = [28 38 42 44 44.5 46]
    [t, ~, swc, ~] = solveEV(cust, dem, st, Q, K, ...
        Bv, tau, speed, serv);
    fprintf('SCEN range %g total %.3f swaps %d\n', ...
        Bv, t, countSwaps(swc));
end
for tv = [0 12 24]
    [t, ~, ~, ~] = solveEV(cust, dem, st, Q, K, ...
        B, tv, speed, serv);
    fprintf('SCEN tau %g total %.3f\n', tv, t);
end
for tv = [22 23]
    [t2, ~, ~, ~] = solveEV(cust, dem, st, Q, 2, ...
        B, tv, speed, serv);
    [t3, ~, ~, ~] = solveEV(cust, dem, st, Q, 3, ...
        B, tv, speed, serv);
    fprintf('SCEN tau %g k2 %.3f k3 %.3f\n', ...
        tv, t2, t3);
end
for s = 1:ns
    keep = [1:s-1 s+1:ns];
    [t, ~, ~, ~] = solveEV(cust, dem, st(keep, :), ...
        Q, K, B, tau, speed, serv);
    fprintf('SCEN close %d total %.3f\n', s, t);
end
[t, ~, swc, ~] = solveEV(cust, dem, st, Q, K, ...
    B / 1.25, tau, speed, serv);
fprintf('SCEN winter total %.3f swaps %d\n', ...
    t, countSwaps(swc));
[t, ~, ~, ~] = solveEV(cust, dem, st, Q, K, ...
    B * 0.85, tau, speed, serv);
fprintf('SCEN degrade total %.3f\n', t);
[t2, ~, ~, ~] = solveEV(cust, dem + 1, st, Q, 2, ...
    B, tau, speed, serv);
[t3, ~, ~, ~] = solveEV(cust, dem + 1, st, Q, 3, ...
    B, tau, speed, serv);
fprintf('SCEN surge k2 %g k3 %.3f\n', t2, t3);
[t4, ~, ~, ~] = solveEV(cust, dem, zeros(0, 2), ...
    Q, 4, B, tau, speed, serv);
[t5, ~, ~, ~] = solveEV(cust, dem, zeros(0, 2), ...
    Q, 5, B, tau, speed, serv);
fprintf('SCEN nostations k4 %g k5 %.3f\n', t4, t5);
keepc = [1 2 3 5 6 7 8];
[t, ~, ~, ~] = solveEV(cust(keepc, :), ...
    dem(keepc), st, Q, K, B, tau, speed, serv);
fprintf('SCEN drop4 total %.3f\n', t);
[t, ~, ~, ~] = solveEV(cust, dem, st, Q, K, ...
    B, tau, 0.4, serv);
fprintf('SCEN traffic total %.3f\n', t);
[t, ~, ~, ~] = solveEV(cust, dem, st, Q, 3, ...
    B, tau, speed, serv);
fprintf('SCEN k3 total %.3f\n', t);
%SCENARIOS-END

function [total, seqs, swaps, times] = solveEV( ...
        cust, dem, st, Q, K, B, tau, speed, serv)
    % Exact EVRP: Pareto labels (time, battery)
    % at (served set, last customer), transitions
    % direct or via one swap station, then a
    % set-partition DP over capacity-feasible
    % route subsets.  Label rows are
    % [time battery prevMask prevCust prevLabel
    % via]; via 0 is direct, else the station
    % used on the leg into this customer, and
    % prevCust 0 marks a label out of the depot.
    n = size(cust, 1);
    ns = size(st, 1);
    pts = [0 0; cust];
    D = zeros(n + 1, n + 1);
    for a = 1:n + 1
        for b = 1:n + 1
            D(a, b) = sqrt((pts(a, 1) - pts(b, 1))^2 ...
                + (pts(a, 2) - pts(b, 2))^2);
        end
    end
    DS = zeros(n + 1, ns);
    SD = zeros(ns, n + 1);
    for a = 1:n + 1
        for s = 1:ns
            DS(a, s) = sqrt((pts(a, 1) - st(s, 1))^2 ...
                + (pts(a, 2) - st(s, 2))^2);
            SD(s, a) = DS(a, s);
        end
    end
    nMask = 2^n;
    mem = mod(floor((0:nMask - 1)' ...
        ./ 2.^(0:n - 1)), 2);
    popc = sum(mem, 2)';
    demMask = (mem * dem')';
    L = cell(nMask, n);
    Lc = cell(nMask, n);
    % Initial labels out of the depot, full battery.
    for j = 1:n
        if dem(j) > Q
            continue;
        end
        C = zeros(0, 6);
        if B >= D(1, j + 1)
            C = [C; D(1, j + 1) / speed + serv, ...
                B - D(1, j + 1), 0, 0, 0, 0];
        end
        for s = 1:ns
            if B >= DS(1, s) && B >= SD(s, j + 1)
                C = [C; (DS(1, s) + SD(s, j + 1)) ...
                    / speed + tau + serv, ...
                    B - SD(s, j + 1), 0, 0, 0, s];
            end
        end
        m = 2^(j - 1);
        L{m + 1, j} = insertLabels(L{m + 1, j}, ...
            paretoFilter(C));
    end
    % Expand labels in increasing served-set size,
    % so every label of a state is final before
    % the state is expanded.
    [~, ord] = sort(popc);
    for oi = 1:nMask
        mask = ord(oi) - 1;
        if demMask(mask + 1) > Q
            continue;
        end
        for i = 1:n
            if ~mem(mask + 1, i)
                continue;
            end
            E = cleanLabels(L{mask + 1, i});
            Lc{mask + 1, i} = E;
            if size(E, 1) == 0
                continue;
            end
            for j = 1:n
                if mem(mask + 1, j) || ...
                        demMask(mask + 1) + dem(j) > Q
                    continue;
                end
                C = zeros(0, 6);
                dij = D(i + 1, j + 1);
                sel = find(E(:, 2) >= dij);
                if numel(sel) > 0
                    C = [C; E(sel, 1) + dij / speed ...
                        + serv, E(sel, 2) - dij, ...
                        mask * ones(numel(sel), 1), ...
                        i * ones(numel(sel), 1), ...
                        E(sel, 7), ...
                        zeros(numel(sel), 1)];
                end
                for s = 1:ns
                    if B < SD(s, j + 1)
                        continue;
                    end
                    sel = find(E(:, 2) >= DS(i + 1, s));
                    if numel(sel) > 0
                        % Every label swapping here
                        % leaves with the same battery,
                        % so only the fastest survives.
                        [bt, bi] = min(E(sel, 1));
                        leg = (DS(i + 1, s) ...
                            + SD(s, j + 1)) / speed ...
                            + tau + serv;
                        C = [C; bt + leg, ...
                            B - SD(s, j + 1), mask, i, ...
                            E(sel(bi), 7), s];
                    end
                end
                nm = mask + 2^(j - 1);
                L{nm + 1, j} = insertLabels( ...
                    L{nm + 1, j}, C);
            end
        end
    end
    % Price every subset as one route.
    routeCost = ones(1, nMask) * inf;
    routeEnd = zeros(nMask, 3);
    for mask = 1:nMask - 1
        if demMask(mask + 1) > Q
            continue;
        end
        cand = zeros(0, 4);
        for i = 1:n
            if ~mem(mask + 1, i)
                continue;
            end
            E = Lc{mask + 1, i};
            if size(E, 1) == 0
                continue;
            end
            sel = find(E(:, 2) >= D(i + 1, 1));
            if numel(sel) > 0
                cand = [cand; E(sel, 1) ...
                    + D(i + 1, 1) / speed, ...
                    i * ones(numel(sel), 1), ...
                    E(sel, 7), ...
                    zeros(numel(sel), 1)];
            end
            for s = 1:ns
                if B < SD(s, 1)
                    continue;
                end
                sel = find(E(:, 2) >= DS(i + 1, s));
                if numel(sel) > 0
                    [bt, bi] = min(E(sel, 1));
                    leg = (DS(i + 1, s) + SD(s, 1)) ...
                        / speed + tau;
                    cand = [cand; bt + leg, i, ...
                        E(sel(bi), 7), s];
                end
            end
        end
        if size(cand, 1) > 0
            [routeCost(mask + 1), bi] = ...
                min(cand(:, 1));
            routeEnd(mask + 1, :) = cand(bi, 2:4);
        end
    end
    % Set partition into at most K routes.
    feas = find(routeCost < inf) - 1;
    % contains(a+1, b+1) is true when a inside b.
    contains = (mem * (1 - mem)') == 0;
    supOf = cell(1, numel(feas));
    for fi = 1:numel(feas)
        supOf{fi} = find(contains(feas(fi) + 1, :)) - 1;
    end
    F = ones(K + 1, nMask) * inf;
    F(1, 1) = 0;
    choice = zeros(K + 1, nMask);
    for k = 1:K
        F(k + 1, :) = F(k, :);
        for fi = 1:numel(feas)
            sub = feas(fi);
            sup = supOf{fi};
            vals = F(k, sup - sub + 1) ...
                + routeCost(sub + 1);
            better = vals < F(k + 1, sup + 1) - 1e-9;
            if any(better)
                F(k + 1, sup(better) + 1) = ...
                    vals(better);
                choice(k + 1, sup(better) + 1) = sub;
            end
        end
    end
    full = nMask - 1;
    total = F(K + 1, full + 1);
    seqs = cell(1, 0);
    swaps = cell(1, 0);
    times = zeros(1, 0);
    if total >= inf
        return;
    end
    routeMasks = zeros(1, 0);
    mask = full;
    for k = K:-1:1
        sub = choice(k + 1, mask + 1);
        if sub > 0
            routeMasks = [routeMasks sub];
            mask = mask - sub;
        end
    end
    for r = 1:numel(routeMasks)
        rm = routeMasks(r);
        i = routeEnd(rm + 1, 1);
        lab = routeEnd(rm + 1, 2);
        via = routeEnd(rm + 1, 3);
        sw = zeros(0, 2);
        if via > 0
            sw = [i via; sw];
        end
        seq = zeros(1, 0);
        curMask = rm;
        while true
            seq = [i seq];
            row = L{curMask + 1, i}(lab, :);
            if row(5) == 0
                if row(6) > 0
                    sw = [0 row(6); sw];
                end
                break;
            end
            if row(6) > 0
                sw = [row(4) row(6); sw];
            end
            curMask = row(3);
            i = row(4);
            lab = row(5);
        end
        seqs{end + 1} = seq;
        swaps{end + 1} = sw;
        times = [times routeCost(rm + 1)];
    end
end

function C = paretoFilter(C)
    % Keep rows [time battery ...] not dominated
    % by another candidate row: sort by time
    % ascending, battery descending, keep a row
    % only if its battery beats every earlier
    % (no slower) row.
    if size(C, 1) <= 1
        return;
    end
    C = sortrows(C, [1 -2]);
    keep = false(size(C, 1), 1);
    bestBatt = -inf;
    for r = 1:size(C, 1)
        if C(r, 2) > bestBatt
            keep(r) = true;
            bestBatt = C(r, 2);
        end
    end
    C = C(keep, :);
end

function E = cleanLabels(E)
    % Pareto-clean label rows with the original
    % row index appended as column 7, so parent
    % pointers still address the stored labels.
    % A dominated label can never lead to a
    % better completion, so expansion and route
    % pricing run on clean labels only.
    if size(E, 1) == 0
        E = zeros(0, 7);
        return;
    end
    E = paretoFilter([E (1:size(E, 1))']);
end

function E = insertLabels(E, C)
    % Append candidate labels not dominated by an
    % existing label.  Existing labels are never
    % removed, even when a candidate dominates
    % them, so parent label indices recorded by
    % later states stay valid.
    if size(C, 1) == 0
        return;
    end
    if size(E, 1) == 0
        E = C;
        return;
    end
    dom = any(E(:, 1)' <= C(:, 1) + 1e-9 & ...
        E(:, 2)' >= C(:, 2) - 1e-9, 2);
    E = [E; C(~dom, :)];
end

function ord = routeOrder(seqs)
    % Lexicographic order of route sequences,
    % shorter first on a common prefix, so the
    % printed plan does not depend on DP order.
    ord = 1:numel(seqs);
    for a = 1:numel(ord)
        for b = a + 1:numel(ord)
            if seqLess(seqs{ord(b)}, seqs{ord(a)})
                tmp = ord(a);
                ord(a) = ord(b);
                ord(b) = tmp;
            end
        end
    end
end

function tf = seqLess(a, b)
    tf = false;
    for i = 1:min(numel(a), numel(b))
        if a(i) < b(i)
            tf = true;
            return;
        elseif a(i) > b(i)
            return;
        end
    end
    tf = numel(a) < numel(b);
end

function c = countSwaps(swaps)
    c = 0;
    for r = 1:numel(swaps)
        c = c + size(swaps{r}, 1);
    end
end

function [total, nRoutes, nSwaps] = nnGreedy( ...
        cust, dem, st, Q, B, tau, speed, serv)
    % Nearest-neighbour dispatch: each van in
    % turn repeatedly drives to the unserved
    % customer whose cheapest feasible leg (direct
    % or via one swap, return to depot still
    % feasible afterwards) adds least time; ties
    % break to the smaller customer, direct
    % before swap, smaller station first.  A van
    % closes when no customer fits; vans are
    % added until all are served.
    n = size(cust, 1);
    ns = size(st, 1);
    pts = [0 0; cust];
    unserved = ones(1, n);
    total = 0;
    nRoutes = 0;
    nSwaps = 0;
    while sum(unserved) > 0
        nRoutes = nRoutes + 1;
        pos = 0;
        batt = B;
        load = 0;
        t = 0;
        while true
            bestAdd = inf;
            bestJ = 0;
            bestBatt = 0;
            bestVia = 0;
            for j = 1:n
                if ~unserved(j) || load + dem(j) > Q
                    continue;
                end
                for via = 0:ns
                    if via == 0
                        leg = distPts(pts, pos, j);
                        if batt < leg
                            continue;
                        end
                        nb = batt - leg;
                        add = leg / speed + serv;
                    else
                        d1 = distSt(pts, pos, st, via);
                        d2 = distSt(pts, j, st, via);
                        if batt < d1 || B < d2
                            continue;
                        end
                        nb = B - d2;
                        add = (d1 + d2) / speed ...
                            + tau + serv;
                    end
                    if ~canReturn(pts, j, nb, st, B)
                        continue;
                    end
                    if add < bestAdd - 1e-9
                        bestAdd = add;
                        bestJ = j;
                        bestBatt = nb;
                        bestVia = via;
                    end
                end
            end
            if bestJ == 0
                break;
            end
            t = t + bestAdd;
            if bestVia > 0
                nSwaps = nSwaps + 1;
            end
            batt = bestBatt;
            load = load + dem(bestJ);
            pos = bestJ;
            unserved(bestJ) = 0;
        end
        if pos == 0
            % No unserved customer is reachable
            % even by a fresh van: dispatch fails.
            total = inf;
            return;
        end
        if pos > 0
            home = distPts(pts, pos, 0);
            if batt >= home
                t = t + home / speed;
            else
                bestLeg = inf;
                for s = 1:ns
                    if batt >= distSt(pts, pos, st, s) ...
                            && B >= distSt(pts, 0, st, s)
                        leg = distSt(pts, pos, st, s) ...
                            + distSt(pts, 0, st, s);
                        if leg < bestLeg
                            bestLeg = leg;
                        end
                    end
                end
                t = t + bestLeg / speed + tau;
                nSwaps = nSwaps + 1;
            end
        end
        total = total + t;
    end
end

function tf = canReturn(pts, j, batt, st, B)
    tf = batt >= distPts(pts, j, 0);
    for s = 1:size(st, 1)
        if batt >= distSt(pts, j, st, s) ...
                && B >= distSt(pts, 0, st, s)
            tf = true;
        end
    end
end

function [total, nRoutes] = cwSavings(cust, dem, ...
        st, Q, B, tau, speed, serv)
    % Clarke-Wright savings built blind to the
    % battery (parallel version, savings sorted
    % descending, ties to the smaller pair), then
    % each route repaired with optimal swap
    % insertion.  Merge only at route ends,
    % either orientation, capacity respected.
    n = size(cust, 1);
    pts = [0 0; cust];
    pairs = zeros(0, 3);
    for i = 1:n
        for j = i + 1:n
            sav = distPts(pts, i, 0) ...
                + distPts(pts, 0, j) ...
                - distPts(pts, i, j);
            pairs = [pairs; sav i j];
        end
    end
    pairs = sortrows(pairs, [-1 2 3]);
    routes = cell(1, n);
    for i = 1:n
        routes{i} = i;
    end
    for p = 1:size(pairs, 1)
        i = pairs(p, 2);
        j = pairs(p, 3);
        ri = 0;
        rj = 0;
        for r = 1:numel(routes)
            if any(routes{r} == i)
                ri = r;
            end
            if any(routes{r} == j)
                rj = r;
            end
        end
        if ri == rj
            continue;
        end
        if sum(dem(routes{ri})) ...
                + sum(dem(routes{rj})) > Q
            continue;
        end
        merged = zeros(1, 0);
        A = routes{ri};
        Bv = routes{rj};
        for fa = 0:1
            for fb = 0:1
                a = A;
                b = Bv;
                if fa
                    a = a(end:-1:1);
                end
                if fb
                    b = b(end:-1:1);
                end
                if (a(end) == i && b(1) == j) || ...
                        (a(end) == j && b(1) == i)
                    merged = [a b];
                end
            end
        end
        if numel(merged) > 0
            keep = setdiff(1:numel(routes), [ri rj]);
            routes = [routes(keep) {merged}];
        end
    end
    total = 0;
    nRoutes = numel(routes);
    for r = 1:nRoutes
        total = total + insertionCost(routes{r}, ...
            cust, st, B, tau, speed, serv);
    end
end

function c = insertionCost(seq, cust, st, B, tau, ...
        speed, serv)
    % Optimal swap insertion into a fixed route
    % by enumerating every choice of direct or
    % station on every leg, depot legs included.
    ns = size(st, 1);
    pts = [0 0; cust];
    v = [0 seq 0];
    legs = numel(v) - 1;
    c = inf;
    for code = 0:(ns + 1)^legs - 1
        batt = B;
        t = 0;
        ok = true;
        x = code;
        for p = 1:legs
            via = mod(x, ns + 1);
            x = floor(x / (ns + 1));
            a = v(p);
            b = v(p + 1);
            if via == 0
                leg = distPts(pts, a, b);
                if batt < leg
                    ok = false;
                    break;
                end
                batt = batt - leg;
                t = t + leg / speed;
            else
                d1 = distSt(pts, a, st, via);
                d2 = distSt(pts, b, st, via);
                if batt < d1 || B < d2
                    ok = false;
                    break;
                end
                batt = B - d2;
                t = t + (d1 + d2) / speed + tau;
            end
            if b > 0
                t = t + serv;
            end
        end
        if ok && t < c
            c = t;
        end
    end
end

function d = distPts(pts, a, b)
    % Node 0 is the depot, customer j is row j+1.
    d = sqrt((pts(a + 1, 1) - pts(b + 1, 1))^2 ...
        + (pts(a + 1, 2) - pts(b + 1, 2))^2);
end

function d = distSt(pts, a, st, s)
    d = sqrt((pts(a + 1, 1) - st(s, 1))^2 ...
        + (pts(a + 1, 2) - st(s, 2))^2);
end
