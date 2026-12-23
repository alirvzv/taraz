sys = ss([-1 0; 0 -2], [1; 1], [1 1], 0);
[y, t, x] = lsim(sys, [0; 0], [5; 6], [1; 1]);
fprintf('%.10g\n', y(1));
fprintf('%.10g\n', y(2));
fprintf('%.10g\n', x(2, 1));
fprintf('%.10g\n', x(2, 2));
sys2 = tf(1, [1 1]);
[yz, tz] = lsim(sys2, [0; 1; 2], [0; 1; 2], [], 'zoh');
fprintf('%.10g\n', yz(3));
