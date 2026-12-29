% Inspection-station placement on a serial line
% (step 1013): the quality thread already holds
% acceptance sampling (acceptsamp.m, doublesamp893.m,
% multisamp897.m, varsamp889.m), SPC charts (spc.m,
% cusumewma.m, econchart.m), gauge R&R (gagerandr.m)
% and FMEA (fmea.m), but no workflow decides WHERE on
% a serial production line inspection stations belong
% when inspection itself is imperfect -- it misses
% some defectives (sensitivity < 1) and rejects some
% good units (false positives).  That placement
% decision, with its error rates priced, is absent.
%
% Model, per started unit, all data synthetic and
% stated below: n = 8 serial stages.  Stage i costs
% a(i) for every unit that reaches it; after stage i
% a good unit turns defective with probability p(i)
% (a defective stays defective).  An optional
% inspection station after stage i costs c(i) per
% unit reaching it, catches a defective with
% probability se(i) and falsely rejects a good unit
% with probability fp(i); removed units cost d each
% to scrap.  A good unit shipped earns contribution
% M; a defective shipped costs L (warranty, return,
% recall exposure).  Objective: expected profit per
% started unit,
%   M*P(good shipped) - processing - inspection
%   - d*P(removed) - L*P(defective shipped),
% so a caught defective is not cheap: it forfeits M
% exactly as a falsely rejected good unit does, and
% early inspection earns only the downstream
% processing it avoids plus the penalty it prevents.
%
% Method: exact enumeration of all 2^8 = 256 station
% subsets; each subset is scored by flowing the good
% and defective probability masses stage by stage.
% Beside the optimum sit three named policies -- no
% inspection, final inspection only, inspect after
% every stage -- and the greedy heuristic (add the
% station with the largest immediate gain, repeat),
% so the textbook shortcuts are priced, not asserted.
%
% Scenarios, each re-enumerated exactly:
%   1 base: imperfect inspection as measured.
%   2 perfect-inspection assumption (se = 1, fp = 0),
%     the textbook simplification; its chosen plan is
%     then cross-evaluated under scenario 1 reality.
%   3 shipped-defective penalty doubled (L = 360,
%     a recall regime).
%   4 every defect rate doubled (process drift);
%     the base plan is cross-evaluated there too.
% Annual figures use a stated volume of 200000
% started units per year.  Limits: defect generation
% is independent across stages and units, inspection
% errors are independent of defect type and of each
% other, removed units are scrapped (no rework loop
% back into the line), and there is no capacity or
% queueing cost at a station -- a station that
% becomes a bottleneck is outside this model.

p  = [0.02 0.015 0.04 0.01 0.03 0.012 0.025 0.008];
a  = [3 4 6 5 8 4 7 10];            % processing cost
c  = [0.8 0.8 1.2 1.0 1.5 1.0 1.4 2.0];  % inspection
se = [0.90 0.92 0.95 0.90 0.94 0.91 0.93 0.97];
fp = [0.02 0.015 0.01 0.02 0.012 0.018 0.014 0.008];
M = 90;                             % contribution
L0 = 180;                           % defective shipped
d = 3;                              % scrap per removed
vol = 200000;                       % units per year
n = 8;
nscen = 4;
PROF = zeros(nscen, 256);           % profit by mask
bestMask = zeros(1, nscen);
bestProf = zeros(1, nscen);

for scen = 1:nscen
    pp = p; ss = se; ff = fp; LL = L0;
    if scen == 2
        ss = ones(1, n); ff = zeros(1, n);
    end
    if scen == 3
        LL = 2 * L0;
    end
    if scen == 4
        pp = 2 * p;
    end
    second = -1e18;
    for mask = 0:255
        g = 1; df = 0;
        proc = 0; insp = 0; rem = 0;
        for i = 1:n
            proc = proc + a(i) * (g + df);
            df = df + g * pp(i);
            g = g * (1 - pp(i));
            if bitand(mask, 2^(i-1)) > 0
                insp = insp + c(i) * (g + df);
                caught = df * ss(i);
                falseR = g * ff(i);
                rem = rem + caught + falseR;
                df = df - caught;
                g = g - falseR;
            end
        end
        profit = M * g - proc - insp - d * rem - LL * df;
        PROF(scen, mask + 1) = profit;
        if mask == 0 || profit > bestProf(scen)
            if mask > 0
                second = bestProf(scen);
            end
            bestProf(scen) = profit;
            bestMask(scen) = mask;
            bg = g; bdf = df; brem = rem;
            bproc = proc; binsp = insp;
        elseif profit > second
            second = profit;
        end
    end
    % Greedy heuristic on the same exact table.
    cur = 0;
    while 1
        gain = 0; pick = 0;
        for i = 1:n
            if bitand(cur, 2^(i-1)) == 0
                v = PROF(scen, cur + 2^(i-1) + 1) ...
                    - PROF(scen, cur + 1);
                if v > gain
                    gain = v; pick = i;
                end
            end
        end
        if pick == 0
            break;
        end
        cur = cur + 2^(pick-1);
    end
    fprintf(['SCEN %d bestMask %d best %.10g none %.10g ' ...
        'final %.10g all %.10g greedyMask %d ' ...
        'greedy %.10g second %.10g\n'], scen, ...
        bestMask(scen), bestProf(scen), PROF(scen, 1), ...
        PROF(scen, 129), PROF(scen, 256), cur, ...
        PROF(scen, cur + 1), second);
    fprintf('COMP %d %.10g %.10g %.10g %.10g %.10g\n', ...
        scen, bg, bdf, brem, bproc, binsp);
end

% Cross-evaluations: a plan chosen under one regime,
% priced under another, from the stored exact tables.
fprintf(['CROSS perfectPlanUnderBase %.10g baseBest %.10g ' ...
    'basePlanUnderDrift %.10g driftBest %.10g ' ...
    'basePlanUnderRecall %.10g recallBest %.10g\n'], ...
    PROF(1, bestMask(2) + 1), bestProf(1), ...
    PROF(4, bestMask(1) + 1), bestProf(4), ...
    PROF(3, bestMask(1) + 1), bestProf(3));

% Marginals around the base optimum: value of each
% chosen station (leave-one-out) and the best single
% addition the optimum refuses.
bm = bestMask(1);
for i = 1:n
    if bitand(bm, 2^(i-1)) > 0
        fprintf('DROP %d %.10g\n', i, ...
            bestProf(1) - PROF(1, bm - 2^(i-1) + 1));
    else
        fprintf('ADD %d %.10g\n', i, ...
            PROF(1, bm + 2^(i-1) + 1) - bestProf(1));
    end
end

% Annual money at the stated volume.
fprintf(['ANNUAL vol %d optVsFinal %.10g ' ...
    'optVsNone %.10g perfectPlanLoss %.10g ' ...
    'driftReplanGain %.10g\n'], vol, ...
    vol * (bestProf(1) - PROF(1, 129)), ...
    vol * (bestProf(1) - PROF(1, 1)), ...
    vol * (bestProf(1) - PROF(1, bestMask(2) + 1)), ...
    vol * (bestProf(4) - PROF(4, bestMask(1) + 1)));

% Outside identity: with no inspection the shipped
% defective share from the stage-by-stage mass flow
% must equal the closed form 1 - prod(1 - p).
g = 1; df = 0;
for i = 1:n
    df = df + g * p(i);
    g = g * (1 - p(i));
end
fprintf('IDENT noInspDef %.10g closed %.10g good %.10g\n', ...
    df, 1 - prod(1 - p), g);
