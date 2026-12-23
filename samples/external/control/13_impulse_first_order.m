sys = tf(1, [1 2]);
[y, t] = impulse(sys, [0 0.5 1]);
for k = 1:length(y)
    fprintf('%.10g\n', y(k));
end
