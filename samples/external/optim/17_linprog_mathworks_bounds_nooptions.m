% Solver-only twin of 02_linprog_mathworks_bounds_optimoptions.m (optimoptions line removed to isolate the optimoptions gap)
f=[-1 -1/3];
A=[1 1; 1 1/4; 1 -1; -1/4 -1; -1 -1; -1 1];
b=[2;1;2;1;-1;2];
Aeq=[1 1/4];
beq=1/2;
lb=[-1;-0.5];
ub=[1.5;1.25];
[x,fval]=linprog(f,A,b,Aeq,beq,lb,ub);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
