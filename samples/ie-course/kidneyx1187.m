% Exact kidney exchange (step 1187): each patient
% has a willing but incompatible donor, so which
% patient-donor pairs exchange in directed cycles
% -- donor of one pair gives to the patient of the
% next -- so total match priority is largest, when
% every cycle must be operated simultaneously and
% is capped at three pairs?  The course set holds
% assignment, matching and fleet assignment but
% never this opening question of an exchange
% programme.  The defining lesson is that the
% third pair is where the transplants are:
% pairwise-only exchange, the historical rule,
% matches 6 of 12 patients, while 3-cycles match
% all 12; and the greedy rule -- take the single
% best cycle first, repeat -- strands three
% patients, because the best cycle in the pool
% steals one pair from each of three different
% optimal cycles.  A cycle is a packing decision,
% not a ranking.
%
% Model, all data synthetic and stated below.
% compat is 12-by-12: compat(i, j) above zero
% means the donor of pair i is compatible with
% the patient of pair j and the value is that
% transplant's priority weight (waiting time,
% sensitisation and match quality folded into one
% number by the programme); zero means
% incompatible, and the diagonal is zero.
% maxCycle = 3 caps cycle length at the usual
% operating-room limit.  The objective is total
% weight first and number of transplants second.
% Weights are modelling inputs, not measured
% claims.  Chains started by a non-directed
% donor, blood-type structure beyond the stated
% compatibilities, and withdrawal risk after
% matching belong to later stages and are outside
% the model.
%
% Exact solver: kidneyx (ext/misc/ext_ie1187.py),
% subset dynamic programming over pairs after
% enumerating every directed cycle of length up
% to maxCycle.  The guard test certifies the
% optimum independently by a mixed-integer
% program (SciPy/HiGHS: one binary variable per
% cycle, one packing constraint per pair) and on
% seeded small instances, sharing no code with
% the subset DP.
%
% The optimum totals 122 with all 12 patients
% transplanted in four 3-cycles: (1 8 10) weight
% 31, (2 7 4) weight 29, (3 6 9) weight 32 and
% (5 11 12) weight 30.  Pairwise-only exchange
% totals 63 with 6 transplanted -- three mutual
% pairs, half the pool left waiting, 48.4% of
% the priority lost.  Greedy best-cycle-first
% totals 93 with 9 transplanted, 23.8% below the
% optimum: it opens with the pool's best cycle
% (6 11 12) at weight 33, which takes pair 6
% from the (3 6 9) cycle and pairs 11 and 12
% from the (5 11 12) cycle, and pairs 3, 5 and 9
% are then stranded with no feasible cycle.
%
% Scenarios, each re-solved exactly.  A fourth
% simultaneous operating room (maxCycle 4):
% 124, still 12 transplanted -- the extra room
% buys 2 priority points and no patient, because
% the pool already packs perfectly in threes.
% The final crossmatch of donor 10 to patient 1
% fails (compat(10, 1) set to zero): 91 with 9
% transplanted -- one failed edge kills a whole
% 3-cycle and no rearrangement rescues its three
% patients.  Pair 6 withdraws before the run:
% 91 with 10 of the remaining 11 transplanted --
% the pool rearranges around the loss.  A new
% compatibility is found, donor 11 to patient 7
% at weight 12: 130, still 12 -- the same
% patients, better matches.  All weights set
% equal (transplant count is the only objective):
% 12 with 12 transplanted -- here the weighted
% optimum and the count optimum agree, which is
% a property of this pool, not a theorem.
compat = [0 0 13 0 13 0 0 10 5 0 0 0; ...
          12 0 0 11 0 11 9 0 0 0 12 0; ...
          8 0 0 0 0 11 0 0 0 8 0 6; ...
          5 11 3 0 0 0 0 0 0 0 0 0; ...
          0 0 0 0 0 0 0 0 0 0 12 11; ...
          0 0 0 0 4 0 0 0 11 0 13 0; ...
          11 0 0 9 0 0 0 0 0 0 13 0; ...
          0 0 6 0 7 0 0 0 0 12 0 10; ...
          0 0 10 0 0 0 0 0 0 0 0 0; ...
          9 0 0 0 0 7 4 0 0 0 10 0; ...
          0 0 0 8 3 0 0 0 0 0 0 9; ...
          0 0 10 0 9 11 0 0 0 11 0 0];

[total, matched, ncycles, cycles] = ...
    kidneyx(compat, 3);
fprintf('PARAM pairs %d edges %d maxCycle %d\n', ...
        size(compat, 1), sum(sum(compat > 0)), 3);
fprintf('OPT total %.0f matched %d cycles %d\n', ...
        total, matched, ncycles);
for i = 1:ncycles
    fprintf('CYCLE %s\n', sprintf('%d ', cycles(i, :)));
end

[t2, m2] = kidneyx(compat, 2);
fprintf('HEUR pairwise total %.0f matched %d\n', ...
        t2, m2);
[t2, m2] = greedy(compat);
fprintf('HEUR greedy total %.0f matched %d\n', ...
        t2, m2);

[t2, m2] = kidneyx(compat, 4);
fprintf('SCEN cycle4 total %.0f matched %d\n', ...
        t2, m2);
compat2 = compat;
compat2(10, 1) = 0;
[t2, m2] = kidneyx(compat2, 3);
fprintf('SCEN crossmatchFail total %.0f matched %d\n', ...
        t2, m2);
keep = [1:5 7:12];
[t2, m2] = kidneyx(compat(keep, keep), 3);
fprintf('SCEN withdraw6 total %.0f matched %d\n', ...
        t2, m2);
compat2 = compat;
compat2(11, 7) = 12;
[t2, m2] = kidneyx(compat2, 3);
fprintf('SCEN newEdge total %.0f matched %d\n', ...
        t2, m2);
[t2, m2] = kidneyx(double(compat > 0), 3);
fprintf('SCEN equalWeights total %.0f matched %d\n', ...
        t2, m2);

function [total, matched] = greedy(compat)
    % Planner rule from its stated definition:
    % repeatedly take the feasible cycle (length 2
    % or 3) of largest total weight, ties broken by
    % the lexicographically smallest cycle as
    % listed from its smallest pair, until no
    % feasible cycle remains.
    n = size(compat, 1);
    list = zeros(0, 4);
    for i = 1:n
        for j = i + 1:n
            if compat(i, j) > 0 && compat(j, i) > 0
                list = [list; compat(i, j) ...
                        + compat(j, i) i j 0];
            end
            for k = j + 1:n
                if compat(i, j) > 0 ...
                        && compat(j, k) > 0 ...
                        && compat(k, i) > 0
                    list = [list; compat(i, j) ...
                            + compat(j, k) ...
                            + compat(k, i) i j k];
                end
                if compat(i, k) > 0 ...
                        && compat(k, j) > 0 ...
                        && compat(j, i) > 0
                    list = [list; compat(i, k) ...
                            + compat(k, j) ...
                            + compat(j, i) i k j];
                end
            end
        end
    end
    used = zeros(1, n);
    total = 0;
    matched = 0;
    while true
        best = 0;
        for r = 1:size(list, 1)
            nodes = list(r, 2:4);
            nodes = nodes(nodes > 0);
            if any(used(nodes))
                continue;
            end
            if best == 0 || list(r, 1) > list(best, 1) ...
                    || (list(r, 1) == list(best, 1) ...
                        && lexless(list(r, 2:4), ...
                                   list(best, 2:4)))
                best = r;
            end
        end
        if best == 0
            break;
        end
        nodes = list(best, 2:4);
        nodes = nodes(nodes > 0);
        used(nodes) = 1;
        total = total + list(best, 1);
        matched = matched + numel(nodes);
    end
end

function tf = lexless(a, b)
    tf = false;
    for i = 1:3
        if a(i) < b(i)
            tf = true;
            return;
        elseif a(i) > b(i)
            return;
        end
    end
end
