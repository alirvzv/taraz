sys = tf(25, [1 6 25]);
[y, t] = step(sys, [0.2 0.5 1 2]);
for k = 1:length(y)
    fprintf('%.10g\n', y(k));
end
