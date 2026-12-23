x = [-0.4 0 0.4 0.8 1.2];
f = [-0.204 -0.07 -0.006 0.442 1.658];
p = polyfit(x, f, 3);
for k = 1:length(p)
    fprintf('%.10g\n', p(k));
end
fprintf('%.10g\n', polyval(p, -0.3));
