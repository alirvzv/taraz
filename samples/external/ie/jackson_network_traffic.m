% Jackson network traffic equations by fixed-point iteration
gamma1 = 2; gamma2 = 0.5;
lam1 = gamma1; lam2 = gamma2;
for it = 1:500
  new1 = gamma1 + 0.25*lam2;
  new2 = gamma2 + 0.5*lam1;
  lam1 = new1; lam2 = new2;
end
exitRate = 0.5*lam1 + 0.75*lam2;
fprintf('%.10g\n', lam1);
fprintf('%.10g\n', lam2);
fprintf('%.10g\n', exitRate);
fprintf('%.10g\n', lam1/(gamma1 + gamma2));
fprintf('%.10g\n', lam2/(gamma1 + gamma2));
