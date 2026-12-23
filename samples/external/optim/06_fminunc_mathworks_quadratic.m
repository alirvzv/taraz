fun=@(x) 3*x(1)^2+2*x(1)*x(2)+x(2)^2-4*x(1)+5*x(2);
x0=[1,1];
[x,fval]=fminunc(fun,x0);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
