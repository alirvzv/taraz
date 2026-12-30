% Exact vaccine dose allocation (step 1168): 600 dose
% batches (1000 doses each) to split across 8 regions
% of different size and risk.  Where does the next
% batch avert the most severe cases?  The course set
% holds inventory rationing between two demand
% classes (ration) and perishable blood stock
% (platelet) but never this opening question of a
% vaccination campaign.  Benefit in a region is
% concave in coverage -- the first batches reach the
% highest-risk people and indirect protection
% saturates -- so a batch is worth less the more a
% region already has, and more in a small high-risk
% region than in a large low-risk one.  The defining
% lesson is marginal equalisation: at the optimum
% every region that is neither floored nor capped has
% nearly the same marginal benefit for its last
% batch, about 8.5 expected severe cases averted per
% batch below, while the floored low-risk region 8
% sits at 6.92.  Equity is priced, not asserted:
% raising every floor to 10% of population costs
% 80.90 expected cases, 1.0% of the benefit -- a
% number a planner can weigh instead of arguing
% fairness in the abstract.
%
% Model, all data synthetic and stated below.  Region
% rows are [pop risk floor cap]: pop in thousands of
% people, risk the expected severe cases per thousand
% unvaccinated over the season, floor and cap the
% fewest and most batches the region may receive (an
% equity floor and a cold-chain cap).  Params is
% [supply batch eff] = [600 1 2.2]: 600 batches of
% 1000 doses (batch = 1 thousand doses) for 2565
% thousand people, eff a dimensionless effectiveness
% including indirect protection.  With x batches,
% coverage is x*batch/pop and expected severe cases
% averted are pop*risk*(1-exp(-eff*coverage)): zero
% at no doses, saturating at pop*risk.  Risk and eff
% are modelling inputs, not measured epidemiological
% claims.  Wastage, two-dose schedules, delivery
% routing and within-region targeting belong to later
% stages and are outside the model.
%
% Exact solver: vaccalloc (ext/misc/ext_ie1168.py),
% dynamic programming over regions and batches used.
% The guard test certifies the optimum independently
% by an incremental-binary MILP (SciPy/HiGHS: one
% binary per batch above the floor with
% marginal-benefit coefficients and precedence
% between consecutive batches) and by exhaustive
% enumeration on seeded small instances.
%
% The optimum averts 8389.12 expected severe cases
% with allocation 113 112 105 36 64 68 72 30 batches,
% coverage 26.9 43.1 58.3 6.9 67.4 20.0 51.4 4.9
% percent: the small high-risk regions 5, 3 and 7 are
% covered past half, the large low-risk region 8
% stays at its floor of 30.  Two planner rules lose.
% Batches in proportion to population (largest
% deficit to the proportional target, floors and caps
% respected) avert 7231.89, 13.8% below the optimum,
% sending 141 batches to region 8 because it is big
% and only 23 to region 5 because it is small.  The
% same number of batches to every region averts
% 8123.99, 3.2% below: fairer in batches, blind to
% risk and saturation.  The third rule -- always give
% the next batch to the region whose marginal benefit
% is highest -- is exact here, not a heuristic: for a
% separable concave benefit under one supply
% constraint marginal greedy lands on the optimum,
% 8389.12 with the same allocation.
%
% Scenarios, each re-solved exactly.  Supply cut to
% 450 batches: 6973.90, allocation 72 87 88 25 55 35
% 58 30 -- regions 4 and 8 fall to their floors.
% Supply raised to 750: 9563.96, allocation 146 132
% 119 76 70 94 83 30 -- region 5 hits its cold-chain
% cap of 70 and region 8 still sits at its floor, so
% extra supply does not reach the lowest-risk region
% until every marginal elsewhere falls to 6.92.
% Every floor raised to 10% of population: 8308.22,
% allocation 99 104 99 52 61 57 67 61 -- the equity
% price is 80.90 expected cases.  Region 5's cap cut
% to 40 (cold chain fails in the highest-risk
% region): 8317.86, a loss of 71.26.  Floors removed
% entirely: 8421.28, allocation 120 116 108 44 65 73
% 74 0 -- region 8 gets nothing and the gain over
% the floored optimum is only 32.17, so the base
% floors are cheap insurance.
regions = [420 7.0 20 260; 260 10.0 15 180; ...
           180 14.0 10 120; 520 4.5 25 300; ...
           95 17.0 6 70; 340 6.0 18 220; ...
           140 12.0 8 100; 610 3.5 30 340];
params = [600 1 2.2];

[alloc, benefit, used] = vaccalloc(regions, params);
fprintf('PARAM regions %d supply %d\n', ...
        size(regions, 1), params(1));
fprintf('OPT benefit %.2f used %d alloc %s\n', ...
        benefit, used, sprintf('%d ', alloc.'));
fprintf('OPT coverage %s\n', sprintf('%.1f ', ...
        100 * alloc.' ./ regions(:, 1).'));

for mode = 1:3
    a = rule(regions, params, mode);
    names = {'prop', 'equal', 'greedy'};
    fprintf('HEUR %s benefit %.2f alloc %s\n', ...
            names{mode}, benefitof(regions, a, params), ...
            sprintf('%d ', a.'));
end

p2 = params;
p2(1) = 450;
[a2, b2] = vaccalloc(regions, p2);
fprintf('SCEN supply450 benefit %.2f alloc %s\n', ...
        b2, sprintf('%d ', a2.'));
p2 = params;
p2(1) = 750;
[a2, b2] = vaccalloc(regions, p2);
fprintf('SCEN supply750 benefit %.2f alloc %s\n', ...
        b2, sprintf('%d ', a2.'));
r2 = regions;
for i = 1:size(regions, 1)
    r2(i, 3) = max(regions(i, 3), ...
                   round(0.1 * regions(i, 1)));
end
[a2, b2] = vaccalloc(r2, params);
fprintf('SCEN floor10 benefit %.2f alloc %s\n', ...
        b2, sprintf('%d ', a2.'));
r2 = regions;
r2(5, 4) = 40;
[a2, b2] = vaccalloc(r2, params);
fprintf('SCEN cap5 benefit %.2f alloc %s\n', ...
        b2, sprintf('%d ', a2.'));
r2 = regions;
r2(:, 3) = 0;
[a2, b2] = vaccalloc(r2, params);
fprintf('SCEN nofloor benefit %.2f alloc %s\n', ...
        b2, sprintf('%d ', a2.'));

function b = benefitof(regions, a, params)
    % Expected severe cases averted, from the model
    % definition, summed over regions.
    b = 0;
    for i = 1:size(regions, 1)
        b = b + regions(i, 1) * regions(i, 2) ...
            * (1 - exp(-params(3) * a(i) ...
                       * params(2) / regions(i, 1)));
    end
end

function a = rule(regions, params, mode)
    % Planner rules, one batch at a time from the
    % floors, caps respected, ties to the lowest
    % region number.  Mode 1: proportional to
    % population -- largest deficit to the target
    % floor + remaining * pop / total pop.  Mode 2:
    % equal batches -- smallest current allocation
    % first.  Mode 3: greedy marginal -- highest
    % marginal benefit of the next batch.
    n = size(regions, 1);
    a = regions(:, 3);
    supply = params(1);
    target = a + (supply - sum(a)) ...
        * regions(:, 1) / sum(regions(:, 1));
    while sum(a) < supply
        best = 0;
        bestkey = -Inf;
        for i = 1:n
            if a(i) >= regions(i, 4)
                continue;
            end
            if mode == 1
                key = target(i) - a(i);
            elseif mode == 2
                key = -a(i);
            else
                up = a;
                up(i) = up(i) + 1;
                key = benefitof(regions, up, params) ...
                    - benefitof(regions, a, params);
            end
            if key > bestkey
                bestkey = key;
                best = i;
            end
        end
        a(best) = a(best) + 1;
    end
end
