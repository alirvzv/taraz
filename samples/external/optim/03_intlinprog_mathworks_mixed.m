f=[8;1];
intcon=2;
A=[-1 -2; -4 -1; 2 1];
b=[14;-33;20];
[x,fval]=intlinprog(f,intcon,A,b);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
