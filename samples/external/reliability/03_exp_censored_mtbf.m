x=[420 890 1250 1600 2100 2600 3000 3000 3000 3000];
cens=[0 0 0 0 0 0 1 1 1 1];
[mu,ci]=expfit(x,0.05,cens);
[m,lam]=mtbf(sum(x),6);
fprintf('%.10g\n',mu);
fprintf('%.10g\n',1/mu);
fprintf('%.10g\n',m);
fprintf('%.10g\n',lam);
fprintf('%.10g\n',exp(-1000/mu));
