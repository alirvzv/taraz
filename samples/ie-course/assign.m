% Assignment problem 4x4 via LP (totally unimodular) + break-even
cost = [9 2 7 8;
        6 4 3 7;
        5 8 1 8;
        7 6 9 4];
f = reshape(cost', 16, 1);
Aeq = zeros(8, 16);
for i = 1:4
    for j = 1:4
        Aeq(i, (i-1)*4+j) = 1;
        Aeq(4+j, (i-1)*4+j) = 1;
    end
end
x = linprog(f, [], [], Aeq, ones(8,1), zeros(16,1), []);
fprintf('%.10g\n', f'*x);
% break-even: fixed 50000, price 120, variable cost 70
fprintf('%.10g\n', 50000/(120-70));
