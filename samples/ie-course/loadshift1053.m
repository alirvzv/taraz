% Flexible-load shifting under a time-of-use tariff and
% an excess-demand charge (step 1053): a factory must
% run four deferrable processes tomorrow -- precooling,
% a batch oven, CIP water heating and fleet EV charging
% -- each for a stated number of hours inside its own
% window, on top of an inflexible baseline load.  In
% which hours should each process run when energy is
% priced by the hour but every kilowatt by which the
% day's peak exceeds the contracted capacity is billed
% again as excess demand?
%
% The course set already holds EOQ with quantity
% discounts (eoqdisc.m), Wagner-Whitin lot sizing
% (ww.m) and queueing staffing (staffing.m), but none
% of them has the defining feature of load shifting:
% the demand charge is levied on the MAXIMUM of the
% total load, so the marginal cost of an hour depends
% on what every other process does in that hour, and
% the naive rule "run everything in the cheapest hours"
% manufactures a new peak exactly where it saves
% energy.  This is the demand-side-management /
% energy-aware scheduling problem of industrial energy
% management: valley filling under a contracted
% capacity, priced against the tariff as written.
%
% Model, all data synthetic and stated below.  Ten
% hourly periods.  B(t) is the inflexible baseline in
% kW, C(t) the energy price in cents per kWh, G(t) the
% grid emission factor in g per kWh (reported, not
% optimised: the cheapest hours are the dirtiest in
% this tariff).  Job j draws P(j) kW when on, must run
% H(j) whole hours inside its window A(j)..W(j), and is
% preemptible between hours at no cost.  The contracted
% capacity K = 185 kW equals the baseline peak and is
% already paid for; the decision cost of a schedule is
%   sum over job-hours P(j)*C(t)                (energy)
%   + D * max(0, peak - K),   D = 40 cents/kW   (excess)
% with peak the maximum total load.  Baseline energy
% and the contract itself are sunk and excluded, so
% every number below is money the schedule controls.
%
% Exact solver: for a candidate peak cap, the cheapest
% flexible energy under that cap is a shortest path
% over (period, remaining hours of every job), solved
% by backward dynamic programming for all candidate
% caps at once -- caps are the values B(t) plus a
% subset sum of job powers, the only peaks a schedule
% can actually attain.  The optimum is the cap
% minimising energy + D*max(0, cap-K), ties to the
% smallest cap, and one optimal schedule is rebuilt by
% a forward greedy pass over the DP table, ties to the
% lexicographically smallest on/off matrix read period
% by period, job 1 first, off before on.  The same
% solver re-prices the demand-charge sensitivity and
% every fragility scenario, so every optimum printed
% is exact for its stated instance.  The witness
% re-derives all of it in Python by complete
% enumeration of the 1,852,200 schedules and again by
% an independent DP.
%
% Thumb rules priced on the same numbers:
%   1 as soon as possible: every job in its first
%     H window hours;
%   2 as late as possible: every job in its last
%     H window hours;
%   3 cheapest hours per job, earliest tie-break --
%     the price-only rule that ignores the peak;
%   4 cheapest hours per job, latest tie-break;
%   5 valley filling in job order: each job in turn
%     takes its cheapest hours that keep the total at
%     or under K, spilling over only if it cannot fit;
%   6 valley filling largest job first;
%   7 steepest local search from rule 3, moving one
%     job-hour at a time;
%   8 steepest local search from rule 1.
% Local-search ties go to the lexicographically
% smallest schedule (job hour-lists in job order).
%
% Sensitivity: the optimum is re-solved at excess
% rates D = 0, 5, 10, 20, 40, 80, and the Pareto curve
% of cheapest flexible energy against peak cap is
% printed from the base DP table.
%
% Fragility scenarios, each re-solved exactly with the
% base optimal schedule held fixed (its cost,
% feasibility and regret recorded; where the held
% schedule is infeasible, a naive patch is also priced:
% the cheapest feasible schedule that changes at most
% one job's hours, everything else held):
%   1 early price spike: C(1) = C(2) = 16;
%   2 heat wave: baseline +25 kW in periods 5..7, so
%     the baseline alone breaches the contract;
%   3 the oven needs a third hour: H(2) = 3;
%   4 the fleet leaves earlier: W(4) = 8;
%   5 the excess rate falls: D = 5;
%   6 CIP water heating is cancelled: job 3 removed;
%   7 the oven is uprated: P(2) = 80 kW;
%   8 the contract is renegotiated up: K = 200 kW.

T = 10;
B = [70 85 105 135 165 185 175 150 120 95];   % baseline kW
C = [4 4 5 7 10 13 12 9 6 5];                % cents/kWh
G = [820 820 780 700 620 540 520 580 660 740]; % g/kWh
P = [40 60 25 50];    % kW when on: precool, oven, CIP, EV
H = [3 2 3 2];        % hours required
A = [1 2 1 4];        % window opens
W = [7 8 10 10];      % window closes
K = 185;              % contracted capacity, kW
D = 40;               % excess-demand rate, cents/kW
NJ = length(P);
MAXH = max(H);

fprintf('PARAM T %d K %d D %d nJobs %d maxH %d\n', ...
    T, K, D, NJ, MAXH);
fprintf('BLINE%s\n', padStr(B, T, 0));
fprintf('CLINE%s\n', padStr(C, T, 0));
fprintf('GLINE%s\n', padStr(G, T, 0));
for j = 1:NJ
    fprintf('JOB %d P %d H %d A %d W %d\n', ...
        j, P(j), H(j), A(j), W(j));
end

% ---- exact base optimum -------------------------------
[cost, flexE, peak, sched, caps, ecap] = solveExact( ...
    B, C, P, H, A, W, D, K);
[~, ~, ~, excess, emis, load] = evaluate( ...
    B, C, G, P, H, A, W, D, K, sched);
fprintf(['OPT cost %d flexE %d peak %d excess %d emis %d ' ...
    'sched%s load%s\n'], cost, flexE, peak, excess, emis, ...
    padStr(flatSched(sched, NJ, MAXH), NJ * MAXH, 0), ...
    padStr(load, T, 0));
optSched = sched;

% ---- thumb rules --------------------------------------
ruleSched = cell(1, 8);
ruleSteps = -ones(1, 8);
ruleSched{1} = edgeSched(H, A, W, NJ, MAXH, 1);
ruleSched{2} = edgeSched(H, A, W, NJ, MAXH, 0);
ruleSched{3} = cheapSched(C, H, A, W, NJ, MAXH, 0);
ruleSched{4} = cheapSched(C, H, A, W, NJ, MAXH, 1);
ruleSched{5} = valleySched(B, C, P, H, A, W, K, ...
    NJ, MAXH, [1 2 3 4]);
[~, bigOrder] = sort(-P);
ruleSched{6} = valleySched(B, C, P, H, A, W, K, ...
    NJ, MAXH, bigOrder);
[ruleSched{7}, ruleSteps(7)] = localSearch( ...
    B, C, G, P, H, A, W, D, K, ruleSched{3});
[ruleSched{8}, ruleSteps(8)] = localSearch( ...
    B, C, G, P, H, A, W, D, K, ruleSched{1});
for r = 1:8
    [rc, rflex, rpeak, rexcess, remis, ~] = evaluate( ...
        B, C, G, P, H, A, W, D, K, ruleSched{r});
    fprintf(['RULE %d cost %d flexE %d peak %d excess %d ' ...
        'emis %d steps %d sched%s\n'], r, rc, rflex, rpeak, ...
        rexcess, remis, ruleSteps(r), ...
        padStr(flatSched(ruleSched{r}, NJ, MAXH), NJ * MAXH, 0));
end

% ---- Pareto curve: cheapest energy by peak cap --------
bestSoFar = Inf;
for i = 1:length(caps)
    if ecap(i) < bestSoFar
        bestSoFar = ecap(i);
        fprintf('PARETO cap %d flexE %d\n', caps(i), ecap(i));
    end
end

% ---- sensitivity: excess-demand rate ------------------
for dVal = [0 5 10 20 40 80]
    [dc, dflex, dpeak, dsched, ~, ~] = solveExact( ...
        B, C, P, H, A, W, dVal, K);
    [~, ~, ~, dexcess, demis, ~] = evaluate( ...
        B, C, G, P, H, A, W, dVal, K, dsched);
    fprintf(['DSENS %d cost %d flexE %d peak %d excess %d ' ...
        'emis %d sched%s\n'], dVal, dc, dflex, dpeak, ...
        dexcess, demis, ...
        padStr(flatSched(dsched, NJ, MAXH), NJ * MAXH, 0));
end

% ---- fragility scenarios ------------------------------
for s = 1:8
    b = B; c = C; p = P; h = H; a = A; w = W;
    dVal = D; kVal = K; held = optSched;
    if s == 1
        c(1) = 16; c(2) = 16;
    elseif s == 2
        b(5:7) = b(5:7) + 25;
    elseif s == 3
        h(2) = 3;
    elseif s == 4
        w(4) = 8;
    elseif s == 5
        dVal = 5;
    elseif s == 6
        p = P([1 2 4]); h = H([1 2 4]);
        a = A([1 2 4]); w = W([1 2 4]);
        held = optSched([1 2 4], :);
    elseif s == 7
        p(2) = 80;
    elseif s == 8
        kVal = 200;
    end
    n = length(p);
    [sc, sflex, speak, ssched, ~, ~] = solveExact( ...
        b, c, p, h, a, w, dVal, kVal);
    [~, ~, ~, ~, semis, ~] = evaluate( ...
        b, c, G, p, h, a, w, dVal, kVal, ssched);
    [heldCost, ~, ~, ~, ~, ~, heldFeas] = evaluateF( ...
        b, c, G, p, h, a, w, dVal, kVal, held);
    if heldFeas
        regret = heldCost - sc;
        patch = held; patchCost = heldCost; patchFeas = 1;
    else
        regret = -1;
        [patch, patchCost, patchFeas] = naivePatch( ...
            b, c, G, p, h, a, w, dVal, kVal, held);
    end
    fprintf(['SCEN %d nJobs %d opt %d optFlexE %d optPeak %d ' ...
        'optEmis %d held %d heldFeas %d regret %d patch %d ' ...
        'patchFeas %d optSched%s heldSched%s patchSched%s\n'], ...
        s, n, sc, sflex, speak, semis, heldCost, heldFeas, ...
        regret, patchCost, patchFeas, ...
        padStr(flatSched(ssched, NJ, MAXH), NJ * MAXH, 0), ...
        padStr(flatSched(held, NJ, MAXH), NJ * MAXH, 0), ...
        padStr(flatSched(patch, NJ, MAXH), NJ * MAXH, 0));
end

% =======================================================
function [cost, flexE, peak, sched, caps, ecap] = ...
        solveExact(B, C, P, H, A, W, D, K)
    % Exact optimum by cap decomposition: batched
    % backward DP over (period, remaining hours) gives
    % the cheapest flexible energy ecap(i) under every
    % candidate peak cap caps(i); the best cap prices
    % the excess demand.  One optimal schedule is then
    % rebuilt from a single-cap DP table.
    T = length(B); n = length(P); maxH = max(H);
    stride = ones(1, n);
    for j = 2:n
        stride(j) = stride(j - 1) * (H(j - 1) + 1);
    end
    S = stride(n) * (H(n) + 1);
    nMask = 2 ^ n;
    BIT = zeros(nMask, n);
    for j = 1:n
        BIT(:, j) = mod(floor((0:nMask - 1)' / 2 ^ (n - j)), 2);
    end
    % BIT row m holds the on/off bits in job order, and
    % rows are enumerated in lexicographic bit order
    % (job 1 first, off before on); the row index is
    % only a label.
    LOADM = (BIT * P')';
    REM = zeros(S, n);
    for j = 1:n
        REM(:, j) = mod(floor((0:S - 1)' / stride(j)), H(j) + 1);
    end
    TRANS = zeros(S, nMask);
    baseIdx = (1:S)';
    for m = 1:nMask
        valid = ones(S, 1);
        for j = 1:n
            if BIT(m, j) > 0
                valid = valid .* (REM(:, j) >= 1);
            end
        end
        TRANS(:, m) = (baseIdx - sum(BIT(m, :) .* stride)) .* valid;
    end
    WINOK = ones(T, nMask);
    for t = 1:T
        for m = 1:nMask
            for j = 1:n
                if BIT(m, j) > 0 && (t < A(j) || t > W(j))
                    WINOK(t, m) = 0;
                end
            end
        end
    end
    capVals = [];
    for t = 1:T
        capVals = [capVals B(t) + LOADM];
    end
    caps = unique(capVals(capVals >= max(B)));
    nCap = length(caps);
    V = Inf * ones(S, nCap);
    V(1, :) = 0;
    for t = T:-1:1
        Vc = Inf * ones(S, nCap);
        for m = 1:nMask
            if ~WINOK(t, m)
                continue;
            end
            cols = find(caps >= B(t) + LOADM(m));
            if isempty(cols)
                continue;
            end
            tr = TRANS(:, m);
            valid = tr > 0;
            cand = Inf * ones(S, length(cols));
            cand(valid, :) = C(t) * LOADM(m) + V(tr(valid), cols);
            Vc(:, cols) = min(Vc(:, cols), cand);
        end
        V = Vc;
    end
    ecap = V(S, :);
    totals = ecap + D * max(0, caps - K);
    kStar = 1;
    for i = 2:nCap
        if totals(i) < totals(kStar)
            kStar = i;
        end
    end
    capStar = caps(kStar);
    flexE = ecap(kStar);
    cost = totals(kStar);
    % Single-cap DP table for reconstruction.  Masks are
    % already enumerated in lexicographic bit order
    % (job 1 first, off before on), so the first mask
    % attaining the DP value at each period gives the
    % lexicographically smallest on/off matrix.
    Vall = Inf * ones(T + 1, S);
    Vall(T + 1, 1) = 0;
    for t = T:-1:1
        Vc = Inf * ones(1, S);
        for m = 1:nMask
            if ~WINOK(t, m)
                continue;
            end
            if B(t) + LOADM(m) > capStar
                continue;
            end
            tr = TRANS(:, m);
            valid = tr > 0;
            cand = Inf * ones(S, 1);
            cand(valid) = C(t) * LOADM(m) + Vall(t + 1, tr(valid))';
            Vc = min(Vc, cand');
        end
        Vall(t, :) = Vc;
    end
    ON = zeros(n, T);
    s = S;
    for t = 1:T
        for m = 1:nMask
            if ~WINOK(t, m)
                continue;
            end
            if B(t) + LOADM(m) > capStar
                continue;
            end
            tr = TRANS(s, m);
            if tr == 0
                continue;
            end
            if C(t) * LOADM(m) + Vall(t + 1, tr) == Vall(t, s)
                ON(:, t) = BIT(m, :)';
                s = tr;
                break;
            end
        end
    end
    sched = zeros(n, maxH);
    load = B;
    for j = 1:n
        hrs = find(ON(j, :) > 0);
        sched(j, 1:length(hrs)) = hrs;
        load = load + P(j) * ON(j, :);
    end
    peak = max(load);
end

function [cost, flexE, peak, excess, emis, load] = ...
        evaluate(B, C, G, P, H, A, W, D, K, sched)
    [cost, flexE, peak, excess, emis, load, ~] = ...
        evaluateF(B, C, G, P, H, A, W, D, K, sched);
end

function [cost, flexE, peak, excess, emis, load, feas] = ...
        evaluateF(B, C, G, P, H, A, W, D, K, sched)
    % Price a schedule (job hour-lists, zero-padded) and
    % check feasibility: exactly H(j) distinct hours,
    % all inside the window.
    n = length(P);
    load = B; flexE = 0; emis = 0; feas = 1;
    for j = 1:n
        cnt = 0;
        for q = 1:size(sched, 2)
            t = sched(j, q);
            if t > 0
                cnt = cnt + 1;
                if t < A(j) || t > W(j)
                    feas = 0;
                end
                for q2 = 1:q - 1
                    if sched(j, q2) == t
                        feas = 0;
                    end
                end
                load(t) = load(t) + P(j);
                flexE = flexE + P(j) * C(t);
                emis = emis + P(j) * G(t);
            end
        end
        if cnt ~= H(j)
            feas = 0;
        end
    end
    peak = max(load);
    excess = max(0, peak - K);
    cost = flexE + D * excess;
end

function sched = edgeSched(H, A, W, n, maxH, earliest)
    sched = zeros(n, maxH);
    for j = 1:n
        if earliest
            sched(j, 1:H(j)) = A(j):A(j) + H(j) - 1;
        else
            sched(j, 1:H(j)) = W(j) - H(j) + 1:W(j);
        end
    end
end

function sched = cheapSched(C, H, A, W, n, maxH, lateTie)
    sched = zeros(n, maxH);
    for j = 1:n
        win = A(j):W(j);
        if lateTie
            key = [C(win)' -win'];
        else
            key = [C(win)' win'];
        end
        [~, ord] = sortrows(key);
        pick = sort(win(ord(1:H(j))));
        sched(j, 1:H(j)) = pick;
    end
end

function sched = valleySched(B, C, P, H, A, W, K, ...
        n, maxH, order)
    % Each job in turn takes its cheapest window hours
    % that keep the running total at or under K; if
    % fewer than H(j) such hours exist it spills into
    % its cheapest remaining hours.
    sched = zeros(n, maxH);
    load = B;
    for oi = 1:n
        j = order(oi);
        win = A(j):W(j);
        key = [C(win)' win'];
        [~, ord] = sortrows(key);
        ranked = win(ord);
        pick = [];
        for q = 1:length(ranked)
            t = ranked(q);
            if length(pick) < H(j) && load(t) + P(j) <= K
                pick = [pick t];
            end
        end
        for q = 1:length(ranked)
            t = ranked(q);
            if length(pick) < H(j) && ~any(pick == t)
                pick = [pick t];
            end
        end
        pick = sort(pick);
        sched(j, 1:H(j)) = pick;
        for q = 1:length(pick)
            load(pick(q)) = load(pick(q)) + P(j);
        end
    end
end

function [sched, steps] = localSearch(B, C, G, P, H, ...
        A, W, D, K, start)
    % Steepest descent moving one job-hour at a time;
    % ties to the lexicographically smallest schedule.
    sched = start;
    [cur, ~, ~, ~, ~, ~] = evaluate(B, C, G, P, H, A, W, ...
        D, K, sched);
    steps = 0;
    n = length(P);
    while 1
        best = sched; bestCost = cur; improved = 0;
        for j = 1:n
            hrs = sched(j, sched(j, :) > 0);
            for oi = 1:length(hrs)
                for t = A(j):W(j)
                    if any(hrs == t)
                        continue;
                    end
                    cand = sched;
                    newHrs = sort([hrs(hrs ~= hrs(oi)) t]);
                    cand(j, :) = 0;
                    cand(j, 1:H(j)) = newHrs;
                    [cc, ~, ~, ~, ~, ~] = evaluate(B, C, G, ...
                        P, H, A, W, D, K, cand);
                    if cc < bestCost || (cc == bestCost ...
                            && improved ...
                            && lexLess(cand, best))
                        best = cand; bestCost = cc;
                        improved = 1;
                    end
                end
            end
        end
        if ~improved
            break;
        end
        sched = best; cur = bestCost; steps = steps + 1;
    end
end

function [patch, patchCost, patchFeas] = naivePatch( ...
        B, C, G, P, H, A, W, D, K, held)
    % Cheapest feasible schedule differing from held in
    % at most one job's hours; ties lexicographic.
    n = length(P);
    patch = held; patchCost = Inf; patchFeas = 0;
    for j = 1:n
        comb = nchoosek(A(j):W(j), H(j));
        for r = 1:size(comb, 1)
            cand = held;
            cand(j, :) = 0;
            cand(j, 1:H(j)) = comb(r, :);
            [cc, ~, ~, ~, ~, ~, feas] = evaluateF(B, C, G, ...
                P, H, A, W, D, K, cand);
            if feas && (cc < patchCost || (cc == patchCost ...
                    && patchFeas && lexLess(cand, patch)))
                patch = cand; patchCost = cc; patchFeas = 1;
            end
        end
    end
end

function tf = lexLess(a, b)
    % Lexicographic compare of schedule matrices read
    % row by row (job hour-lists in job order).
    tf = 0;
    for j = 1:size(a, 1)
        for q = 1:size(a, 2)
            if a(j, q) ~= b(j, q)
                tf = a(j, q) < b(j, q);
                return;
            end
        end
    end
end

function v = flatSched(sched, nRows, maxH)
    % Schedule as one row vector of nRows*maxH entries,
    % zero-padded rows for removed jobs.
    v = zeros(1, nRows * maxH);
    for j = 1:size(sched, 1)
        v((j - 1) * maxH + 1:j * maxH) = sched(j, :);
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
