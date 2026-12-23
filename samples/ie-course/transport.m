% Transportation problem: 3 plants, 4 warehouses (balanced)
supply = [100 150 120];
demand = [80 90 110 90];
cost = [4 6 8 5;
        5 4 7 6;
        6 7 5 4];
% variables x_ij row-major, 12 vars
f = reshape(cost', 12, 1);
Aeq = zeros(7, 12);
beq = [supply'; demand'];
for i = 1:3
    for j = 1:4
        Aeq(i, (i-1)*4+j) = 1;
        Aeq(3+j, (i-1)*4+j) = 1;
    end
end
x = linprog(f, [], [], Aeq, beq, zeros(12,1), []);
fprintf('%.10g\n', f'*x);
X = reshape(x, 4, 3)';
fprintf('%.10g\n', sum(X, 2));
fprintf('%.10g\n', sum(X, 1)');
