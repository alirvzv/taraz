% Critical fractile, then uniform quantile and normal quantile by bisection
p = 7; c = 5; salvage = 0;
cu = p - c;
co = c - salvage;
frac = cu/(cu + co);
qUniform = 50 + (80 - 50)*frac;
mu = 50; sigma = 20;
lo = -5; hi = 5;
for it = 1:100
  z = (lo + hi)/2;
  cdf = 0.5*(1 + erf(z/sqrt(2)));
  if cdf < frac
    lo = z;
  else
    hi = z;
  end
end
qNormal = mu + sigma*(lo + hi)/2;
fprintf('%.10g\n', frac);
fprintf('%.10g\n', qUniform);
fprintf('%.10g\n', qNormal);
fprintf('%.10g\n', cu);
fprintf('%.10g\n', co);
