% M/G/1 Pollaczek-Khinchine mean wait (minutes) vs service variability
lambdaPerHour = 48; meanServiceMin = 1;
rho = (lambdaPerHour/60)*meanServiceMin;
cvs = [0 0.5 1 2];
fprintf('%.10g\n', rho);
wqHalf = 0;
for i = 1:4
  cv = cvs(i);
  Wq = rho*(1 + cv*cv)/(2*(1 - rho))*meanServiceMin;
  if i == 2
    wqHalf = Wq;
  end
  fprintf('%.10g\n', Wq);
end
fprintf('%.10g\n', (lambdaPerHour/60)*wqHalf);
