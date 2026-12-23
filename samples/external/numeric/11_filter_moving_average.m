x = [1.02 0.95 1.10 0.88 1.15 0.92 1.05 0.99 1.08 0.90 1.12 0.97];
b = ones(1,5)/5;
y = filter(b, 1, x);
for k = 1:length(y)
    fprintf('%.10g\n', y(k));
end
