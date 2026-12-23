% Equal-payment loan amortization schedule, manual loop
P = 10000; i = 0.12; n = 5;
pay = P*i/(1 - (1+i)^(-n));
bal = P; totInt = 0;
int1 = 0; prin1 = 0; bal1 = 0; bal3 = 0;
for t = 1:n
  intr = bal*i;
  prin = pay - intr;
  bal = bal - prin;
  totInt = totInt + intr;
  if t == 1
    int1 = intr; prin1 = prin; bal1 = bal;
  end
  if t == 3
    bal3 = bal;
  end
end
fprintf('%.10g\n', pay);
fprintf('%.10g\n', int1);
fprintf('%.10g\n', prin1);
fprintf('%.10g\n', bal1);
fprintf('%.10g\n', bal3);
fprintf('%.10g\n', totInt);
fprintf('%.10g\n', bal);
