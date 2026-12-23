% Wyndor: max 3x1+5x2 s.t. x1<=4, 2x2<=12, 3x1+2x2<=18, x>=0
f=[-3;-5];
A=[1 0; 0 2; 3 2];
b=[4;12;18];
lb=zeros(2,1);
[x,fval]=linprog(f,A,b,[],[],lb);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', -fval);
