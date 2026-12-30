% Mixed-model assembly line sequencing (step 1137):
% one shift must build a stated count of each of four
% car models, the models carry different options, and
% each option station is staffed for the average rate
% at which its option is consumed.  In what order do
% the units enter the line so cumulative option use
% tracks its ideal level rate?  The course set holds
% line balancing and lot streaming, but never this
% sequencing question.  Its defining lesson is that
% levelling is a horizon property, not a position
% property: the optimum leaves early positions
% deliberately off-ideal to keep the whole shift
% level, while goal chasing -- pick at each position
% the model that leaves cumulative use closest to
% ideal -- is exact at every step it takes and still
% loses over the shift, because it spends the model a
% later position needed.
%
% Model, all data synthetic and stated below.  Counts
% to build this shift and option content per unit
% (1 = the unit takes the option):
%   model  count  sunroof  AWD  tow
%   A      4      1        0    1
%   B      3      1        1    0
%   C      4      0        0    1
%   D      2      0        1    1
% Thirteen units; option totals 7 sunroofs, 5 AWD,
% 10 tow packages, so ideal cumulative use after k
% units is k*7/13, k*5/13, k*10/13.  Station workload
% weights are 2, 5, 1: the AWD station is the heavy
% one.  A sequence pays at every position the weighted
% squared deviation of actual cumulative option use
% from ideal (the Miltenburg levelling objective).
% Changeovers and spacing rules are outside the model:
% they do not rank level sequences of the same mix.
%
% Exact solver: carseq (ext/misc/ext_ie1137.py),
% dynamic programming over built-count vectors.  The
% guard test certifies the optimum independently by
% exhaustive enumeration of all 900900 distinct
% sequences, by Dijkstra over the count-state graph
% for the scenarios, and by brute-force permutations
% on 40 seeded small instances.
%
% The optimum is 9.0769 with sequence
% C B A D A C B C A D A B C.  Note it opens with C,
% the model with neither sunroof nor AWD, and holds
% both D units (AWD + tow) to positions 4 and 10:
% early positions sit off-ideal so the heavy AWD
% station never sees two AWD units close together.
% All three shop rules lose.  Goal chasing scores
% 14.4615 (+59.3%): it opens A D A D, perfecting the
% first positions, spends both D units by position 4,
% and then cannot repair the AWD spacing it created.
% Levelling by model mix scores 14.9231 (+64.4%): it
% keeps each model's own share level and never looks
% at options, so AWD units land where the model mix
% puts them.  Batching each model in one block scores
% 241.4615: the stations alternate between starved
% and flooded, which is what levelling exists to
% prevent.
%
% Scenarios, each re-solved exactly.  Mix shift, A up
% to 6 and C down to 2: 9.3846, and here goal chasing
% happens to reach the optimum -- greedy is exact
% when the mix leaves it nothing to spend wrongly.
% AWD station becomes the bottleneck, weight 5 to 12:
% 16.6154 with the same sequence; the base optimum
% was already AWD-led.  Double horizon, every count
% doubled: 18.1538, exactly twice the base cost, and
% the optimal sequence is the base sequence repeated
% -- levelling scales by repetition.  A rush model E
% with all three options, 2 units, is added: 11.0222,
% the E units held to positions 6 and 10.
models = [4 1 0 1; 3 1 1 0; 4 0 0 1; 2 0 1 1];
weights = [2 5 1];

fprintf('PARAM units %d models %d options %d\n', ...
        sum(models(:, 1)), size(models, 1), ...
        size(models, 2) - 1);
[seq, cost, info] = carseq(models, weights);
fprintf('OPT cost %.4f seq %s\n', cost, ...
        sprintf('%d ', seq));

gseq = goalchasing(models, weights);
fprintf('HEUR goalchasing cost %.4f seq %s\n', ...
        seqcost(models, weights, gseq), ...
        sprintf('%d ', gseq));
mseq = modellevel(models);
fprintf('HEUR modellevel cost %.4f seq %s\n', ...
        seqcost(models, weights, mseq), ...
        sprintf('%d ', mseq));
bseq = batching(models);
fprintf('HEUR batching cost %.4f seq %s\n', ...
        seqcost(models, weights, bseq), ...
        sprintf('%d ', bseq));

mix = [6 1 0 1; 3 1 1 0; 2 0 0 1; 2 0 1 1];
[s2, c2] = carseq(mix, weights);
fprintf('SCEN mixshift cost %.4f seq %s\n', c2, ...
        sprintf('%d ', s2));
[s2, c2] = carseq(models, [2 12 1]);
fprintf('SCEN bottleneck cost %.4f seq %s\n', c2, ...
        sprintf('%d ', s2));
dbl = models;
dbl(:, 1) = 2 * models(:, 1);
[s2, c2] = carseq(dbl, weights);
fprintf('SCEN double cost %.4f seq %s\n', c2, ...
        sprintf('%d ', s2));
rush = [models; 2 1 1 1];
[s2, c2] = carseq(rush, weights);
fprintf('SCEN rush cost %.4f seq %s\n', c2, ...
        sprintf('%d ', s2));

function c = seqcost(models, weights, seq)
    % Weighted squared deviation of cumulative option
    % use from ideal level use, summed over positions.
    counts = models(:, 1);
    opts = models(:, 2:end);
    units = sum(counts);
    totals = counts' * opts;
    cum = zeros(1, size(opts, 2));
    c = 0;
    for k = 1:units
        cum = cum + opts(seq(k), :);
        dev = cum - k * totals / units;
        c = c + sum(weights .* dev .^ 2);
    end
end

function seq = goalchasing(models, weights)
    % Toyota goal chasing: at each position pick the
    % remaining model whose options leave cumulative
    % use closest to ideal; ties to the lower model.
    counts = models(:, 1);
    opts = models(:, 2:end);
    units = sum(counts);
    totals = counts' * opts;
    rem = counts';
    cum = zeros(1, size(opts, 2));
    seq = zeros(1, units);
    for k = 1:units
        best = Inf;
        pick = 0;
        for i = 1:size(models, 1)
            if rem(i) > 0
                dev = cum + opts(i, :) ...
                      - k * totals / units;
                c = sum(weights .* dev .^ 2);
                if c < best - 1e-9
                    best = c;
                    pick = i;
                end
            end
        end
        seq(k) = pick;
        rem(pick) = rem(pick) - 1;
        cum = cum + opts(pick, :);
    end
end

function seq = modellevel(models)
    % Level by model mix: at each position pick the
    % model furthest behind its level share of the
    % shift; options are never looked at.
    counts = models(:, 1);
    units = sum(counts);
    rem = counts';
    done = zeros(1, size(models, 1));
    seq = zeros(1, units);
    for k = 1:units
        best = -Inf;
        pick = 0;
        for i = 1:size(models, 1)
            if rem(i) > 0
                behind = k * counts(i) / units - done(i);
                if behind > best + 1e-9
                    best = behind;
                    pick = i;
                end
            end
        end
        seq(k) = pick;
        rem(pick) = rem(pick) - 1;
        done(pick) = done(pick) + 1;
    end
end

function seq = batching(models)
    % One block per model, largest count first, ties
    % to the lower model number.
    counts = models(:, 1);
    units = sum(counts);
    rem = counts';
    seq = zeros(1, units);
    pos = 1;
    while pos <= units
        pick = 0;
        best = -1;
        for i = 1:size(models, 1)
            if rem(i) > best
                best = rem(i);
                pick = i;
            end
        end
        for t = 1:rem(pick)
            seq(pos) = pick;
            pos = pos + 1;
        end
        rem(pick) = 0;
    end
end
