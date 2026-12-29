% Batching parts into additive-manufacturing builds
% (step 1038): which of eight parts should share a
% build plate, when every build takes as long as its
% tallest part?
%
% The course set already holds bin packing
% (binpack.m), one-dimensional cutting stock
% (cutstock.m) and lot sizing (lotsize.m, clsp.m,
% elsp.m), but none of them has the defining feature
% of a powder-bed / resin build: all parts on the
% plate grow layer by layer together, so a build's
% time is set by the TALLEST part in it, not by the
% sum of part times, while the plate area caps how
% much footprint can ride along.  A short part beside
% a tall one is nearly free in time but eats plate;
% a tall part forces every build-mate to wait for
% its full height.  The decision is the partition of
% the parts into builds minimising total machine
% time.  After the batch-scheduling model of
% additive manufacturing, e.g. Kucukkoc, Li, Tang
% and Zhang, "Scheduling of additive manufacturing
% machines", and the build-job batching literature
% surveyed there; here the batching is solved
% exactly for a small order book instead of by the
% heuristics that literature usually benchmarks.
%
% Model, all data synthetic and stated below.  Part
% i has footprint a_i (cm^2 of plate) and height
% h_i (mm).  A build B is feasible when
% sum_{i in B} a_i <= A (usable plate area) and
% takes setup + max_{i in B} h_i / rate hours, with
% setup the per-build changeover (plate swap, powder
% refill, warm-up) and rate the vertical build rate
% in mm/h, the same for every part.  Parts are
% indivisible, builds run sequentially on one
% machine, nesting geometry inside the plate is
% abstracted to the area cap, and support structures
% and scan time are outside the model (see the note
% for where this breaks).  The partition is solved
% exactly by subset dynamic programming over all
% 255 nonempty part subsets: every subset is priced
% as a build, then dp[mask] is the cheapest split
% of mask into a build containing the lowest set
% bit plus the optimal rest.
%
% Thumb rules priced on the same numbers:
%   1 every part alone in its own build;
%   2 first-fit decreasing footprint (pack the plate
%     by area, height ignored -- the bin-packing
%     habit);
%   3 first-fit decreasing height (height bands,
%     area only as a cap);
%   4 next-fit decreasing height (close the build
%     when the next part does not fit);
%   5 first-fit in order-book order;
%   6 rule 2 + steepest move/swap local search;
%   7 rule 5 + the same local search.
% Local search moves one part to another (or a new)
% build or swaps two parts between builds, always
% taking the single largest improvement, until no
% move or swap improves; scan order and tie rules
% are fixed in the code so the witness can replay it.
%
% Curves re-solve exactly: plate area A = 600, 700,
% 800, 1000, 1100 around the base 900, and setup =
% 0, 0.25, 1.5, 3, 6 h around the base 0.75 h.
% Fragility scenarios, each re-solved exactly with
% the base partition held fixed and its regret (or
% infeasibility) recorded:
%   1 part 4 height truly 1.25x the estimate;
%   2 part 8 height truly 2x (a short part misread);
%   3 all heights truly 0.8x;
%   4 all footprints truly 1.1x (nesting worse than
%     the area estimate);
%   5 part 6 footprint truly 1.3x;
%   6 build rate truly 6 mm/h, not 10;
%   7 part 2 cancelled after planning;
%   8 part 1 height truly 1.4x.

N = 8;
% footprint cm^2, height mm -- synthetic order book:
% 1 bracket, 2 housing, 3 manifold, 4 impeller,
% 5 cover plate, 6 casing, 7 spacer set, 8 duct.
DATA = [220 105;
        340  95;
        240 115;
        220 120;
        160  30;
        350 105;
        220  25;
        250  60];
A0 = 900; S0 = 0.75; R0 = 10;

% Member lists, lowest set bit, base area and base
% max height for every mask, computed once.  Arrays
% are indexed mask+1 so mask 0 is allowed.
MEM = zeros(256, N); NMEM = zeros(1, 256);
LOW = zeros(1, 256);
MASKA = zeros(1, 256); MASKH = zeros(1, 256);
for mask = 1:255
    k = 0; ar = 0; mh = 0;
    for i = 1:N
        if mod(floor(mask / 2^(i - 1)), 2) == 1
            k = k + 1; MEM(mask + 1, k) = i;
            ar = ar + DATA(i, 1);
            if DATA(i, 2) > mh
                mh = DATA(i, 2);
            end
            if LOW(mask + 1) == 0
                LOW(mask + 1) = 2^(i - 1);
            end
        end
    end
    NMEM(mask + 1) = k;
    MASKA(mask + 1) = ar; MASKH(mask + 1) = mh;
end

% Solver runs.  Run 1: base.  Runs 2..6: area curve.
% Runs 7..11: setup curve.  Runs 12..19: fragility
% scenarios 1..8.  Each run is described by plate
% area, setup, rate, uniform scales on footprint
% and height, one optional single-part override
% (part, field, factor), field 1 = footprint,
% 2 = height, and the target mask of parts to build
% (255, or 253 when part 2 is cancelled).
RUN_A   = [900 600 700 800 1000 1100 ...
           900 900 900 900 900 ...
           900 900 900 900 900 900 900 900];
RUN_S   = [0.75 0.75 0.75 0.75 0.75 0.75 ...
           0 0.25 1.5 3 6 ...
           0.75 0.75 0.75 0.75 0.75 0.75 0.75 0.75];
RUN_R   = [10 10 10 10 10 10 10 10 10 10 10 ...
           10 10 10 10 10 6 10 10];
RUN_AS  = [1 1 1 1 1 1 1 1 1 1 1 1 1 1 1.1 1 1 1 1];
RUN_HS  = [1 1 1 1 1 1 1 1 1 1 1 1 1 0.8 1 1 1 1 1];
RUN_OP  = [0 0 0 0 0 0 0 0 0 0 0 4 8 0 0 6 0 0 1];
RUN_OF  = [0 0 0 0 0 0 0 0 0 0 0 2 2 0 0 1 0 0 2];
RUN_OV  = [1 1 1 1 1 1 1 1 1 1 1 1.25 2 1 1 1.3 1 1 1.4];
RUN_TGT = [255 255 255 255 255 255 255 255 255 255 255 ...
           255 255 255 255 255 255 253 255];
NRUN = 19;

runTotal = zeros(1, NRUN); runNB = zeros(1, NRUN);
runBuilds = zeros(NRUN, N);
runHeld = zeros(1, NRUN); runHeldFeas = zeros(1, NRUN);
baseBuilds = zeros(1, N); baseNB = 0;

for run = 1:NRUN
    PA = DATA(:, 1)' * RUN_AS(run);
    PH = DATA(:, 2)' * RUN_HS(run);
    if RUN_OP(run) > 0
        t = RUN_OP(run);
        if RUN_OF(run) == 1
            PA(t) = PA(t) * RUN_OV(run);
        else
            PH(t) = PH(t) * RUN_OV(run);
        end
    end
    Av = RUN_A(run); Sv = RUN_S(run); Rv = RUN_R(run);

    % Price every subset as a build under this run.
    BC = zeros(1, 256);
    for mask = 1:255
        if run <= 11
            ar = MASKA(mask + 1); mh = MASKH(mask + 1);
        else
            ar = 0; mh = 0;
            for k = 1:NMEM(mask + 1)
                i = MEM(mask + 1, k);
                ar = ar + PA(i);
                if PH(i) > mh
                    mh = PH(i);
                end
            end
        end
        if ar <= Av
            BC(mask + 1) = Sv + mh / Rv;
        else
            BC(mask + 1) = Inf;
        end
    end

    % Exact partition by subset DP.
    dp = zeros(1, 256); choice = zeros(1, 256);
    for mask = 1:255
        low = LOW(mask + 1);
        best = Inf; bestSub = mask;
        sub = mask;
        while sub > 0
            if bitand(sub, low) == low ...
                    && BC(sub + 1) < Inf
                val = BC(sub + 1) + dp(mask - sub + 1);
                if val < best
                    best = val; bestSub = sub;
                end
            end
            sub = bitand(sub - 1, mask);
        end
        dp(mask + 1) = best; choice(mask + 1) = bestSub;
    end
    tgt = RUN_TGT(run);
    runTotal(run) = dp(tgt + 1);
    mask = tgt; nb = 0;
    while mask > 0
        g = choice(mask + 1);
        nb = nb + 1; runBuilds(run, nb) = g;
        mask = mask - g;
    end
    runNB(run) = nb;
    if run == 1
        baseNB = nb; baseBuilds = runBuilds(1, :);
        runHeld(run) = dp(tgt + 1); runHeldFeas(run) = 1;
    elseif run >= 12
        % Hold the base partition (dropping a cancelled
        % part from its build) under this run's data.
        held = 0; feas = 1;
        for k = 1:baseNB
            g = baseBuilds(k);
            if run == 18
                g = g - bitand(g, 2);
            end
            if g > 0
                ar = 0; mh = 0;
                for j = 1:NMEM(g + 1)
                    i = MEM(g + 1, j);
                    ar = ar + PA(i);
                    if PH(i) > mh
                        mh = PH(i);
                    end
                end
                if ar > Av
                    feas = 0;
                end
                held = held + Sv + mh / Rv;
            end
        end
        runHeld(run) = held; runHeldFeas(run) = feas;
    end
end

optTotal = runTotal(1);
singTotal = 0;
for i = 1:N
    singTotal = singTotal + S0 + DATA(i, 2) / R0;
end
totalArea = sum(DATA(:, 1));
minBuildsArea = ceil(totalArea / A0);
heightSumOpt = 0;
for k = 1:baseNB
    heightSumOpt = heightSumOpt ...
        + MASKH(baseBuilds(k) + 1);
end

for i = 1:N
    fprintf('PART %d area %.10g height %.10g\n', i, ...
        DATA(i, 1), DATA(i, 2));
end
fprintf(['OPT total %.10g nBuilds %d ' ...
    'singletonTotal %.10g saveVsSingletonPct %.10g ' ...
    'minBuildsArea %d totalArea %.10g ' ...
    'heightSumOpt %.10g\n'], optTotal, baseNB, ...
    singTotal, 100 * (singTotal - optTotal) / singTotal, ...
    minBuildsArea, totalArea, heightSumOpt);
for k = 1:baseNB
    g = baseBuilds(k);
    fprintf(['BUILD %d mask %d n %d area %.10g ' ...
        'maxh %.10g time %.10g utilPct %.10g ' ...
        'slackArea %.10g\n'], k, g, NMEM(g + 1), ...
        MASKA(g + 1), MASKH(g + 1), ...
        S0 + MASKH(g + 1) / R0, ...
        100 * MASKA(g + 1) / A0, A0 - MASKA(g + 1));
end

% Thumb rules 2..5: orders and fit modes.
ordArea = 1:N; ordHeight = 1:N;
for a = 1:N
    for b = a + 1:N
        if DATA(ordArea(b), 1) > DATA(ordArea(a), 1) ...
                || (DATA(ordArea(b), 1) ...
                    == DATA(ordArea(a), 1) ...
                    && ordArea(b) < ordArea(a))
            tmp = ordArea(a); ordArea(a) = ordArea(b);
            ordArea(b) = tmp;
        end
        if DATA(ordHeight(b), 2) > DATA(ordHeight(a), 2) ...
                || (DATA(ordHeight(b), 2) ...
                    == DATA(ordHeight(a), 2) ...
                    && ordHeight(b) < ordHeight(a))
            tmp = ordHeight(a); ordHeight(a) = ordHeight(b);
            ordHeight(b) = tmp;
        end
    end
end
ORDERS = [ordArea; ordHeight; ordHeight; 1:N];
MODES = [1 1 2 1];

ruleTotal = zeros(1, 7); ruleNB = zeros(1, 7);
ruleIters = zeros(1, 7); ruleBuilds = zeros(7, N);
for i = 1:N
    ruleBuilds(1, i) = 2^(i - 1);
end
ruleNB(1) = N; ruleTotal(1) = singTotal;

for r = 2:5
    builds = zeros(1, N); barea = zeros(1, N); nb = 0;
    for pos = 1:N
        i = ORDERS(r - 1, pos);
        placed = 0;
        if MODES(r - 1) == 1
            firstB = 1;
        else
            firstB = max(nb, 1);
        end
        for b = firstB:nb
            if placed == 0 ...
                    && barea(b) + DATA(i, 1) <= A0
                builds(b) = builds(b) + 2^(i - 1);
                barea(b) = barea(b) + DATA(i, 1);
                placed = 1;
            end
        end
        if placed == 0
            nb = nb + 1;
            builds(nb) = 2^(i - 1);
            barea(nb) = DATA(i, 1);
        end
    end
    ruleNB(r) = nb;
    for b = 1:nb
        ruleBuilds(r, b) = builds(b);
        ruleTotal(r) = ruleTotal(r) ...
            + S0 + MASKH(builds(b) + 1) / R0;
    end
end

% Rules 6..7: steepest move/swap local search from
% rules 2 and 5.  Scan: all moves (source build,
% part, target build ascending; target nb+1 is a new
% build), then all swaps (build pair, parts
% ascending).  Strict improvement only, first best
% kept, so the path is deterministic.
for ls = 1:2
    srcRule = 2;
    if ls == 2
        srcRule = 5;
    end
    builds = ruleBuilds(srcRule, :);
    nb = ruleNB(srcRule);
    cur = ruleTotal(srcRule);
    iters = 0;
    improving = 1;
    while improving == 1 && iters < 20
        bestCost = cur; bestType = 0;
        bestA = 0; bestB = 0; bestI = 0; bestJ = 0;
        for ai = 1:nb
            for i = 1:N
                biti = 2^(i - 1);
                if bitand(builds(ai), biti) == biti
                    na = builds(ai) - biti;
                    ca = 0;
                    if na > 0
                        ca = S0 + MASKH(na + 1) / R0;
                    end
                    for bi = 1:nb + 1
                        if bi ~= ai
                            if bi <= nb
                                nbmask = builds(bi) + biti;
                                oldB = S0 ...
                                    + MASKH(builds(bi) + 1) / R0;
                            else
                                nbmask = biti; oldB = 0;
                            end
                            if MASKA(nbmask + 1) <= A0
                                newCost = cur ...
                                    - (S0 + MASKH(builds(ai) + 1) / R0) ...
                                    - oldB + ca ...
                                    + S0 + MASKH(nbmask + 1) / R0;
                                if newCost < bestCost - 1e-12
                                    bestCost = newCost;
                                    bestType = 1; bestA = ai;
                                    bestB = bi; bestI = i;
                                    bestJ = 0;
                                end
                            end
                        end
                    end
                end
            end
        end
        for ai = 1:nb
            for bi = ai + 1:nb
                for i = 1:N
                    biti = 2^(i - 1);
                    if bitand(builds(ai), biti) == biti
                        for j = 1:N
                            bitj = 2^(j - 1);
                            if bitand(builds(bi), bitj) == bitj
                                na = builds(ai) - biti + bitj;
                                nbmask = builds(bi) - bitj + biti;
                                if MASKA(na + 1) <= A0 ...
                                        && MASKA(nbmask + 1) <= A0
                                    newCost = cur ...
                                        - (S0 + MASKH(builds(ai) + 1) / R0) ...
                                        - (S0 + MASKH(builds(bi) + 1) / R0) ...
                                        + S0 + MASKH(na + 1) / R0 ...
                                        + S0 + MASKH(nbmask + 1) / R0;
                                    if newCost < bestCost - 1e-12
                                        bestCost = newCost;
                                        bestType = 2; bestA = ai;
                                        bestB = bi; bestI = i;
                                        bestJ = j;
                                    end
                                end
                            end
                        end
                    end
                end
            end
        end
        if bestType == 0
            improving = 0;
        else
            if bestType == 1
                builds(bestA) = builds(bestA) ...
                    - 2^(bestI - 1);
                if bestB <= nb
                    builds(bestB) = builds(bestB) ...
                        + 2^(bestI - 1);
                else
                    nb = nb + 1;
                    builds(nb) = 2^(bestI - 1);
                end
            else
                builds(bestA) = builds(bestA) ...
                    - 2^(bestI - 1) + 2^(bestJ - 1);
                builds(bestB) = builds(bestB) ...
                    - 2^(bestJ - 1) + 2^(bestI - 1);
            end
            % Compact out empty builds, order kept.
            compact = zeros(1, N); cn = 0;
            for b = 1:nb
                if builds(b) > 0
                    cn = cn + 1; compact(cn) = builds(b);
                end
            end
            builds = compact; nb = cn;
            cur = bestCost; iters = iters + 1;
        end
    end
    r = 5 + ls;
    ruleNB(r) = nb; ruleTotal(r) = cur;
    ruleIters(r) = iters;
    for b = 1:nb
        ruleBuilds(r, b) = builds(b);
    end
end

for r = 1:7
    fprintf(['RULE %d total %.10g gapPct %.10g ' ...
        'nBuilds %d iters %d %d %d %d %d %d %d %d %d\n'], ...
        r, ruleTotal(r), ...
        100 * (ruleTotal(r) - optTotal) / optTotal, ...
        ruleNB(r), ruleIters(r), ruleBuilds(r, 1), ...
        ruleBuilds(r, 2), ruleBuilds(r, 3), ...
        ruleBuilds(r, 4), ruleBuilds(r, 5), ...
        ruleBuilds(r, 6), ruleBuilds(r, 7), ...
        ruleBuilds(r, 8));
end
for k = 1:5
    run = k + 1;
    fprintf(['ACURVE %.10g total %.10g nBuilds %d ' ...
        '%d %d %d %d %d %d %d %d\n'], RUN_A(run), ...
        runTotal(run), runNB(run), runBuilds(run, 1), ...
        runBuilds(run, 2), runBuilds(run, 3), ...
        runBuilds(run, 4), runBuilds(run, 5), ...
        runBuilds(run, 6), runBuilds(run, 7), ...
        runBuilds(run, 8));
end
for k = 1:5
    run = k + 6;
    fprintf(['SCURVE %.10g total %.10g nBuilds %d ' ...
        '%d %d %d %d %d %d %d %d\n'], RUN_S(run), ...
        runTotal(run), runNB(run), runBuilds(run, 1), ...
        runBuilds(run, 2), runBuilds(run, 3), ...
        runBuilds(run, 4), runBuilds(run, 5), ...
        runBuilds(run, 6), runBuilds(run, 7), ...
        runBuilds(run, 8));
end
for s = 1:8
    run = s + 11;
    if runHeldFeas(run) == 1
        regret = runHeld(run) - runTotal(run);
    else
        regret = -1;
    end
    fprintf(['SCEN %d total %.10g held %.10g ' ...
        'heldFeasible %d regret %.10g nBuilds %d ' ...
        '%d %d %d %d %d %d %d %d\n'], s, ...
        runTotal(run), runHeld(run), ...
        runHeldFeas(run), regret, runNB(run), ...
        runBuilds(run, 1), runBuilds(run, 2), ...
        runBuilds(run, 3), runBuilds(run, 4), ...
        runBuilds(run, 5), runBuilds(run, 6), ...
        runBuilds(run, 7), runBuilds(run, 8));
end
