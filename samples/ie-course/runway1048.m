% Aircraft landing sequencing on a single runway
% (step 1048): eight arrivals are already in the holding
% pattern and the controller must choose the landing
% ORDER.  What order minimises the weighted delay cost
% when a heavy aircraft leaves a wake that forces the
% next aircraft to wait, and how much of that saving
% survives a fairness limit on how far any aircraft may
% be moved from its first-come-first-served slot?
%
% The course set already holds queueing staffing
% (staffing.m, erlangc.m), berth allocation
% (berthalloc.m) and mixed-model sequencing (mmseq.m),
% but none of them has the defining feature of runway
% sequencing: the separation between two consecutive
% landings depends on the ORDERED PAIR of wake
% categories, so the sequence itself creates or destroys
% runway capacity.  A light aircraft behind a heavy one
% needs the largest gap in the table; the same light
% aircraft ahead of the heavy one needs the smallest.
% This is the aircraft landing problem of Beasley and
% co-workers, with the constrained-position-shifting
% (CPS) fairness device used in practice: no aircraft
% may move more than k positions from its FCFS slot.
%
% Model, all data synthetic and stated below.  Aircraft
% are numbered in FCFS order (by earliest time E), so
% aircraft i holds FCFS position i.  Each aircraft has
% a wake category CAT (1 heavy, 2 medium, 3 light), an
% earliest landing time E (it cannot land before the
% holding pattern delivers it), a scheduled target time
% T, a delay cost W per minute landed after T (passenger
% connections, crew and fuel, in abstract cost units),
% and a latest time L = T + 18 beyond which it must
% divert, so a sequence landing any aircraft after its
% L is infeasible.  SEP(a,b) is the minimum minutes
% between a landing of category a and the next landing
% of category b.  Landing early is free (the gate is
% assumed available), so for a fixed sequence every
% aircraft lands as early as E and the separation from
% its predecessor allow; deliberate idling can never
% reduce a tardiness-only cost, and the timing of a
% sequence is therefore determined, not chosen.  The
% objective is sum_i W(i) * max(0, t(i) - T(i)).
%
% Exact solver: complete enumeration of the 8! = 40320
% sequences, held as one permutation matrix and priced
% position by position across all rows at once by the
% determined timing above, infeasible sequences
% rejected, ties counted and the lexicographically
% smallest optimum kept.  The same
% enumerator re-solves the CPS curve, the delay-cost
% sensitivity and every fragility scenario, so every
% optimum printed is exact for its stated instance.
% The witness re-derives all of it in Python by brute
% force over itertools.permutations and again by a
% subset DP with Pareto (time, cost) frontiers.
%
% Thumb rules priced on the same numbers:
%   1 FCFS, by earliest time E (the baseline);
%   2 earliest target time first (EDD);
%   3 heavy first, then medium, then light, target
%     time inside a category;
%   4 light first, then medium, then heavy;
%   5 ATC dispatch: repeatedly land the aircraft with
%     the highest apparent-tardiness priority
%     W(i) * exp(-max(T(i)-ready(i),0) / (K * pbar)),
%     K = 2, pbar the mean separation, ready(i) the
%     earliest i could land next;
%   6 greedy cheapest append: repeatedly append the
%     aircraft whose addition raises the partial
%     sequence cost least;
%   7 cheapest insertion: insert the aircraft one by
%     one in FCFS order, each at the position that
%     makes the partial sequence cheapest;
%   8 steepest swap/insertion local search from FCFS,
%     feasible neighbours only.
% Dispatch rules 5 and 6 do not look at the latest
% times; their feasibility is reported, not assumed.
% All ties go to the lowest aircraft number, except
% insertion, where ties go to the earliest position.
%
% Fairness curve: exact optimum under CPS k = 0,1,2,3
% (k = 0 is FCFS itself).  Sensitivity: the optimum is
% re-solved with the delay cost W(5) of the aircraft
% the base optimum sacrifices raised to 4, 5, 6 and 7.
%
% Fragility scenarios, each re-solved exactly with the
% base optimal sequence held fixed (its cost,
% feasibility and regret recorded; where the held
% sequence is infeasible, a naive patch is also priced:
% relocate the first violated aircraft to its cheapest
% feasible position, everything else unchanged):
%   1 low visibility: every separation grows by 1;
%   2 aircraft 5 declares minimum fuel: L(5) = 16;
%   3 aircraft 1 is late inbound: E(1) = 8, target
%     unchanged;
%   4 runway inspection: no landing in [12, 16);
%   5 aircraft 6 is a heavier variant: category M -> H;
%   6 aircraft 8 feeds a connection bank: T(8) = 12
%     and W(8) = 20;
%   7 stronger wake behind heavies: the heavy row of
%     SEP grows by 1;
%   8 aircraft 2 is cancelled: seven aircraft remain.

N = 8;
CAT = [1 3 2 1 3 2 3 2];        % 1 heavy, 2 medium, 3 light
E   = [0 1 2 4 5 7 9 11];       % earliest landing
TT  = [6 4 7 12 9 13 14 17];    % scheduled target
W   = [10 4 6 12 3 8 5 7];      % delay cost per minute
L   = TT + 18;                  % latest landing (divert)
SEP = [4 5 6; 3 3 4; 2 2 2];    % leader row, follower column
CLOSED = [0 0];                 % no closure in the base case
JOBS = 1:N;

for i = 1:N
    fprintf('AC %d cat %d E %d T %d W %d L %d\n', ...
        i, CAT(i), E(i), TT(i), W(i), L(i));
end
for a = 1:3
    fprintf('SEPROW %d %d %d %d\n', a, SEP(a,1), SEP(a,2), SEP(a,3));
end

% ---- exact base optimum -------------------------------
[optCost, optSeq, nOpt, nFeas] = solveExact(JOBS, SEP, ...
    E, TT, W, CAT, L, CLOSED, 99);
[~, optTimes, ~] = evaluate(optSeq, SEP, E, TT, W, CAT, L, CLOSED);
tard = zeros(1, N); waitSum = 0; maxShift = 0;
for k = 1:N
    tard(k) = max(0, optTimes(k) - TT(optSeq(k)));
    waitSum = waitSum + optTimes(k) - E(optSeq(k));
    maxShift = max(maxShift, abs(k - optSeq(k)));
end
fprintf(['OPT cost %d makespan %d totalTard %d maxTard %d ' ...
    'nTardy %d waitSum %d nOpt %d nFeas %d maxShift %d ' ...
    'seq%s times%s\n'], ...
    optCost, optTimes(N), sum(tard), max(tard), ...
    sum(tard > 0), waitSum, nOpt, nFeas, maxShift, ...
    padStr(optSeq, N, 0), padStr(optTimes, N, -1));

% ---- thumb rules --------------------------------------
ruleSeq = zeros(8, N); ruleSteps = -ones(1, 8);
ruleSeq(1, :) = sortBy(E, E, N);                 % FCFS
ruleSeq(2, :) = sortBy(TT, E, N);                % EDD
ruleSeq(3, :) = sortBy(CAT, TT, N);              % heavy first
ruleSeq(4, :) = sortBy(-CAT, TT, N);             % light first
ruleSeq(5, :) = atcRule(SEP, E, TT, W, CAT, N);  % ATC dispatch
ruleSeq(6, :) = greedyRule(SEP, E, TT, W, CAT, L, N);
ruleSeq(7, :) = insertionRule(SEP, E, TT, W, CAT, L, N);
[ruleSeq(8, :), ruleSteps(8)] = localSearch(ruleSeq(1, :), ...
    SEP, E, TT, W, CAT, L, CLOSED);
for r = 1:8
    seq = ruleSeq(r, :);
    [c, times, feas] = evaluate(seq, SEP, E, TT, W, CAT, L, CLOSED);
    fprintf('RULE %d cost %d feas %d steps %d seq%s times%s\n', ...
        r, c, feas, ruleSteps(r), padStr(seq, N, 0), ...
        padStr(times, N, -1));
end

% ---- fairness curve: constrained position shifting ----
for k = 0:3
    [c, seq, ~, nf] = solveExact(JOBS, SEP, E, TT, W, CAT, ...
        L, CLOSED, k);
    [~, times, ~] = evaluate(seq, SEP, E, TT, W, CAT, L, CLOSED);
    fprintf('CPS %d cost %d nFeas %d seq%s times%s\n', ...
        k, c, nf, padStr(seq, N, 0), padStr(times, N, -1));
end

% ---- sensitivity: delay cost of aircraft 5 ------------
for w5 = [4 5 6 7]
    W2 = W; W2(5) = w5;
    [c, seq, ~, ~] = solveExact(JOBS, SEP, E, TT, W2, CAT, ...
        L, CLOSED, 99);
    [~, times, ~] = evaluate(seq, SEP, E, TT, W2, CAT, L, CLOSED);
    pos5 = find(seq == 5);
    fprintf('W5 %d cost %d pos5 %d seq%s times%s\n', ...
        w5, c, pos5, padStr(seq, N, 0), padStr(times, N, -1));
end

% ---- fragility scenarios ------------------------------
for s = 1:8
    sep = SEP; e = E; tt = TT; w = W; cat = CAT;
    latest = L; closed = CLOSED; jobs = JOBS; held = optSeq;
    if s == 1
        sep = SEP + 1;
    elseif s == 2
        latest(5) = 16;
    elseif s == 3
        e(1) = 8;
    elseif s == 4
        closed = [12 16];
    elseif s == 5
        cat(6) = 1;
    elseif s == 6
        tt(8) = 12; w(8) = 20;
    elseif s == 7
        sep(1, :) = SEP(1, :) + 1;
    elseif s == 8
        jobs = [1 3 4 5 6 7 8];
        held = optSeq(optSeq ~= 2);
    end
    n = length(jobs);
    [c, seq, ~, ~] = solveExact(jobs, sep, e, tt, w, cat, ...
        latest, closed, 99);
    [~, times, ~] = evaluate(seq, sep, e, tt, w, cat, ...
        latest, closed);
    [heldCost, heldTimes, heldFeas] = evaluate(held, sep, e, ...
        tt, w, cat, latest, closed);
    if heldFeas
        regret = heldCost - c;
        patch = held; patchCost = heldCost; patchFeas = 1;
    else
        regret = -1;
        [patch, patchCost, patchFeas] = naivePatch(held, ...
            heldTimes, sep, e, tt, w, cat, latest, closed);
    end
    fprintf(['SCEN %d n %d opt %d held %d heldFeas %d ' ...
        'regret %d patch %d patchFeas %d seq%s times%s ' ...
        'heldTimes%s patchSeq%s\n'], ...
        s, n, c, heldCost, heldFeas, regret, patchCost, ...
        patchFeas, padStr(seq, N, 0), padStr(times, N, -1), ...
        padStr(heldTimes, N, -1), padStr(patch, N, 0));
end

% =======================================================
function [cost, times, feas] = evaluate(seq, sep, e, tt, w, ...
        cat, latest, closed)
    % Determined timing: land as early as E and the
    % separation from the predecessor allow, waiting out
    % a runway closure window [closed(1), closed(2)).
    n = length(seq);
    times = zeros(1, n); cost = 0; feas = 1;
    for k = 1:n
        i = seq(k);
        if k == 1
            t = e(i);
        else
            t = max(e(i), times(k-1) + sep(cat(seq(k-1)), cat(i)));
        end
        if closed(2) > closed(1) && t >= closed(1) && t < closed(2)
            t = closed(2);
        end
        times(k) = t;
        cost = cost + w(i) * max(0, t - tt(i));
        if t > latest(i)
            feas = 0;
        end
    end
end

function [bestCost, bestSeq, nOpt, nFeas] = solveExact(jobs, ...
        sep, e, tt, w, cat, latest, closed, cpsK)
    % Enumerate every sequence of jobs as a permutation
    % matrix and price all rows together, position by
    % position; keep the lexicographically smallest
    % cheapest feasible sequence, count optima and
    % feasible sequences.  cpsK bounds |position -
    % aircraft number| because aircraft are numbered in
    % FCFS order; 99 = no bound.
    n = length(jobs);
    P = perms(jobs);
    maxId = max(jobs);
    S = zeros(maxId, maxId);   % separation by aircraft pair
    for i = 1:maxId
        for j = 1:maxId
            S(i, j) = sep(cat(i), cat(j));
        end
    end
    t = e(P(:, 1))';
    if closed(2) > closed(1)
        t(t >= closed(1) & t < closed(2)) = closed(2);
    end
    cost = w(P(:, 1))' .* max(0, t - tt(P(:, 1))');
    feas = t <= latest(P(:, 1))';
    for k = 2:n
        idx = P(:, k-1) + (P(:, k) - 1) * maxId;
        t = max(e(P(:, k))', t + S(idx));
        if closed(2) > closed(1)
            t(t >= closed(1) & t < closed(2)) = closed(2);
        end
        cost = cost + w(P(:, k))' .* max(0, t - tt(P(:, k))');
        feas = feas & (t <= latest(P(:, k))');
    end
    if cpsK < 99
        feas = feas & all(abs(P - repmat(1:n, size(P, 1), 1)) ...
            <= cpsK, 2);
    end
    nFeas = sum(feas);
    if nFeas == 0
        bestCost = Inf; bestSeq = jobs; nOpt = 0;
        return;
    end
    bestCost = min(cost(feas));
    cand = P(cost == bestCost & feas, :);
    nOpt = size(cand, 1);
    cand = sortrows(cand);
    bestSeq = cand(1, :);
end

function seq = sortBy(key1, key2, n)
    % Indices 1..n sorted by (key1, key2, index).
    seq = 1:n;
    for a = 1:n-1
        for b = a+1:n
            i = seq(a); j = seq(b);
            if key1(j) < key1(i) || (key1(j) == key1(i) && ...
                    (key2(j) < key2(i) || ...
                    (key2(j) == key2(i) && j < i)))
                seq(a) = j; seq(b) = i;
            end
        end
    end
end

function seq = atcRule(sep, e, tt, w, cat, n)
    pbar = mean(sep(:)); K = 2;
    remaining = 1:n; seq = zeros(1, n); tNow = 0; prev = 0;
    for k = 1:n
        bestI = 0; bestPr = -Inf;
        for r = 1:length(remaining)
            i = remaining(r);
            if prev == 0
                ready = e(i);
            else
                ready = max(e(i), tNow + sep(cat(prev), cat(i)));
            end
            pr = w(i) * exp(-max(tt(i) - ready, 0) / (K * pbar));
            if pr > bestPr
                bestPr = pr; bestI = i; bestReady = ready;
            end
        end
        seq(k) = bestI; tNow = bestReady; prev = bestI;
        remaining = remaining(remaining ~= bestI);
    end
end

function seq = greedyRule(sep, e, tt, w, cat, latest, n)
    remaining = 1:n; seq = [];
    for k = 1:n
        bestI = 0; bestC = Inf;
        for r = 1:length(remaining)
            i = remaining(r);
            [c, ~, ~] = evaluate([seq i], sep, e, tt, w, cat, ...
                latest, [0 0]);
            if c < bestC
                bestC = c; bestI = i;
            end
        end
        seq = [seq bestI];
        remaining = remaining(remaining ~= bestI);
    end
end

function seq = insertionRule(sep, e, tt, w, cat, latest, n)
    seq = [];
    for i = 1:n
        bestPos = 1; bestC = Inf; bestSeq = [i];
        for pos = 1:length(seq)+1
            cand = [seq(1:pos-1) i seq(pos:end)];
            [c, ~, ~] = evaluate(cand, sep, e, tt, w, cat, ...
                latest, [0 0]);
            if c < bestC
                bestC = c; bestPos = pos; bestSeq = cand;
            end
        end
        seq = bestSeq;
    end
end

function [seq, steps] = localSearch(seq, sep, e, tt, w, cat, ...
        latest, closed)
    % Steepest feasible swap/insertion descent; swaps
    % scanned first, then insertions, first best kept.
    n = length(seq); steps = 0;
    [cur, ~, ~] = evaluate(seq, sep, e, tt, w, cat, latest, closed);
    while true
        bestC = cur; bestSeq = seq;
        for a = 1:n-1
            for b = a+1:n
                cand = seq; cand(a) = seq(b); cand(b) = seq(a);
                [c, ~, feas] = evaluate(cand, sep, e, tt, w, ...
                    cat, latest, closed);
                if feas && c < bestC
                    bestC = c; bestSeq = cand;
                end
            end
        end
        for a = 1:n
            for b = 1:n
                if a == b
                    continue;
                end
                rest = seq(seq ~= seq(a));
                cand = [rest(1:b-1) seq(a) rest(b:end)];
                [c, ~, feas] = evaluate(cand, sep, e, tt, w, ...
                    cat, latest, closed);
                if feas && c < bestC
                    bestC = c; bestSeq = cand;
                end
            end
        end
        if bestC >= cur
            break;
        end
        seq = bestSeq; cur = bestC; steps = steps + 1;
    end
end

function [patch, patchCost, patchFeas] = naivePatch(held, ...
        heldTimes, sep, e, tt, w, cat, latest, closed)
    % Relocate the first violated aircraft to its
    % cheapest feasible position, rest unchanged.
    n = length(held); bad = 0;
    for k = 1:n
        if heldTimes(k) > latest(held(k))
            bad = held(k); break;
        end
    end
    rest = held(held ~= bad);
    patch = held; patchCost = Inf; patchFeas = 0;
    for pos = 1:n
        cand = [rest(1:pos-1) bad rest(pos:end)];
        [c, ~, feas] = evaluate(cand, sep, e, tt, w, cat, ...
            latest, closed);
        if feas && c < patchCost
            patch = cand; patchCost = c; patchFeas = 1;
        end
    end
end

function s = padStr(v, n, pad)
    % ' v1 v2 ...' padded to n entries, as one string so
    % each record prints in a single fprintf call.
    if length(v) < n
        v = [v pad * ones(1, n - length(v))];
    end
    s = sprintf(' %d', v(1:n));
end
