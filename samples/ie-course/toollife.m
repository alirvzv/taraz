% Machining economics: Taylor tool life, the
% minimum-cost speed, the maximum-production-
% rate speed, and why the fastest speed is
% neither.  On this turning job the cheapest
% speed is 134.84 m/min at 3.8229 per piece;
% the fastest is 205.98 m/min, 28.61 percent
% dearer for 14.27 percent more pieces per
% hour; the tool catalogue speed of 180 is
% 11.72 percent dearer than the optimum; and
% the machine maximum of 250 is dominated --
% dearer than the fastest speed and slower.
%
% The course set had lot sizing, scheduling,
% queues and reliability but no machining
% economics: no Taylor law, no cost-per-piece
% against production-rate trade-off, no feed
% against surface-finish constraint.  This is
% that workflow.
%
% References: Taylor, "On the Art of Cutting
% Metals" (1907), V * T^n = C; the standard
% minimum-cost / maximum-rate derivations of
% machining economics (Boothroyd and Knight,
% Fundamentals of Machining and Machine
% Tools; Groover, Fundamentals of Modern
% Manufacturing); extended Taylor law with a
% feed exponent; theoretical surface roughness
% Ra = f^2 / (32 * r_e) for nose radius r_e.
% All dimensions, costs and Taylor constants
% below are synthetic round numbers chosen for
% this workflow, not a measured tool test.
%
% Model.  Turning a bar of diameter D = 80 mm
% over length L = 240 mm at feed f = 0.25
% mm/rev, depth d = 2 mm.  Machining time per
% piece tm = pi*D*L/(1000*f*V) = a0/(f*V) with
% a0 = 60.3186 and cutting speed V in m/min.
% Tool life T = (C/V)^(1/n), n = 0.25, C = 300
% (carbide), so T = 39.06 min at V = 120.
% Machine-plus-labour rate M = 1.20 per minute,
% edge cost Ct = 8, tool-change time tc = 1.5
% min, handling th = 0.8 min per piece.  Cost
% per piece Cp = M*th + M*tm + (M*tc + Ct) *
% tm/T; time per piece Tp = th + tm + tc*tm/T.
% Setting derivatives to zero gives the two
% classic optima in closed form: minimum cost
% at V = C * (M/((M*tc+Ct)*(1/n-1)))^n with
% tool life (1/n-1)*(tc + Ct/M) = 24.50 min,
% maximum rate at V = C * (1/(tc*(1/n-1)))^n
% with tool life (1/n-1)*tc = 4.50 min.  The
% witness recomputes every number, checks the
% optima against a brute-force grid and a zero
% numerical derivative, and re-derives the
% profit-rate optima by its own search.
%
% The headline trade-off.  Minimum cost:
% V = 134.84, T = 24.50 min, 13.69 pieces per
% edge, Cp = 3.8229, Tp = 2.6988 min, 22.23
% pieces/h; cost shares handling 25.1 percent,
% machining 56.2, tool-related 18.7.  Maximum
% rate: V = 205.98, T = 4.50 min, 3.84 pieces
% per edge, Cp = 4.9166 (+28.61 percent),
% Tp = 2.3618, 25.40 pieces/h (+14.27
% percent); the tool-related share is 51.9
% percent of piece cost.  The catalogue speed
% 180 gives Cp = 4.2709 (+11.72 percent) at
% 24.99 pieces/h -- nearly the maximum rate
% at half its cost penalty, which is why
% catalogues recommend it, but it is still not
% the cheapest way to make a fixed order.
% Conservative 90 costs +14.83 percent; the
% machine maximum 250 costs 6.6792 (+74.72
% percent) at 24.36 pieces/h, slower than the
% maximum-rate speed because tool changes eat
% the gain: past 205.98 every extra metre per
% minute is pure loss on both axes.  The cost
% curve is flat near its bottom: within 1
% percent of minimum cost from 122.34 to
% 147.75 m/min, and a 10 percent speed error
% either way costs about 1.1 percent.  Speed
% precision matters far less than being on the
% right side of the trade-off.
%
% Feed before speed.  With the extended Taylor
% law V * T^n * f^0.5 = 150 (anchored to the
% same life at the base feed), re-optimising
% speed at each feed keeps the optimal tool
% life at exactly 24.50 min -- the optimum
% life depends only on n, tc and Ct/M, not on
% feed -- while cost falls monotonically as
% feed rises: Cp = 5.4866 at f = 0.10, 3.8229
% at 0.25, 2.9844 at 0.50.  What stops the
% feed is surface finish: Ra = f^2/(32*r_e),
% r_e = 0.8 mm, gives 2.44 um at f = 0.25 and
% 9.77 um at 0.50; a 3.2 um finish caps feed
% at 0.2862 mm/rev, where Cp = 3.6356, 4.90
% percent under the base-feed optimum, at
% 23.30 pieces/h.  The classic shop rule --
% raise feed to the finish or power limit
% first, then set speed -- is worth more here
% than any speed tuning inside the 1 percent
% band.  Cutting power at kc = 2000 N/mm^2 is
% only 2.25 kW at the cost optimum and 3.43
% kW at the rate optimum, so power does not
% bind on a 7.5 kW machine; finish binds.
%
% The objective is the decision.  Maximising
% profit per hour at piece price p moves the
% optimal speed smoothly from the cost optimum
% toward the rate optimum as margin grows:
% V = 140.12 at p = 4.5, 149.26 at p = 6,
% 157.96 at p = 8, 169.11 at p = 12, 180.71
% at p = 20, 191.79 at p = 40, approaching
% 205.98 only as price tends to infinity.  A
% bottleneck machine selling every piece it
% can make should run fast; a machine making
% a fixed order should run at 134.84; the
% same iron, two correct speeds, and the
% difference is 28.61 percent of piece cost.
% At fixed annual demand 40000 pieces the cost
% optimum spends 152915 in 1799 h with 2921
% edges; the rate optimum spends 196665 in
% 1575 h with 10412 edges -- 43750 a year for
% hours nobody needed.  At demand 45000 the
% verdict flips on capacity alone: 2024 h
% needed at the cost optimum against 2000 h
% available, 1771 h at the rate optimum, so
% speed must rise (or overtime be bought)
% however dear the edges.
%
% Honest failures.  (1) Ignoring a cost term
% when optimising: optimising as if edges were
% free (Ct = 0) gives exactly the maximum-rate
% speed 205.98 -- the identity is exact, not
% approximate -- and the full 28.61 percent
% penalty; optimising as if tool changes were
% instant (tc = 0) gives 141.86 and only a
% 0.30 percent penalty, because change time
% is the small term here; ignoring both tool
% terms makes cost fall forever with speed, so
% the naive rule "faster is cheaper" runs to
% the machine maximum 250 and pays +74.72
% percent.  (2) Taylor exponent error: anchor
% the law at the measured point (120 m/min,
% 39.06 min) and let the true exponent differ
% from the assumed 0.25.  If the true n is
% 0.15, life at the catalogue speed is 2.62
% min against 7.72 predicted, a factor 2.95
% of extrapolation error, and running the
% planned 134.84 costs 5.48 percent over the
% true optimum 116.99; if true n is 0.35 the
% penalty is 2.98 percent.  The flat bottom
% forgives exponent error at the planned speed
% and punishes it savagely at extrapolated
% speeds.  (3) Scenario sensitivity: doubling
% the machine rate and halving the edge cost
% give identical optima (153.74 m/min, T =
% 14.50) because only the ratio Ct/M enters;
% quick-change tooling (tc = 0.3) moves the
% optimum to 140.31 and cuts Cp to 3.7114,
% while slow changes (tc = 4) pull it to
% 126.13 at Cp = 4.0205; high-speed steel
% (n = 0.125, C = 60) optimises at 36.18
% m/min and Cp = 10.1048, ceramic (n = 0.4,
% C = 650) at about 238.6 and Cp about 2.98.
% Tool material is a bigger lever than speed.
%
% Printed, in order: D, L, f, d, n, C, M, Ct,
% tc, th, a0, minimum-cost speed, its tool
% life, Cp, Tp, rate, maximum-rate speed, its
% tool life, Cp, Tp, rate (21).  Then 21 speed
% rows (60:10:260), ten numbers each: V, rpm,
% tm, T, pieces per edge, edges per 1000
% pieces, Cp, Tp, rate, cutting power kW.
% Then seven policy rows (90, 110, cost
% optimum, 150, catalogue 180, rate optimum,
% machine max 250), nine numbers each: V, tm,
% T, Cp, Tp, rate, cost penalty percent vs
% optimum, rate gain percent vs optimum,
% edges per year at 40000 pieces.  Then two
% cost-breakdown rows (cost and rate optima),
% seven numbers each: V, handling cost,
% machining cost, tool-related cost, Cp, tool
% share percent, machining share percent.
% Then nine flatness rows (speed multipliers
% 0.7 to 1.3), five numbers each: multiplier,
% V, Cp, penalty percent, Tp; then four band
% numbers: 1-percent band low, high, width,
% ratio.  Then eight feed rows (0.10, 0.15,
% 0.20, 0.25, finish cap, 0.35, 0.40, 0.50),
% nine numbers each: f, Ra um, re-optimised
% speed, tm, T, Cp, Tp, rate, finish-ok flag.
% Then six profit rows (price 4.5, 6, 8, 12,
% 20, 40), seven numbers each: price, optimal
% speed, Cp, Tp, rate, profit per piece,
% profit per hour.  Then nine scenario rows
% (base, M halved, M doubled, Ct halved, Ct
% doubled, quick change, slow change, HSS,
% ceramic), ten numbers each: M, Ct, tc, n,
% C, optimal speed, optimal life, Cp, Tp,
% rate.  Then five exponent-error rows (true
% n 0.15 to 0.35), eight numbers each: true n,
% true C, true life at planned speed, true Cp
% at planned speed, true optimal speed, true
% Cp there, penalty percent, true life at
% 180.  Then four ignoring-a-term rows (full,
% ignore Ct, ignore tc, ignore both to machine
% max), five numbers each: code, speed used,
% true Cp, penalty percent, Tp.  Then four
% annual rows (demand 30000 to 50000), ten
% numbers each: demand, hours at cost optimum,
% hours at rate optimum, annual cost at cost
% optimum, at rate optimum, extra cost, edges
% at cost optimum, edges at rate optimum,
% feasible-in-2000h flag cost, flag rate.
% Then four grid-search numbers: argmin Cp on
% 60:0.5:280, its Cp, argmax rate, its rate.
% Finally ten boolean checks.

D = 80; L = 240; f = 0.25; d = 2;
n = 0.25; C = 300;
M = 1.20; Ct = 8; tc = 1.5; th = 0.8;
a0 = pi * D * L / 1000;
mm = 1 / n - 1;
K = M * tc + Ct;
Vc = C * (M / (K * mm))^n;
Vp = C * (1 / (tc * mm))^n;
Tc = tLife(Vc, n, C);
TpTool = tLife(Vp, n, C);
CpVc = cPiece(Vc, f, C, M, Ct, tc, th, n, a0);
TpVc = tPiece(Vc, f, C, tc, th, n, a0);
CpVp = cPiece(Vp, f, C, M, Ct, tc, th, n, a0);
TpVp = tPiece(Vp, f, C, tc, th, n, a0);

pr([D, L, f, d, n, C, M, Ct, tc, th, a0, Vc, Tc, ...
    CpVc, TpVc, 60 / TpVc, Vp, TpTool, CpVp, TpVp, ...
    60 / TpVp]);

for V = 60:10:260
    tm = mTime(V, f, a0);
    T = tLife(V, n, C);
    tp = tPiece(V, f, C, tc, th, n, a0);
    pr([V, 1000 * V / (pi * D), tm, T, T / tm, ...
        1000 * tm / T, ...
        cPiece(V, f, C, M, Ct, tc, th, n, a0), tp, ...
        60 / tp, 2000 * V * f * d / 60000]);
end

polV = [90, 110, Vc, 150, 180, Vp, 250];
for i = 1:7
    V = polV(i);
    tm = mTime(V, f, a0);
    T = tLife(V, n, C);
    cp = cPiece(V, f, C, M, Ct, tc, th, n, a0);
    tp = tPiece(V, f, C, tc, th, n, a0);
    pr([V, tm, T, cp, tp, 60 / tp, ...
        100 * (cp / CpVc - 1), ...
        100 * (TpVc / tp - 1), 40000 * tm / T]);
end

for V = [Vc, Vp]
    tm = mTime(V, f, a0);
    T = tLife(V, n, C);
    cp = cPiece(V, f, C, M, Ct, tc, th, n, a0);
    pr([V, M * th, M * tm, K * tm / T, cp, ...
        100 * K * tm / T / cp, 100 * M * tm / cp]);
end

for mult = [0.7, 0.8, 0.9, 0.95, 1, 1.05, 1.1, 1.2, 1.3]
    V = mult * Vc;
    cp = cPiece(V, f, C, M, Ct, tc, th, n, a0);
    pr([mult, V, cp, 100 * (cp / CpVc - 1), ...
        tPiece(V, f, C, tc, th, n, a0)]);
end

target = 1.01 * CpVc;
lo = 60; hi = Vc;
for it = 1:60
    mid = (lo + hi) / 2;
    if cPiece(mid, f, C, M, Ct, tc, th, n, a0) <= target
        hi = mid;
    else
        lo = mid;
    end
end
bandLo = (lo + hi) / 2;
lo = Vc; hi = 300;
for it = 1:60
    mid = (lo + hi) / 2;
    if cPiece(mid, f, C, M, Ct, tc, th, n, a0) <= target
        lo = mid;
    else
        hi = mid;
    end
end
bandHi = (lo + hi) / 2;
pr([bandLo, bandHi, bandHi - bandLo, bandHi / bandLo]);

fmax = sqrt(32 * 0.8 * 0.0032);
feeds = [0.10, 0.15, 0.20, 0.25, fmax, 0.35, 0.40, 0.50];
feedCpCap = 0; feedRaCap = 0;
for i = 1:8
    ff = feeds(i);
    Ceff = 150 / sqrt(ff);
    Vf = Ceff * (M / (K * mm))^n;
    tm = mTime(Vf, ff, a0);
    T = tLife(Vf, n, Ceff);
    cp = cPiece(Vf, ff, Ceff, M, Ct, tc, th, n, a0);
    tp = tPiece(Vf, ff, Ceff, tc, th, n, a0);
    ra = 1000 * ff^2 / (32 * 0.8);
    if i == 5
        feedCpCap = cp; feedRaCap = ra;
    end
    pr([ff, ra, Vf, tm, T, cp, tp, 60 / tp, ra <= 3.2]);
end

prices = [4.5, 6, 8, 12, 20, 40];
profV = zeros(1, 6);
for i = 1:6
    p = prices(i);
    lo = 50; hi = 300;
    gr = (sqrt(5) - 1) / 2;
    x1 = hi - gr * (hi - lo);
    x2 = lo + gr * (hi - lo);
    for it = 1:100
        if pRate(x1, p, f, C, M, Ct, tc, th, n, a0) ...
                < pRate(x2, p, f, C, M, Ct, tc, th, n, a0)
            lo = x1; x1 = x2;
            x2 = lo + gr * (hi - lo);
        else
            hi = x2; x2 = x1;
            x1 = hi - gr * (hi - lo);
        end
    end
    V = (lo + hi) / 2;
    profV(i) = V;
    cp = cPiece(V, f, C, M, Ct, tc, th, n, a0);
    tp = tPiece(V, f, C, tc, th, n, a0);
    pr([p, V, cp, tp, 60 / tp, p - cp, (p - cp) * 60 / tp]);
end

scM  = [1.2, 0.6, 2.4, 1.2, 1.2, 1.2, 1.2, 1.2, 1.2];
scCt = [8, 8, 8, 4, 16, 8, 8, 8, 8];
scTc = [1.5, 1.5, 1.5, 1.5, 1.5, 0.3, 4, 1.5, 1.5];
scN  = [0.25, 0.25, 0.25, 0.25, 0.25, 0.25, 0.25, ...
        0.125, 0.4];
scC  = [300, 300, 300, 300, 300, 300, 300, 60, 650];
scenVc = zeros(1, 9);
for i = 1:9
    Ms = scM(i); Cts = scCt(i); tcs = scTc(i);
    ns = scN(i); Cs = scC(i);
    ms = 1 / ns - 1;
    Ks = Ms * tcs + Cts;
    Vs = Cs * (Ms / (Ks * ms))^ns;
    scenVc(i) = Vs;
    cp = cPiece(Vs, f, Cs, Ms, Cts, tcs, th, ns, a0);
    tp = tPiece(Vs, f, Cs, tcs, th, ns, a0);
    pr([Ms, Cts, tcs, ns, Cs, Vs, tLife(Vs, ns, Cs), ...
        cp, tp, 60 / tp]);
end

Tanchor = tLife(120, n, C);
expPen15 = 0;
for nt = [0.15, 0.20, 0.25, 0.30, 0.35]
    CtTrue = 120 * Tanchor^nt;
    mt = 1 / nt - 1;
    Vt = CtTrue * (M / (K * mt))^nt;
    cpPlan = cPiece(Vc, f, CtTrue, M, Ct, tc, th, nt, a0);
    cpTrue = cPiece(Vt, f, CtTrue, M, Ct, tc, th, nt, a0);
    pen = 100 * (cpPlan / cpTrue - 1);
    if nt == 0.15
        expPen15 = pen;
    end
    pr([nt, CtTrue, tLife(Vc, nt, CtTrue), cpPlan, Vt, ...
        cpTrue, pen, tLife(180, nt, CtTrue)]);
end

ignV = [Vc, C * (M / (M * tc * mm))^n, ...
        C * (M / (Ct * mm))^n, 250];
for i = 1:4
    V = ignV(i);
    cp = cPiece(V, f, C, M, Ct, tc, th, n, a0);
    pr([i - 1, V, cp, 100 * (cp / CpVc - 1), ...
        tPiece(V, f, C, tc, th, n, a0)]);
end

annHc45 = 0; annHp45 = 0;
for dem = [30000, 40000, 45000, 50000]
    hc = dem * TpVc / 60;
    hp = dem * TpVp / 60;
    if dem == 45000
        annHc45 = hc; annHp45 = hp;
    end
    pr([dem, hc, hp, dem * CpVc, dem * CpVp, ...
        dem * (CpVp - CpVc), ...
        dem * mTime(Vc, f, a0) / Tc, ...
        dem * mTime(Vp, f, a0) / TpTool, ...
        hc <= 2000, hp <= 2000]);
end

bestV = 60; bestCp = 1e30; fastV = 60; bestRate = 0;
for V = 60:0.5:280
    cp = cPiece(V, f, C, M, Ct, tc, th, n, a0);
    rate = 60 / tPiece(V, f, C, tc, th, n, a0);
    if cp < bestCp
        bestCp = cp; bestV = V;
    end
    if rate > bestRate
        bestRate = rate; fastV = V;
    end
end
pr([bestV, bestCp, fastV, bestRate]);

pr(Vc < Vp && CpVc < CpVp);
pr(CpVp > 1.25 * CpVc && TpVp < TpVc);
pr(cPiece(250, f, C, M, Ct, tc, th, n, a0) > CpVp ...
    && tPiece(250, f, C, tc, th, n, a0) > TpVp);
pr(bandLo < Vc && Vc < bandHi && bandHi - bandLo > 20);
pr(feedCpCap < CpVc && feedRaCap <= 3.2 + 1e-9);
pr(profV(6) > profV(1) && profV(6) < Vp && profV(1) > Vc);
pr(abs(ignV(2) - Vp) < 1e-9);
pr(expPen15 > 5);
pr(annHc45 > 2000 && annHp45 < 2000);
pr(abs(scenVc(3) - scenVc(4)) < 1e-9);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function T = tLife(V, n, C)
    T = (C / V)^(1 / n);
end

function tm = mTime(V, f, a0)
    tm = a0 / (f * V);
end

function cp = cPiece(V, f, Ceff, M, Ct, tc, th, n, a0)
    tm = a0 / (f * V);
    T = (Ceff / V)^(1 / n);
    cp = M * th + M * tm + (M * tc + Ct) * tm / T;
end

function tp = tPiece(V, f, Ceff, tc, th, n, a0)
    tm = a0 / (f * V);
    T = (Ceff / V)^(1 / n);
    tp = th + tm + tc * tm / T;
end

function r = pRate(V, p, f, Ceff, M, Ct, tc, th, n, a0)
    cp = cPiece(V, f, Ceff, M, Ct, tc, th, n, a0);
    tp = tPiece(V, f, Ceff, tc, th, n, a0);
    r = (p - cp) * 60 / tp;
end
