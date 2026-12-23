fun=@(x) x(1)*exp(-x(1)^2-x(2)^2)+(x(1)^2+x(2)^2)/20;
x0=[-0.5;0];
options=optimoptions('fminunc','Display','off');
[x,fval]=fminunc(fun,x0,options);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
