% Unit commitment (step 1085): which generating units
% should be on in each of the next fourteen hours, and
% at what output, when starting a unit costs money, a
% unit that is on cannot go below its minimum stable
% output, minimum up and down times bind, and the
% committed capacity must cover demand plus an 8%
% spinning reserve?  This is the day-ahead scheduling
% problem of every power system, and a core industrial
% -engineering / operations-research workflow: a mixed
% integer program in production, solved here exactly
% by dynamic programming because the fleet is small.
%
% The course set already holds the neighbouring energy
% problems -- battarb.m arbitrages a battery against a
% tariff, loadshift1053.m shifts deferrable factory
% load under a demand charge -- and the lot-sizing
% family (ww.m, clsp.m, elsp.m) whose setup-cost logic
% unit commitment shares, but no sample commits units
% with minimum up/down times and reserve, and none
% prices the named heuristics against the optimum.
% Taraz does have a unitcommitment builtin (MILP via
% HiGHS, quadratic fuel cost, ramp limits); it is run
% on the same data at the end of this script for
% comparison.  Its model differs from the one below:
% a starting unit is capped at Pmin in its first hour
% and ramp limits bind, and its initStatus assumes
% the minimum time in the initial state is already
% spent, where the model below carries the hours
% already spent (initHours) explicitly.  The exact
% solver below is therefore written in this script
% itself, as local functions.  The witness re-derives
% every optimum with scipy.optimize.milp (HiGHS
% branch-and-cut on a binary formulation written for
% the witness), a different method sharing no code
% with the DP, and cross-checks the DP on seeded
% random small fleets against brute-force enumeration
% of commitment schedules.
%
% Model, all data synthetic and stated below.  Unit i
% has minimum and maximum output Pmin/Pmax (MW), no
% -load cost a ($/h while on), marginal fuel cost b
% ($/MWh, linear), start-up cost S ($ per start),
% minimum up and down times (h), and an initial state
% with the hours already spent in it.  Demand D(t) MW
% must be met exactly in each hour t = 1..14; the
% committed Pmax must reach D(t) * 1.08; an on unit
% produces between Pmin and Pmax.  For a fixed
% commitment the cheapest dispatch is merit order:
% every on unit at Pmin, the remaining demand filled
% from the cheapest marginal cost upward -- exact for
% linear fuel costs.  Minimum up/down times bind
% inside the horizon; a run still open at t = 14 need
% not complete beyond it.  The demand profile is a
% two-peak "duck curve": morning peak, midday valley
% (solar hours), higher evening peak, so the binding
% question is whether the mid-merit unit 3, cheap to
% run (b = 15) but heavy to keep (a = 1500 $/h,
% Pmin = 90 MW) and expensive to restart (S = 5000,
% minimum down 3 h), should shut through the valley
% or burn at minimum load until the evening ramp.
%
% Exact solver: ucExact below, dynamic programming
% over run-length states.  The state after hour t is
% each unit's signed run length, capped at its minimum
% up or down time (so a capped counter means "free to
% switch"); the transition to a candidate commitment
% subset checks the minimum-time rules, adds start-up
% costs for off-to-on switches and the merit-order
% dispatch cost of the subset.  The cheapest cost to
% each state is all the future needs, so the cheapest
% end state is the exact optimum, ties broken toward
% the first state and subset reached.
%
% The optimum costs 214280 for the fourteen hours
% (no-load 39160, fuel 165820, start-ups 9300, four
% starts): units 1 and 2 never shut, unit 3 starts at
% hour 3 and stays on through the valley at or near
% minimum load, unit 4 covers both peaks, and the
% peaker unit 5 runs only hours 10-12.  Keeping unit
% 3 on through the valley is the decision the whole
% problem turns on: forcing it off for hours 7-9
% costs 215600 (+1320) once the restart and the
% peaker hours it drags in are paid, while forcing
% it on for all fourteen hours costs 216000.
%
% Two named heuristics, priced on the same numbers:
%   1 priority list (average full-load cost ranking):
%     units ranked by a/Pmax + b, committed forward
%     hour by hour in rank order -- must-on units
%     (minimum up time unmet) first, must-off units
%     (minimum down time unmet) skipped -- until
%     committed capacity covers demand plus reserve:
%     218910, 2.16% over the optimum;
%   2 myopic cheapest subset: each hour, the feasible
%     subset with the lowest dispatch-plus-start-up
%     cost that hour, no lookahead at all: 219220,
%     2.31% over.
% Both shut unit 3 through the valley and pay to
% restart it for the evening peak; neither can see
% that burning at minimum load for three valley hours
% is cheaper than the restart.  Reserve, each level
% re-solved exactly: 0% costs 211100, 4% 213740, 8%
% 214280, 12% 214280 (the same schedule already
% carries it), and 16% is infeasible -- the fleet's
% 1270 MW cannot cover the 1120 MW peak plus 16%.
% Start-up costs scaled: free starts 201870, half
% 209040, double 222890.  Variants, each exact:
% demand 10% lower 186374; minimum up/down times
% removed 214040 (they barely bind the optimum);
% unit 3 retrofitted to
% Pmin = 0 saves only 270 (214010); shaving the
% evening peak by 40 MW (hour 12 demand 1120 -> 1080,
% a demand-response call) saves 960 (213320).

% Unit rows: Pmin Pmax a b S minup mindown initOn initH
U = [100 400  800 12 9000 6 4 1 10;
      80 300  600 14 7000 5 3 1 10;
      90 250 1500 15 5000 4 3 0 10;
      40 200  300 24 1800 3 2 0 10;
      20 120  120 36  700 2 1 0 10];
D = [680 780 920 1020 980 820 660 600 680 880 1060 ...
     1120 980 780];
res = 0.08;
N = size(U, 1);
T = length(D);
zeroNT = zeros(N, T);

fprintf('PARAM N %d T %d RES %.10g\n', N, T, res);
for i = 1:N
    fprintf('UNIT %d %s\n', i, sprintf('%g ', U(i, :)));
end
fprintf('DEMAND %s\n', sprintf('%g ', D));

[opt, sched] = ucExact(U, D, res, 1, zeroNT, zeroNT);
[tot, noload, fuel, startup, starts, P, feas] = ...
    ucPrice(U, D, res, sched, 1);
fprintf('OPT %.10g\n', opt);
fprintf('OPTPRICE %.10g FEAS %d\n', tot, feas);
fprintf('OPTDECOMP %.10g %.10g %.10g STARTS %d\n', ...
        noload, fuel, startup, starts);
for i = 1:N
    fprintf('OPTSCHED %d %s\n', i, sprintf('%g ', sched(i, :)));
end
for i = 1:N
    fprintf('OPTP %d %s\n', i, sprintf('%.10g ', P(i, :)));
end

% Heuristic 1: priority list, average full-load cost.
s1 = ucPriority(U, D, res);
[c1, ~, ~, ~, st1, ~, f1] = ucPrice(U, D, res, s1, 1);
fprintf('HEUR1 %.10g GAP %.10g STARTS %d FEAS %d\n', ...
        c1, 100 * (c1 - opt) / opt, st1, f1);
for i = 1:N
    fprintf('HEUR1SCHED %d %s\n', i, sprintf('%g ', s1(i, :)));
end

% Heuristic 2: myopic cheapest feasible subset.
s2 = ucMyopic(U, D, res);
[c2, ~, ~, ~, st2, ~, f2] = ucPrice(U, D, res, s2, 1);
fprintf('HEUR2 %.10g GAP %.10g STARTS %d FEAS %d\n', ...
        c2, 100 * (c2 - opt) / opt, st2, f2);
for i = 1:N
    fprintf('HEUR2SCHED %d %s\n', i, sprintf('%g ', s2(i, :)));
end

% Reserve sweep, each re-solved exactly.
for r = [0 0.04 0.08 0.12 0.16]
    c = ucExact(U, D, r, 1, zeroNT, zeroNT);
    fprintf('SWEEPRES %.10g %.10g\n', r, c);
end

% Start-up cost sweep, each re-solved exactly.
for m = [0 0.5 1 2]
    c = ucExact(U, D, res, m, zeroNT, zeroNT);
    fprintf('SWEEPSU %.10g %.10g\n', m, c);
end

% Variants, each re-solved exactly.
c = ucExact(U, D * 0.9, res, 1, zeroNT, zeroNT);
fprintf('VARIANT dem90 %.10g\n', c);
Umt = U;
Umt(:, 6) = ones(N, 1);
Umt(:, 7) = ones(N, 1);
c = ucExact(Umt, D, res, 1, zeroNT, zeroNT);
fprintf('VARIANT mintime1 %.10g\n', c);
forceOff = zeroNT;
forceOff(3, 7:9) = [1 1 1];
c = ucExact(U, D, res, 1, zeroNT, forceOff);
fprintf('VARIANT u3offvalley %.10g\n', c);
forceOn = zeroNT;
forceOn(3, :) = ones(1, T);
c = ucExact(U, D, res, 1, forceOn, zeroNT);
fprintf('VARIANT u3onall %.10g\n', c);
Up0 = U;
Up0(3, 1) = 0;
c = ucExact(Up0, D, res, 1, zeroNT, zeroNT);
fprintf('VARIANT u3pmin0 %.10g\n', c);
Dshave = D;
Dshave(12) = 1080;
c = ucExact(U, Dshave, res, 1, zeroNT, zeroNT);
fprintf('VARIANT peakshave %.10g\n', c);

% Built-in comparison: Taraz unitcommitment (MILP,
% quadratic fuel a*P^2 + b*P + c, ramp limits, a
% starting unit capped at Pmin in its first hour).
% Fuel mapped as 0*P^2 + b*P + a; ramp limits Pmax.
gen = [U(:, 1) U(:, 2) zeros(N, 1) U(:, 4) U(:, 3) ...
       U(:, 5) U(:, 6) U(:, 7) U(:, 2) U(:, 2) U(:, 8)];
[ub, info] = unitcommitment(gen, D, res);
fprintf('BUILTIN %.10g\n', info.totalCost);
for i = 1:N
    fprintf('BUILTINSCHED %d %s\n', i, ...
            sprintf('%g ', ub(i, :)));
end

function DC = ucDispatchCosts(U, D, res)
    % DC(t, s+1): merit-order dispatch cost of commitment
    % subset s (bit i-1 = unit i on) in hour t, inf if
    % the subset cannot meet demand plus reserve or its
    % minimum outputs already exceed demand.  Vectorised
    % over subsets: units fill in marginal-cost order.
    N = size(U, 1);
    T = length(D);
    nsub = 2^N;
    bits = mod(floor((0:nsub - 1)' ./ 2 .^ (0:N - 1)), 2);
    cap = bits * U(:, 2);
    pmin = bits * U(:, 1);
    noload = bits * U(:, 3);
    [~, ord] = sort(U(:, 4));
    DC = ones(T, nsub) * inf;
    for t = 1:T
        rem = D(t) - pmin;
        fuel = bits * (U(:, 4) .* U(:, 1));
        for k = 1:N
            i = ord(k);
            add = bits(:, i) .* min(max(rem, 0), ...
                                    U(i, 2) - U(i, 1));
            fuel = fuel + U(i, 4) * add;
            rem = rem - add;
        end
        feas = cap >= D(t) * (1 + res) - 1e-9 & ...
               pmin <= D(t) + 1e-9 & rem <= 1e-6;
        row = ones(1, nsub) * inf;
        row(feas') = (noload(feas) + fuel(feas))';
        DC(t, :) = row;
    end
end

function [cost, sched] = ucExact(U, D, res, suMult, ...
                                 forceOn, forceOff)
    % Exact unit commitment by DP over signed run-length
    % states (capped at each unit's minimum up/down
    % time).  forceOn/forceOff are N-by-T 0/1 matrices
    % pinning unit-hours on or off; suMult scales every
    % start-up cost.  cost is inf if no feasible
    % schedule exists.
    %
    % The DP step runs backward over predecessors: a
    % state s (one signed counter per unit) has at most
    % two possible previous counters per unit -- the
    % counter one hour younger, or, where the counter
    % sits at its cap, the capped counter itself; a
    % counter of +1 was just started (previous counter
    % -mindown, start-up cost paid) and a counter of -1
    % was just shut (previous counter +minup).  So s
    % has at most 2^N predecessor states, indexed by a
    % choice pattern, and the value update is a gather
    % over patterns plus an elementwise minimum.  The
    % value function of every hour is kept so the
    % optimal schedule is recovered by backtracking.
    N = size(U, 1);
    T = length(D);
    nsub = 2^N;
    bits = mod(floor((0:nsub - 1)' ./ 2 .^ (0:N - 1)), 2);
    DC = ucDispatchCosts(U, D, res);
    for t = 1:T
        bad = bits * forceOff(:, t) > 0 | ...
              (1 - bits) * forceOn(:, t) > 0;
        DC(t, bad') = inf;
    end
    radix = (U(:, 6) + U(:, 7))';
    nstate = prod(radix);
    stride = ones(1, N);
    for i = 2:N
        stride(i) = stride(i - 1) * radix(i - 1);
    end
    % Signed run-length counter of every state: digit d
    % of unit i means counter d - mindown (d < mindown,
    % off) or d - mindown + 1 (on).
    digits = mod(floor((0:nstate - 1)' ./ stride), radix);
    Cmat = digits - U(:, 7)' + (digits >= U(:, 7)');
    uOfState = 1 + (Cmat > 0) * (2 .^ (0:N - 1))';
    % Predecessor options A/B per unit and state, as
    % digits, with the start-up cost each option pays.
    predDigA = digits;
    predDigB = digits;
    suA = zeros(nstate, N);
    suB = zeros(nstate, N);
    for i = 1:N
        d = digits(:, i);
        nc = Cmat(:, i);
        md = U(i, 7);
        mu = U(i, 6);
        maxd = md + mu - 1;
        predDigA(:, i) = ((nc > 1) & (nc < mu)) .* (d - 1) + ...
            ((nc == mu) & (mu > 1)) .* (d - 1) + ...
            (nc == -1) * maxd + ...
            ((nc < -1) & (nc > -md)) .* (d + 1) + ...
            ((nc == -md) & (md > 1)) .* (d + 1);
        predDigB(:, i) = ((nc == 1) & (mu == 1)) .* d + ...
            ((nc > 1) & (nc < mu)) .* (d - 1) + ...
            ((nc == mu) & (mu > 1)) .* d + ...
            ((nc == -1) & (md > 1)) * maxd + ...
            ((nc == -1) & (md == 1)) .* d + ...
            ((nc < -1) & (nc > -md)) .* (d + 1) + ...
            ((nc == -md) & (md > 1)) .* d;
        suA(:, i) = (nc == 1) * U(i, 5);
        suB(:, i) = ((nc == 1) & (mu > 1)) * U(i, 5);
    end
    npat = 2^N;
    patBits = mod(floor((0:npat - 1)' ./ 2 .^ (0:N - 1)), 2);
    PredIdx = zeros(npat, nstate);
    SuPat = zeros(npat, nstate);
    for p = 1:npat
        chooseB = patBits(p, :);
        pd = predDigA .* (1 - chooseB) + predDigB .* chooseB;
        PredIdx(p, :) = (1 + pd * stride')';
        SuPat(p, :) = ((suA .* (1 - chooseB) + ...
                        suB .* chooseB) * ones(N, 1))';
    end
    SuPat = SuPat * suMult;
    % Initial state from initOn / initHours.
    initIdx = 1;
    for i = 1:N
        if U(i, 8) > 0
            d = min(U(i, 9), U(i, 6)) + U(i, 7) - 1;
        else
            d = U(i, 7) - min(U(i, 9), U(i, 7));
        end
        initIdx = initIdx + d * stride(i);
    end
    Vall = ones(T + 1, nstate) * inf;
    Vall(1, initIdx) = 0;
    for t = 1:T
        dcCol = DC(t, :)';
        dcState = dcCol(uOfState);
        Vt = Vall(t, :);
        Cand = Vt(PredIdx) + SuPat + dcState';
        W = Cand(1, :);
        for p = 2:npat
            W = min(W, Cand(p, :));
        end
        Vall(t + 1, :) = W;
    end
    [cost, sEnd] = min(Vall(T + 1, :));
    sched = zeros(N, T);
    if cost == inf
        return;
    end
    s = sEnd;
    for t = T:-1:1
        Vt = Vall(t, :);
        vals = Vt(PredIdx(:, s))' + SuPat(:, s);
        [~, p] = min(vals);
        sched(:, t) = bits(uOfState(s), :)';
        s = PredIdx(p, s);
    end
end

function [total, noload, fuel, startup, starts, P, feas] = ...
        ucPrice(U, D, res, sched, suMult)
    % Price a commitment schedule from first principles:
    % merit-order dispatch each hour, start-up cost on
    % every off-to-on switch (initial state counts).
    % feas = 0 if any hour cannot meet demand plus
    % reserve, minimum outputs exceed demand, or a
    % minimum up/down run is broken inside the horizon.
    N = size(U, 1);
    T = length(D);
    [~, ord] = sort(U(:, 4));
    P = zeros(N, T);
    noload = 0;
    fuel = 0;
    startup = 0;
    starts = 0;
    feas = 1;
    for t = 1:T
        on = sched(:, t);
        cap = sum(U(:, 2) .* on);
        pmin = sum(U(:, 1) .* on);
        if cap < D(t) * (1 + res) - 1e-9 || ...
                pmin > D(t) + 1e-9
            feas = 0;
        end
        rem = D(t) - pmin;
        for i = 1:N
            if on(i) > 0
                P(i, t) = U(i, 1);
                noload = noload + U(i, 3);
            end
        end
        for k = 1:N
            i = ord(k);
            if on(i) > 0
                add = min(rem, U(i, 2) - U(i, 1));
                if add < 0
                    add = 0;
                end
                P(i, t) = P(i, t) + add;
                rem = rem - add;
            end
        end
        if rem > 1e-6
            feas = 0;
        end
        for i = 1:N
            fuel = fuel + U(i, 4) * P(i, t);
            if t == 1
                prev = U(i, 8);
            else
                prev = sched(i, t - 1);
            end
            if on(i) > 0 && prev == 0
                startup = startup + U(i, 5) * suMult;
                starts = starts + 1;
            end
        end
    end
    % Minimum up/down runs (a run open at t = T need not
    % complete; the initial run carries initHours).
    for i = 1:N
        runStart = 1;
        for t = 2:T + 1
            if t == T + 1 || sched(i, t) ~= sched(i, runStart)
                len = t - runStart;
                if runStart == 1 && sched(i, 1) == U(i, 8)
                    len = len + U(i, 9);
                end
                if sched(i, runStart) > 0
                    need = U(i, 6);
                else
                    need = U(i, 7);
                end
                if len < need && t <= T
                    feas = 0;
                end
                runStart = t;
            end
        end
    end
    total = noload + fuel + startup;
    if feas == 0
        total = inf;
    end
end

function sched = ucPriority(U, D, res)
    % Priority-list heuristic: rank by average full-load
    % cost a/Pmax + b; commit forward hour by hour.
    % Must-on units (minimum up time unmet) are committed
    % first, must-off units (minimum down time unmet)
    % are skipped, then units are added in rank order
    % until committed capacity covers demand plus
    % reserve.  If minimum outputs then exceed demand,
    % the lowest-ranked droppable units are dropped.
    N = size(U, 1);
    T = length(D);
    aflc = U(:, 3) ./ U(:, 2) + U(:, 4);
    [~, rank] = sort(aflc);
    counters = zeros(N, 1);
    for i = 1:N
        if U(i, 8) > 0
            counters(i) = min(U(i, 9), U(i, 6));
        else
            counters(i) = -min(U(i, 9), U(i, 7));
        end
    end
    sched = zeros(N, T);
    for t = 1:T
        on = zeros(N, 1);
        for i = 1:N
            if counters(i) > 0 && counters(i) < U(i, 6)
                on(i) = 1;
            end
        end
        cap = sum(U(:, 2) .* on);
        for k = 1:N
            if cap >= D(t) * (1 + res) - 1e-9
                break;
            end
            i = rank(k);
            if on(i) > 0
                continue;
            end
            if counters(i) < 0 && -counters(i) < U(i, 7)
                continue;
            end
            on(i) = 1;
            cap = cap + U(i, 2);
        end
        pmin = sum(U(:, 1) .* on);
        for k = N:-1:1
            if pmin <= D(t) + 1e-9
                break;
            end
            i = rank(k);
            if on(i) > 0 && ~(counters(i) > 0 && ...
                    counters(i) < U(i, 6))
                on(i) = 0;
                pmin = pmin - U(i, 1);
            end
        end
        sched(:, t) = on;
        for i = 1:N
            c = counters(i);
            if on(i) > 0
                if c < 0
                    counters(i) = 1;
                else
                    counters(i) = min(c + 1, U(i, 6));
                end
            else
                if c > 0
                    counters(i) = -1;
                else
                    counters(i) = -min(-c + 1, U(i, 7));
                end
            end
        end
    end
end

function sched = ucMyopic(U, D, res)
    % Myopic heuristic: each hour commit the feasible
    % subset with the lowest dispatch-plus-start-up cost
    % that hour (ties: lowest subset index), respecting
    % minimum up/down times from the current counters,
    % with no lookahead.
    N = size(U, 1);
    T = length(D);
    nsub = 2^N;
    bits = zeros(nsub, N);
    for s = 0:nsub - 1
        for i = 1:N
            bits(s + 1, i) = mod(floor(s / 2^(i - 1)), 2);
        end
    end
    DC = ucDispatchCosts(U, D, res);
    counters = zeros(N, 1);
    for i = 1:N
        if U(i, 8) > 0
            counters(i) = min(U(i, 9), U(i, 6));
        else
            counters(i) = -min(U(i, 9), U(i, 7));
        end
    end
    sched = zeros(N, T);
    for t = 1:T
        best = inf;
        bestU = 0;
        for u = 1:nsub
            if DC(t, u) == inf
                continue;
            end
            ok = 1;
            su = 0;
            for i = 1:N
                want = bits(u, i);
                c = counters(i);
                if want == 1 && c < 0
                    if -c < U(i, 7)
                        ok = 0;
                        break;
                    end
                    su = su + U(i, 5);
                elseif want == 0 && c > 0 && c < U(i, 6)
                    ok = 0;
                    break;
                end
            end
            if ok == 1 && DC(t, u) + su < best - 1e-9
                best = DC(t, u) + su;
                bestU = u;
            end
        end
        if bestU == 0
            sched = zeros(N, T);
            return;
        end
        sched(:, t) = bits(bestU, :)';
        for i = 1:N
            c = counters(i);
            if bits(bestU, i) > 0
                if c < 0
                    counters(i) = 1;
                else
                    counters(i) = min(c + 1, U(i, 6));
                end
            else
                if c > 0
                    counters(i) = -1;
                else
                    counters(i) = -min(-c + 1, U(i, 7));
                end
            end
        end
    end
end
