sys = tf(1, [1 3 2]);
[r, k] = rlocus(sys, [0 0.1 0.2]);
for j = 1:3
    s = sort(real(r(:, j)));
    fprintf('%.10g\n', s(1));
    fprintf('%.10g\n', s(2));
end
