rng(42);
fun=@(x) 20+sum(x.^2-10*cos(2*pi*x));
[x,fval]=ga(fun,2,[],[],[],[],[-5.12 -5.12],[5.12 5.12]);
fprintf('%.10g\n', fval);
