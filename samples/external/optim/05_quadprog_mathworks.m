H=[1 -1; -1 2];
f=[-2;-6];
A=[1 1; -1 2; 2 1];
b=[2;2;3];
[x,fval]=quadprog(H,f,A,b);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
