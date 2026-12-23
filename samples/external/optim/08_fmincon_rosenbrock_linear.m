fun=@(x) 100*(x(2)-x(1)^2)^2+(1-x(1))^2;
x0=[-1,2];
A=[1,2];
b=1;
[x,fval]=fmincon(fun,x0,A,b);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
