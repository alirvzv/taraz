% Solver-only twin of 16_fminunc_bowlpeak_tutorial.m (optimoptions line removed to isolate the optimoptions gap)
fun=@(x) x(1)*exp(-x(1)^2-x(2)^2)+(x(1)^2+x(2)^2)/20;
x0=[-0.5;0];
[x,fval]=fminunc(fun,x0);
fprintf('%.10g\n', x(1));
fprintf('%.10g\n', x(2));
fprintf('%.10g\n', fval);
