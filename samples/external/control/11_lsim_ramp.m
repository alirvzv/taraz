sys = tf(1, [1 1]);
t = 0:0.1:2;
u = t;
[y, tout] = lsim(sys, u, t);
fprintf('%.10g\n', y(11));
fprintf('%.10g\n', y(21));
