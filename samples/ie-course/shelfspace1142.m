% Retail shelf-space allocation (step 1142): one shelf
% run holds 36 facings and six products compete for
% them.  Each product's daily sales saturate as facings
% grow (space elasticity), and a product only becomes
% visible as a display block once it reaches a threshold
% number of facings, at which point its sales rate steps
% up.  How many facings does each product earn?  The
% course set holds warehouse slotting and assortment
% choice, but never this planogram question between
% them.  Its defining lesson is that shelf space is a
% concentration decision, not a sharing decision: the
% optimum parks products exactly on their thresholds
% and delists the weakest product outright, while the
% sharing rules -- marginal greedy, share in proportion
% to sales potential, equal facings -- spread the shelf
% thin and cross almost no threshold.
%
% Model, all data synthetic and stated below.  Per
% product: A saturation sales (units/day), b facings at
% half of A, margin per unit, threshold facings for a
% display block, uplift of the sales rate once the
% threshold is reached.  With x facings a product sells
% A*x/(x+b) units a day, times (1+uplift) when
% x >= threshold; zero facings means delisted.
%   prod   A    b  margin  thr  uplift
%   1     180   8    1.8    10    0.25
%   2     140   6    2.5    10    0.35
%   3     140   6    2.5    10    0.25
%   4      50   4    1.2     7    0.35
%   5      50   8    3.5     8    0
%   6      90   6    1.8     8    0.35
% Adjacency, eye-level position and replenishment
% labour are outside the model: they do not rank facing
% counts on one shelf run.
%
% Exact solver: shelfspace (ext/misc/ext_ie1142.py),
% dynamic programming over products and facings used.
% The guard test certifies the optimum independently by
% exhaustive enumeration of all 749398 allocations of
% this instance, by a facing-level MILP (SciPy/HiGHS)
% for the scenarios, and by brute-force enumeration on
% 40 seeded small instances.
%
% The optimum earns 895.48 a day with allocation
% 10 10 10 0 3 3: products 1-3 sit exactly on their
% display thresholds, product 4 is delisted outright,
% and products 5-6 keep a thin presence.  All three
% shop rules lose.  Marginal greedy earns 802.87
% (optimum +11.5%): it prices facings one at a time, so
% the cheap early facings of every product win and it
% ends at 8 11 8 1 4 4, crossing one threshold of six.
% Sharing in proportion to sales potential A*margin
% earns 725.13 (+23.5%) at 8 9 9 2 4 4: proportional
% is fair to products and blind to thresholds.  Equal
% facings earn 680.86 (+31.5%): six facings each is
% visible to nobody.
%
% Scenarios, each re-solved exactly.  A longer shelf,
% 42 facings: 978.45 at 10 10 10 1 3 8 -- the extra
% facings buy product 6 its threshold and readmit
% product 4 with a single facing.  A shorter shelf, 30
% facings: 793.75 at 10 10 10 0 0 0 -- the three
% threshold blocks are the whole shelf and products
% 4-6 are all delisted.  No visibility uplift anywhere
% (pure concave space elasticity): 726.66 at
% 9 9 9 1 4 4, and now marginal greedy is exact, as it
% must be without thresholds.  Product 4's margin
% triples to 3.6: 930.84 at 10 10 10 3 1 2 -- it earns
% facings back but still not its threshold.
products = [180 8 1.8 10 0.25; 140 6 2.5 10 0.35; ...
            140 6 2.5 10 0.25; 50 4 1.2 7 0.35; ...
            50 8 3.5 8 0; 90 6 1.8 8 0.35];
shelf = 36;

fprintf('PARAM shelf %d products %d\n', ...
        shelf, size(products, 1));
[alloc, profit, info] = shelfspace(products, shelf);
fprintf('OPT profit %.2f alloc %s\n', profit, ...
        sprintf('%d ', alloc));

galloc = marginalgreedy(products, shelf);
fprintf('HEUR greedy profit %.2f alloc %s\n', ...
        allocprofit(products, galloc), ...
        sprintf('%d ', galloc));
palloc = proportional(products, shelf);
fprintf('HEUR proportional profit %.2f alloc %s\n', ...
        allocprofit(products, palloc), ...
        sprintf('%d ', palloc));
ealloc = equalshare(products, shelf);
fprintf('HEUR equal profit %.2f alloc %s\n', ...
        allocprofit(products, ealloc), ...
        sprintf('%d ', ealloc));

[a2, p2] = shelfspace(products, 42);
fprintf('SCEN longshelf profit %.2f alloc %s\n', p2, ...
        sprintf('%d ', a2));
[a2, p2] = shelfspace(products, 30);
fprintf('SCEN shortshelf profit %.2f alloc %s\n', p2, ...
        sprintf('%d ', a2));
plain = products;
plain(:, 5) = 0;
[a2, p2] = shelfspace(plain, shelf);
fprintf('SCEN nouplift profit %.2f alloc %s\n', p2, ...
        sprintf('%d ', a2));
rich = products;
rich(4, 3) = 3.6;
[a2, p2] = shelfspace(rich, shelf);
fprintf('SCEN margin4 profit %.2f alloc %s\n', p2, ...
        sprintf('%d ', a2));

function p = allocprofit(products, alloc)
    % Total daily margin of an allocation, from the
    % model definition.
    p = 0;
    for i = 1:size(products, 1)
        x = alloc(i);
        if x > 0
            rate = products(i, 1) * x ...
                   / (x + products(i, 2));
            if x >= products(i, 4)
                rate = rate * (1 + products(i, 5));
            end
            p = p + products(i, 3) * rate;
        end
    end
end

function alloc = marginalgreedy(products, shelf)
    % Add facings one at a time where the next facing
    % earns the most; ties to the lower product.
    n = size(products, 1);
    alloc = zeros(1, n);
    for step = 1:shelf
        best = -Inf;
        pick = 0;
        for i = 1:n
            trial = alloc;
            trial(i) = trial(i) + 1;
            gain = allocprofit(products, trial) ...
                   - allocprofit(products, alloc);
            if gain > best + 1e-9
                best = gain;
                pick = i;
            end
        end
        alloc(pick) = alloc(pick) + 1;
    end
end

function alloc = proportional(products, shelf)
    % Share the shelf in proportion to sales potential
    % A*margin, largest remainder rounding.
    w = (products(:, 1) .* products(:, 3))';
    raw = shelf * w / sum(w);
    alloc = floor(raw);
    left = shelf - sum(alloc);
    [~, order] = sort(raw - alloc, 'descend');
    for k = 1:left
        alloc(order(k)) = alloc(order(k)) + 1;
    end
end

function alloc = equalshare(products, shelf)
    % Every product the same facings; the remainder
    % goes to the first products.
    n = size(products, 1);
    alloc = floor(shelf / n) * ones(1, n);
    for k = 1:(shelf - sum(alloc))
        alloc(k) = alloc(k) + 1;
    end
end
