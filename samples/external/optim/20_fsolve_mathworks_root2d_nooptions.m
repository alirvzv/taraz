% Solver-only twin of 10_fsolve_mathworks_root2d.m (optimoptions line removed to isolate the optimoptions gap)
fun=@(x) [exp(-exp(-(x(1)+x(2))))-x(2)*(1+x(1)^2); x(1)*cos(x(2))+x(2)*sin(x(1))-0.5];
x0=[0,0];
x=fsolve(fun,x0);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
