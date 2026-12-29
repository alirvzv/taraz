% Tool switching on a flexible machine (step 1043):
% in what order should eight jobs run on one machining
% centre whose tool magazine holds only five of the ten
% tools the jobs need, so that tool insertions are fewest?
%
% The course set already holds tool life (toollife.m),
% SMED (smed.m) and lot sizing, but none of them has the
% defining feature of a flexible manufacturing cell: each
% job needs a subset of tools, the magazine cannot hold
% them all, and a tool evicted to make room must be loaded
% again when a later job needs it.  The sequence therefore
% decides how many times tools are inserted, and grouping
% jobs that share tools is worth machine downtime.  This
% is the tool switching problem of Tang and Denardo
% (1988), who also proved that for a fixed sequence the
% Keep Tool Needed Soonest (KTNS) loading rule -- evict
% the tool whose next use is farthest away -- minimises
% insertions.  Here the sequence itself is optimised
% exactly for a small order book, and KTNS is used only
% to price the thumb-rule sequences; the exact solver
% below makes no KTNS assumption, it chooses evictions
% explicitly.
%
% Model, all data synthetic and stated below.  Job j
% needs the tool set REQ(j) (a bit mask over tools
% 1..10, tool 11 appearing only in one scenario) and
% takes PROC(j) minutes of cutting.  The magazine holds
% at most C tools and starts empty unless a scenario
% says otherwise.  Running a job loads every needed tool
% not already in the magazine; each such load is one
% insertion and takes SWITCH minutes of downtime,
% including the initial loading of the first job, because
% the machine starts empty.  Evictions are free, one copy
% of each tool exists, tool wear and breakage are outside
% the model except as scenarios, and every job runs once
% on the single machine.  The objective is the number of
% insertions; makespan is PROC sum plus SWITCH times
% insertions, so the two objectives coincide.
%
% Exact solver: dynamic programming over (set of jobs
% done, magazine contents).  dp[mask, mag] is the fewest
% insertions reaching that state.  Adding job j to a
% state costs the tools of j missing from mag, and the
% new magazine must contain REQ(j), hold at most C tools,
% and keep only tools that were already present besides
% REQ(j).  For each job the transition over all source
% magazines is a superset minimum over tool subsets,
% computed for all source masks at once by the standard
% SOS (sum-over-subsets) sweep, one vectorised pass per
% tool bit; masks are processed by increasing popcount.
% One optimal sequence is recovered by backtracking,
% ties broken by lowest job index, then lowest magazine
% mask.  The witness re-derives every optimum by brute
% force over all 40320 sequences with KTNS pricing and
% again by an independent (mask, magazine) DP in Python.
%
% Thumb rules priced on the same numbers, all priced by
% KTNS simulation with ties evicting the larger tool id:
%   1 order-book order;
%   2 greedy maximum tool overlap with the previous job,
%     starting from job 1, ties to the lowest job index;
%   3 sort by smallest required tool, ties by job index;
%   4 sort by number of required tools, descending;
%   5 rule 1 + steepest swap/insertion local search;
%   6 rule 2 + the same local search;
%   7 rule 3 + the same local search.
% Local search scans all swaps (i < j ascending) then all
% insertions (from i to position j, both ascending),
% takes the single largest improvement, first best kept,
% and stops when no neighbour improves.
%
% Capacity curve re-solves exactly at C = 4 and C = 6
% around the base C = 5.  Fragility scenarios, each
% re-solved exactly with the base sequence held fixed
% (its cost, feasibility and regret recorded; a naive
% patch sequence is also priced where the held sequence
% becomes infeasible):
%   1 job 2 cancelled after planning;
%   2 job 4 truly also needs tool 7;
%   3 job 6 truly does not need tool 9 (overstated);
%   4 magazine starts with the previous shift's tools
%     {1,3,7,8,9} instead of empty;
%   5 job 8 is urgent and must run first;
%   6 job 7 must precede job 3 (fixture precedence);
%   7 tool 7 breaks; every job needing it uses a
%     substitute tool 11 instead;
%   8 job 7 must finish within the first three positions.

N = 8; T = 11; W = 2048; C0 = 5; SWITCH = 4;
% Required-tool masks.  Jobs: 1 flange {1,3,6,8},
% 2 housing {2,3,5,10}, 3 manifold {1,5,7,8},
% 4 shaft {2,6,10}, 5 cover {1,4,7,8},
% 6 casing {3,5,7,9}, 7 spacer {1,3,7,9},
% 8 duct {1,4,8,10}.  Tools 1..10: end mill, drill,
% tap, reamer, face mill, boring bar, countersink,
% chamfer mill, slotting cutter, thread mill.
REQ0 = [165 534 209 546 201 340 325 649];
PROC = [42 35 48 26 39 44 31 37];

% Shared tables over all magazine masks 0..W-1.
ALL = 0:W - 1;
POP = zeros(1, W);
for t = 1:T
    POP = POP + (bitand(ALL, 2^(t - 1)) > 0);
end
COLWO = zeros(T, W / 2);
for t = 1:T
    COLWO(t, :) = find(bitand(ALL, 2^(t - 1)) == 0);
end
TLIST = zeros(W, T); NT = zeros(1, W);
for m = 0:W - 1
    tl = find(bitand(m, 2.^(0:T - 1)) > 0);
    NT(m + 1) = length(tl);
    if ~isempty(tl)
        TLIST(m + 1, 1:length(tl)) = tl;
    end
end
MASKS = zeros(9, 256); NMASK = zeros(1, 9);
for m = 0:255
    L = POP(m + 1);
    NMASK(L + 1) = NMASK(L + 1) + 1;
    MASKS(L + 1, NMASK(L + 1)) = m;
end

% Solver runs.  Run 1: base.  Runs 2..3: capacity
% curve.  Runs 4..11: fragility scenarios 1..8.  Each
% run: capacity, target job mask, initial magazine,
% first job (0 = free), precedence pair (PA before PB,
% 0 = none), deadline job and last allowed position
% (0 = none), requirement override job (0 = none,
% 9 = substitute tool 7 by tool 11 in every job) and
% the override mask.
RUN_C   = [5 4 6 5 5 5 5 5 5 5 5];
RUN_TGT = [255 255 255 253 255 255 255 255 255 255 255];
RUN_INIT = [0 0 0 0 0 0 453 0 0 0 0];
RUN_FIRST = [0 0 0 0 0 0 0 8 0 0 0];
RUN_PA  = [0 0 0 0 0 0 0 0 7 0 0];
RUN_PB  = [0 0 0 0 0 0 0 0 3 0 0];
RUN_DJ  = [0 0 0 0 0 0 0 0 0 0 7];
RUN_DP  = [0 0 0 0 0 0 0 0 0 0 3];
RUN_OJ  = [0 0 0 0 4 6 0 0 0 9 0];
RUN_OM  = [0 0 0 0 610 84 0 0 0 0 0];
NRUN = 11;

runBest = zeros(1, NRUN);
runSeq = zeros(NRUN, N);
runLen = zeros(1, NRUN);
for run = 1:NRUN
    REQ = REQ0;
    if RUN_OJ(run) >= 1 && RUN_OJ(run) <= N
        REQ(RUN_OJ(run)) = RUN_OM(run);
    elseif RUN_OJ(run) == 9
        for j = 1:N
            if bitand(REQ(j), 64) == 64
                REQ(j) = REQ(j) - 64 + 1024;
            end
        end
    end
    [best, seq] = solve_run(REQ, RUN_C(run), ...
        RUN_TGT(run), RUN_INIT(run), RUN_FIRST(run), ...
        RUN_PA(run), RUN_PB(run), RUN_DJ(run), ...
        RUN_DP(run), N, T, W, ALL, POP, COLWO, ...
        MASKS, NMASK);
    runBest(run) = best;
    runLen(run) = length(seq);
    runSeq(run, 1:length(seq)) = seq;
    if run == 1
        baseSeq = seq; baseBest = best;
    end
end

% Distinct tools in the base book: a lower bound on
% insertions, since every tool must be loaded once.
unionMask = 0;
for j = 1:N
    unionMask = bitor(unionMask, REQ0(j));
end
distinctTools = POP(unionMask + 1);
procSum = sum(PROC);

MISS0 = miss_table(REQ0, N, W, ALL, POP);
orderSeq = 1:N;
orderIns = eval_seq(orderSeq, REQ0, C0, 0, MISS0, ...
    POP, TLIST, NT, W);

for j = 1:N
    tl = TLIST(REQ0(j) + 1, 1:NT(REQ0(j) + 1));
    padded = zeros(1, 5);
    padded(1:length(tl)) = tl;
    fprintf(['JOB %d reqMask %d nTools %d proc %d ' ...
        'tools %d %d %d %d %d\n'], j, REQ0(j), ...
        NT(REQ0(j) + 1), PROC(j), padded(1), ...
        padded(2), padded(3), padded(4), padded(5));
end
fprintf(['OPT insertions %d distinctTools %d ' ...
    'reloads %d procSum %d switchMin %d ' ...
    'makespanOpt %d makespanOrder %d ' ...
    'saveMin %d savePct %.10g seq ' ...
    '%d %d %d %d %d %d %d %d\n'], baseBest, ...
    distinctTools, baseBest - distinctTools, ...
    procSum, SWITCH, procSum + SWITCH * baseBest, ...
    procSum + SWITCH * orderIns, ...
    SWITCH * (orderIns - baseBest), ...
    100 * SWITCH * (orderIns - baseBest) / ...
    (procSum + SWITCH * orderIns), ...
    baseSeq(1), baseSeq(2), baseSeq(3), baseSeq(4), ...
    baseSeq(5), baseSeq(6), baseSeq(7), baseSeq(8));

% Thumb rules 1..4: construct the sequences.
ruleSeq = zeros(7, N);
ruleIns = zeros(1, 7);
ruleIters = zeros(1, 7);
ruleSeq(1, :) = orderSeq;
% Rule 2: greedy maximum overlap with previous job.
seq = zeros(1, N); seq(1) = 1; used = 1;
for pos = 2:N
    bestJ = 0; bestOv = -1;
    for j = 1:N
        if bitand(used, 2^(j - 1)) == 0
            ov = POP(bitand(REQ0(j), ...
                REQ0(seq(pos - 1))) + 1);
            if ov > bestOv
                bestOv = ov; bestJ = j;
            end
        end
    end
    seq(pos) = bestJ;
    used = used + 2^(bestJ - 1);
end
ruleSeq(2, :) = seq;
% Rule 3: sort by smallest required tool, then index.
keys = zeros(1, N);
for j = 1:N
    keys(j) = TLIST(REQ0(j) + 1, 1) * 100 + j;
end
ruleSeq(3, :) = sort_by_key(keys, N);
% Rule 4: sort by tool count descending, then index.
for j = 1:N
    keys(j) = (10 - NT(REQ0(j) + 1)) * 100 + j;
end
ruleSeq(4, :) = sort_by_key(keys, N);
for r = 1:4
    ruleIns(r) = eval_seq(ruleSeq(r, :), REQ0, C0, 0, ...
        MISS0, POP, TLIST, NT, W);
end
% Rules 5..7: steepest swap/insertion local search
% from rules 1, 2 and 3.
for ls = 1:3
    src = ls;
    seq = ruleSeq(src, :);
    cur = ruleIns(src);
    iters = 0;
    improving = 1;
    while improving == 1 && iters < 20
        bestVal = cur; bestSeq = seq;
        for i = 1:N
            for j = i + 1:N
                cand = seq;
                tmp = cand(i); cand(i) = cand(j);
                cand(j) = tmp;
                v = eval_seq(cand, REQ0, C0, 0, MISS0, ...
                    POP, TLIST, NT, W);
                if v < bestVal
                    bestVal = v; bestSeq = cand;
                end
            end
        end
        for i = 1:N
            for j = 1:N
                if i ~= j
                    cand = zeros(1, N);
                    rest = zeros(1, N - 1); k = 0;
                    for q = 1:N
                        if q ~= i
                            k = k + 1;
                            rest(k) = seq(q);
                        end
                    end
                    cand(1:j - 1) = rest(1:j - 1);
                    cand(j) = seq(i);
                    cand(j + 1:N) = rest(j:N - 1);
                    v = eval_seq(cand, REQ0, C0, 0, ...
                        MISS0, POP, TLIST, NT, W);
                    if v < bestVal
                        bestVal = v; bestSeq = cand;
                    end
                end
            end
        end
        if bestVal < cur
            seq = bestSeq; cur = bestVal;
            iters = iters + 1;
        else
            improving = 0;
        end
    end
    r = 4 + ls;
    ruleSeq(r, :) = seq;
    ruleIns(r) = cur;
    ruleIters(r) = iters;
end
for r = 1:7
    fprintf(['RULE %d insertions %d gap %d ' ...
        'gapPct %.10g iters %d seq ' ...
        '%d %d %d %d %d %d %d %d\n'], r, ruleIns(r), ...
        ruleIns(r) - baseBest, ...
        100 * (ruleIns(r) - baseBest) / baseBest, ...
        ruleIters(r), ruleSeq(r, 1), ruleSeq(r, 2), ...
        ruleSeq(r, 3), ruleSeq(r, 4), ruleSeq(r, 5), ...
        ruleSeq(r, 6), ruleSeq(r, 7), ruleSeq(r, 8));
end

for k = 1:2
    run = k + 1;
    fprintf(['CCURVE %d insertions %d seq ' ...
        '%d %d %d %d %d %d %d %d\n'], RUN_C(run), ...
        runBest(run), runSeq(run, 1), runSeq(run, 2), ...
        runSeq(run, 3), runSeq(run, 4), runSeq(run, 5), ...
        runSeq(run, 6), runSeq(run, 7), runSeq(run, 8));
end

% Fragility: held base sequence and a naive patch,
% priced under each scenario's own data.
for s = 1:8
    run = s + 3;
    REQ = REQ0;
    if RUN_OJ(run) >= 1 && RUN_OJ(run) <= N
        REQ(RUN_OJ(run)) = RUN_OM(run);
    elseif RUN_OJ(run) == 9
        for j = 1:N
            if bitand(REQ(j), 64) == 64
                REQ(j) = REQ(j) - 64 + 1024;
            end
        end
    end
    MISS = miss_table(REQ, N, W, ALL, POP);
    % Held sequence: base sequence minus cancelled jobs.
    held = zeros(1, N); hLen = 0;
    for q = 1:N
        j = baseSeq(q);
        if bitand(RUN_TGT(run), 2^(j - 1)) > 0
            hLen = hLen + 1; held(hLen) = j;
        end
    end
    held = held(1:hLen);
    heldFeas = seq_feasible(held, RUN_FIRST(run), ...
        RUN_PA(run), RUN_PB(run), RUN_DJ(run), ...
        RUN_DP(run));
    heldIns = eval_seq(held, REQ, RUN_C(run), ...
        RUN_INIT(run), MISS, POP, TLIST, NT, W);
    if heldFeas == 1
        regret = heldIns - runBest(run);
    else
        regret = -1;
    end
    % Naive patch: scenario 5 move job 8 to the front,
    % scenario 6 swap the positions of jobs 7 and 3,
    % scenario 8 move job 7 to the front; elsewhere the
    % held sequence itself.
    naive = held;
    if s == 5
        naive = move_front(held, 8);
    elseif s == 6
        naive = swap_jobs(held, 7, 3);
    elseif s == 8
        naive = move_front(held, 7);
    end
    naiveIns = eval_seq(naive, REQ, RUN_C(run), ...
        RUN_INIT(run), MISS, POP, TLIST, NT, W);
    paddedSeq = zeros(1, N);
    paddedSeq(1:runLen(run)) = runSeq(run, 1:runLen(run));
    fprintf(['SCEN %d insertions %d held %d ' ...
        'heldFeasible %d regret %d naive %d seq ' ...
        '%d %d %d %d %d %d %d %d\n'], s, ...
        runBest(run), heldIns, heldFeas, regret, ...
        naiveIns, paddedSeq(1), paddedSeq(2), ...
        paddedSeq(3), paddedSeq(4), paddedSeq(5), ...
        paddedSeq(6), paddedSeq(7), paddedSeq(8));
end

function MISS = miss_table(REQ, N, W, ALL, POP)
    MISS = zeros(N, W);
    for j = 1:N
        MISS(j, :) = POP(bitand(REQ(j), ...
            (W - 1) - ALL) + 1);
    end
end

function ins = eval_seq(seq, REQ, C, initMag, MISS, ...
        POP, TLIST, NT, W)
    % KTNS pricing of one sequence: load missing tools,
    % evict farthest-next-use (ties: larger tool id).
    n = length(seq);
    NU = ones(n + 2, size(TLIST, 2)) * 999;
    for pos = n:-1:1
        NU(pos, :) = NU(pos + 1, :);
        jt = TLIST(REQ(seq(pos)) + 1, ...
            1:NT(REQ(seq(pos)) + 1));
        NU(pos, jt) = pos;
    end
    mag = initMag; ins = 0;
    for pos = 1:n
        need = REQ(seq(pos));
        ins = ins + MISS(seq(pos), mag + 1);
        mag = bitor(mag, need);
        excess = POP(mag + 1) - C;
        while excess > 0
            cand = bitand(mag, (W - 1) - need);
            ct = TLIST(cand + 1, 1:NT(cand + 1));
            evictBit = 0; evictNext = -1;
            for q = 1:length(ct)
                t = ct(q);
                if NU(pos + 1, t) >= evictNext
                    evictNext = NU(pos + 1, t);
                    evictBit = 2^(t - 1);
                end
            end
            mag = mag - evictBit;
            excess = excess - 1;
        end
    end
end

function ok = can_add(srcMask, L, j, firstJob, pa, pb, ...
        dj, dpPos)
    % May job j be added next to a set of L done jobs?
    ok = 1;
    if firstJob > 0 && L == 0 && j ~= firstJob
        ok = 0;
    end
    if pb > 0 && j == pb && ...
            bitand(srcMask, 2^(pa - 1)) == 0
        ok = 0;
    end
    if dj > 0 && j == dj && L + 1 > dpPos
        ok = 0;
    end
    if dj > 0 && j ~= dj && L == dpPos - 1 && ...
            bitand(srcMask, 2^(dj - 1)) == 0
        ok = 0;
    end
end

function ok = seq_feasible(seq, firstJob, pa, pb, dj, ...
        dpPos)
    ok = 1;
    if firstJob > 0 && seq(1) ~= firstJob
        ok = 0;
    end
    if pb > 0
        posA = 0; posB = 0;
        for q = 1:length(seq)
            if seq(q) == pa
                posA = q;
            end
            if seq(q) == pb
                posB = q;
            end
        end
        if posA > posB
            ok = 0;
        end
    end
    if dj > 0
        for q = 1:length(seq)
            if seq(q) == dj && q > dpPos
                ok = 0;
            end
        end
    end
end

function out = move_front(seq, job)
    out = zeros(1, length(seq));
    out(1) = job; k = 1;
    for q = 1:length(seq)
        if seq(q) ~= job
            k = k + 1; out(k) = seq(q);
        end
    end
end

function out = swap_jobs(seq, a, b)
    out = seq;
    for q = 1:length(seq)
        if seq(q) == a
            out(q) = b;
        elseif seq(q) == b
            out(q) = a;
        end
    end
end

function seq = sort_by_key(keys, N)
    seq = 1:N;
    for a = 1:N
        for b = a + 1:N
            if keys(seq(b)) < keys(seq(a))
                tmp = seq(a); seq(a) = seq(b);
                seq(b) = tmp;
            end
        end
    end
end

function [best, seq] = solve_run(REQ, C, target, ...
        initMag, firstJob, pa, pb, dj, dpPos, N, T, W, ...
        ALL, POP, COLWO, MASKS, NMASK)
    ADD = miss_table(REQ, N, W, ALL, POP);
    VALIDB = zeros(N, W); NVALID = zeros(1, N);
    for j = 1:N
        vb = find(bitand(ALL, REQ(j)) == REQ(j) & ...
            POP <= C) - 1;
        NVALID(j) = length(vb);
        VALIDB(j, 1:length(vb)) = vb;
    end
    dp = ones(256, W) * Inf;
    dp(1, initMag + 1) = 0;
    for L = 0:N - 1
        srcAll = MASKS(L + 1, 1:NMASK(L + 1));
        srcAll = srcAll(bitand(srcAll, target) == srcAll);
        for j = 1:N
            bitj = 2^(j - 1);
            if bitand(target, bitj) == 0
                continue;
            end
            src = srcAll(bitand(srcAll, bitj) == 0);
            keep = zeros(1, length(src)); nk = 0;
            for q = 1:length(src)
                if can_add(src(q), L, j, firstJob, pa, ...
                        pb, dj, dpPos) == 1
                    nk = nk + 1; keep(nk) = src(q);
                end
            end
            src = keep(1:nk);
            if isempty(src)
                continue;
            end
            F = dp(src + 1, :) + ADD(j, :);
            for t = 1:T
                wo = COLWO(t, :);
                F(:, wo) = min(F(:, wo), ...
                    F(:, wo + 2^(t - 1)));
            end
            vb = VALIDB(j, 1:NVALID(j));
            dst = src + bitj;
            dp(dst + 1, vb + 1) = min( ...
                dp(dst + 1, vb + 1), ...
                F(:, vb - REQ(j) + 1));
        end
    end
    [best, bi] = min(dp(target + 1, :));
    % Backtrack one optimal sequence.
    mask = target; b = bi - 1;
    rev = zeros(1, N); nRev = 0;
    while mask > 0
        L = POP(mask + 1) - 1;
        chosen = 0; chosenA = 0;
        for j = 1:N
            bitj = 2^(j - 1);
            if bitand(mask, bitj) == bitj && ...
                    bitand(b, REQ(j)) == REQ(j) && ...
                    POP(b + 1) <= C && ...
                    can_add(mask - bitj, L, j, firstJob, ...
                    pa, pb, dj, dpPos) == 1
                vals = dp(mask - bitj + 1, :) + ADD(j, :);
                bad = bitand(b - REQ(j), (W - 1) - ALL);
                vals = vals + 999 * (bad > 0);
                [mv, ai] = min(vals);
                if mv == dp(mask + 1, b + 1)
                    chosen = j; chosenA = ai - 1;
                    break;
                end
            end
        end
        nRev = nRev + 1; rev(nRev) = chosen;
        mask = mask - 2^(chosen - 1);
        b = chosenA;
    end
    seq = zeros(1, nRev);
    for q = 1:nRev
        seq(q) = rev(nRev - q + 1);
    end
end
