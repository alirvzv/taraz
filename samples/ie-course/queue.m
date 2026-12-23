% Queueing: M/M/1 and M/M/c (Erlang C)
lam = 8; mu = 10;
rho = lam/mu;
L = rho/(1-rho);
Lq = rho^2/(1-rho);
W = L/lam;
Wq = Lq/lam;
fprintf('%.10g\n', rho);
fprintf('%.10g\n', L);
fprintf('%.10g\n', Lq);
fprintf('%.10g\n', W);
fprintf('%.10g\n', Wq);
% M/M/c
c = 3; lam2 = 24; mu2 = 10;
a = lam2/mu2;
rho2 = a/c;
s = 0;
for k = 0:c-1
    s = s + a^k/factorial(k);
end
pw = (a^c/(factorial(c)*(1-rho2))) / (s + a^c/(factorial(c)*(1-rho2)));
Lq2 = pw*rho2/(1-rho2);
Wq2 = Lq2/lam2;
fprintf('%.10g\n', pw);
fprintf('%.10g\n', Lq2);
fprintf('%.10g\n', Wq2);
