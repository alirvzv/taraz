% Grouping preventive-maintenance activities under a
% shared shutdown setup (step 1033): which of eight PM
% tasks on one line should be executed together, and
% how often should each group be visited?
%
% The maintenance thread already holds single-component
% age replacement (prevmaint.m), repairman queues
% (machrepair.m) and tool life (toollife.m), but no
% workflow prices the economic dependence between
% tasks: every intervention on the line costs one
% shared setup S (shutdown, lockout/tagout, crew
% mobilisation, restart scrap) no matter how many
% tasks ride on it, so grouping saves setups but
% forces tasks off their own best intervals.  After
% Wildeman, Dekker and Smit, "A dynamic policy for
% grouping maintenance activities", European Journal
% of Operational Research 99 (1997) 530-551, whose
% premise is exactly that shared set-up cost; here
% the tentative plan is the stationary group interval
% and the grouping structure is optimised exactly,
% without their rolling-horizon shift step.
%
% Model, all data synthetic and stated below.  Task i
% (1 spindle bearing, 2 hydraulic seal kit, 3 gearbox
% oil and inspection, 4 coolant pump, 5 servo drive
% fan and filter, 6 conveyor belt splice, 7 press
% clutch overhaul, 8 lubrication system) has PM cost
% cp (parts and task labour, excluding the shared
% setup), minimal-repair failure cost cf (repair plus
% unplanned-stop loss), and Weibull wear with scale
% eta weeks and shape beta > 1.  Failures between PM
% visits are minimally repaired, so expected failures
% in an interval of length T are the cumulative
% intensity Lambda(T) = (T/eta)^beta; PM renews the
% task age.  A group G visited every T weeks costs,
% per week,
%   g_G(T) = [S + sum cp_i
%             + sum cf_i (T/eta_i)^beta_i] / T.
% The best T for a fixed group solves the first-order
% condition sum cf_i (beta_i-1) (T/eta_i)^beta_i
% = S + sum cp_i (left side strictly increasing, so
% bisection is exact).  The decision is the partition
% of the eight tasks minimising the sum of group
% rates, solved exactly by subset dynamic programming
% over all 255 nonempty subsets: every subset is
% priced at its own best interval, then dp[mask] is
% the cheapest split of mask into a group containing
% the lowest set bit plus the optimal rest.
%
% Thumb rules priced on the same numbers: every task
% alone at its own interval; all eight in one group
% at its best interval; greedy merging (start alone,
% repeatedly merge the pair with the largest saving
% while any saving is positive); grouping by similar
% individual intervals (sort by singleton T*, chunk
% into pairs, triples, quads); and fixed-calendar
% all-in-one visits every 8, 13 (quarterly) or 26
% weeks regardless of wear.  The setup curve re-solves
% exactly at S = 0, 100, ..., 3200: at S = 0 grouping
% can only hurt, and the curve shows where the
% structure flips as shutdowns get expensive.
%
% Fragility, each scenario re-solved exactly, the base
% partition held fixed (its intervals re-tuned) and
% its regret against re-optimising recorded:
%   setup truly half, double, quadruple the estimate;
%   failure cost truly half or double, all tasks;
%   wear scale eta truly 0.8x, all tasks;
%   shape beta truly 0.5 lower or higher, all tasks;
%   PM cost truly 1.5x, all tasks;
%   task 7 failure cost truly 3x (one task misread);
%   task 5 eta truly 0.55x (one task wears faster);
%   task 3 eta truly 1.6x (one task wears slower).
% Limits: intervals are stationary and groups are
% visited on their own clocks, so two groups can
% still collide in the same week and no crew-capacity
% or calendar constraint is modelled; failures are
% minimally repaired and never force a group visit
% early (no opportunistic maintenance at a failure or
% at another group's shutdown); PM durations, spare
% availability and production-loss differences between
% planned and unplanned stops beyond cf are outside
% the model; wear parameters are taken as known in
% the base case, which the fragility block prices.

N = 8;
% cp, cf, eta (weeks), beta -- synthetic
DATA = [ 400  6000 26 2.2;
         250  4000 20 2.0;
         900 15000 52 2.6;
         150  2500 13 1.8;
         600  9000 39 2.4;
         300  5000 30 1.6;
        1200 20000 65 3.0;
         200  3500 17 2.1];
S0 = 800;

% Member lists for every mask, computed once.
MEM = zeros(255, N); NMEM = zeros(1, 255);
for mask = 1:255
    k = 0;
    for i = 1:N
        if mod(floor(mask / 2^(i - 1)), 2) == 1
            k = k + 1; MEM(mask, k) = i;
        end
    end
    NMEM(mask) = k;
end

% Solver runs.  Run 1: base.  Runs 2..9: setup curve
% at SCURVE_S.  Runs 10..21: fragility scenarios 1..12.
% Each run is described by S, uniform scales on cp,
% cf, eta, a uniform beta shift, and one optional
% single-task override (task, field, factor), field
% 1 = cp, 2 = cf, 3 = eta.
SCURVE_S = [0 100 200 400 800 1200 1600 3200];
RUN_S    = [S0, SCURVE_S, 400 1600 3200 S0 S0 S0 S0 S0 S0 S0 S0 S0];
RUN_CP   = [1 1 1 1 1 1 1 1 1  1 1 1 1 1 1 1 1 1.5 1 1 1];
RUN_CF   = [1 1 1 1 1 1 1 1 1  1 1 1 0.5 2 1 1 1 1 1 1 1];
RUN_ETA  = [1 1 1 1 1 1 1 1 1  1 1 1 1 1 0.8 1 1 1 1 1 1];
RUN_BETA = [0 0 0 0 0 0 0 0 0  0 0 0 0 0 0 -0.5 0.5 0 0 0 0];
RUN_OT   = [0 0 0 0 0 0 0 0 0  0 0 0 0 0 0 0 0 0 7 5 3];
RUN_OF   = [0 0 0 0 0 0 0 0 0  0 0 0 0 0 0 0 0 0 2 3 3];
RUN_OV   = [1 1 1 1 1 1 1 1 1  1 1 1 1 1 1 1 1 1 3 0.55 1.6];
NRUN = 21;

runTotal = zeros(1, NRUN); runNG = zeros(1, NRUN);
runGroups = zeros(NRUN, N); runHeld = zeros(1, NRUN);
baseSubT = zeros(1, 255); baseSubC = zeros(1, 255);
baseGroups = zeros(1, N); baseNG = 0;

for run = 1:NRUN
    CP = DATA(:, 1)' * RUN_CP(run);
    CF = DATA(:, 2)' * RUN_CF(run);
    ETA = DATA(:, 3)' * RUN_ETA(run);
    BETA = DATA(:, 4)' + RUN_BETA(run);
    if RUN_OT(run) > 0
        t = RUN_OT(run);
        if RUN_OF(run) == 1
            CP(t) = CP(t) * RUN_OV(run);
        elseif RUN_OF(run) == 2
            CF(t) = CF(t) * RUN_OV(run);
        else
            ETA(t) = ETA(t) * RUN_OV(run);
        end
    end
    Sv = RUN_S(run);

    % Price every subset at its best interval.
    subC = zeros(1, 255); subT = zeros(1, 255);
    for mask = 1:255
        A = Sv;
        for k = 1:NMEM(mask)
            A = A + CP(MEM(mask, k));
        end
        lo = 0.01; hi = 520;
        for it = 1:34
            mid = 0.5 * (lo + hi);
            f = -A;
            for k = 1:NMEM(mask)
                i = MEM(mask, k);
                f = f + CF(i) * (BETA(i) - 1) ...
                    * (mid / ETA(i))^BETA(i);
            end
            if f < 0
                lo = mid;
            else
                hi = mid;
            end
        end
        T = 0.5 * (lo + hi);
        cyc = A;
        for k = 1:NMEM(mask)
            i = MEM(mask, k);
            cyc = cyc + CF(i) * (T / ETA(i))^BETA(i);
        end
        subT(mask) = T; subC(mask) = cyc / T;
    end

    % Exact partition by subset DP.
    dp = zeros(1, 256); choice = zeros(1, 256);
    for mask = 1:255
        low = 1;
        for i = 1:N
            if mod(floor(mask / 2^(i - 1)), 2) == 1
                low = 2^(i - 1); break;
            end
        end
        best = Inf; bestSub = mask;
        sub = mask;
        while sub > 0
            if bitand(sub, low) == low
                val = subC(sub) + dp(mask - sub + 1);
                if val < best
                    best = val; bestSub = sub;
                end
            end
            sub = bitand(sub - 1, mask);
        end
        dp(mask + 1) = best; choice(mask + 1) = bestSub;
    end
    runTotal(run) = dp(256);
    mask = 255; ng = 0;
    while mask > 0
        g = choice(mask + 1);
        ng = ng + 1; runGroups(run, ng) = g;
        mask = mask - g;
    end
    runNG(run) = ng;
    if run == 1
        baseSubT = subT; baseSubC = subC;
        baseNG = ng; baseGroups = runGroups(1, :);
        runHeld(run) = dp(256);
    else
        held = 0;
        for k = 1:baseNG
            held = held + subC(baseGroups(k));
        end
        runHeld(run) = held;
    end
end

optTotal = runTotal(1);
singTotal = 0;
for i = 1:N
    singTotal = singTotal + baseSubC(2^(i - 1));
end
allOne = baseSubC(255);

for i = 1:N
    fprintf(['TASK %d cp %.10g cf %.10g eta %.10g ' ...
        'beta %.10g tstar %.10g rate %.10g\n'], i, ...
        DATA(i, 1), DATA(i, 2), DATA(i, 3), DATA(i, 4), ...
        baseSubT(2^(i - 1)), baseSubC(2^(i - 1)));
end
fprintf(['OPT total %.10g annual %.10g nGroups %d ' ...
    'singletonTotal %.10g allOneTotal %.10g ' ...
    'saveVsSingletonPct %.10g\n'], optTotal, ...
    optTotal * 52, baseNG, singTotal, allOne, ...
    100 * (singTotal - optTotal) / singTotal);
for k = 1:baseNG
    mask = baseGroups(k); T = baseSubT(mask);
    pm = 0; fail = 0; foc = -S0; expFail = 0;
    for j = 1:NMEM(mask)
        i = MEM(mask, j);
        pm = pm + DATA(i, 1);
        fail = fail + DATA(i, 2) * (T / DATA(i, 3))^DATA(i, 4);
        foc = foc + DATA(i, 2) * (DATA(i, 4) - 1) ...
            * (T / DATA(i, 3))^DATA(i, 4) - DATA(i, 1);
        expFail = expFail + (T / DATA(i, 3))^DATA(i, 4);
    end
    fprintf(['GROUP %d mask %d n %d T %.10g rate %.10g ' ...
        'setupRate %.10g pmRate %.10g failRate %.10g ' ...
        'visitsYr %.10g expFailYr %.10g foc %.10g\n'], ...
        k, mask, NMEM(mask), T, baseSubC(mask), S0 / T, ...
        pm / T, fail / T, 52 / T, expFail / T * 52, foc);
end

% Thumb rules on base subset prices.
% Rule 1 singletons, 2 all-in-one, 3 greedy merge,
% 4/5/6 similar-interval chunks of 2/3/4.
ruleTotal = zeros(1, 6); ruleNG = zeros(1, 6);
ruleGroups = zeros(6, N);
for i = 1:N
    ruleGroups(1, i) = 2^(i - 1);
end
ruleNG(1) = N; ruleTotal(1) = singTotal;
ruleGroups(2, 1) = 255; ruleNG(2) = 1;
ruleTotal(2) = allOne;

GM = [1 2 4 8 16 32 64 128]; ng = N;
while ng > 1
    bestSave = 0; bestA = 0; bestB = 0;
    for a = 1:ng
        for b = a + 1:ng
            save = baseSubC(GM(a)) + baseSubC(GM(b)) ...
                - baseSubC(GM(a) + GM(b));
            if save > bestSave
                bestSave = save; bestA = a; bestB = b;
            end
        end
    end
    if bestA == 0
        break;
    end
    GM(bestA) = GM(bestA) + GM(bestB);
    for a = bestB:ng - 1
        GM(a) = GM(a + 1);
    end
    ng = ng - 1;
end
ruleNG(3) = ng;
for k = 1:ng
    ruleGroups(3, k) = GM(k);
    ruleTotal(3) = ruleTotal(3) + baseSubC(GM(k));
end

ord = 1:N;
for a = 1:N
    for b = a + 1:N
        if baseSubT(2^(ord(b) - 1)) ...
                < baseSubT(2^(ord(a) - 1))
            tmp = ord(a); ord(a) = ord(b); ord(b) = tmp;
        end
    end
end
for r = 4:6
    chunk = r - 2; k = 0; tot = 0;
    for start = 1:chunk:N
        mask = 0;
        for j = start:min(start + chunk - 1, N)
            mask = mask + 2^(ord(j) - 1);
        end
        k = k + 1; ruleGroups(r, k) = mask;
        tot = tot + baseSubC(mask);
    end
    ruleNG(r) = k; ruleTotal(r) = tot;
end
for r = 1:6
    fprintf(['RULE %d total %.10g gapPct %.10g ' ...
        'nGroups %d %d %d %d %d %d %d %d %d\n'], ...
        r, ruleTotal(r), ...
        100 * (ruleTotal(r) - optTotal) / optTotal, ...
        ruleNG(r), ruleGroups(r, 1), ruleGroups(r, 2), ...
        ruleGroups(r, 3), ruleGroups(r, 4), ...
        ruleGroups(r, 5), ruleGroups(r, 6), ...
        ruleGroups(r, 7), ruleGroups(r, 8));
end
for Tfix = [8 13 26]
    cyc = S0 + sum(DATA(:, 1));
    for i = 1:N
        cyc = cyc + DATA(i, 2) * (Tfix / DATA(i, 3))^DATA(i, 4);
    end
    fprintf('FIXED %d total %.10g gapPct %.10g\n', Tfix, ...
        cyc / Tfix, 100 * (cyc / Tfix - optTotal) / optTotal);
end

for k = 1:8
    run = k + 1;
    fprintf(['SCURVE %.10g total %.10g nGroups %d ' ...
        '%d %d %d %d %d %d %d %d\n'], ...
        SCURVE_S(k), runTotal(run), runNG(run), ...
        runGroups(run, 1), runGroups(run, 2), ...
        runGroups(run, 3), runGroups(run, 4), ...
        runGroups(run, 5), runGroups(run, 6), ...
        runGroups(run, 7), runGroups(run, 8));
end
for s = 1:12
    run = s + 9;
    fprintf(['SCEN %d total %.10g held %.10g ' ...
        'regret %.10g regretPct %.10g nGroups %d ' ...
        '%d %d %d %d %d %d %d %d\n'], s, ...
        runTotal(run), runHeld(run), ...
        runHeld(run) - runTotal(run), ...
        100 * (runHeld(run) - runTotal(run)) ...
        / runTotal(run), runNG(run), ...
        runGroups(run, 1), runGroups(run, 2), ...
        runGroups(run, 3), runGroups(run, 4), ...
        runGroups(run, 5), runGroups(run, 6), ...
        runGroups(run, 7), runGroups(run, 8));
end
