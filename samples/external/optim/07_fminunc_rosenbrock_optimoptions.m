fun=@(x) 100*(x(2)-x(1)^2)^2+(1-x(1))^2;
x0=[-1.9,2];
options=optimoptions('fminunc','Display','off','Algorithm','quasi-newton');
[x,fval]=fminunc(fun,x0,options);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
