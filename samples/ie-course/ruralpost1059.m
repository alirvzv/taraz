% Rural postman / snow-plough arc routing (step 1059):
% after a snowfall one plough must clear eight named
% street segments in a ten-junction district and return
% to the depot at junction 1.  It may drive any street
% empty (deadhead) at the same per-segment cost.  In
% which order, and entering each required segment from
% which end, should it clear them so that service plus
% deadhead is cheapest?
%
% The course set already holds node routing (tsp.m,
% vrp.m, vrptw.m) and shortest paths, but none of them
% has the defining feature of arc routing: the demand
% sits on EDGES, not nodes.  A required segment is
% served by traversing it, its two ends are not
% interchangeable stops, and deadhead travel between
% services is itself a shortest-path problem on the
% same streets.  This is the rural postman problem of
% winter maintenance, street sweeping, refuse
% collection and pipeline inspection.
%
% Model, all data synthetic and stated below.  Fifteen
% streets [u v cost required]; cost is minutes to drive
% the segment either way, loaded or empty.  Eight
% segments are required.  A tour is a closed walk from
% the depot traversing every required segment at least
% once; cost is the sum over every traversal.  Service
% minutes are unavoidable (48), so the decision is the
% deadhead: the optimum below deadheads only 12.
%
% Exact solver: ruralpostman (ext/misc/ext_ie1059.py) --
% Dijkstra shortest paths between the depot and every
% required endpoint, then DP over (served subset, last
% required segment, orientation).  Exact because any
% tour read in first-service order is deadhead paths
% each costing at least the shortest path between its
% endpoints, and the DP walk itself is feasible at the
% DP cost.  The witness re-derives every optimum by
% Dijkstra over (junction, served-mask) states of the
% original graph, a different state space.
%
% A certificate cheaper than the DP: in any closed
% tour every junction has even degree, so the deadhead
% traversals must pair up the odd-degree junctions of
% the required subgraph (here 5, 7, 9, 10).  Deadhead
% therefore costs at least the cheapest pairing of
% those junctions by shortest-path distance (12), and
% 48 + 12 = 60 meets the DP optimum: the printed tour
% is provably optimal before any enumeration.
%
% Thumb rules priced on the same numbers (deadhead by
% shortest path, ties to the earliest required segment
% in sheet order, then to entering at its first end):
%   1 sheet order, enter at the nearer end;
%   2 nearest unserved segment (deadhead only);
%   3 nearest by deadhead + service;
%   4 cheapest service first, nearer end;
%   5 dearest service first, nearer end;
%   6 farthest unserved segment first;
%   7 steepest local search on the service sequence
%     from rule 2 (relocate / swap / reverse, sequence
%     priced with optimal orientations);
%   8 the same local search from rule 1.
% Rules 7-8 reach the optimum here -- the exact solver
% is what proves they did, and rules 1-6 show the price
% of not searching: the dispatcher's nearest-street
% rule (2) pays 106 against 60.
%
% Fragility scenarios, each re-solved exactly:
%   1 street 5-7 closed (the optimum deadheads it);
%   2 deep snow doubles segment 3-5 (row 4);
%   3 segment 5-6 (row 5) also required;
%   4 segment 3-5 already cleared by another crew;
%   5 depot moved to junction 8, off the optimal tour;
%   6 open tour, no return to depot;
%   7 street 1-3 (row 2) closed;
%   8 street 8-10 (row 9) closed.
% Fleet question: split the eight segments between two
% ploughs (both from depot 1) minimising first the
% makespan (when the district is done), then total
% minutes; and separately minimising total minutes.
% One plough: 60 done at 60.  Two ploughs finish at
% 48 but burn 95 minutes in total; the cheapest split
% by total minutes (74) leaves one plough a single
% segment and finishes at 60 -- a second crew buys
% time, never minutes, on this district.

E = [1 2 7 1; 1 3 11 0; 3 4 4 1; 3 5 10 1; 5 6 11 0; ...
     3 7 8 0; 4 8 5 0; 2 9 2 1; 8 10 11 0; 6 9 8 0; ...
     1 4 8 1; 2 6 8 1; 2 10 2 1; 6 7 7 1; 5 7 8 0];
depot = 1;
nNodes = 10;
reqRows = find(E(:, 4) == 1)';
nReq = length(reqRows);

fprintf('PARAM nodes %d edges %d required %d depot %d\n', ...
    nNodes, size(E, 1), nReq, depot);
for i = 1:size(E, 1)
    fprintf('EDGE %d %d %d %d %d\n', i, E(i, 1), E(i, 2), ...
        E(i, 3), E(i, 4));
end

% ---- exact base optimum -------------------------------
[cost, route, order] = ruralpostman(E, depot);
service = sum(E(reqRows, 3));
fprintf('OPT cost %d service %d deadhead %d\n', ...
    cost, service, cost - service);
fprintf('ROUTE%s\n', padStr(route, length(route), 0));
fprintf('ORDER%s\n', padStr(order, length(order), 0));

% ---- odd-degree pairing lower bound -------------------
D = allPairs(E, nNodes);
deg = zeros(1, nNodes);
for i = 1:nReq
    r = reqRows(i);
    deg(E(r, 1)) = deg(E(r, 1)) + 1;
    deg(E(r, 2)) = deg(E(r, 2)) + 1;
end
odd = find(mod(deg, 2) == 1);
matchDead = pairingBound(D, odd);
fprintf('BOUND service %d odd%s matchdead %d bound %d\n', ...
    service, padStr(odd, length(odd), 0), matchDead, ...
    service + matchDead);

% ---- thumb rules --------------------------------------
ruleCost = zeros(1, 8);
ruleSeq = cell(1, 8);
[ruleCost(1), ruleSeq{1}] = fixedOrder(E, D, reqRows, ...
    depot, 1:nReq);
[ruleCost(2), ruleSeq{2}] = greedyWalk(E, D, reqRows, ...
    depot, 1);
[ruleCost(3), ruleSeq{3}] = greedyWalk(E, D, reqRows, ...
    depot, 2);
[~, cheapOrd] = sort(E(reqRows, 3));
[ruleCost(4), ruleSeq{4}] = fixedOrder(E, D, reqRows, ...
    depot, cheapOrd');
[~, dearOrd] = sort(-E(reqRows, 3));
[ruleCost(5), ruleSeq{5}] = fixedOrder(E, D, reqRows, ...
    depot, dearOrd');
[ruleCost(6), ruleSeq{6}] = greedyWalk(E, D, reqRows, ...
    depot, 3);
[ruleCost(7), ruleSeq{7}] = localSearch(E, D, reqRows, ...
    depot, ruleSeq{2});
[ruleCost(8), ruleSeq{8}] = localSearch(E, D, reqRows, ...
    depot, ruleSeq{1});
for r = 1:8
    fprintf('RULE %d cost %d seq%s\n', r, ruleCost(r), ...
        padStr(ruleSeq{r}, nReq, 0));
end

% ---- fragility scenarios ------------------------------
for s = 1:8
    Es = E;
    depS = depot;
    openS = 0;
    if s == 1
        Es(15, :) = [];
    elseif s == 2
        Es(4, 3) = 20;
    elseif s == 3
        Es(5, 4) = 1;
    elseif s == 4
        Es(4, 4) = 0;
    elseif s == 5
        depS = 8;
    elseif s == 6
        openS = 1;
    elseif s == 7
        Es(2, :) = [];
    elseif s == 8
        Es(9, :) = [];
    end
    if openS == 1
        cs = ruralpostman(Es, depS, 'open');
    else
        cs = ruralpostman(Es, depS);
    end
    fprintf('SCEN %d cost %d\n', s, cs);
end

% ---- two-plough split ---------------------------------
% Enumerate masks with required segment 1 in crew A;
% ties to the smallest mask, as the witness enumerates.
bestMake = Inf; bestMakeTot = Inf; bestMakeMask = -1;
bestTot = Inf; bestTotMask = -1;
bestMakeA = 0; bestMakeB = 0; bestTotA = 0; bestTotB = 0;
for mask = 1:(2^nReq - 2)
    if mod(mask, 2) == 0
        continue;
    end
    EA = E; EB = E;
    for i = 1:nReq
        if bitget(mask, i) == 1
            EB(reqRows(i), 4) = 0;
        else
            EA(reqRows(i), 4) = 0;
        end
    end
    ca = ruralpostman(EA, depot);
    cb = ruralpostman(EB, depot);
    mk = max(ca, cb);
    if mk < bestMake || (mk == bestMake && ...
            ca + cb < bestMakeTot)
        bestMake = mk; bestMakeTot = ca + cb;
        bestMakeMask = mask; bestMakeA = ca; bestMakeB = cb;
    end
    if ca + cb < bestTot
        bestTot = ca + cb; bestTotMask = mask;
        bestTotA = ca; bestTotB = cb;
    end
end
fprintf(['CREW2MAKE makespan %d total %d mask %d ' ...
    'a %d b %d\n'], bestMake, bestMakeTot, bestMakeMask, ...
    bestMakeA, bestMakeB);
fprintf('CREW2TOTAL total %d mask %d a %d b %d\n', ...
    bestTot, bestTotMask, bestTotA, bestTotB);

% =======================================================
function D = allPairs(E, nNodes)
    % Floyd-Warshall over the street graph.
    D = Inf * ones(nNodes, nNodes);
    for i = 1:nNodes
        D(i, i) = 0;
    end
    for i = 1:size(E, 1)
        u = E(i, 1); v = E(i, 2);
        if E(i, 3) < D(u, v)
            D(u, v) = E(i, 3);
            D(v, u) = E(i, 3);
        end
    end
    for k = 1:nNodes
        for i = 1:nNodes
            for j = 1:nNodes
                if D(i, k) + D(k, j) < D(i, j)
                    D(i, j) = D(i, k) + D(k, j);
                end
            end
        end
    end
end

function b = pairingBound(D, odd)
    % Cheapest perfect pairing of the odd junctions by
    % shortest-path distance, by recursion on the first.
    if isempty(odd)
        b = 0;
        return;
    end
    b = Inf;
    for j = 2:length(odd)
        rest = odd([2:j-1, j+1:length(odd)]);
        cand = D(odd(1), odd(j)) + pairingBound(D, rest);
        if cand < b
            b = cand;
        end
    end
end

function [total, seq] = fixedOrder(E, D, reqRows, depot, seq)
    % Serve required segments in the given sequence
    % (indices into reqRows), entering each at its
    % nearer end, deadheading by shortest path.
    cur = depot;
    total = 0;
    for t = 1:length(seq)
        r = reqRows(seq(t));
        u = E(r, 1); v = E(r, 2);
        if D(cur, u) <= D(cur, v)
            total = total + D(cur, u) + E(r, 3);
            cur = v;
        else
            total = total + D(cur, v) + E(r, 3);
            cur = u;
        end
    end
    total = total + D(cur, depot);
end

function [total, seq] = greedyWalk(E, D, reqRows, depot, mode)
    % Repeatedly take the unserved segment minimising
    % the mode key: 1 deadhead, 2 deadhead + service,
    % 3 farthest (negative deadhead).  Ties to the
    % earliest segment in sheet order, then to entering
    % at its first end; strict improvement only.
    nReq = length(reqRows);
    left = ones(1, nReq);
    cur = depot;
    total = 0;
    seq = zeros(1, nReq);
    for t = 1:nReq
        bestKey = Inf; bestI = 0; bestA = 0; bestB = 0;
        for i = 1:nReq
            if left(i) == 0
                continue;
            end
            r = reqRows(i);
            ends = [E(r, 1) E(r, 2); E(r, 2) E(r, 1)];
            for o = 1:2
                a = ends(o, 1);
                if mode == 1
                    key = D(cur, a);
                elseif mode == 2
                    key = D(cur, a) + E(r, 3);
                else
                    key = -D(cur, a);
                end
                if key < bestKey
                    bestKey = key; bestI = i;
                    bestA = a; bestB = ends(o, 2);
                end
            end
        end
        r = reqRows(bestI);
        total = total + D(cur, bestA) + E(r, 3);
        cur = bestB;
        left(bestI) = 0;
        seq(t) = bestI;
    end
    total = total + D(cur, depot);
end

function c = seqCost(E, D, reqRows, depot, seq)
    % Cheapest walk serving the sequence in order, with
    % orientations chosen optimally by a two-state DP.
    r = reqRows(seq(1));
    u = E(r, 1); v = E(r, 2);
    dp = [D(depot, u) + E(r, 3), D(depot, v) + E(r, 3)];
    heads = [v, u];
    for t = 2:length(seq)
        r = reqRows(seq(t));
        u = E(r, 1); v = E(r, 2);
        ndp = [min(dp(1) + D(heads(1), u), ...
                   dp(2) + D(heads(2), u)) + E(r, 3), ...
               min(dp(1) + D(heads(1), v), ...
                   dp(2) + D(heads(2), v)) + E(r, 3)];
        dp = ndp;
        heads = [v, u];
    end
    c = min(dp(1) + D(heads(1), depot), ...
            dp(2) + D(heads(2), depot));
end

function [best, seq] = localSearch(E, D, reqRows, depot, seq)
    % Steepest descent over relocate / swap / reverse
    % moves on the service sequence; ties to the
    % lexicographically smallest sequence.
    nReq = length(seq);
    best = seqCost(E, D, reqRows, depot, seq);
    improved = 1;
    while improved == 1
        improved = 0;
        candBest = best;
        candSeq = seq;
        for i = 1:nReq
            for j = 1:nReq
                s = seq;
                x = s(i);
                s(i) = [];
                s = [s(1:j-1), x, s(j:length(s))];
                c = seqCost(E, D, reqRows, depot, s);
                if c < candBest || (c == candBest && ...
                        lexLess(s, candSeq) == 1)
                    candBest = c; candSeq = s;
                end
            end
        end
        for i = 1:nReq
            for j = i+1:nReq
                s = seq;
                tmp = s(i); s(i) = s(j); s(j) = tmp;
                c = seqCost(E, D, reqRows, depot, s);
                if c < candBest || (c == candBest && ...
                        lexLess(s, candSeq) == 1)
                    candBest = c; candSeq = s;
                end
                s = [seq(1:i-1), seq(j:-1:i), ...
                     seq(j+1:nReq)];
                c = seqCost(E, D, reqRows, depot, s);
                if c < candBest || (c == candBest && ...
                        lexLess(s, candSeq) == 1)
                    candBest = c; candSeq = s;
                end
            end
        end
        if candBest < best
            best = candBest;
            seq = candSeq;
            improved = 1;
        end
    end
end

function tf = lexLess(a, b)
    tf = 0;
    for i = 1:length(a)
        if a(i) ~= b(i)
            tf = a(i) < b(i);
            return;
        end
    end
end

function s = padStr(v, n, pad)
    % ' v1 v2 ...' padded to n entries, one fprintf.
    if length(v) < n
        v = [v pad * ones(1, n - length(v))];
    end
    s = sprintf(' %d', v(1:n));
end
