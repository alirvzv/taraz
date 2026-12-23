% Facility location: centre of gravity, Weiszfeld geometric median,
% best single candidate site (1-median) and best pair (2-median,
% exhaustive search over all candidate pairs).
% Customers: rows are [x  y  annual demand]; distances are Euclidean.
cust = [ 2  3 120;
         5  8  80;
         9  4  90;
        12 10  60;
         7  2 100;
        14  6  90];
% Candidate sites: rows are [x  y].
cand = [ 3  4;
         6  6;
        10  5;
        12  8;
         8  3];
n = size(cust, 1);
m = size(cand, 1);

% --- Centre of gravity (demand-weighted centroid) ---
total_demand = sum(cust(:, 3));
cx = sum(cust(:, 1) .* cust(:, 3)) / total_demand;
cy = sum(cust(:, 2) .* cust(:, 3)) / total_demand;
cost_centroid = 0;
for i = 1:n
    d = sqrt((cust(i,1)-cx)^2 + (cust(i,2)-cy)^2);
    cost_centroid = cost_centroid + cust(i,3) * d;
end

% --- Geometric median by Weiszfeld iteration (min weighted distance) ---
mx = cx; my = cy;
for iter = 1:10000
    numx = 0; numy = 0; den = 0;
    for i = 1:n
        d = sqrt((cust(i,1)-mx)^2 + (cust(i,2)-my)^2);
        numx = numx + cust(i,3) * cust(i,1) / d;
        numy = numy + cust(i,3) * cust(i,2) / d;
        den  = den  + cust(i,3) / d;
    end
    newx = numx / den; newy = numy / den;
    step = sqrt((newx-mx)^2 + (newy-my)^2);
    mx = newx; my = newy;
    if step < 1e-12
        break;
    end
end
cost_median = 0;
for i = 1:n
    d = sqrt((cust(i,1)-mx)^2 + (cust(i,2)-my)^2);
    cost_median = cost_median + cust(i,3) * d;
end
saving_median_pct = 100 * (cost_centroid - cost_median) / cost_centroid;

% --- Best single candidate site (1-median over candidates) ---
best1_site = 0; best1_cost = inf;
for j = 1:m
    c = 0;
    for i = 1:n
        d = sqrt((cust(i,1)-cand(j,1))^2 + (cust(i,2)-cand(j,2))^2);
        c = c + cust(i,3) * d;
    end
    if c < best1_cost
        best1_cost = c; best1_site = j;
    end
end

% --- Best pair of candidate sites (2-median, exhaustive) ---
% Each customer is served by the nearer facility; ties go to the first.
best_a = 0; best_b = 0; best2_cost = inf;
best_load_a = 0; best_load_b = 0;
for a = 1:m-1
    for b = a+1:m
        c = 0; load_a = 0; load_b = 0;
        for i = 1:n
            da = sqrt((cust(i,1)-cand(a,1))^2 + (cust(i,2)-cand(a,2))^2);
            db = sqrt((cust(i,1)-cand(b,1))^2 + (cust(i,2)-cand(b,2))^2);
            if da <= db
                c = c + cust(i,3) * da; load_a = load_a + cust(i,3);
            else
                c = c + cust(i,3) * db; load_b = load_b + cust(i,3);
            end
        end
        if c < best2_cost
            best2_cost = c; best_a = a; best_b = b;
            best_load_a = load_a; best_load_b = load_b;
        end
    end
end
saving_pair_pct = 100 * (best1_cost - best2_cost) / best1_cost;

fprintf('%.10g\n', total_demand);
fprintf('%.10g\n', cx);
fprintf('%.10g\n', cy);
fprintf('%.10g\n', cost_centroid);
fprintf('%.10g\n', mx);
fprintf('%.10g\n', my);
fprintf('%.10g\n', cost_median);
fprintf('%.10g\n', saving_median_pct);
fprintf('%.10g\n', best1_site);
fprintf('%.10g\n', best1_cost);
fprintf('%.10g\n', best_a);
fprintf('%.10g\n', best_b);
fprintf('%.10g\n', best2_cost);
fprintf('%.10g\n', best_load_a);
fprintf('%.10g\n', best_load_b);
fprintf('%.10g\n', saving_pair_pct);
