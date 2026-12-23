% min -5x1-4x2-6x3 s.t. x1-x2+x3<=20, 3x1+2x2+4x3<=42, 3x1+2x2<=30, x>=0
f=[-5;-4;-6];
A=[1 -1 1; 3 2 4; 3 2 0];
b=[20;42;30];
lb=zeros(3,1);
[x,fval]=linprog(f,A,b,[],[],lb);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', x(3));
fprintf('%.10g\n', fval);
