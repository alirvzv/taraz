rng(11); n=20000; lam=0.8; mu=1;
ia=exprnd(1/lam,n,1); sv=exprnd(1/mu,n,1);
w=zeros(n,1);
for i=2:n
 w(i)=max(0,w(i-1)+sv(i-1)-ia(i));
end
fprintf('%.10g\n',mean(w));
fprintf('%.10g\n',mean(sv));
fprintf('%.10g\n',mean(ia));
