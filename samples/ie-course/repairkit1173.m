% Exact repair-kit stocking (step 1173): which spare
% parts ride in the technician's van, and how many
% of each, when the van is limited by weight and by
% volume at the same time and a missing part means
% a second visit.  The course set holds warehouse
% slotting, spare-parts pooling and inventory
% rationing but never this opening question of a
% field service operation.  Demand for each part
% over the week is Poisson and the expected
% shortage cost of stocking x units is the shortage
% price times E[(D-x)+], decreasing and convex in
% x.  With one scarcity that convexity makes
% marginal greedy exact (vaccalloc, step 1168); the
% defining lesson here is that two scarcities break
% it: the next unit with the highest expected
% saving may be heavy and bulky and block two
% lighter units whose combined saving is larger, so
% marginal greedy finishes 17.6% above the exact
% optimum below and benefit-per-kilogram greedy,
% which prices one scarcity and ignores the other,
% 8.8% above.  Even benefit per combined resource
% share stays 1.8% above: only pricing both
% scarcities together reaches the optimum.  The
% frequent cheap part (filters, 5.1 failures a week
% at 120 a shortage) is stocked zero deep while the
% rare expensive motor (0.7 a week at 5200) rides
% along: frequency is not value.
%
% Model, all data synthetic and stated below.  Part
% rows are [lambda cost weight volume cap]: lambda
% mean failures per week, cost the price of one
% unit short (second visit, downtime, penalty),
% weight and volume of one unit in hectograms and
% decilitres, cap the most units that may ride;
% caps = [260 210] is the van: 26 kg and 21 L.
% Lambda and cost are modelling inputs, not measured
% field claims.  Routing, replenishment lead time,
% part commonality and technician skill belong to
% later stages and are outside the model.
%
% Exact solver: repairkit (ext/misc/ext_ie1173.py),
% dynamic programming over the (weight, volume)
% grid.  The guard test certifies the optimum
% independently by an incremental-binary MILP
% (SciPy/HiGHS: one binary per stocked unit,
% marginal-saving coefficients, precedence between
% consecutive units, one weight and one volume
% constraint) and by exhaustive enumeration on
% seeded small instances.
%
% The optimum stocks 3 2 1 0 1 0 1 2 0 2 units at
% an expected shortage cost of 7546.38 a week,
% filling the weight limit exactly (260) with 4
% decilitres of volume to spare, against 18986.00
% for an empty van.  Marginal greedy stocks
% 1 1 2 0 2 0 0 1 0 1 at 8873.92, 17.6% above: it
% takes the second motor and second compressor
% early and then cannot fit the control boards.
% Benefit-per-kilogram greedy stocks
% 2 3 1 2 1 1 2 1 0 1 at 8211.20, 8.8% above: it
% fills the volume with light bulky seal kits and
% hose sets.  Benefit per combined resource share
% stocks 3 1 1 2 1 1 2 2 0 1 at 7679.63, still
% 1.8% above.
%
% Scenarios, each re-solved exactly.  Weight limit
% cut to 200 (20 kg): 9036.21, stock
% 2 2 1 1 1 0 2 1 0 1 -- the second inverter goes
% and a filter and a second hose set come in.
% Volume limit cut to 150 (15 L): 9293.54, stock
% 2 0 1 0 1 0 1 2 0 1 -- the bulky seal kits leave
% entirely.  Both limits raised 20% to [312 252]:
% 6280.17, stock 3 1 2 1 1 1 2 2 0 2.  Motor
% failures double (lambda 0.7 to 1.4): 9270.04,
% stock 3 2 1 1 2 0 0 1 0 1 -- the second motor
% enters and the hose set and one inverter leave.
% Compressor shortage price doubles: 8103.96,
% stock 2 1 2 2 1 0 2 2 0 1.
parts = [2.4 900 14 9 8; 3.8 350 6 14 10; ...
         1.2 2400 38 30 5; 5.1 120 3 5 12; ...
         0.7 5200 55 42 3; 2.9 480 11 18 8; ...
         4.4 210 5 7 11; 1.6 1500 24 16 6; ...
         3.3 260 8 22 9; 0.9 3100 30 20 4];
caps = [260 210];

[stock, cost, wused, vused] = repairkit(parts, caps);
fprintf('PARAM parts %d caps %d %d\n', ...
        size(parts, 1), caps(1), caps(2));
fprintf('OPT cost %.2f wused %d vused %d stock %s\n', ...
        cost, wused, vused, sprintf('%d ', stock.'));
fprintf('EMPTY cost %.2f\n', costof(parts, ...
        zeros(size(parts, 1), 1)));

for mode = 1:3
    a = rule(parts, caps, mode);
    names = {'marginal', 'perkg', 'combined'};
    fprintf('HEUR %s cost %.2f stock %s\n', ...
            names{mode}, costof(parts, a), ...
            sprintf('%d ', a.'));
end

[a2, c2] = repairkit(parts, [200 210]);
fprintf('SCEN weight200 cost %.2f stock %s\n', ...
        c2, sprintf('%d ', a2.'));
[a2, c2] = repairkit(parts, [260 150]);
fprintf('SCEN volume150 cost %.2f stock %s\n', ...
        c2, sprintf('%d ', a2.'));
[a2, c2] = repairkit(parts, [312 252]);
fprintf('SCEN both20 cost %.2f stock %s\n', ...
        c2, sprintf('%d ', a2.'));
p2 = parts;
p2(5, 1) = 2 * p2(5, 1);
[a2, c2] = repairkit(p2, caps);
fprintf('SCEN motorsurge cost %.2f stock %s\n', ...
        c2, sprintf('%d ', a2.'));
p2 = parts;
p2(3, 2) = 2 * p2(3, 2);
[a2, c2] = repairkit(p2, caps);
fprintf('SCEN compcost cost %.2f stock %s\n', ...
        c2, sprintf('%d ', a2.'));

function s = shortage(lam, x)
    % E[(D-x)+] for D ~ Poisson(lam), pmf recurrence.
    pmf = exp(-lam);
    s = 0;
    for d = 0:120
        if d > 0
            pmf = pmf * lam / d;
        end
        if d > x
            s = s + (d - x) * pmf;
        end
    end
end

function c = costof(parts, a)
    % Expected weekly shortage cost from the model
    % definition, summed over parts.
    c = 0;
    for i = 1:size(parts, 1)
        c = c + parts(i, 2) ...
            * shortage(parts(i, 1), a(i));
    end
end

function a = rule(parts, caps, mode)
    % Greedy rules, one unit at a time while it fits
    % both scarcities and the part cap, ties to the
    % lowest part number.  Mode 1 marginal: highest
    % expected saving of the next unit.  Mode 2
    % perkg: highest saving per hectogram.  Mode 3
    % combined: highest saving per combined resource
    % share weight/W + volume/V.
    n = size(parts, 1);
    a = zeros(n, 1);
    w = 0;
    v = 0;
    while true
        best = 0;
        bestkey = -Inf;
        for i = 1:n
            if a(i) >= parts(i, 5) ...
                    || w + parts(i, 3) > caps(1) ...
                    || v + parts(i, 4) > caps(2)
                continue;
            end
            gain = parts(i, 2) ...
                * (shortage(parts(i, 1), a(i)) ...
                   - shortage(parts(i, 1), a(i) + 1));
            if mode == 1
                key = gain;
            elseif mode == 2
                key = gain / parts(i, 3);
            else
                key = gain / (parts(i, 3) / caps(1) ...
                              + parts(i, 4) / caps(2));
            end
            if key > bestkey
                bestkey = key;
                best = i;
            end
        end
        if best == 0
            break;
        end
        a(best) = a(best) + 1;
        w = w + parts(best, 3);
        v = v + parts(best, 4);
    end
end
