fun=@(x) [exp(-exp(-(x(1)+x(2))))-x(2)*(1+x(1)^2); x(1)*cos(x(2))+x(2)*sin(x(1))-0.5];
x0=[0,0];
options=optimoptions('fsolve','Display','off');
x=fsolve(fun,x0,options);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
