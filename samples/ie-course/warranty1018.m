% Manufacturer warranty design (step 1018): choose the
% warranty length W and the selling price p together.
% The reliability thread already holds age/block
% replacement (prevmaint.m), burn-in (burnin.m) and
% reliability allocation (relalloc.m) -- all from the
% owner's or the designer's side.  No workflow prices
% the warranty itself from the manufacturer's side,
% where a longer W both costs claims and sells units.
% That joint (W, p) decision is absent, and is here.
%
% Model, all data synthetic and stated below.  Unit
% lifetime is Weibull, shape beta = 2.2 (wear-out),
% mean life mu = 4 years held fixed in every scenario
% so eta = mu / gamma(1 + 1/beta); holding the mean
% fixed isolates the shape effect.  Production cost
% c0 = 400 per unit.  Annual demand is
%   D(p, W) = A - B p + G (1 - exp(-W / tau)),
% A = 60000, B = 55, G = 7000, tau = 1.5 years: the
% warranty's demand pull saturates, the first year
% selling far more than the fifth.  W is chosen from
% the realistic menu 0 : 0.25 : 5 years (21 values,
% enumerated exactly); for each W the price is the
% closed-form maximiser of D * margin, margin linear
% in p, so p* = (alpha K + B bc) / (2 alpha B) with
% K = A + G (1 - exp(-W / tau)), margin = alpha p - bc.
% If p* reaches the choke price K / B the product is
% not sold at that W and profit is 0, never negative
% demand times negative margin.
%
% Four warranty policies, each optimised over the same
% menu, because the contract wording is a decision:
%   1 FRW minimal repair, non-renewing: every failure
%     inside W is repaired at cost 120, repair restores
%     function not age (as-bad-as-old), so expected
%     claims per unit are the cumulative hazard
%     H(W) = (W / eta)^beta; alpha = 1,
%     bc = c0 + 120 H(W).
%   2 PRW pro-rata, first failure only: rebate of the
%     fraction (1 - t / W) of the price on a failure
%     at age t < W.  Expected rebate fraction
%     r(W) = (1 / W) int_0^W F(t) dt, in closed form
%     through the incomplete gamma function, since
%     int_0^W R(t) dt = (eta / beta) gamma(1 / beta)
%     gammainc((W / eta)^beta, 1 / beta) and
%     int F = W - int R.  alpha = 1 - r(W), bc = c0:
%     the rebate scales with the price itself.
%   3 FRW replacement, non-renewing: every failure
%     inside the original W earns a new unit costing
%     380, the clock never restarts, so expected
%     replacements are the renewal function m(W),
%     m = F + f * m, computed here by discretised
%     convolution at h = 0.002 years (2500 steps);
%     alpha = 1, bc = c0 + 380 m(W).
%   4 FRW replacement, renewing: each replacement
%     carries a fresh warranty of length W, so the
%     process restarts at every claim and expected
%     replacements E[N] solve E[N] = F(W) (1 + E[N]),
%     i.e. E[N] = F(W) / (1 - F(W)); alpha = 1,
%     bc = c0 + 380 F(W) / (1 - F(W)).  Same shelf
%     label "free replacement" as policy 3, different
%     contract, different cost.
%
% Fragility, each scenario re-enumerated exactly for
% policy 1 (the base winner), the base menu choice
% W = 2 repriced optimally under the scenario and the
% regret against re-optimising W recorded:
%   beta truly 1.4 or 3.0 (shape misread, mean fixed),
%   demand pull G truly half or double the estimate,
%   only 70% or 50% of failures ever claimed (claim
%   friction the design assumed away).
% Plus the contract-wording trap priced directly: the
% policy-3 optimum (W, p) held fixed while the
% contract turns out renewing, and W = 5 under both
% wordings.  Limits: demand is a stated linear form,
% not estimated; failures are independent across
% units (no common-cause recall); claim cost is
% constant per claim; no discounting inside W, no
% competitor response, and the buyer side enters only
% through the demand pull G.

mu = 4; beta0 = 2.2;
eta0 = mu / gamma(1 + 1 / beta0);
c0 = 400; crRepair = 120; crRepl = 380;
A = 60000; B = 55; G0 = 7000; tau = 1.5;
Wg = 0:0.25:5; nW = 21;

% Renewal function m(W) on the menu, base beta, by
% discretised convolution h = 0.002 (policy 3).
h = 0.002; K = 2500;
tt = (1:K) * h;
Fv = 1 - exp(-(tt / eta0) .^ beta0);
fk = diff([0 Fv]);
mv = zeros(1, K + 1);
for k = 1:K
    mv(k + 1) = Fv(k) + sum(fk(1:k) .* mv(k:-1:1));
end
mMenu = zeros(1, nW);
for j = 1:nW
    mMenu(j) = mv(round(Wg(j) / h) + 1);
end

% Policy tables: profit, price, demand, margin,
% expected claims (or rebate fraction for policy 2)
% and warranty cost per unit, per policy and menu W.
PROF = zeros(4, nW); PRICE = zeros(4, nW);
DEM = zeros(4, nW); MARG = zeros(4, nW);
CLAIM = zeros(4, nW); WCOST = zeros(4, nW);
for pol = 1:4
    for j = 1:nW
        W = Wg(j);
        F = 1 - exp(-(W / eta0)^beta0);
        if pol == 1
            cl = (W / eta0)^beta0;
            alpha = 1; bc = c0 + crRepair * cl;
            wcost = crRepair * cl;
        elseif pol == 2
            if W == 0
                cl = 0;
            else
                intR = (eta0 / beta0) * gamma(1 / beta0) ...
                    * gammainc((W / eta0)^beta0, 1 / beta0);
                cl = (W - intR) / W;
            end
            alpha = 1 - cl; bc = c0;
            wcost = -1;   % rebate, priced below at p*
        elseif pol == 3
            cl = mMenu(j);
            alpha = 1; bc = c0 + crRepl * cl;
            wcost = crRepl * cl;
        else
            cl = F / (1 - F);
            alpha = 1; bc = c0 + crRepl * cl;
            wcost = crRepl * cl;
        end
        Kd = A + G0 * (1 - exp(-W / tau));
        p = (alpha * Kd + B * bc) / (2 * alpha * B);
        D = Kd - B * p;
        margin = alpha * p - bc;
        if D <= 0
            D = 0; profit = 0;
        else
            profit = D * margin;
        end
        if pol == 2
            wcost = cl * p;
        end
        PROF(pol, j) = profit; PRICE(pol, j) = p;
        DEM(pol, j) = D; MARG(pol, j) = margin;
        CLAIM(pol, j) = cl; WCOST(pol, j) = wcost;
    end
    % Optimum and runner-up on the menu.
    bj = 1; sj = 1;
    for j = 1:nW
        if PROF(pol, j) > PROF(pol, bj)
            sj = bj; bj = j;
        elseif j ~= bj && PROF(pol, j) > PROF(pol, sj)
            sj = j;
        end
    end
    fprintf(['POLICY %d bestW %.10g p %.10g D %.10g ' ...
        'margin %.10g profit %.10g secondW %.10g ' ...
        'secondProfit %.10g claims %.10g wcost %.10g ' ...
        'Fbest %.10g\n'], pol, Wg(bj), PRICE(pol, bj), ...
        DEM(pol, bj), MARG(pol, bj), PROF(pol, bj), ...
        Wg(sj), PROF(pol, sj), CLAIM(pol, bj), ...
        WCOST(pol, bj), 1 - exp(-(Wg(bj) / eta0)^beta0));
    for W = [0 1 2 3 5]
        j = round(W / 0.25) + 1;
        fprintf('NAMED %d W %.10g profit %.10g p %.10g D %.10g\n', ...
            pol, W, PROF(pol, j), PRICE(pol, j), DEM(pol, j));
    end
end

% Flatness around the policy-1 optimum: one menu step
% either side, the cost of rounding W to whole years.
fprintf(['FLAT minus %.10g best %.10g plus %.10g ' ...
    'wholeYearBest %.10g noWarranty %.10g\n'], ...
    PROF(1, 8), PROF(1, 9), PROF(1, 10), ...
    max([PROF(1, 1) PROF(1, 5) PROF(1, 9) ...
         PROF(1, 13) PROF(1, 17) PROF(1, 21)]), ...
    PROF(1, 1));

% Fragility scenarios for policy 1.  Scenario table:
% beta, G, claim rate.  Base menu choice W = 2 (index
% 9) repriced under each scenario; regret is the gap
% to re-optimising W on the same menu.
SC = [2.2 7000 1.0;    % 1 base
      1.4 7000 1.0;    % 2 shape truly 1.4
      3.0 7000 1.0;    % 3 shape truly 3.0
      2.2 3500 1.0;    % 4 demand pull half
      2.2 14000 1.0;   % 5 demand pull double
      2.2 7000 0.7;    % 6 claim rate 70%
      2.2 7000 0.5];   % 7 claim rate 50%
for s = 1:7
    bb = SC(s, 1); GG = SC(s, 2); claim = SC(s, 3);
    ee = mu / gamma(1 + 1 / bb);
    bestP = -1; bestW = 0; baseWP = 0;
    for j = 1:nW
        W = Wg(j);
        bc = c0 + claim * crRepair * (W / ee)^bb;
        Kd = A + GG * (1 - exp(-W / tau));
        p = (Kd + B * bc) / (2 * B);
        D = Kd - B * p;
        if D <= 0
            profit = 0;
        else
            profit = D * (p - bc);
        end
        if profit > bestP
            bestP = profit; bestW = W;
        end
        if j == 9
            baseWP = profit;
        end
    end
    fprintf(['SCEN %d bestW %.10g bestProfit %.10g ' ...
        'baseWProfit %.10g regret %.10g\n'], ...
        s, bestW, bestP, baseWP, bestP - baseWP);
end

% Contract-wording trap: policy-3 optimum held fixed
% while the contract is in fact renewing (policy 4
% cost at the same W and p), and W = 5 both ways.
bj3 = 1;
for j = 1:nW
    if PROF(3, j) > PROF(3, bj3)
        bj3 = j;
    end
end
W3 = Wg(bj3); p3 = PRICE(3, bj3);
F3 = 1 - exp(-(W3 / eta0)^beta0);
bcRen = c0 + crRepl * F3 / (1 - F3);
Kd3 = A + G0 * (1 - exp(-W3 / tau));
profitRenSame = (Kd3 - B * p3) * (p3 - bcRen);
fprintf(['CROSS nonrenewW %.10g nonrenewP %.10g ' ...
    'nonrenewProfit %.10g renewSameProfit %.10g ' ...
    'renewReoptProfit %.10g W5nonrenew %.10g ' ...
    'W5renew %.10g W5renewMargin %.10g ' ...
    'W5renewClaims %.10g W5nonrenewClaims %.10g\n'], ...
    W3, p3, PROF(3, bj3), profitRenSame, ...
    max(PROF(4, :)), PROF(3, 21), PROF(4, 21), ...
    MARG(4, 21), CLAIM(4, 21), CLAIM(3, 21));

% Outside identities, independent of the tables:
% H(W) = -log(1 - F(W)); renewing E[N] as the
% geometric series sum F^k; int F + int R = W at
% W = 2 with int F by trapezoid on a fine grid.
W = 2;
F = 1 - exp(-(W / eta0)^beta0);
geo = 0; term = F;
for k = 1:200
    geo = geo + term; term = term * F;
end
tg = 0:0.001:W;
Fg = 1 - exp(-(tg / eta0) .^ beta0);
intF = trapz(tg, Fg);
intR = (eta0 / beta0) * gamma(1 / beta0) ...
    * gammainc((W / eta0)^beta0, 1 / beta0);
fprintf(['IDENT H %.10g neglog %.10g geo %.10g ' ...
    'Fover1mF %.10g intF %.10g intR %.10g sum %.10g ' ...
    'eta %.10g F2 %.10g\n'], (W / eta0)^beta0, ...
    -log(1 - F), geo, F / (1 - F), intF, intR, ...
    intF + intR, eta0, F);
