% Reddy Mikks: max 5x1+4x2 s.t. 6x1+4x2<=24, x1+2x2<=6, -x1+x2<=1, x2<=2, x>=0
f=[-5;-4];
A=[6 4; 1 2; -1 1; 0 1];
b=[24;6;1;2];
lb=zeros(2,1);
[x,fval]=linprog(f,A,b,[],[],lb);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', -fval);
