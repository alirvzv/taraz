% Cutting stock (step 1091): a steel service centre cuts
% 600 cm bars into five ordered lengths.  How many bars
% does the order really need, what do the shop-floor rules
% waste, and which bar length should purchasing buy?
%
% The course set holds lot sizing, facility location and
% project crashing, but no cutting-stock workflow.  Its
% defining lesson is Gilmore-Gomory (1961/1963): the set
% of cutting patterns is too large to write down in
% general, yet the LP over ALL patterns is solvable by
% pricing one new pattern at a time from the dual prices
% (an integer knapsack), and that LP bound is so tight
% that the integer optimum is its ceiling -- the shop
% rules that ignore the pattern structure pay whole extra
% bars.
%
% Model, all data synthetic and stated below.  Stock
% length L = 600 cm; widths w = [270 235 185 180 170] cm
% with demands d = [6 20 19 7 8] pieces (60 pieces,
% 12455 cm of ordered length).  A pattern is a count
% vector fitting one bar; overproduction is allowed and
% counts as scrap.  Minimise bars cut.
%
% Exact solver: cutstock (ext/misc/ext_ie1091.py) --
% column generation on the pattern LP (restricted master
% by HiGHS, pricing by exact knapsack DP), then the
% integer optimum over the generated pool; when it equals
% ceil(bound) the bound itself certifies that no
% ungenerated pattern can do better.  The witness
% re-derives every bound by LP over the fully enumerated
% pattern set and every optimum by DP over demand states,
% two methods sharing no code with the solver.
%
% The LP bound is 21.8333 bars from a pool of 9 patterns
% (35 exist): the fractional plan cuts 3 bars of [2 0 0 0
% 0], 2.5 of [0 2 0 0 0], 1.333 of [0 0 3 0 0], 8 of
% [0 1 1 0 1] and 7 of [0 1 1 1 0] -- the last fills the
% bar to the centimetre (235+185+180 = 600).  The integer
% optimum is 22 bars, exactly ceil(bound), so the bound
% certifies it; waste is 745 cm, 5.6% of the 13200 cm
% bought.  Rounding the LP plan up cuts 23 bars; first-fit
% and best-fit decreasing both cut 25, three bars (13.6%)
% over the optimum, because they commit the long pieces
% first and strand the offcuts.  Dual prices say what one
% more piece of each length costs at the margin, in bars:
% 0.5, 0.5, 0.333, 0.167, 0.167 -- the two short lengths
% ride almost free in the shadow of the long ones.
%
% Scenarios, each re-solved exactly.  Bar length: 550 cm
% needs 25 bars, 650 needs 20, 700 needs 19; at a price of
% 40 + 0.18*L per bar (fixed handling plus steel by
% length) the order costs 3475, 3256, 3140, 3154 -- the
% 650 cm bar is the cheapest purchase, not the standard
% 600.  A 0.5 cm saw kerf (lengths doubled, kerf added to
% every width and to L) raises the optimum to 23 bars:
% the kerf kills the exactly-full pattern [0 1 1 1 0] and
% one whole bar pays for half a centimetre per cut.
% Demand up 20% (rounded up per width) needs 27 bars
% against 30 by first-fit; a rush of ten extra 185 cm
% pieces needs 26; outsourcing the 270 cm length leaves
% 19 bars for the rest.

L = 600;
w = [270 235 185 180 170];
d = [6 20 19 7 8];
m = length(w);

fprintf('PARAM L %d widths %d pieces %d ordered %d\n', ...
        L, m, sum(d), sum(w .* d));
for i = 1:m
    fprintf('WIDTH %d %d %d\n', i, w(i), d(i));
end

[bound, opt, plan, lpplan, duals, info] = cutstock(L, w, d);
fprintf('LP bound %.10f pool %d iters %d certified %d\n', ...
        bound, info(1), info(2), info(3));
fprintf('DUALS %s\n', sprintf('%.10f ', duals));
for r = 1:size(lpplan, 1)
    fprintf('LPPLAN %.10f %s\n', lpplan(r, 1), ...
            sprintf('%d ', lpplan(r, 2:end)));
end
fprintf('OPT bars %d waste %d\n', opt, opt * L - sum(w .* d));
for r = 1:size(plan, 1)
    fprintf('PLAN %d %s\n', plan(r, 1), ...
            sprintf('%d ', plan(r, 2:end)));
end

ffd = fitDecreasing(L, w, d, 1);
bfd = fitDecreasing(L, w, d, 2);
roundup = sum(ceil(lpplan(:, 1) - 1e-9));
fprintf('HEUR ffd %d bfd %d roundup %d\n', ffd, bfd, roundup);

for Ls = [550 600 650 700]
    [bs, os] = cutstock(Ls, w, d);
    price = 40 + 0.18 * Ls;
    fprintf('BARLEN %d bound %.10f opt %d price %.2f cost %.2f\n', ...
            Ls, bs, os, price, os * price);
end

% Saw kerf 0.5 cm: double every length, add 1 (the kerf
% in doubled units) to each width and to L, so a pattern
% of k pieces pays k-1 kerfs inside the bar.
[bk, ok] = cutstock(2 * L + 1, 2 * w + 1, d);
fprintf('SCEN kerf bound %.10f opt %d\n', bk, ok);

d20 = ceil(1.2 * d);
[b2, o2] = cutstock(L, w, d20);
fprintf('SCEN demand20 bound %.10f opt %d ffd %d\n', ...
        b2, o2, fitDecreasing(L, w, d20, 1));

drush = d;
drush(3) = drush(3) + 10;
[br, orr] = cutstock(L, w, drush);
fprintf('SCEN rush185 bound %.10f opt %d\n', br, orr);

[bd, od] = cutstock(L, w(2:end), d(2:end));
fprintf('SCEN drop270 bound %.10f opt %d\n', bd, od);

function bars = fitDecreasing(L, w, d, mode)
    % First-fit (mode 1) / best-fit (mode 2) decreasing:
    % pieces longest first, each into the first / tightest
    % open bar that still holds it, else a new bar.
    pieces = [];
    for i = 1:length(w)
        pieces = [pieces, repmat(w(i), 1, d(i))];
    end
    pieces = sort(pieces, 'descend');
    rem = [];
    for p = pieces
        j = [];
        if mode == 1
            j = find(rem >= p, 1);
        else
            best = inf;
            for k = 1:length(rem)
                if rem(k) >= p && rem(k) - p < best
                    best = rem(k) - p;
                    j = k;
                end
            end
        end
        if isempty(j)
            rem = [rem, L - p];
        else
            rem(j) = rem(j) - p;
        end
    end
    bars = length(rem);
end
