% Demand forecasting: moving average, exp smoothing, trend
demand = [120 135 128 142 150 147 160 158 172 169 180 188];
ma3 = mean(demand(10:12));
alpha = 0.3;
F = demand(1);
for t = 2:12
    F = alpha*demand(t-1) + (1-alpha)*F;
end
F13 = alpha*demand(12) + (1-alpha)*F;
months = 1:12;
p = polyfit(months, demand, 1);
trend13 = polyval(p, 13);
% MAD of 3-month MA over months 4..12
err = 0;
for t = 4:12
    err = err + abs(demand(t) - mean(demand(t-3:t-1)));
end
mad = err/9;
fprintf('%.10g\n', ma3);
fprintf('%.10g\n', F13);
fprintf('%.10g\n', p(1));
fprintf('%.10g\n', trend13);
fprintf('%.10g\n', mad);
