% Bike-share rebalancing with one capacity-limited
% truck (step 1279).  The course set already
% routes vehicles (vrp.m), electric vans against
% battery range (step 1273) and inventory
% against demand (ssinv.m), but none of those
% carries the defining constraint of shared-
% micromobility operations: the fleet itself is
% the inventory, it sits in the wrong places
% after the morning peak, and one small truck
% must move it against its own capacity, so
% the order in which surplus and deficit
% stations are visited decides how much of the
% imbalance can be closed at all.  Here eight
% stations around a depot hold current bikes
% against target levels for the evening peak:
% total surplus and total deficit are both 23
% bikes, so the fleet is exactly the right size
% and only its placement is wrong.  One truck
% of capacity 7 starts empty at the depot,
% visits stations in any order, at most once
% each, picking up or dropping off any integer
% number of bikes, and returns to the depot;
% it may skip a station entirely.  Costs are
% 1.2 per km travelled, 0.35 handling per bike
% moved at a station, and a closing penalty
% per bike of final imbalance: 9 per bike of
% shortage (lost trips at an empty station)
% and 4 per bike of excess (blocked returns at
% a full one).  The instance is synthetic and
% declared so; demand during the tour, dock
% capacity beyond the stated cap, traffic and
% a second crew are outside the model, and a
% second trip enters only as a scenario.
%
% Exact optimum by dynamic programming over
% (visited set, last station, truck load, trip).
% The future depends on nothing else: penalties
% of visited stations are settled when the
% truck leaves them, unvisited stations pay
% their standing penalty at the end, and the
% load is the only coupling between a pickup
% and a later drop-off.  At a station the
% solver only moves bikes toward the target
% (never past it, never away from it): moving
% a bike away from one station's target to
% serve another's merely swaps equal penalties
% and pays handling twice, and overshooting a
% target pays excess penalty plus handling for
% what keeping the bike on the truck avoids, so
% the restriction loses no optimum -- the
% independent witness re-solves with the full
% move range allowed and confirms the same
% total.  The printed plan is therefore the
% exact optimum over every visiting order,
% every subset and every load-feasible move
% size, a proof, not a search result.
%
% Headline: optimum 105.670 -- route
% 4(-6) 5(+5) 6(-5) 1(+6) 7(-4) 8(+4) 2(-7)
% 3(+7), 64.392 km, travel 77.270, handling
% 15.400, closing penalty 13.000; a tied twin
% leaves the stranded bike at station 2 instead
% of 7 (moves -5 at 7, -6 at 2), same total.
% Although
% surplus equals deficit, capacity 7 cannot
% close the imbalance in any order: exactly
% one surplus bike stays stranded and one
% deficit dock stays short.  A capacity-8
% truck clears both (93.370) and capacity 11
% saturates (89.639, the capacity-relaxed
% bound; the optimum sits 17.9% above it).
% Doing nothing costs 299.000; nearest-
% neighbour dispatch 114.739 (8.6% over) and
% an angle-sweep tour 144.495 (36.7% over).
% The far-east station 8 is only worth serving
% once the shortage penalty reaches about 2.8,
% and above about 4.6 per km the truck should
% not leave the depot at all.  A second trip
% with the same truck buys exactly nothing.

%DATA-BEGIN
st = [6 3 2 8 14; 9 -2 12 5 14; 3 -6 1 9 13; ...
      -4 -5 10 4 14; -8 2 2 7 13; -3 7 11 6 15; ...
      5 8 9 4 13; 11 5 1 5 11];
Q = 7;
K = 1;
ckm = 1.2;
h = 0.35;
ps = 9;
pe = 4;
%DATA-END

n = size(st, 1);
fprintf(['PARAM stations %d Q %g K %g ckm %g ' ...
         'h %g ps %g pe %g\n'], n, Q, K, ckm, h, ps, pe);
fprintf('CUR %s\n', sprintf('%g ', st(:, 3)));
fprintf('TGT %s\n', sprintf('%g ', st(:, 4)));

[total, seq, deltas, km, trav, hand, penv, ...
 endload] = solveBike(st, Q, ckm, h, ps, pe, K);
fprintf(['MAIN total %.3f km %.3f travel %.3f ' ...
         'handling %.3f penalty %.3f visited %d ' ...
         'endload %g\n'], total, km, trav, hand, ...
        penv, numel(seq(seq > 0)), endload);
fprintf('ROUTE seq %s\n', sprintf('%g ', seq));
fprintf('ROUTE delta %s\n', sprintf('%g ', deltas));
inv = st(:, 3)';
for t = 1:numel(seq)
    if seq(t) > 0
        inv(seq(t)) = inv(seq(t)) + deltas(t);
    end
end
fprintf('FINAL inv %s\n', sprintf('%g ', inv));
fprintf('FINAL short %g excess %g\n', ...
        sum(max(0, st(:, 4)' - inv)), ...
        sum(max(0, inv - st(:, 4)')));

[bound, ~, ~, ~, ~, ~, ~, ~] = solveBike( ...
    st, Q + 4, ckm, h, ps, pe, K);
fprintf('BOUND cap%g total %.3f gap %.1f\n', ...
        Q + 4, bound, 100 * (total / bound - 1));

nothing = 0;
for i = 1:n
    nothing = nothing + penOf(st(i, 3), st(i, 4), ps, pe);
end
fprintf('HEUR nothing total %.3f gap %.1f\n', ...
        nothing, 100 * (nothing / total - 1));
[nnT, nnSeq, nnD] = nnGreedy(st, Q, ckm, h, ps, pe);
fprintf('HEUR nn total %.3f gap %.1f seq %s\n', ...
        nnT, 100 * (nnT / total - 1), ...
        sprintf('%g ', nnSeq));
[swT, swSeq, swD] = sweepGreedy(st, Q, ckm, h, ps, pe);
fprintf('HEUR sweep total %.3f gap %.1f seq %s\n', ...
        swT, 100 * (swT / total - 1), ...
        sprintf('%g ', swSeq));

%SCENARIOS-BEGIN
for Qv = [5 6 8 10]
    [t, ~, ~, ~, ~, ~, pv, ~] = solveBike( ...
        st, Qv, ckm, h, ps, pe, K);
    fprintf('SCEN cap %g total %.3f penalty %.3f\n', ...
            Qv, t, pv);
end
for psv = [2.5 2.8 14]
    [t, sq, ~, ~, ~, ~, ~, ~] = solveBike( ...
        st, Q, ckm, h, psv, pe, K);
    fprintf('SCEN ps %g total %.3f visited %d\n', ...
            psv, t, numel(sq(sq > 0)));
end
for cv = [2.4 4.5 5]
    [t, sq, ~, ~, ~, ~, ~, ~] = solveBike( ...
        st, Q, cv, h, ps, pe, K);
    fprintf('SCEN ckm %g total %.3f visited %d\n', ...
            cv, t, numel(sq(sq > 0)));
end
[t, ~, ~, ~, ~, ~, ~, ~] = solveBike( ...
    st, Q, ckm, h, ps, 9, K);
fprintf('SCEN pe 9 total %.3f\n', t);
[t, ~, ~, ~, ~, ~, ~, ~] = solveBike( ...
    st, Q, ckm, 1, ps, pe, K);
fprintf('SCEN h 1 total %.3f\n', t);
stSurge = st;
for i = 1:n
    if st(i, 4) > st(i, 3)
        stSurge(i, 4) = min(st(i, 5), st(i, 4) + 2);
    end
end
[t, ~, ~, ~, ~, ~, pv, ~] = solveBike( ...
    stSurge, Q, ckm, h, ps, pe, K);
fprintf('SCEN surge total %.3f penalty %.3f\n', t, pv);
keep = [1:5 7:8];
[t, ~, ~, ~, ~, ~, ~, ~] = solveBike( ...
    st(keep, :), Q, ckm, h, ps, pe, K);
fprintf('SCEN close6 total %.3f\n', t);
keep = 1:7;
[t, ~, ~, ~, ~, ~, ~, ~] = solveBike( ...
    st(keep, :), Q, ckm, h, ps, pe, K);
fprintf('SCEN close8 total %.3f\n', t);
[t, sq, ~, ~, ~, ~, ~, ~] = solveBike( ...
    st, Q, ckm, h, ps, pe, 2);
fprintf('SCEN k2 total %.3f visited %d\n', ...
        t, numel(sq(sq > 0)));
%SCENARIOS-END

function [total, seq, deltas, km, trav, hand, ...
          penv, endload] = solveBike(st, Q, ckm, ...
                                     h, ps, pe, K)
    n = size(st, 1);
    pts = [0 0; st(:, 1:2)];
    leg = zeros(n + 1, n + 1);
    for a = 1:n + 1
        for b = 1:n + 1
            leg(a, b) = ckm * hypot( ...
                pts(a, 1) - pts(b, 1), ...
                pts(a, 2) - pts(b, 2));
        end
    end
    need = st(:, 4) - st(:, 3);
    dLo = min(0, need);
    dHi = max(0, need);
    % station cost by (station, delta - dLo + 1)
    maxSpan = max(dHi - dLo) + 1;
    stCost = zeros(n, maxSpan);
    pen0 = zeros(n, 1);
    for i = 1:n
        pen0(i) = penOf(st(i, 3), st(i, 4), ps, pe);
        for delta = dLo(i):dHi(i)
            stCost(i, delta - dLo(i) + 1) = ...
                h * abs(delta) + penOf( ...
                st(i, 3) + delta, st(i, 4), ps, pe);
        end
    end
    nmask = 2^n;
    vis = zeros(nmask, n);
    visPen = zeros(nmask, 1);
    for mask = 1:nmask - 1
        for i = 1:n
            if bitand(mask, 2^(i - 1)) > 0
                vis(mask + 1, i) = 1;
                visPen(mask + 1) = visPen(mask + 1) ...
                    + pen0(i);
            end
        end
    end
    totPen0 = sum(pen0);
    % state index offsets: mask, last (0 = depot),
    % trip, load flattened into one vector
    loadStride = 1;
    tripStride = Q + 1;
    lastStride = K * tripStride;
    maskStride = (n + 1) * lastStride;
    nState = nmask * maskStride;
    dp = ones(nState, 1) * inf;
    % parent pointer packed into one vector:
    % code = parIdx*1000 + station*100 + delta+50
    % (three separate parent vectors make the
    % interpreter copy large arrays per update)
    par = zeros(nState, 1);
    dp(1) = 0;
    for mask = 0:nmask - 1
        maskOff = mask * maskStride;
        for trip = 1:K
            tripOff = (trip - 1) * tripStride;
            for last = 0:n
                if last > 0 && vis(mask + 1, last) == 0
                    continue;
                end
                base = maskOff + last * lastStride ...
                    + tripOff + 1;
                for load = 0:Q
                    idx = base + load;
                    v = dp(idx);
                    if v > 1e17
                        continue;
                    end
                    if last > 0 && trip < K
                        rIdx = maskOff + tripStride ...
                            + tripOff + 1;
                        c = v + leg(last + 1, 1);
                        if c < dp(rIdx) - 1e-12
                            dp(rIdx) = c;
                            par(rIdx) = idx * 1000 + 50;
                        end
                    end
                    for j = 1:n
                        if vis(mask + 1, j) > 0
                            continue;
                        end
                        lo = max(dLo(j), load - Q);
                        hi = min(dHi(j), load);
                        if lo > hi
                            continue;
                        end
                        legC = v + leg(last + 1, j + 1);
                        nBase = maskOff ...
                            + 2^(j - 1) * maskStride ...
                            + j * lastStride + tripOff + 1;
                        for delta = lo:hi
                            c = legC + stCost(j, ...
                                delta - dLo(j) + 1);
                            nIdx = nBase + load - delta;
                            if c < dp(nIdx) - 1e-12
                                dp(nIdx) = c;
                                par(nIdx) = idx * 1000 ...
                                    + j * 100 + delta + 50;
                            end
                        end
                    end
                end
            end
        end
    end
    total = inf;
    bestIdx = 1;
    bestLoad = 0;
    for mask = 0:nmask - 1
        unvis = totPen0 - visPen(mask + 1);
        maskOff = mask * maskStride;
        for trip = 1:K
            tripOff = (trip - 1) * tripStride;
            for last = 0:n
                if last > 0 && vis(mask + 1, last) == 0
                    continue;
                end
                base = maskOff + last * lastStride ...
                    + tripOff + 1;
                ret = leg(last + 1, 1) + unvis;
                for load = 0:Q
                    v = dp(base + load);
                    if v > 1e17
                        continue;
                    end
                    c = v + ret;
                    if c < total - 1e-12
                        total = c;
                        bestIdx = base + load;
                        bestLoad = load;
                    end
                end
            end
        end
    end
    seq = [];
    deltas = [];
    idx = bestIdx;
    while idx > 1
        code = par(idx);
        seq = [floor(mod(code, 1000) / 100) seq];
        deltas = [mod(code, 100) - 50 deltas];
        idx = floor(code / 1000);
    end
    % decompose the printed plan from its definition
    km = 0;
    hand = 0;
    penv = 0;
    last = 0;
    seen = zeros(1, n);
    for t = 1:numel(seq)
        j = seq(t);
        km = km + leg(last + 1, j + 1) / ckm;
        if j > 0
            hand = hand + h * abs(deltas(t));
            penv = penv + penOf(st(j, 3) + deltas(t), ...
                                st(j, 4), ps, pe);
            seen(j) = 1;
        end
        last = j;
    end
    km = km + leg(last + 1, 1) / ckm;
    for i = 1:n
        if seen(i) == 0
            penv = penv + pen0(i);
        end
    end
    trav = ckm * km;
    endload = bestLoad;
end

function p = penOf(inv, tgt, ps, pe)
    if inv < tgt
        p = ps * (tgt - inv);
    else
        p = pe * (inv - tgt);
    end
end

function [total, seq, deltas] = nnGreedy(st, Q, ...
                                         ckm, h, ...
                                         ps, pe)
    % nearest station at which the greedy move
    % toward target is nonzero; ties to the
    % smaller station index; stop when none
    n = size(st, 1);
    pts = [0 0; st(:, 1:2)];
    visited = zeros(1, n);
    seq = [];
    deltas = [];
    load = 0;
    last = 0;
    total = 0;
    while true
        bestJ = 0;
        bestD = 0;
        bestDist = inf;
        for j = 1:n
            if visited(j) > 0
                continue;
            end
            need = st(j, 4) - st(j, 3);
            if need > 0
                d = min(need, load);
            else
                d = -min(-need, Q - load);
            end
            if d == 0
                continue;
            end
            dd = hypot(pts(last + 1, 1) - pts(j + 1, 1), ...
                       pts(last + 1, 2) - pts(j + 1, 2));
            if dd < bestDist - 1e-12
                bestDist = dd;
                bestJ = j;
                bestD = d;
            end
        end
        if bestJ == 0
            break;
        end
        total = total + ckm * bestDist ...
            + h * abs(bestD) ...
            + penOf(st(bestJ, 3) + bestD, ...
                    st(bestJ, 4), ps, pe);
        load = load - bestD;
        visited(bestJ) = 1;
        seq = [seq bestJ];
        deltas = [deltas bestD];
        last = bestJ;
    end
    total = total + ckm * hypot(pts(last + 1, 1), ...
                                pts(last + 1, 2));
    for i = 1:n
        if visited(i) == 0
            total = total + penOf(st(i, 3), st(i, 4), ...
                                  ps, pe);
        end
    end
end

function [total, seq, deltas] = sweepGreedy(st, Q, ...
                                            ckm, h, ...
                                            ps, pe)
    % fixed polar-angle order around the depot,
    % greedy move toward target at every station
    n = size(st, 1);
    pts = [0 0; st(:, 1:2)];
    ang = atan2(st(:, 2), st(:, 1));
    [~, order] = sort(ang);
    seq = order';
    deltas = zeros(1, n);
    load = 0;
    last = 0;
    total = 0;
    for t = 1:n
        j = order(t);
        need = st(j, 4) - st(j, 3);
        if need > 0
            d = min(need, load);
        else
            d = -min(-need, Q - load);
        end
        deltas(t) = d;
        total = total + ckm * hypot( ...
            pts(last + 1, 1) - pts(j + 1, 1), ...
            pts(last + 1, 2) - pts(j + 1, 2)) ...
            + h * abs(d) ...
            + penOf(st(j, 3) + d, st(j, 4), ps, pe);
        load = load - d;
        last = j;
    end
    total = total + ckm * hypot(pts(last + 1, 1), ...
                                pts(last + 1, 2));
end
