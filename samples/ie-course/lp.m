% Production mix LP: maximize 40x + 30y
% s.t. 2x + y <= 100 (labor), x + 2y <= 80 (material), x + y <= 60
f = [-40; -30];
A = [2 1; 1 2; 1 1];
b = [100; 80; 60];
lb = [0; 0];
x = linprog(f, A, b, [], [], lb, []);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', 40*x(1) + 30*x(2));
