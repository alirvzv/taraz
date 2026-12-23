% Aggregate production planning as an LP over 4 periods.
% Variables x = [P(1..4) regular, O(1..4) overtime, I(1..4) inventory,
% B(1..4) backlog]. Balance: I_t - B_t - P_t - O_t - I_{t-1} + B_{t-1}
% = -demand_t (period 1 also carries the opening inventory of 10).
demand = [90 120 110 140];
f = [10; 10; 10; 10; 16; 16; 16; 16; 1; 1; 1; 1; 20; 20; 20; 20];
Aeq = zeros(4, 16);
beq = zeros(4, 1);
for t = 1:4
  Aeq(t,t) = -1;        % regular production
  Aeq(t,4+t) = -1;      % overtime
  Aeq(t,8+t) = 1;       % ending inventory
  Aeq(t,12+t) = -1;     % ending backlog
  if t > 1
    Aeq(t,8+t-1) = -1;
    Aeq(t,12+t-1) = 1;
  end
  beq(t) = -demand(t);
end
beq(1) = 10 - demand(1);
lb = zeros(16, 1);
ub = [100; 100; 100; 100; 30; 30; 30; 30; ...
      1000000; 1000000; 1000000; 1000000; ...
      1000000; 1000000; 1000000; 1000000];
[x, fval] = linprog(f, [], [], Aeq, beq, lb, ub);
sumP = 0; sumO = 0; sumB = 0;
for t = 1:4
  sumP = sumP + x(t);
  sumO = sumO + x(4+t);
  sumB = sumB + x(12+t);
end
fprintf('%.10g\n', fval);
fprintf('%.10g\n', sumP);
fprintf('%.10g\n', sumO);
fprintf('%.10g\n', x(12));
fprintf('%.10g\n', sumB);
for t = 1:4
  fprintf('%.10g\n', x(t));
end
for t = 1:4
  fprintf('%.10g\n', x(4+t));
end
