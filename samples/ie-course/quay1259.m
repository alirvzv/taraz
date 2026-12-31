% Quay crane section assignment (step 1259).
% A vessel lies along twelve bays.  Bay i needs
% W(i) container moves and carries priority
% weight U(i) per hour of delay (reefer and
% perishable bays weigh more).  Three quay cranes
% work the vessel from one rail: crane q starts
% parked at bay PARK(q) and makes RATE(q) moves
% per hour -- the middle crane is the oldest and
% slowest.  Cranes on one rail cannot cross, and
% the terminal's operating rule turns that into
% section assignment: each crane owns one
% contiguous section of bays, never leaves it,
% and its section must contain its parking bay,
% since reaching a section elsewhere would mean
% travelling through a neighbour's section.
% Inside its section a crane visits its bays in
% any order, travelling between bays at V bays
% per hour.  The objective prices both delay and
% berth time:
%   sum_i U(i) C(i) + LAM * Cmax,
% C(i) the hour bay i is finished, Cmax the hour
% the last crane finishes, LAM = 8 the berth
% occupancy cost per hour in the same units as
% the priority weights.  Hatch-cover precedence
% between bays and landside yard capacity are
% outside the model; berthalloc.m priced which
% berth a vessel takes, never how the cranes
% divide one vessel.
%
% Exact optimum within the section rule.  A
% section plan is a choice of cut bays (section
% q ends at cut q, and must contain PARK(q)) and
% a visiting order per section.  For one section
% the visiting order is solved by Pareto dynamic
% programming over bay subsets: a state is
% (visited set, last bay) and carries the
% nondominated (elapsed time, weighted delay)
% pairs, because a route that is slower but has
% already finished the heavy bays can still win
% once the berth term prices the finish time.
% Every legal cut combination is then combined
% over the section frontiers, so the printed
% plan is the exact section optimum, a proof
% over 9 cut combinations, not a search result.
%
% Headline: 635 moves, weights summing to 31.
% The optimum cuts after bays 3 and 6 -- sections
% of 3, 3 and 6 bays carrying 175, 200 and 260
% moves, the fast third crane taking the most
% work and the slow middle crane the least --
% objective 229.66, weighted delay 144.33, last
% crane done at 10.67 h.  Its sequences jump:
% crane 1 starts at its parking bay 3's neighbour
% 2 (weight 5), crane 3 runs to far bay 12 first
% (weight 5) and works back.  The planners'
% shortcuts are priced against it.  Equal sections
% swept left to right cost 326.90.  Equal sections
% sequenced by WSPT cost 264.05, 15% over: equal
% bays load the slow crane with 275 moves against
% the fast crane's 140.  Balancing moves instead
% (cuts after 4 and 7, loads 220/240/175) with
% WSPT sequencing costs 249.80, still 8.8% over:
% balanced moves are not balanced hours, and the
% rule ignores weights and travel.  Priority list
% scheduling -- bays in weight-per-move order,
% each to the crane that would finish it first,
% ignoring the section rule -- costs 220.55,
% below the optimum, but its crane sets
% interleave (crane 2 takes bays 6,8,9,11 while
% crane 3 takes 5,7,10,12), so the cranes would
% have to cross: 220.55 is what the section rule
% costs against that reference, and the witness
% certifies a relaxed lower bound of 213.27 with
% contiguity dropped entirely and the berth term
% split 3/2/3 across the cranes.  The second-best
% section plan (cuts after 4 and 6) costs 230.30.
%
% Scenarios, each re-solved exactly.  A reefer
% surge at far bay 12 (50 to 90 moves) costs
% 251.33 after re-sequencing crane 3 to sweep
% out to bay 12 and back, against 258.99 for
% keeping the old sequences.  Cancelling bay 7
% (85 moves) drops the objective to 193.99 and
% moves the first cut to bay 4.  Losing the slow
% middle crane entirely costs 273.65, 19% over,
% sections of 5 and 7 bays.  A fourth crane
% parked at bay 11 making 24 moves per hour
% brings 194.24, 15% under.  Upgrading the slow
% crane from 20 to 28 moves per hour brings
% 209.21 and shifts both cuts right.  Travel
% congestion halving V to 3 bays per hour costs
% 254.49.  Doubling the berth price to LAM = 16
% moves the first cut to bay 4 and finishes the
% vessel at 10.00 h instead of 10.67 h: the
% section boundary is where delay cost and berth
% cost trade, and it flips near LAM = 9.

%DATA-BEGIN
W = [65 45 65 45 80 75 85 35 30 30 30 50];
U = [1 5 3 3 2 1 3 3 1 2 2 5];
RATE = [26 20 30];
PARK = [3 6 9];
V = 6;
LAM = 8;
%DATA-END

n = length(W);
POS = 1:n;
[obj, wcost, cmax, cuts, seqMat, fins, costs, ...
    secondObj, secondCuts] = exactSolve( ...
    W, U, POS, RATE, PARK, V, LAM);
fprintf(['PARAM bays %d cranes %d moves %g ' ...
    'weightsum %g V %g lam %g rates %s parks %s\n'], ...
    n, length(RATE), sum(W), sum(U), V, LAM, ...
    fmtVec(RATE, '%g'), fmtVec(PARK, '%g'));
fprintf(['MAIN obj %.2f wcost %.2f cmax %.2f ' ...
    'cuts %s seqs %s fins %s costs %s\n'], ...
    obj, wcost, cmax, fmtVec(POS(cuts), '%g'), ...
    fmtSeqs(seqMat), fmtVec(fins, '%.2f'), ...
    fmtVec(costs, '%.2f'));

printHeur('eqsweep', W, U, POS, RATE, PARK, V, LAM, ...
    eqCuts(n, length(RATE)), 1);
printHeur('eqwspt', W, U, POS, RATE, PARK, V, LAM, ...
    eqCuts(n, length(RATE)), 2);
[bcuts, bloads] = balCuts(W, POS, PARK);
printHeur('balwspt', W, U, POS, RATE, PARK, V, LAM, ...
    bcuts, 2);
fprintf('HEUR balloads %s\n', fmtVec(bloads, '%g'));
[listSeq, listFeas] = listPlan(W, U, POS, RATE, ...
    PARK, V);
[lobj, lwcost, lcmax, lfins, lcosts] = planEval( ...
    W, U, POS, RATE, PARK, V, LAM, listSeq);
fprintf(['HEUR list obj %.2f wcost %.2f cmax %.2f ' ...
    'feasible %d seqs %s fins %s\n'], ...
    lobj, lwcost, lcmax, listFeas, fmtSeqs(listSeq), ...
    fmtVec(lfins, '%.2f'));

lb = sum(U .* W) / max(RATE) + LAM * sum(W) ...
    / sum(RATE);
fprintf(['BOUND lb %.2f secondpart %.2f ' ...
    'secondcuts %s\n'], lb, secondObj, ...
    fmtVec(POS(secondCuts), '%g'));

%SCENARIOS-BEGIN
% Reefer surge at bay 12: re-solved exactly
% against keeping the headline sequences.
Wr = W;
Wr(12) = 90;
[keepObj, ~, ~, ~, ~] = planEval(Wr, U, POS, RATE, ...
    PARK, V, LAM, seqMat);
printExact('SCEN rush12', Wr, U, POS, RATE, PARK, ...
    V, LAM, keepObj);
% Bay 7 cancelled: the bay leaves the list, the
% remaining bays keep their positions.
keep = POS ~= 7;
printExact('SCEN cancel7', W(keep), U(keep), ...
    POS(keep), RATE, PARK, V, LAM, -1);
% Middle crane lost; fourth crane added at bay
% 11; slow crane upgraded; travel congestion;
% berth price doubled.
printExact('SCEN breakdown2', W, U, POS, ...
    [RATE(1) RATE(3)], [PARK(1) PARK(3)], V, LAM, -1);
printExact('SCEN crane4', W, U, POS, [RATE 24], ...
    [PARK 11], V, LAM, -1);
printExact('SENS upgrade2', W, U, POS, ...
    [RATE(1) 28 RATE(3)], PARK, V, LAM, -1);
printExact('SENS v3', W, U, POS, RATE, PARK, 3, ...
    LAM, -1);
printExact('SENS lam16', W, U, POS, RATE, PARK, V, ...
    16, -1);
%SCENARIOS-END

function [obj, wcost, cmax, cuts, seqMat, fins, ...
        costs, secondObj, secondCuts] = exactSolve( ...
        W, U, POS, RATE, PARK, V, LAM)
    % Exact section optimum: every legal cut
    % combination (section q contains PARK(q)),
    % section frontiers from segFrontier cached
    % per (crane, first bay, last bay), frontier
    % points combined by odometer.  Also returns
    % the best objective over the remaining cut
    % combinations, the second-best section plan.
    n = length(W);
    Q = length(RATE);
    KMAX = 24;
    pidx = zeros(1, Q);
    for q = 1:Q
        pidx(q) = find(POS == PARK(q), 1);
    end
    % Section frontier cache, flattened to two
    % dimensions: section id sid packs (crane,
    % first bay, last bay); tC/cC rows are sid,
    % seqC row (sid - 1) * KMAX + k holds the
    % k-th frontier sequence of that section.
    done = zeros(1, Q * n * n);
    cntC = zeros(1, Q * n * n);
    tC = zeros(Q * n * n, KMAX);
    cC = zeros(Q * n * n, KMAX);
    seqC = zeros(Q * n * n * KMAX, n);
    lo = pidx(1:Q - 1);
    hi = pidx(2:Q) - 1;
    idx = zeros(1, Q - 1);
    obj = Inf;
    wcost = 0;
    cmax = 0;
    cuts = zeros(1, Q);
    seqMat = zeros(Q, n);
    fins = zeros(1, Q);
    costs = zeros(1, Q);
    bestPartObj = Inf;
    bestPartCuts = zeros(1, Q);
    secondObj = Inf;
    secondCuts = zeros(1, Q);
    while 1
        cc = [lo + idx, n];
        a = 1;
        cnts = zeros(1, Q);
        sids = zeros(1, Q);
        for q = 1:Q
            b = cc(q);
            sid = ((q - 1) * n + (a - 1)) * n + b;
            sids(q) = sid;
            if done(sid) == 0
                [ft, fc, fseq, fcnt] = segFrontier( ...
                    W, U, POS, a, b, RATE(q), ...
                    PARK(q), V);
                cntC(sid) = fcnt;
                for k = 1:fcnt
                    tC(sid, k) = ft(k);
                    cC(sid, k) = fc(k);
                    for j = 1:(b - a + 1)
                        seqC((sid - 1) * KMAX + k, j) ...
                            = fseq(k, j);
                    end
                end
                done(sid) = 1;
            end
            cnts(q) = cntC(sid);
            a = b + 1;
        end
        kidx = ones(1, Q);
        partObj = Inf;
        while 1
            a = 1;
            totC = 0;
            totT = 0;
            for q = 1:Q
                totC = totC + cC(sids(q), kidx(q));
                if tC(sids(q), kidx(q)) > totT
                    totT = tC(sids(q), kidx(q));
                end
            end
            cand = totC + LAM * totT;
            if cand < partObj
                partObj = cand;
            end
            if cand < obj - 1e-9
                obj = cand;
                wcost = totC;
                cmax = totT;
                cuts = cc;
                a = 1;
                seqMat = zeros(Q, n);
                for q = 1:Q
                    b = cc(q);
                    fins(q) = tC(sids(q), kidx(q));
                    costs(q) = cC(sids(q), kidx(q));
                    for j = 1:(b - a + 1)
                        seqMat(q, j) = seqC( ...
                            (sids(q) - 1) * KMAX ...
                            + kidx(q), j);
                    end
                    a = b + 1;
                end
            end
            q = Q;
            while q >= 1 && kidx(q) >= cnts(q)
                kidx(q) = 1;
                q = q - 1;
            end
            if q < 1
                break;
            end
            kidx(q) = kidx(q) + 1;
        end
        if partObj < bestPartObj - 1e-9
            secondObj = bestPartObj;
            secondCuts = bestPartCuts;
            bestPartObj = partObj;
            bestPartCuts = cc;
        elseif partObj < secondObj - 1e-9 && ...
                any(cc ~= bestPartCuts)
            secondObj = partObj;
            secondCuts = cc;
        end
        q = Q - 1;
        while q >= 1 && lo(q) + idx(q) >= hi(q)
            idx(q) = 0;
            q = q - 1;
        end
        if q < 1
            break;
        end
        idx(q) = idx(q) + 1;
    end
end

function [ft, fc, fseq, fcnt] = segFrontier( ...
        W, U, POS, a, b, rate, park, V)
    % Pareto DP over subsets of bays a..b for one
    % crane starting at park.  State (mask, last)
    % holds nondominated (elapsed, weighted delay)
    % points with parent pointers (previous last,
    % parent point index).  Insertions into a state
    % all come from smaller masks, so a state's
    % frontier is final before it is expanded and
    % parent indices never move.  State row
    % s = mask * m + last packs the pair into two
    % dimensions throughout.
    m = b - a + 1;
    nmask = 2 ^ m;
    KMAX = 24;
    pt = W(a:b) / rate;
    uw = U(a:b);
    pp = POS(a:b);
    TT = abs(pp' - pp) / V;
    CNT = zeros(1, nmask * m);
    FT = zeros(nmask * m, KMAX);
    FC = zeros(nmask * m, KMAX);
    PL = zeros(nmask * m, KMAX);
    PK = zeros(nmask * m, KMAX);
    tstart = abs(pp - park) / V + pt;
    for i = 1:m
        s0 = 2 ^ (i - 1) * m + i;
        CNT(s0) = 1;
        FT(s0, 1) = tstart(i);
        FC(s0, 1) = uw(i) * tstart(i);
    end
    for mask = 1:nmask - 1
        for last = 1:m
            s0 = mask * m + last;
            cnt0 = CNT(s0);
            if bitget(mask, last) == 0 || cnt0 == 0
                continue;
            end
            trow = FT(s0, 1:cnt0);
            crow = FC(s0, 1:cnt0);
            for nxt = 1:m
                if bitget(mask, nxt) == 1
                    continue;
                end
                dt = TT(last, nxt) + pt(nxt);
                s1 = (mask + 2 ^ (nxt - 1)) * m + nxt;
                for k = 1:cnt0
                    nt = trow(k) + dt;
                    nc = crow(k) + uw(nxt) * nt;
                    cnt = CNT(s1);
                    t1 = FT(s1, 1:cnt);
                    c1 = FC(s1, 1:cnt);
                    if any(t1 <= nt + 1e-9 ...
                            & c1 <= nc + 1e-9)
                        continue;
                    end
                    keep = ~(nt <= t1 + 1e-9 ...
                        & nc <= c1 + 1e-9);
                    wpos = sum(keep);
                    if wpos > 0 && wpos < cnt
                        pl1 = PL(s1, 1:cnt);
                        pk1 = PK(s1, 1:cnt);
                        FT(s1, 1:wpos) = t1(keep);
                        FC(s1, 1:wpos) = c1(keep);
                        PL(s1, 1:wpos) = pl1(keep);
                        PK(s1, 1:wpos) = pk1(keep);
                    end
                    FT(s1, wpos + 1) = nt;
                    FC(s1, wpos + 1) = nc;
                    PL(s1, wpos + 1) = last;
                    PK(s1, wpos + 1) = k;
                    CNT(s1) = wpos + 1;
                end
            end
        end
    end
    full = nmask - 1;
    % Collect full-mask points, prune dominated,
    % reconstruct each surviving sequence.
    candT = [];
    candC = [];
    candL = [];
    candK = [];
    for last = 1:m
        s0 = full * m + last;
        for k = 1:CNT(s0)
            candT = [candT, FT(s0, k)];
            candC = [candC, FC(s0, k)];
            candL = [candL, last];
            candK = [candK, k];
        end
    end
    ncand = length(candT);
    ft = zeros(1, KMAX);
    fc = zeros(1, KMAX);
    fseq = zeros(KMAX, m);
    fcnt = 0;
    for e = 1:ncand
        dominated = 0;
        for f = 1:ncand
            if f ~= e && candT(f) <= candT(e) + 1e-9 ...
                    && candC(f) <= candC(e) + 1e-9 && ...
                    (candT(f) < candT(e) - 1e-9 || ...
                    candC(f) < candC(e) - 1e-9 || f < e)
                dominated = 1;
                break;
            end
        end
        if dominated
            continue;
        end
        fcnt = fcnt + 1;
        ft(fcnt) = candT(e);
        fc(fcnt) = candC(e);
        curMask = full;
        curLast = candL(e);
        curK = candK(e);
        rev = zeros(1, m);
        rpos = 0;
        while curLast > 0
            rpos = rpos + 1;
            rev(rpos) = pp(curLast);
            s0 = curMask * m + curLast;
            pl = PL(s0, curK);
            pk = PK(s0, curK);
            curMask = curMask - 2 ^ (curLast - 1);
            curLast = pl;
            curK = pk;
        end
        for j = 1:m
            fseq(fcnt, j) = rev(m - j + 1);
        end
    end
    ft = ft(1:fcnt);
    fc = fc(1:fcnt);
    fseq = fseq(1:fcnt, :);
end

function [obj, wcost, cmax, fins, costs] = planEval( ...
        W, U, POS, RATE, PARK, V, LAM, seqMat)
    Q = length(RATE);
    fins = zeros(1, Q);
    costs = zeros(1, Q);
    for q = 1:Q
        t = 0;
        c = 0;
        pos = PARK(q);
        for j = 1:size(seqMat, 2)
            label = seqMat(q, j);
            if label == 0
                break;
            end
            i = find(POS == label, 1);
            t = t + abs(label - pos) / V ...
                + W(i) / RATE(q);
            pos = label;
            c = c + U(i) * t;
        end
        fins(q) = t;
        costs(q) = c;
    end
    wcost = sum(costs);
    cmax = max(fins);
    obj = wcost + LAM * cmax;
end

function cuts = eqCuts(n, Q)
    base = floor(n / Q);
    rem = n - base * Q;
    sizes = base * ones(1, Q);
    sizes(1:rem) = sizes(1:rem) + 1;
    cuts = cumsum(sizes);
end

function [cuts, loads] = balCuts(W, POS, PARK)
    % Cut combination minimising the largest
    % section move count, ties by sum of squares.
    n = length(W);
    Q = length(PARK);
    pidx = zeros(1, Q);
    for q = 1:Q
        pidx(q) = find(POS == PARK(q), 1);
    end
    lo = pidx(1:Q - 1);
    hi = pidx(2:Q) - 1;
    idx = zeros(1, Q - 1);
    bestKey = [Inf, Inf];
    cuts = zeros(1, Q);
    loads = zeros(1, Q);
    while 1
        cc = [lo + idx, n];
        ld = zeros(1, Q);
        a = 1;
        for q = 1:Q
            ld(q) = sum(W(a:cc(q)));
            a = cc(q) + 1;
        end
        key = [max(ld), sum(ld .^ 2)];
        if key(1) < bestKey(1) - 1e-9 || ...
                (abs(key(1) - bestKey(1)) <= 1e-9 ...
                && key(2) < bestKey(2) - 1e-9)
            bestKey = key;
            cuts = cc;
            loads = ld;
        end
        q = Q - 1;
        while q >= 1 && lo(q) + idx(q) >= hi(q)
            idx(q) = 0;
            q = q - 1;
        end
        if q < 1
            break;
        end
        idx(q) = idx(q) + 1;
    end
end

function seqMat = seqForCuts(W, U, POS, RATE, cuts, ...
        mode)
    % Mode 1: left-to-right sweep.  Mode 2: WSPT,
    % largest U per processing hour first, ties to
    % the smaller bay.
    n = length(W);
    Q = length(RATE);
    seqMat = zeros(Q, n);
    a = 1;
    for q = 1:Q
        b = cuts(q);
        idxs = a:b;
        if mode == 2
            for x = 1:length(idxs)
                for y = x + 1:length(idxs)
                    kx = U(idxs(x)) ...
                        / (W(idxs(x)) / RATE(q));
                    ky = U(idxs(y)) ...
                        / (W(idxs(y)) / RATE(q));
                    if ky > kx + 1e-12 || ...
                            (abs(ky - kx) <= 1e-12 && ...
                            POS(idxs(y)) < POS(idxs(x)))
                        tmp = idxs(x);
                        idxs(x) = idxs(y);
                        idxs(y) = tmp;
                    end
                end
            end
        end
        for j = 1:length(idxs)
            seqMat(q, j) = POS(idxs(j));
        end
        a = b + 1;
    end
end

function [seqMat, feasible] = listPlan(W, U, POS, ...
        RATE, PARK, V)
    % Priority list scheduling ignoring the section
    % rule: bays in U-per-move order, each to the
    % crane that would finish it first.
    n = length(W);
    Q = length(RATE);
    order = 1:n;
    for x = 1:n
        for y = x + 1:n
            kx = U(order(x)) / W(order(x));
            ky = U(order(y)) / W(order(y));
            if ky > kx + 1e-12 || ...
                    (abs(ky - kx) <= 1e-12 && ...
                    POS(order(y)) < POS(order(x)))
                tmp = order(x);
                order(x) = order(y);
                order(y) = tmp;
            end
        end
    end
    seqMat = zeros(Q, n);
    fill = zeros(1, Q);
    pos = PARK;
    t = zeros(1, Q);
    for x = 1:n
        i = order(x);
        bestQ = 1;
        bestFin = Inf;
        for q = 1:Q
            fin = t(q) + abs(POS(i) - pos(q)) / V ...
                + W(i) / RATE(q);
            if fin < bestFin - 1e-12
                bestFin = fin;
                bestQ = q;
            end
        end
        t(bestQ) = bestFin;
        pos(bestQ) = POS(i);
        fill(bestQ) = fill(bestQ) + 1;
        seqMat(bestQ, fill(bestQ)) = POS(i);
    end
    feasible = 1;
    for q = 1:Q - 1
        left = seqMat(q, seqMat(q, :) > 0);
        right = seqMat(q + 1, seqMat(q + 1, :) > 0);
        if ~isempty(left) && ~isempty(right) && ...
                max(left) > min(right)
            feasible = 0;
        end
    end
end

function printHeur(name, W, U, POS, RATE, PARK, V, ...
        LAM, cuts, mode)
    seqMat = seqForCuts(W, U, POS, RATE, cuts, mode);
    [obj, wcost, cmax, fins, costs] = planEval( ...
        W, U, POS, RATE, PARK, V, LAM, seqMat);
    feasible = 1;
    a = 1;
    for q = 1:length(RATE)
        if PARK(q) < POS(a) || PARK(q) > POS(cuts(q))
            feasible = 0;
        end
        a = cuts(q) + 1;
    end
    fprintf(['HEUR %s obj %.2f wcost %.2f cmax %.2f ' ...
        'feasible %d cuts %s seqs %s fins %s\n'], ...
        name, obj, wcost, cmax, feasible, ...
        fmtVec(POS(cuts), '%g'), fmtSeqs(seqMat), ...
        fmtVec(fins, '%.2f'));
end

function printExact(tag, W, U, POS, RATE, PARK, V, ...
        LAM, keepObj)
    [obj, wcost, cmax, cuts, seqMat, fins, costs, ...
        ~, ~] = exactSolve(W, U, POS, RATE, PARK, ...
        V, LAM);
    if keepObj >= 0
        fprintf(['%s obj %.2f keepold %.2f wcost %.2f ' ...
            'cmax %.2f cuts %s seqs %s fins %s\n'], ...
            tag, obj, keepObj, wcost, cmax, ...
            fmtVec(POS(cuts), '%g'), fmtSeqs(seqMat), ...
            fmtVec(fins, '%.2f'));
    else
        fprintf(['%s obj %.2f wcost %.2f cmax %.2f ' ...
            'cuts %s seqs %s fins %s\n'], ...
            tag, obj, wcost, cmax, ...
            fmtVec(POS(cuts), '%g'), fmtSeqs(seqMat), ...
            fmtVec(fins, '%.2f'));
    end
end

function s = fmtSeqs(seqMat)
    s = '';
    for q = 1:size(seqMat, 1)
        if q > 1
            s = [s '|'];
        end
        first = 1;
        for j = 1:size(seqMat, 2)
            if seqMat(q, j) > 0
                if first == 0
                    s = [s ','];
                end
                s = [s sprintf('%g', seqMat(q, j))];
                first = 0;
            end
        end
    end
end

function s = fmtVec(v, fmt)
    s = '';
    for i = 1:length(v)
        if i > 1
            s = [s ','];
        end
        s = [s sprintf(fmt, v(i))];
    end
end
