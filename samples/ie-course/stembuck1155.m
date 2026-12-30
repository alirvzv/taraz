% Optimal stem bucking (step 1155): one felled stem,
% measured in 24 half-metre segments from butt to top,
% tapering from 44 cm to 21 cm, with defect segments
% at 10 and 18, and a five-product price list.  Where
% should the harvester head cross-cut?  The course set
% holds cutting as a stock question (cutstock: how
% many rolls to open), but never this bucking question
% inside one stem that is already felled.  Its defining
% lesson is that wasting wood can raise value: the
% optimum deliberately throws away the defect segment
% (and the tip) to keep the next sawlog clear, and a
% plan with zero waste is worth less, while the two
% operator rules cut where they stand.
%
% Model, all data synthetic and stated below.  Segment
% i has diameter(i) cm and defect(i) = 1 when it
% carries a defect.  Each product row is
% [length min_diameter price max_defects], length in
% segments: a log occupies that many consecutive
% segments, the diameter at its last (small-end)
% segment must reach min_diameter, the defect segments
% inside it must not exceed max_defects, and it earns
% price.  A segment may be wasted for no value.
%   product        length  min_diam  price  max_defects
%   1 beam         12      28        560    1
%   2 veneer       9       32        600    0
%   3 sawlog       6       26        400    0
%   4 short log    4       22        140    1
%   5 pulpwood     3       15        90     99
% Saw kerf, bark, volume-based pricing and demand caps
% are outside the model: they do not change where the
% cuts fall in the single-stem problem.
%
% Exact solver: stembuck (ext/misc/ext_ie1155.py),
% dynamic programming over cut positions.  The guard
% test certifies the optimum independently by a
% set-covering MILP (SciPy/HiGHS) for this instance and
% its scenarios, and by exhaustive cut-or-waste
% enumeration on seeded small instances.
%
% The optimum is worth 1230 with plan
% 2 2 2 2 2 2 2 2 2 0 3 3 3 3 3 3 5 5 5 4 4 4 4 0:
% a veneer log off the clear butt (segments 1-9), the
% defect segment 10 thrown away so the sawlog 11-16
% is clear, pulpwood 17-19 absorbing the second
% defect, a short log 20-23, and the tip wasted.
% Both operator rules lose.  Longest-log-first is
% worth 930 (24.4% below the optimum): it spends the
% clear butt on the 12-segment beam, near the lowest
% price per segment on the list, and the top is left
% to short logs and a wasted tip.  Highest price per
% segment first is worth 1110 (9.8% below): it takes
% the veneer log, then fills the defect segment into
% a short log at once instead of stepping over it, so
% no sawlog ever fits clear and the whole tail goes
% to short logs -- a zero-waste plan worth less than
% the optimum that wastes two segments.
%
% Scenarios, each re-solved exactly.  Veneer price
% falls to 480: 1170 with 3 3 3 3 3 3 4 4 4 4 3 3 3 3
% 3 3 5 5 5 4 4 4 4 0 -- veneer leaves the plan and
% two sawlogs carry the stem, wasting only the tip.
% A pruned, defect-free stem: 1380 with three sawlogs
% and two pulpwood logs and no waste -- the two
% defects cost 150, and the best clear stem uses no
% veneer at all.  Pulpwood price doubles to 180:
% 1500, veneer off the butt and the entire tail
% pulpwood.  Beam price rises 25% to 700: still 1230
% with the same plan -- the beam stays out of the
% optimum even at the higher price, because taking it
% blocks the veneer log.
diameter = 44:-1:21;
defect = zeros(1, 24);
defect(10) = 1;
defect(18) = 1;
products = [12 28 560 1; 9 32 600 0; 6 26 400 0; ...
            4 22 140 1; 3 15 90 99];

fprintf('PARAM segments %d products %d\n', ...
        length(diameter), size(products, 1));
[plan, value, logs] = stembuck(diameter, products, ...
                               defect);
fprintf('OPT value %.2f plan %s\n', value, ...
        sprintf('%d ', plan));
fprintf('OPT logs %d waste %d\n', size(logs, 1), ...
        sum(plan == 0));

[lplan, lvalue] = greedy(diameter, products, defect, 1);
fprintf('HEUR longest value %.2f plan %s\n', lvalue, ...
        sprintf('%d ', lplan));
[dplan, dvalue] = greedy(diameter, products, defect, 2);
fprintf('HEUR density value %.2f plan %s\n', dvalue, ...
        sprintf('%d ', dplan));

p2 = products;
p2(2, 3) = 480;
[plan2, value2] = stembuck(diameter, p2, defect);
fprintf('SCEN veneer480 value %.2f plan %s\n', value2, ...
        sprintf('%d ', plan2));
[plan2, value2] = stembuck(diameter, products, ...
                           zeros(1, 24));
fprintf('SCEN clearstem value %.2f plan %s\n', value2, ...
        sprintf('%d ', plan2));
p3 = products;
p3(5, 3) = 180;
[plan2, value2] = stembuck(diameter, p3, defect);
fprintf('SCEN pulp180 value %.2f plan %s\n', value2, ...
        sprintf('%d ', plan2));
p4 = products;
p4(1, 3) = 700;
[plan2, value2] = stembuck(diameter, p4, defect);
fprintf('SCEN beam700 value %.2f plan %s\n', value2, ...
        sprintf('%d ', plan2));

function [plan, value] = greedy(diameter, products, ...
                                defect, mode)
    % Cut where you stand: at each segment take the
    % feasible product the rule ranks first -- mode 1
    % the longest (ties to the higher price), mode 2
    % the highest price per segment (ties to the
    % longer log); waste the segment when nothing
    % feasible starts there.  Value from the model
    % definition.
    n = length(diameter);
    plan = zeros(1, n);
    value = 0;
    i = 1;
    while i <= n
        pick = 0;
        picklen = 0;
        bestkey = -Inf;
        for k = 1:size(products, 1)
            len = products(k, 1);
            if i + len - 1 <= n ...
                    && diameter(i + len - 1) ...
                        >= products(k, 2) ...
                    && sum(defect(i:i + len - 1)) ...
                        <= products(k, 4)
                if mode == 1
                    key = len * 10000 + products(k, 3);
                else
                    key = products(k, 3) / len * 10000 ...
                          + len;
                end
                if key > bestkey
                    bestkey = key;
                    pick = k;
                    picklen = len;
                end
            end
        end
        if pick == 0
            i = i + 1;
        else
            plan(i:i + picklen - 1) = pick;
            value = value + products(pick, 3);
            i = i + picklen;
        end
    end
end
