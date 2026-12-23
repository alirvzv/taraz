% Regression, correlation, two-sample t-test
x = [1 2 3 4 5 6 7 8 9 10]';
y = [2.1 3.9 6.2 7.8 10.1 11.9 14.2 15.8 18.1 19.9]';
p = polyfit(x, y, 1);
r = corrcoef(x, y);
a = [12.1 11.8 12.4 12.0 11.9 12.2 12.3 11.7];
b = [12.6 12.9 12.4 12.8 13.0 12.5 12.7 12.9];
[h, pval] = ttest2(a, b);
fprintf('%.10g\n', p(1));
fprintf('%.10g\n', p(2));
fprintf('%.10g\n', r(1,2));
fprintf('%.10g\n', mean(a));
fprintf('%.10g\n', mean(b));
fprintf('%.10g\n', pval);
