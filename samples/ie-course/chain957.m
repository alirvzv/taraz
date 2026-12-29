% Critical chain project management
% (step 957): the project thread
% already holds CPM (cpm.m), PERT
% (pert.m), crashing (crash.m,
% crashing.m), RCPSP (rcpsp.m) and
% earned value (evm.m), and Taraz
% itself has cpm/cpmMakespan/pert
% builtins; none of them removes
% the safety hidden inside each
% task estimate, levels the
% resources to find the longest
% resource-feasible chain, pools
% the removed safety into project
% and feeding buffers, or manages
% execution by buffer consumption
% (the fever chart).  That absent
% mechanism -- Goldratt's critical
% chain -- is this workflow.
%
% Instance, synthetic and stated
% plainly: installing a production
% line, 18 tasks, 7 resource pools
% (1 ENG, 2 PROC, 3 CIVIL, 4 VENDOR,
% 5 CTRL, 6 ELEC, 7 MECH).  Each
% task carries an aggressive
% duration a (the estimator's 50%
% date) and a safe duration s (the
% 90% date); duration is modelled
% lognormal with median a and 90th
% percentile s, so sigma =
% ln(s/a)/z90 exactly.  Two pools
% are contended in parallel:
% controls design and HMI design
% share the single CTRL engineer,
% mechanical and piping install
% share the single MECH crew, so
% the precedence-only critical path
% is not resource-feasible.
%
% Method.  Priority order is CPM
% latest start (aggressive), ties
% by task id; scheduling is list
% scheduling on resource slots
% (each pool has cap slots, a task
% takes the earliest free slot) --
% a labelled operational dispatch
% rule, not a claim of RCPSP
% optimality.  The critical chain
% is the longest aggressive path in
% the graph of precedence edges
% plus resource sequencing edges
% (in each pool, in start order,
% task i is sequenced after task
% i-cap).  The promise is chain
% length + project buffer PB =
% k * sd(chain), k from a menu;
% two contractor options (second
% CTRL engineer, second MECH crew)
% can be bought.  Completion risk
% uses a labelled approximation:
% every maximal path sum is normal
% with its exact mean and sd, and
% paths are treated as independent
% although they share tasks, so
% P(T<=t) is the product of path
% CDFs and E[(T-p)+] its grid
% integral.  The witness re-derives
% every number independently and
% measures this approximation
% against seeded discrete-event
% simulation of the actual network.
%
% Economics, synthetic: an earlier
% promised handover earns cp = 2000
% per day, lateness costs cL = 9000
% per day of expected tardiness,
% the CTRL contractor costs 4000
% and the MECH contractor 5000 for
% the project.  Expected cost =
% fees + cp*promise + cL*E[tard].
% Part (A) optimises (contractors,
% k) jointly and under constraints;
% (B) buffer and contractor
% ladders; (C) rivals: safe CPM
% promise, safe levelled promise,
% aggressive with no buffer,
% cut-and-paste buffer (half the
% removed safety), root-square-
% error buffer, chosen design;
% (D) task table; (E) longest paths
% and feeding buffers at each
% merge into the chain; (F) fever
% chart zones and execution
% scenarios; (G) estimate
% percentile ablation; (H) common-
% cause correlation between task
% durations; (I) robustness and
% regret; (J) completion
% distribution; (K) price
% ablations; (L) identities.
%
% Interpreter gap: Taraz has CPM
% and PERT builtins but no
% critical-chain, resource-levelling
% or buffer builtin, so levelling,
% chain extraction, path
% enumeration and buffer risk are
% the code below.
%
% Output is numbers only, in the
% order the witness consumes them.

V = zeros(1, 4000);
k = 0;

A = [4 5 6 5 10 12 10 8 14 6 7 4 9 6 6 5 4 3];
S = [7 9 12 8 16 20 17 14 24 10 12 8 15 10 11 9 6 5];
RES = [1 1 2 3 3 4 5 5 5 6 6 7 7 7 5 5 1 1];
PRED = zeros(18, 4);
PRED(2, 1) = 1;
PRED(3, 1) = 2;
PRED(4, 1) = 1;
PRED(5, 1) = 4;
PRED(6, 1) = 3;
PRED(7, 1) = 2;
PRED(8, 1) = 2;
PRED(9, 1) = 7; PRED(9, 2) = 8;
PRED(10, 1) = 2;
PRED(11, 1) = 10; PRED(11, 2) = 5;
PRED(12, 1) = 6; PRED(12, 2) = 5;
PRED(13, 1) = 12;
PRED(14, 1) = 12;
PRED(15, 1) = 9; PRED(15, 2) = 13;
PRED(15, 3) = 14; PRED(15, 4) = 11;
PRED(16, 1) = 15;
PRED(17, 1) = 13;
PRED(18, 1) = 16; PRED(18, 2) = 17;

cp = 2000; cL = 9000;
feeC = 4000; feeM = 5000;
fees = [0 feeC feeM feeC + feeM];
z90 = norminv(0.9);
hdr = [cp cL feeC feeM 18 z90];
for j = 1:6, k = k + 1; V(k) = hdr(j); end

[MEAN, SD, SIG] = taskStats(A, S, 1);
[ES, EF, LS, LF, mkCpm] = cpmCalc(A, PRED);
order = priorityOrder(LS);
[OPT, PM, PSD, PA, PSDS, NP, CH] = ...
    optTables(A, MEAN, SD, PRED, RES, order, fees);
[POtab, ETtab] = designTable(OPT, PM, PSD, NP);

% ---------- (A) designs ----------
% row: [mode opt k fee mk sdChain
%       PB promise Pontime Etard cost]
% mode 1 joint, 2 no contractor,
% 3 promise <= 72, 4 P >= 0.90,
% 5 cL = 18000, 6 cp = 800
des = zeros(6, 11);
for mode = 1:6
    cpM = cp; cLM = cL;
    if mode == 5, cLM = 18000; end
    if mode == 6, cpM = 800; end
    d = designCalc(OPT, POtab, ETtab, cpM, cLM, mode, 1, 0);
    row = [mode d];
    des(mode, :) = row;
    for j = 1:11, k = k + 1; V(k) = row(j); end
end
opt = des(1, 2); kk = des(1, 3);
promise = des(1, 8); PB = des(1, 7);
poChosen = des(1, 9);
% sensitivity: joint design at other
% (cp, cL) pairs
% row: [cp cL opt k promise Pontime
%       Etard cost]
pairs = [800 9000; 2000 3000; ...
         2000 18000; 4000 9000];
for a = 1:4
    d = designCalc(OPT, POtab, ETtab, pairs(a, 1), pairs(a, 2), 1, 1, 0);
    row = [pairs(a, 1) pairs(a, 2) d(1) d(2) ...
           d(7) d(8) d(9) d(10)];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end
% continuous k optimum at chosen opt,
% golden section on [0, 3]
% row: [kStar promise Pontime Etard cost]
pmCh = PM(opt, :); psdCh = PSD(opt, :);
npCh = NP(opt);
mkCh = OPT(opt, 1); sdCh = OPT(opt, 2);
gr = (sqrt(5) - 1)/2;
lo = 0; hi = 3;
x1 = hi - gr*(hi - lo);
x2 = lo + gr*(hi - lo);
f1 = costAtK(x1, mkCh, sdCh, pmCh, psdCh, ...
             npCh, fees(opt), cp, cL);
f2 = costAtK(x2, mkCh, sdCh, pmCh, psdCh, ...
             npCh, fees(opt), cp, cL);
for it = 1:60
    if f1 > f2
        lo = x1; x1 = x2; f1 = f2;
        x2 = lo + gr*(hi - lo);
        f2 = costAtK(x2, mkCh, sdCh, pmCh, ...
                     psdCh, npCh, fees(opt), cp, cL);
    else
        hi = x2; x2 = x1; f2 = f1;
        x1 = hi - gr*(hi - lo);
        f1 = costAtK(x1, mkCh, sdCh, pmCh, ...
                     psdCh, npCh, fees(opt), cp, cL);
    end
end
kStar = (lo + hi)/2;
promStar = mkCh + kStar*sdCh;
[poStar, etStar] = riskCalc(pmCh, psdCh, npCh, promStar);
row = [kStar promStar poStar etStar ...
       fees(opt) + cp*promStar + cL*etStar];
for j = 1:5, k = k + 1; V(k) = row(j); end

% ---------- (B) ladders ----------
% k ladder at chosen opt
% row: [k PB promise Pontime Etard cost]
for a = 0:12
    kv = a*0.25;
    prom = mkCh + kv*sdCh;
    [po, et] = riskCalc(pmCh, psdCh, npCh, prom);
    row = [kv kv*sdCh prom po et ...
           fees(opt) + cp*prom + cL*et];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% contractor options at chosen k
% row: [opt fee mk sdChain promise
%       Pontime Etard cost]
for o = 1:4
    prom = OPT(o, 1) + kk*OPT(o, 2);
    [po, et] = riskCalc(PM(o, :), PSD(o, :), NP(o), prom);
    row = [o fees(o) OPT(o, 1) OPT(o, 2) prom po et ...
           fees(o) + cp*prom + cL*et];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

% ---------- (C) rivals ----------
% kind 1 safe CPM promise executed
% base, 2 safe levelled promise base,
% 3 aggressive no buffer base,
% 4 cut-and-paste base, 5 root-
% square-error base, 6 chosen
% row: [kind opt promise PB Pontime
%       Etard fee cost]
[ESs, EFs, LSs, LFs, mkCpmSafe] = cpmCalc(S, PRED);
capsBase = ones(1, 7);
[stSafe, fiSafe] = sgsCalc(S, PRED, RES, capsBase, order);
chainBase = CH(1, :);
sumSafeBase = 0; cutPB = 0; rse2 = 0;
for j = 1:18
    if chainBase(j) > 0
        t = chainBase(j);
        sumSafeBase = sumSafeBase + S(t);
        cutPB = cutPB + 0.5*(S(t) - A(t));
        rse2 = rse2 + ((S(t) - A(t))/2)^2;
    end
end
rsePB = sqrt(rse2);
rivProm = [mkCpmSafe fiSafe(18) OPT(1, 1) ...
           OPT(1, 1) + cutPB OPT(1, 1) + rsePB promise];
rivPB = [mkCpmSafe - OPT(1, 1) fiSafe(18) - OPT(1, 1) ...
         0 cutPB rsePB PB];
rivOpt = [1 1 1 1 1 opt];
for kind = 1:6
    o = rivOpt(kind);
    [po, et] = riskCalc(PM(o, :), PSD(o, :), NP(o), ...
                        rivProm(kind));
    row = [kind o rivProm(kind) rivPB(kind) po et ...
           fees(o) fees(o) + cp*rivProm(kind) + cL*et];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

% ---------- (D) task table ----------
% chosen-opt schedule
% row: [id a s res sigma mean sd
%       chainFlag start finish float]
capsCh = capsFor(opt);
[stCh, fiCh] = sgsCalc(A, PRED, RES, capsCh, order);
chainIds = CH(opt, :);
chainFlag = zeros(1, 18);
for j = 1:18
    if chainIds(j) > 0
        chainFlag(chainIds(j)) = 1;
    end
end
for i = 1:18
    row = [i A(i) S(i) RES(i) SIG(i) MEAN(i) SD(i) ...
           chainFlag(i) stCh(i) fiCh(i) LS(i) - ES(i)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (E) paths and feeding ----------
% top 8 maximal paths at chosen opt
% row: [rank agg mean sd slack nTasks
%       ids padded to 10]
EDGES = edgeCalc(PRED, RES, stCh, capsCh);
[P, np2, plen] = pathsCalc(EDGES);
[pagg, pmn, psd, psds] = pathStats(P, np2, plen, A, MEAN, SD);
idx = 1:np2;
for a = 1:np2
    for b = a + 1:np2
        if pagg(idx(b)) > pagg(idx(a))
            tmp = idx(a); idx(a) = idx(b); idx(b) = tmp;
        end
    end
end
for r = 1:8
    p = idx(r);
    ids = zeros(1, 10);
    for j = 1:min(plen(p), 10)
        ids(j) = P(p, j);
    end
    row = [r pagg(p) pmn(p) psd(p) mkCh - pagg(p) ...
           plen(p) ids];
    for j = 1:16, k = k + 1; V(k) = row(j); end
end
% feeding segments: for each chain
% task m and non-chain predecessor f
% in the edge graph, the longest
% non-chain segment ending at f
% count, then rows:
% [merge f nSeg agg mean sd window
%  float FB effFB plannedStart
%  earliestStart trunc Pover Edelay
%  ids padded to 6]
distNC = zeros(1, 18);
predNC = zeros(1, 18);
for i = 1:18
    if chainFlag(i) == 1
        distNC(i) = -1e9;
    else
        best = 0; bp = 0;
        for j = 1:6
            p = EDGES(i, j);
            if p > 0 && chainFlag(p) == 0
                if distNC(p) > best
                    best = distNC(p); bp = p;
                end
            end
        end
        distNC(i) = A(i) + best;
        predNC(i) = bp;
    end
end
feedRows = zeros(20, 21);
nFeed = 0;
for jj = 1:18
    m = chainIds(jj);
    if m == 0
        continue;
    end
    for f = 1:18
        if chainFlag(f) == 1
            continue;
        end
        isPred = 0;
        for j = 1:6
            if EDGES(m, j) == f
                isPred = 1;
            end
        end
        if isPred == 0
            continue;
        end
        seg = zeros(1, 6);
        nSeg = 0; cur = f;
        while cur > 0 && nSeg < 6
            nSeg = nSeg + 1;
            seg(nSeg) = cur;
            cur = predNC(cur);
        end
        ids = zeros(1, 6);
        aggSeg = 0; meanSeg = 0; varSeg = 0;
        for j = 1:nSeg
            t = seg(nSeg - j + 1);
            ids(j) = t;
            aggSeg = aggSeg + A(t);
            meanSeg = meanSeg + MEAN(t);
            varSeg = varSeg + SD(t)^2;
        end
        sdSeg = sqrt(varSeg);
        earliest = stCh(ids(1));
        window = stCh(m) - earliest;
        floatSeg = window - aggSeg;
        FB = kk*sdSeg;
        effFB = min(FB, floatSeg);
        planned = stCh(m) - FB - aggSeg;
        trunc = 0;
        if planned < earliest
            trunc = 1;
        end
        z = (window - meanSeg)/sdSeg;
        pover = 1 - normcdf(z);
        edelay = sdSeg*normpdf(z) ...
            - (window - meanSeg)*(1 - normcdf(z));
        nFeed = nFeed + 1;
        feedRows(nFeed, :) = [m f nSeg aggSeg meanSeg ...
            sdSeg window floatSeg FB effFB planned ...
            earliest trunc pover edelay ids];
    end
end
k = k + 1; V(k) = nFeed;
for r = 1:nFeed
    for j = 1:21, k = k + 1; V(k) = feedRows(r, j); end
end

% ---------- (F) fever chart ----------
% operational zones adopted here:
% green consumption <= (1+x)/3,
% yellow <= (2+x)/3, else red,
% x = chain completion fraction
% row: [x greenMax yellowMax]
for a = 0:10
    x = a/10;
    row = [x (1 + x)/3 (2 + x)/3];
    for j = 1:3, k = k + 1; V(k) = row(j); end
end
% execution scenarios: j chain tasks
% done, elapsed = aggressive / mean /
% safe cumulative (scen 1/2/3)
% row: [j x scen elapsed consumed
%       consumption zone forecastMean
%       PontimeRemaining]
nChain = 0;
for j = 1:18
    if chainIds(j) > 0
        nChain = nChain + 1;
    end
end
js = [0 2 4 6 8 nChain];
for a = 1:6
    j = js(a);
    aggCum = 0; meanCum = 0; safeCum = 0;
    remMean = 0; remVar = 0;
    for t = 1:nChain
        id = chainIds(t);
        if t <= j
            aggCum = aggCum + A(id);
            meanCum = meanCum + MEAN(id);
            safeCum = safeCum + S(id);
        else
            remMean = remMean + MEAN(id);
            remVar = remVar + SD(id)^2;
        end
    end
    x = aggCum/mkCh;
    elaps = [aggCum meanCum safeCum];
    for scen = 1:3
        elapsed = elaps(scen);
        consumed = elapsed - aggCum;
        consumption = consumed/PB;
        if consumption <= (1 + x)/3
            zone = 1;
        elseif consumption <= (2 + x)/3
            zone = 2;
        else
            zone = 3;
        end
        if remVar > 0
            poRem = normcdf((promise - elapsed ...
                             - remMean)/sqrt(remVar));
        else
            poRem = 0;
            if elapsed <= promise
                poRem = 1;
            end
        end
        row = [j x scen elapsed consumed consumption ...
               zone elapsed + remMean poRem];
        for jj = 1:9, k = k + 1; V(k) = row(jj); end
    end
end

% ---------- (G) estimate percentile ----------
% planner quotes p_q estimates as
% aggressive; total protection held
% constant: PB_q = max(0, PB -
% (chainAgg_q - chainAgg))
% row: [q zq chainAggQ PBq promiseQ
%       Pontime Etard cost]
qs = [0.5 0.6 0.7 0.8 0.9];
for a = 1:5
    zq = norminv(qs(a));
    aggQ = 0;
    for t = 1:nChain
        id = chainIds(t);
        aggQ = aggQ + A(id)*exp(SIG(id)*zq);
    end
    PBq = max(0, PB - (aggQ - mkCh));
    promQ = aggQ + PBq;
    [po, et] = riskCalc(pmCh, psdCh, npCh, promQ);
    row = [qs(a) zq aggQ PBq promQ po et ...
           fees(opt) + cp*promQ + cL*et];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end

% ---------- (H) correlation ----------
% equicorrelated task durations on
% the critical chain only, labelled
% chain-only approximation (the
% path-product form would double
% count the common cause across
% paths sharing tasks); promise
% kept, then promise resized to
% restore the chain service level
% row: [rho sdChainAdj Pontime Etard
%       costNoResize promiseNeeded
%       costResized]
chainMean = OPT(opt, 3);
chainSdSum = PSDS(opt, OPT(opt, 6));
zChain0 = (promise - chainMean)/sdCh;
rhos = [0 0.1 0.2 0.3 0.5];
for a = 1:5
    rho = rhos(a);
    sdChainAdj = sqrt(sdCh^2 ...
        + rho*(chainSdSum^2 - sdCh^2));
    z = (promise - chainMean)/sdChainAdj;
    po = normcdf(z);
    et = sdChainAdj*normpdf(z) ...
        - (promise - chainMean)*(1 - normcdf(z));
    costNo = fees(opt) + cp*promise + cL*et;
    promNeed = chainMean + zChain0*sdChainAdj;
    zN = (promNeed - chainMean)/sdChainAdj;
    etN = sdChainAdj*normpdf(zN) ...
        - (promNeed - chainMean)*(1 - normcdf(zN));
    row = [rho sdChainAdj po et costNo promNeed ...
           fees(opt) + cp*promNeed + cL*etN];
    for j = 1:7, k = k + 1; V(k) = row(j); end
end

% ---------- (I) robustness ----------
% row: [case Pontime Etard costActual
%       costRedesign regret]
% 1 as designed, 2 sigma x1.25,
% 3 fabrication (task 6) x1.3,
% 4 CTRL contractor unavailable
% (opt 3, promise kept), 5 MECH
% contractor unavailable (opt 2),
% 6 cL actually 18000, 7 cp actually
% 800
for cs = 1:7
    if cs == 1
        [po, et] = riskCalc(pmCh, psdCh, npCh, promise);
        costAct = fees(opt) + cp*promise + cL*et;
        costRed = des(1, 11);
    elseif cs == 2
        [M2, SD2, SG2] = taskStats(A, S, 1.25);
        [O2, PM2, PSD2, PA2, PSDS2, NP2, CH2] = ...
            optTables(A, M2, SD2, PRED, RES, order, fees);
        [po, et] = riskCalc(PM2(opt, :), PSD2(opt, :), ...
                            NP2(opt), promise);
        costAct = fees(opt) + cp*promise + cL*et;
        [PO2, ET2] = designTable(O2, PM2, PSD2, NP2);
        d = designCalc(O2, PO2, ET2, cp, cL, 1, 1, 0);
        costRed = d(10);
    elseif cs == 3
        A3 = A; S3 = S;
        A3(6) = A3(6)*1.3; S3(6) = S3(6)*1.3;
        [M3, SD3, SG3] = taskStats(A3, S3, 1);
        [O3, PM3, PSD3, PA3, PSDS3, NP3, CH3] = ...
            optTables(A3, M3, SD3, PRED, RES, order, fees);
        [po, et] = riskCalc(PM3(opt, :), PSD3(opt, :), ...
                            NP3(opt), promise);
        costAct = fees(opt) + cp*promise + cL*et;
        [PO3, ET3] = designTable(O3, PM3, PSD3, NP3);
        d = designCalc(O3, PO3, ET3, cp, cL, 1, 1, 0);
        costRed = d(10);
    elseif cs == 4 || cs == 5
        oAlt = 3;
        if cs == 5
            oAlt = 2;
        end
        [po, et] = riskCalc(PM(oAlt, :), PSD(oAlt, :), ...
                            NP(oAlt), promise);
        costAct = fees(oAlt) + cp*promise + cL*et;
        d = designCalc(OPT, POtab, ETtab, cp, cL, 1, 1, oAlt);
        costRed = d(10);
    elseif cs == 6
        [po, et] = riskCalc(pmCh, psdCh, npCh, promise);
        costAct = fees(opt) + cp*promise + 18000*et;
        d = designCalc(OPT, POtab, ETtab, cp, 18000, 1, 1, 0);
        costRed = d(10);
    else
        [po, et] = riskCalc(pmCh, psdCh, npCh, promise);
        costAct = fees(opt) + 800*promise + cL*et;
        d = designCalc(OPT, POtab, ETtab, 800, cL, 1, 1, 0);
        costRed = d(10);
    end
    row = [cs po et costAct costRed costAct - costRed];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end

% ---------- (J) distribution ----------
% percentiles of the path-product
% approximation by bisection
% row: [p tApprox]
ps = [0.1 0.25 0.5 0.75 0.8 0.9 0.95 0.99];
for a = 1:8
    lo = 20; hi = 200;
    for it = 1:60
        mid = (lo + hi)/2;
        [poMid, etMid] = riskCalc(pmCh, psdCh, npCh, mid);
        if poMid < ps(a)
            lo = mid;
        else
            hi = mid;
        end
    end
    row = [ps(a) (lo + hi)/2];
    for j = 1:2, k = k + 1; V(k) = row(j); end
end
% row: [meanApprox sdApprox Pontime]
tg = 0:0.25:200;
F = ones(1, length(tg));
for p = 1:npCh
    F = F .* normcdf((tg - pmCh(p))/psdCh(p));
end
surv = 1 - F;
eT = 0.25*(sum(surv) ...
           - 0.5*(surv(1) + surv(length(surv))));
ts = 2*tg .* surv;
eT2 = 0.25*(sum(ts) - 0.5*(ts(1) + ts(length(ts))));
row = [eT sqrt(max(0, eT2 - eT^2)) poChosen];
for j = 1:3, k = k + 1; V(k) = row(j); end

% ---------- (K) price ablations ----------
% cL ladder, joint redesign
% row: [cL opt k promise Pontime cost]
cLs = [1500 3000 6000 9000 18000 36000];
for a = 1:6
    d = designCalc(OPT, POtab, ETtab, cp, cLs(a), 1, 1, 0);
    row = [cLs(a) d(1) d(2) d(7) d(8) d(10)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% cp ladder, joint redesign
% row: [cp opt k promise Pontime cost]
cps = [400 800 1200 2000 3200 5000];
for a = 1:6
    d = designCalc(OPT, POtab, ETtab, cps(a), cL, 1, 1, 0);
    row = [cps(a) d(1) d(2) d(7) d(8) d(10)];
    for j = 1:6, k = k + 1; V(k) = row(j); end
end
% contractor fee scale, joint redesign
% row: [scale opt k promise cost]
scales = [0 0.5 1 2 4];
for a = 1:5
    d = designCalc(OPT, POtab, ETtab, cp, cL, 1, scales(a), 0);
    row = [scales(a) d(1) d(2) d(7) d(10)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end

% ---------- (L) identities ----------
% row: [cpmAgg cpmSafe mkBase mkChosen
%       resourceDelay sumSafeChainBase
%       cutPastePB rsePB PBchosen
%       promise chainMeanChosen
%       chainSdChosen]
row = [mkCpm mkCpmSafe OPT(1, 1) mkCh ...
       OPT(1, 1) - mkCpm sumSafeBase cutPB rsePB ...
       PB promise OPT(opt, 3) sdCh];
for j = 1:12, k = k + 1; V(k) = row(j); end
% chain ids base, then chosen,
% padded to 10
for o = [1 opt]
    ids = zeros(1, 10);
    for j = 1:10
        ids(j) = CH(o, j);
    end
    for j = 1:10, k = k + 1; V(k) = ids(j); end
end
% row: [nPathsBase nPathsChosen
%       lowerBoundChosen gapChosen]
lb = mkCpm;
for r = 1:7
    work = 0;
    for i = 1:18
        if RES(i) == r
            work = work + A(i);
        end
    end
    lb = max(lb, ceil(work/capsCh(r)));
end
row = [NP(1) npCh lb mkCh - lb];
for j = 1:4, k = k + 1; V(k) = row(j); end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function caps = capsFor(opt)
    caps = ones(1, 7);
    if opt == 2 || opt == 4
        caps(5) = 2;
    end
    if opt == 3 || opt == 4
        caps(7) = 2;
    end
end

function [MEAN, SD, SIG] = taskStats(A, S, scale)
    % lognormal median A, p90 = S;
    % sigma scaled by scale
    z90 = norminv(0.9);
    SIG = zeros(1, 18);
    MEAN = zeros(1, 18);
    SD = zeros(1, 18);
    for i = 1:18
        SIG(i) = scale*log(S(i)/A(i))/z90;
        MEAN(i) = A(i)*exp(SIG(i)^2/2);
        SD(i) = MEAN(i)*sqrt(exp(SIG(i)^2) - 1);
    end
end

function [ES, EF, LS, LF, mk] = cpmCalc(dur, PRED)
    % precedence-only CPM; task ids are
    % a topological order
    ES = zeros(1, 18); EF = zeros(1, 18);
    for i = 1:18
        e = 0;
        for j = 1:4
            p = PRED(i, j);
            if p > 0
                e = max(e, EF(p));
            end
        end
        ES(i) = e; EF(i) = e + dur(i);
    end
    mk = max(EF);
    LS = zeros(1, 18); LF = zeros(1, 18);
    for i = 18:-1:1
        lf = mk;
        for t = 1:18
            for j = 1:4
                if PRED(t, j) == i
                    lf = min(lf, LS(t));
                end
            end
        end
        LF(i) = lf; LS(i) = lf - dur(i);
    end
end

function order = priorityOrder(LS)
    % CPM latest start, ties by id
    order = 1:18;
    for a = 1:18
        for b = a + 1:18
            if LS(order(b)) < LS(order(a)) || ...
               (LS(order(b)) == LS(order(a)) ...
                && order(b) < order(a))
                tmp = order(a);
                order(a) = order(b);
                order(b) = tmp;
            end
        end
    end
end

function [st, fi] = sgsCalc(dur, PRED, RES, caps, order)
    % list scheduling on resource slots
    st = zeros(1, 18); fi = zeros(1, 18);
    slotFree = zeros(7, 2);
    for a = 1:18
        i = order(a);
        est = 0;
        for j = 1:4
            p = PRED(i, j);
            if p > 0
                est = max(est, fi(p));
            end
        end
        r = RES(i);
        slot = 1;
        for s = 2:caps(r)
            if slotFree(r, s) < slotFree(r, slot)
                slot = s;
            end
        end
        st(i) = max(est, slotFree(r, slot));
        fi(i) = st(i) + dur(i);
        slotFree(r, slot) = fi(i);
    end
end

function EDGES = edgeCalc(PRED, RES, st, caps)
    % precedence edges plus resource
    % sequencing edges: in each pool,
    % in start order (ties by id), task
    % at position q > cap follows the
    % task at position q - cap
    EDGES = zeros(18, 6);
    cnt = zeros(1, 18);
    for i = 1:18
        for j = 1:4
            p = PRED(i, j);
            if p > 0
                cnt(i) = cnt(i) + 1;
                EDGES(i, cnt(i)) = p;
            end
        end
    end
    for r = 1:7
        lst = zeros(1, 18); n = 0;
        for i = 1:18
            if RES(i) == r
                n = n + 1; lst(n) = i;
            end
        end
        for a = 1:n
            for b = a + 1:n
                if st(lst(b)) < st(lst(a)) || ...
                   (st(lst(b)) == st(lst(a)) ...
                    && lst(b) < lst(a))
                    tmp = lst(a); lst(a) = lst(b);
                    lst(b) = tmp;
                end
            end
        end
        for q = caps(r) + 1:n
            i = lst(q); p = lst(q - caps(r));
            dup = 0;
            for j = 1:cnt(i)
                if EDGES(i, j) == p
                    dup = 1;
                end
            end
            if dup == 0
                cnt(i) = cnt(i) + 1;
                EDGES(i, cnt(i)) = p;
            end
        end
    end
end

function [P, np, plen] = pathsCalc(EDGES)
    % all maximal paths by DFS,
    % successors in increasing id
    SUCC = zeros(18, 6);
    scnt = zeros(1, 18);
    hasPred = zeros(1, 18);
    for i = 1:18
        for j = 1:6
            p = EDGES(i, j);
            if p > 0
                hasPred(i) = 1;
                scnt(p) = scnt(p) + 1;
                SUCC(p, scnt(p)) = i;
            end
        end
    end
    for i = 1:18
        for a = 1:scnt(i)
            for b = a + 1:scnt(i)
                if SUCC(i, b) < SUCC(i, a)
                    tmp = SUCC(i, a);
                    SUCC(i, a) = SUCC(i, b);
                    SUCC(i, b) = tmp;
                end
            end
        end
    end
    P = zeros(64, 18); plen = zeros(1, 64); np = 0;
    path = zeros(1, 18);
    for i = 1:18
        if hasPred(i) == 0
            path(1) = i;
            [P, np, plen] = dfsPaths(i, path, 1, ...
                                     SUCC, scnt, P, np, plen);
        end
    end
end

function [P, np, plen] = dfsPaths(node, path, len, ...
                                  SUCC, scnt, P, np, plen)
    if scnt(node) == 0
        np = np + 1;
        plen(np) = len;
        for j = 1:len
            P(np, j) = path(j);
        end
    else
        for s = 1:scnt(node)
            path(len + 1) = SUCC(node, s);
            [P, np, plen] = dfsPaths(SUCC(node, s), ...
                path, len + 1, SUCC, scnt, P, np, plen);
        end
    end
end

function [agg, mn, sd, sdsum] = pathStats(P, np, plen, ...
                                          A, MEAN, SD)
    agg = zeros(1, 64); mn = zeros(1, 64);
    sd = zeros(1, 64); sdsum = zeros(1, 64);
    for p = 1:np
        v = 0;
        for j = 1:plen(p)
            t = P(p, j);
            agg(p) = agg(p) + A(t);
            mn(p) = mn(p) + MEAN(t);
            sdsum(p) = sdsum(p) + SD(t);
            v = v + SD(t)^2;
        end
        sd(p) = sqrt(v);
    end
end

function [po, et] = riskCalc(pmn, psd, np, promise)
    % labelled path-product normal
    % approximation; Etard by grid
    % integral of 1 - F from promise
    po = 1;
    for p = 1:np
        po = po*normcdf((promise - pmn(p))/psd(p));
    end
    tg = promise:0.25:promise + 90;
    F = ones(1, length(tg));
    for p = 1:np
        F = F .* normcdf((tg - pmn(p))/psd(p));
    end
    surv = 1 - F;
    et = 0.25*(sum(surv) ...
               - 0.5*(surv(1) + surv(length(surv))));
end

function c = costAtK(kv, mk, sdChain, pmn, psd, np, ...
                     fee, cp, cL)
    prom = mk + kv*sdChain;
    [po, et] = riskCalc(pmn, psd, np, prom);
    c = fee + cp*prom + cL*et;
end

function [OPT, PM, PSD, PA, PSDS, NP, CH] = ...
        optTables(A, MEAN, SD, PRED, RES, order, fees)
    % per contractor option: OPT row =
    % [mk sdChain chainMean nPaths fee
    %  chainPathIdx], path matrices
    % PM/PSD/PA/PSDS (4 x 64), NP path
    % counts, CH chain ids (4 x 18)
    OPT = zeros(4, 6);
    PM = zeros(4, 64); PSD = zeros(4, 64);
    PA = zeros(4, 64); PSDS = zeros(4, 64);
    NP = zeros(1, 4); CH = zeros(4, 18);
    for o = 1:4
        caps = capsFor(o);
        [st, fi] = sgsCalc(A, PRED, RES, caps, order);
        EDGES = edgeCalc(PRED, RES, st, caps);
        [P, np, plen] = pathsCalc(EDGES);
        [agg, mn, sd, sdsum] = pathStats(P, np, plen, ...
                                         A, MEAN, SD);
        NP(o) = np;
        PM(o, :) = mn; PSD(o, :) = sd;
        PA(o, :) = agg; PSDS(o, :) = sdsum;
        best = 1;
        for p = 2:np
            if agg(p) > agg(best)
                best = p;
            end
        end
        OPT(o, :) = [agg(best) sd(best) mn(best) np ...
                     fees(o) best];
        for j = 1:plen(best)
            CH(o, j) = P(best, j);
        end
    end
end

function [POtab, ETtab] = designTable(OPT, PM, PSD, NP)
    % Pontime and Etard for every
    % contractor option and menu k,
    % computed once and reused by
    % every design search
    POtab = zeros(4, 13); ETtab = zeros(4, 13);
    for o = 1:4
        for a = 0:12
            prom = OPT(o, 1) + a*0.25*OPT(o, 2);
            [po, et] = riskCalc(PM(o, :), PSD(o, :), ...
                                NP(o), prom);
            POtab(o, a + 1) = po;
            ETtab(o, a + 1) = et;
        end
    end
end

function d = designCalc(OPT, POtab, ETtab, cp, cL, ...
                        mode, feeScale, restrictOpt)
    % menu search over contractor
    % options and k = 0:0.25:3; first
    % minimum in menu order wins ties
    % d = [opt k fee mk sdChain PB
    %      promise Pontime Etard cost]
    fees = [0 4000 5000 9000]*feeScale;
    best = 1e18; d = zeros(1, 10);
    for o = 1:4
        if restrictOpt > 0 && o ~= restrictOpt
            continue;
        end
        if mode == 2 && o ~= 1
            continue;
        end
        for a = 0:12
            kv = a*0.25;
            prom = OPT(o, 1) + kv*OPT(o, 2);
            if mode == 3 && prom > 72
                continue;
            end
            po = POtab(o, a + 1);
            et = ETtab(o, a + 1);
            if mode == 4 && po < 0.90
                continue;
            end
            cost = fees(o) + cp*prom + cL*et;
            if cost < best
                best = cost;
                d = [o kv fees(o) OPT(o, 1) OPT(o, 2) ...
                     kv*OPT(o, 2) prom po et cost];
            end
        end
    end
end
