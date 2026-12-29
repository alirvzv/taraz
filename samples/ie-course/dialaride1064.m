% Dial-a-ride / demand-responsive paratransit (step 1064):
% one three-seat vehicle must carry six named passengers
% from their pickups to their own deliveries and return to
% the depot.  Passengers may share the vehicle, but nobody
% may ride longer than 55 minutes.  In which order should
% the twelve stops be served so the vehicle finishes
% earliest -- and, among routes finishing together, keeps
% passengers on board least in total?
%
% The course set already holds node routing (tsp.m,
% vrp.m, vrptw.m) and arc routing (ruralpost1059.m), but
% none of them has the defining feature of dial-a-ride:
% stops come in PAIRS.  A delivery is meaningless before
% its own pickup, the seat capacity is shared by whoever
% is on board at the same time, and the service promise
% is a cap on each passenger's ride time, not on the
% vehicle's day.  Sharing is the saving; the ride cap is
% what limits it.  This is the scheduling problem of
% patient transport, community shuttles and shared-ride
% taxis.
%
% Model, all data synthetic and stated below.  Request i
% is row i of P, [px py dx dy] on a city grid; travel
% time is Manhattan distance in minutes.  Boarding takes
% 3 minutes, alighting 2; a passenger's ride time runs
% from the end of boarding to arrival at the delivery.
% The vehicle starts and ends at the depot, carries at
% most Q = 3 passengers at once, and every ride is at
% most 55 minutes.  Direct rides alone would take
% 14 8 27 23 17 29 minutes, so the cap allows sharing
% detours but not unlimited ones.
%
% Exact solver: dialaride (ext/misc/ext_ie1064.py) --
% label-setting DP over (served-stop mask, last stop),
% where a label carries the clock, the boarding-end time
% of every passenger on board, and an adjusted ride value
% whose full-mask value is total ride time.  A label is
% discarded only when another label at the same state is
% no later, has every on-board passenger boarded no
% earlier (more ride budget left), and is no worse in
% adjusted ride; every completion of the discarded label
% is then matched or beaten, so the result is the exact
% lexicographic optimum in (completion, total ride), not
% a heuristic.  Waiting never helps: with no time
% windows it only delays later events and lengthens the
% rides of passengers already on board.  The witness
% re-derives every optimum by exhaustive enumeration of
% stop sequences, a different method.
%
% A cheap lower bound: the route is a spanning path over
% depot plus twelve stops, so travel alone costs at
% least the minimum spanning tree (74), plus 30 minutes
% of boarding and alighting that no route can avoid:
% 104.  The optimum is 154, so precedence, capacity and
% the ride cap together cost at most 50 over that bound
% -- and the bound is honest about being weak, because a
% tree need not respect any pairing.
%
% Thumb rules priced on the same numbers (ties stated in
% each local function):
%   1 sheet-order taxi: one passenger at a time, in
%     request order, never sharing;
%   2 nearest feasible stop (the dispatcher's rule):
%     drive to whichever legal next stop is closest;
%   3 cheapest pair insertion in sheet order;
%   4 cheapest pair insertion, farthest pickup first;
%   5 regret-2 pair insertion;
%   6 steepest pair-relocate local search from rule 2
%     (move one whole request to new positions -- the
%     natural neighbourhood here, since moving a single
%     stop usually breaks its pairing);
%   7 the same local search from rule 3;
%   8 the same local search from rule 1.
% The dispatcher's nearest-stop rule (2) pays 178
% against the optimum 154, 15.6% over; sheet-order
% insertion (3) is worse still at 190, because early
% requests claim the route and later pairs must thread
% through it, while regret insertion (5) reaches 162.
% Pair-relocate local search from rules 2 and 1 reaches
% 154 -- but on routes whose passengers ride 195 and
% 206 minutes in total against the optimum's 182:
% finishing together is not serving alike, which is why
% the exact solver optimises total ride second.  From
% rule 3 it stalls at 158, and only the exact solver
% proves that 154 is the floor at all.
%
% What the constraints cost, each re-solved exactly:
%   1 two seats instead of three: 168;
%   2 four seats: 154 -- the fourth seat is worthless
%     on this sheet, three already bind only where the
%     ride cap binds too;
%   3 ride cap tightened to 40: 164;
%   4 ride cap tightened to 45: still 154, but total
%     ride rises to 206 -- the cap forbids the one
%     55-minute ride and the replacement route spreads
%     the pain over everyone;
%   5 no ride cap at all: 146 -- the service promise
%     costs 8 minutes of vehicle time, 5.5%;
%   6 congestion: every travel time x1.25, cap kept:
%     185;
%   7 depot moved to (6, 0): 154, the same work from
%     the other side of the district;
%   8 one seat (never share, best order): 206 --
%     sharing saves 52 minutes, a quarter of the day,
%     against the best unshared route, and 90 against
%     the sheet-order taxi rule.
% Dropping one request (family drives them instead)
% saves between 13 and 35 minutes depending on who
% drops: request 6 is the expensive one, request 2
% nearly free because the vehicle passes anyway.
%
% Fleet question: split the six requests between two
% three-seat vehicles, both from the depot, minimising
% first the makespan (when the last passenger is home),
% then total vehicle minutes; and separately minimising
% total minutes.  One vehicle: done at 154.  Two
% vehicles finish at 91 but burn 170 minutes in total;
% the cheapest split by total minutes (168) gives one
% vehicle a single request and still finishes at 141.
% The second vehicle buys time, never minutes -- the
% same verdict as the second snow plough in step 1059,
% here with passengers waiting on it.

P = [-7 12 -2 3; 2 3 0 9; -9 -7 8 3; 12 -7 2 6; ...
     12 3 -4 4; -6 13 7 -3];
depot = [0 0];
Q = 3;
maxRide = 55;
n = size(P, 1);
D = distMatrix(P, depot);

fprintf('PARAM requests %d seats %d maxride %d depot %d %d\n', ...
    n, Q, maxRide, depot(1), depot(2));
for i = 1:n
    direct = abs(P(i, 1) - P(i, 3)) + abs(P(i, 2) - P(i, 4));
    fprintf('REQ %d %d %d %d %d direct %d\n', i, P(i, 1), ...
        P(i, 2), P(i, 3), P(i, 4), direct);
end

% ---- exact base optimum -------------------------------
[cost, route, rides] = dialaride(P, depot, Q, maxRide);
[~, totRide, worstRide, maxOn] = seqEval(P, D, route, ...
    Q, maxRide);
fprintf(['OPT cost %g totalride %g maxride %g ' ...
    'maxonboard %d\n'], cost, totRide, worstRide, maxOn);
fprintf('ROUTE%s\n', padStr(route, length(route)));
fprintf('RIDES%s\n', padStr(rides, n));

% ---- spanning-tree lower bound ------------------------
[mst, bound] = mstBound(P, depot);
fprintf('BOUND mst %d service %d bound %d\n', mst, ...
    bound - mst, bound);

% ---- thumb rules --------------------------------------
ruleSeq = cell(1, 8);
seq1 = zeros(1, 2 * n);
for i = 1:n
    seq1(2 * i - 1) = i;
    seq1(2 * i) = -i;
end
ruleSeq{1} = seq1;
ruleSeq{2} = nearestRule(P, D, Q, maxRide);
ruleSeq{3} = insertionRule(P, D, 1:n, Q, maxRide);
ruleSeq{4} = insertionRule(P, D, ...
    farthestOrder(P, depot), Q, maxRide);
ruleSeq{5} = regretRule(P, D, Q, maxRide);
ruleSeq{6} = localSearch(P, D, ruleSeq{2}, Q, maxRide);
ruleSeq{7} = localSearch(P, D, ruleSeq{3}, Q, maxRide);
ruleSeq{8} = localSearch(P, D, ruleSeq{1}, Q, maxRide);
for r = 1:8
    [rc, rt, rw, ~] = seqEval(P, D, ruleSeq{r}, Q, ...
        maxRide);
    fprintf(['RULE %d cost %g totalride %g maxride %g ' ...
        'seq%s\n'], r, rc, rt, rw, ...
        padStr(ruleSeq{r}, 2 * n));
end

% ---- constraint scenarios, each re-solved exactly ------
for s = 1:8
    Ps = P;
    depS = depot;
    qS = Q;
    mrS = maxRide;
    if s == 1
        qS = 2;
    elseif s == 2
        qS = 4;
    elseif s == 3
        mrS = 40;
    elseif s == 4
        mrS = 45;
    elseif s == 5
        mrS = Inf;
    elseif s == 6
        Ps = 1.25 * P;
        depS = 1.25 * depot;
    elseif s == 7
        depS = [6 0];
    elseif s == 8
        qS = 1;
    end
    [cs, ~, ridesS] = dialaride(Ps, depS, qS, mrS);
    fprintf('SCEN %d cost %g totalride %g\n', s, cs, ...
        sum(ridesS));
end

% ---- dropping one request -----------------------------
for k = 1:n
    keep = [1:k-1, k+1:n];
    ck = dialaride(P(keep, :), depot, Q, maxRide);
    fprintf('DROP %d cost %g saving %g\n', k, ck, cost - ck);
end

% ---- two-vehicle split --------------------------------
% Enumerate masks with request 1 in vehicle A; ties to
% the smallest mask, as the witness enumerates.
bestMake = Inf; bestMakeTot = Inf; bestMakeMask = -1;
bestTot = Inf; bestTotMask = -1;
bestMakeA = 0; bestMakeB = 0; bestTotA = 0; bestTotB = 0;
for mask = 1:(2^n - 2)
    if mod(mask, 2) == 0
        continue;
    end
    idxA = [];
    idxB = [];
    for i = 1:n
        if bitget(mask, i) == 1
            idxA = [idxA, i];
        else
            idxB = [idxB, i];
        end
    end
    ca = dialaride(P(idxA, :), depot, Q, maxRide);
    cb = dialaride(P(idxB, :), depot, Q, maxRide);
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
fprintf(['CREW2MAKE makespan %g total %g mask %d ' ...
    'a %g b %g\n'], bestMake, bestMakeTot, bestMakeMask, ...
    bestMakeA, bestMakeB);
fprintf('CREW2TOTAL total %g mask %d a %g b %g\n', ...
    bestTot, bestTotMask, bestTotA, bestTotB);

% =======================================================
function D = distMatrix(P, depot)
    % Manhattan distances between signed stops, indexed
    % by code + n + 1 so depot (code 0) sits in the
    % middle: rows/cols run -n..-1, 0, 1..n.
    n = size(P, 1);
    pts = zeros(2 * n + 1, 2);
    for i = 1:n
        pts(n + 1 - i, :) = P(i, 3:4);
        pts(n + 1 + i, :) = P(i, 1:2);
    end
    pts(n + 1, :) = depot;
    D = zeros(2 * n + 1, 2 * n + 1);
    for a = 1:(2 * n + 1)
        for b = 1:(2 * n + 1)
            D(a, b) = abs(pts(a, 1) - pts(b, 1)) + ...
                abs(pts(a, 2) - pts(b, 2));
        end
    end
end

function [cost, totRide, worstRide, maxOn] = ...
        seqEval(P, D, seq, Q, maxRide)
    % Simulate a signed stop sequence (possibly partial,
    % as during insertion): cost is completion including
    % the return to depot, Inf when precedence, capacity
    % or the ride cap is violated.  Boarding 3 minutes,
    % alighting 2; ride runs from end of boarding to
    % arrival at the delivery.
    n = size(P, 1);
    picked = zeros(1, n);
    pickTime = zeros(1, n);
    clock = 0;
    cur = n + 1;
    onboard = 0;
    maxOn = 0;
    totRide = 0;
    worstRide = 0;
    cost = Inf;
    for t = 1:length(seq)
        code = seq(t);
        arr = clock + D(cur, code + n + 1);
        if code > 0
            if picked(code) == 1 || onboard >= Q
                return;
            end
            picked(code) = 1;
            onboard = onboard + 1;
            if onboard > maxOn
                maxOn = onboard;
            end
            clock = arr + 3;
            pickTime(code) = clock;
        else
            i = -code;
            if picked(i) ~= 1
                return;
            end
            picked(i) = 2;
            ride = arr - pickTime(i);
            if ride > maxRide
                return;
            end
            totRide = totRide + ride;
            if ride > worstRide
                worstRide = ride;
            end
            onboard = onboard - 1;
            clock = arr + 2;
        end
        cur = code + n + 1;
    end
    cost = clock + D(cur, n + 1);
end

function seq = nearestRule(P, D, Q, maxRide)
    % Dispatcher's rule: repeatedly drive to the nearest
    % legal next stop -- a pickup while a seat is free,
    % or the delivery of a passenger on board whose ride
    % would still respect the cap.  Ties to the earliest
    % stop in node order [pickups, then deliveries].
    % The rule can strand a passenger past the cap; on
    % this sheet it serves everyone.
    n = size(P, 1);
    picked = zeros(1, n);
    pickTime = zeros(1, n);
    clock = 0;
    cur = n + 1;
    onboard = 0;
    seq = [];
    for step = 1:(2 * n)
        bestD = Inf;
        bestCode = 0;
        bestArr = 0;
        for side = 1:2
            for i = 1:n
                if side == 1
                    code = i;
                    if picked(i) ~= 0 || onboard >= Q
                        continue;
                    end
                else
                    code = -i;
                    if picked(i) ~= 1
                        continue;
                    end
                end
                d = D(cur, code + n + 1);
                arr = clock + d;
                if code < 0 && arr - pickTime(i) > maxRide
                    continue;
                end
                if d < bestD
                    bestD = d;
                    bestCode = code;
                    bestArr = arr;
                end
            end
        end
        if bestCode == 0
            return;
        end
        seq = [seq, bestCode];
        cur = bestCode + n + 1;
        if bestCode > 0
            picked(bestCode) = 1;
            onboard = onboard + 1;
            clock = bestArr + 3;
            pickTime(bestCode) = clock;
        else
            picked(-bestCode) = 2;
            onboard = onboard - 1;
            clock = bestArr + 2;
        end
    end
end

function cand = insertPair(seq, i, a, b)
    % Insert pickup i at position a and delivery -i at
    % position b of the original sequence (a <= b), in
    % the generation order the witness enumerates.
    L = length(seq);
    cand = [seq(1:a-1), i, seq(a:b-1), -i, seq(b:L)];
end

function seq = insertionRule(P, D, order, Q, maxRide)
    % Cheapest pair insertion: take requests in the given
    % order, insert each pickup/delivery pair at the
    % feasible positions minimising completion so far;
    % ties to the earliest positions in generation order.
    seq = [];
    for t = 1:length(order)
        i = order(t);
        L = length(seq);
        best = Inf;
        bestSeq = [];
        for a = 1:(L + 1)
            for b = a:(L + 1)
                cand = insertPair(seq, i, a, b);
                c = seqEval(P, D, cand, Q, maxRide);
                if c < best
                    best = c;
                    bestSeq = cand;
                end
            end
        end
        seq = bestSeq;
    end
end

function seq = regretRule(P, D, Q, maxRide)
    % Regret-2 insertion: at each step, for every
    % uninserted request find its cheapest and second
    % distinct feasible insertion costs; insert the
    % request whose regret (second minus cheapest) is
    % largest -- the one that loses most by waiting.
    % Ties to the smallest cheapest cost, then to the
    % earliest request; insertion positions as in
    % insertionRule.
    n = size(P, 1);
    left = ones(1, n);
    seq = [];
    for step = 1:n
        L = length(seq);
        pickI = 0;
        pickRegret = -Inf;
        pickC1 = Inf;
        pickSeq = [];
        for i = 1:n
            if left(i) == 0
                continue;
            end
            costs = [];
            c1 = Inf;
            bestSeq = [];
            for a = 1:(L + 1)
                for b = a:(L + 1)
                    cand = insertPair(seq, i, a, b);
                    c = seqEval(P, D, cand, Q, maxRide);
                    if c < Inf
                        costs = [costs, c];
                        if c < c1
                            c1 = c;
                            bestSeq = cand;
                        end
                    end
                end
            end
            c2 = c1;
            for t = 1:length(costs)
                if costs(t) > c1 && (c2 == c1 || ...
                        costs(t) < c2)
                    c2 = costs(t);
                end
            end
            regret = c2 - c1;
            if regret > pickRegret || (regret == ...
                    pickRegret && c1 < pickC1)
                pickRegret = regret;
                pickC1 = c1;
                pickI = i;
                pickSeq = bestSeq;
            end
        end
        seq = pickSeq;
        left(pickI) = 0;
    end
end

function ord = farthestOrder(P, depot)
    % Requests by decreasing depot-to-pickup distance,
    % ties to sheet order (selection sort, stated ties).
    n = size(P, 1);
    d = zeros(1, n);
    for i = 1:n
        d(i) = abs(depot(1) - P(i, 1)) + ...
            abs(depot(2) - P(i, 2));
    end
    ord = 1:n;
    for a = 1:n
        for b = a+1:n
            if d(ord(b)) > d(ord(a)) || (d(ord(b)) == ...
                    d(ord(a)) && ord(b) < ord(a))
                tmp = ord(a);
                ord(a) = ord(b);
                ord(b) = tmp;
            end
        end
    end
end

function seq = localSearch(P, D, seq, Q, maxRide)
    % Steepest descent over pair-relocate moves: take
    % one whole request out and reinsert its pair at
    % every feasible pair of positions.  Ties to the
    % lexicographically smallest sequence; move only on
    % strict improvement.
    n = size(P, 1);
    L = length(seq);
    best = seqEval(P, D, seq, Q, maxRide);
    improved = 1;
    while improved == 1
        improved = 0;
        candBest = best;
        candSeq = seq;
        for i = 1:n
            base = [];
            for t = 1:L
                if seq(t) ~= i && seq(t) ~= -i
                    base = [base, seq(t)];
                end
            end
            Lb = length(base);
            for a = 1:(Lb + 1)
                for b = a:(Lb + 1)
                    s = insertPair(base, i, a, b);
                    c = seqEval(P, D, s, Q, maxRide);
                    if c < candBest || (c == candBest && ...
                            lexLess(s, candSeq) == 1)
                        candBest = c;
                        candSeq = s;
                    end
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

function [mst, bound] = mstBound(P, depot)
    % Prim minimum spanning tree over depot plus all
    % stops; bound adds the unavoidable boarding and
    % alighting minutes (5 per request).
    n = size(P, 1);
    pts = [depot; P(:, 1:2); P(:, 3:4)];
    m = size(pts, 1);
    inTree = zeros(1, m);
    inTree(1) = 1;
    mst = 0;
    for step = 2:m
        bestD = Inf;
        bestJ = 0;
        for a = 1:m
            if inTree(a) == 0
                continue;
            end
            for b = 1:m
                if inTree(b) == 1
                    continue;
                end
                d = abs(pts(a, 1) - pts(b, 1)) + ...
                    abs(pts(a, 2) - pts(b, 2));
                if d < bestD
                    bestD = d;
                    bestJ = b;
                end
            end
        end
        mst = mst + bestD;
        inTree(bestJ) = 1;
    end
    bound = mst + 5 * n;
end

function s = padStr(v, n)
    % ' v1 v2 ...' padded to n entries, one fprintf.
    if length(v) < n
        v = [v zeros(1, n - length(v))];
    end
    s = sprintf(' %g', v(1:n));
end
