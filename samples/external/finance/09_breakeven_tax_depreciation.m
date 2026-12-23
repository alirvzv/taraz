% Break-even quantity: cash, accounting, after-tax; target-profit quantity
depr = (1000000 - 100000)/10;
margin = 50 - 30;
F = 200000; tax = 0.30;
qCash = F/margin;
qAcct = (F + depr)/margin;
qAfter = (F + depr - depr/(1 - tax))/margin;
qTarget = (F + depr + 70000/(1 - tax))/margin;
atcf = (margin*20000 - F - depr)*(1 - tax) + depr;
fprintf('%.10g\n', depr);
fprintf('%.10g\n', qCash);
fprintf('%.10g\n', qAcct);
fprintf('%.10g\n', qAfter);
fprintf('%.10g\n', qTarget);
fprintf('%.10g\n', atcf);
