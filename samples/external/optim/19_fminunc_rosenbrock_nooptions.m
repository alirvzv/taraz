% Solver-only twin of 07_fminunc_rosenbrock_optimoptions.m (optimoptions line removed to isolate the optimoptions gap)
fun=@(x) 100*(x(2)-x(1)^2)^2+(1-x(1))^2;
x0=[-1.9,2];
[x,fval]=fminunc(fun,x0);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
