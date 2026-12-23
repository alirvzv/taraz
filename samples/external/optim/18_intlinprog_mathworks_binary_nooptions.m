% Solver-only twin of 04_intlinprog_mathworks_binary_optimoptions.m (optimoptions line removed to isolate the optimoptions gap)
% Multiple optima exist (fval=-12); print fval and equality LHS 4x1+2x2+x3 (=12) only.
f=[-3;-2;-1];
intcon=3;
A=[1 1 1];
b=7;
Aeq=[4 2 1];
beq=12;
lb=zeros(3,1);
ub=[Inf;Inf;1];
[x,fval]=intlinprog(f,intcon,A,b,Aeq,beq,lb,ub);
fprintf('%.10g\n', fval);
fprintf('%.10g\n', 4*x(1)+2*x(2)+x(3));
